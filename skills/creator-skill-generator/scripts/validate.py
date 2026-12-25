#!/usr/bin/env python3
"""Check a skill folder, prove its quotes are real, and pack it for upload.

Usage:
  python3 scripts/validate.py SKILL_FOLDER
  python3 scripts/validate.py SKILL_FOLDER --corpus WORK/corpus
  python3 scripts/validate.py SKILL_FOLDER --corpus WORK/corpus --zip dist

Checks: the Agent Skills spec, limits that claude.ai and Codex add, broken links,
leftover placeholders, secrets, hidden characters and script syntax. With --corpus
it also finds every cited quote in the source it names.

Quote format it understands:
  > "exact words from the source" [S001#3]
  He calls this "the exact words" [S002].
  A line used in two pieces, "exact words" [S002, S007].
A quote it cannot pair with its citation is reported, never skipped in silence.

Exit codes: 0 = pass (warnings allowed), 1 = errors, 2 = bad arguments.
--zip only writes the file when there are no errors. Python 3.9+, standard library only.
"""
from __future__ import annotations

import argparse
import ast
import json
import re
import sys
import unicodedata
import zipfile
from pathlib import Path

ALLOWED = {"name", "description", "license", "compatibility", "metadata", "allowed-tools"}
TEXT_SUFFIXES = {".md", ".txt", ".json", ".yaml", ".yml", ".py", ".sh", ".js", ".ts", ".html", ".csv", ".toml"}
SKIP_PARTS = {"__pycache__", "node_modules", ".git"}
SECRETS = re.compile(
    r"\bsk-[A-Za-z0-9_-]{20,}|\bAKIA[0-9A-Z]{16}\b|\bgh[pousr]_[A-Za-z0-9]{30,}|\bgithub_pat_\w{30,}"
    r"|\bxox[abprs]-[\w-]{10,}|\bAIza[\w-]{30,}|-----BEGIN [A-Z ]*PRIVATE KEY-----|\bA{12,}[\w%]{40,}")
HOME_PATH = re.compile(r"(?<![\w/])/(?:Users|home)/(?!you\b|name\b|user\b)[\w.-]+/|\b[A-Z]:\\Users\\")
PLACEHOLDER = re.compile(r"\{\{[^}\n]*\}\}|\bTODO\b|\bTBD\b|\bFIXME\b|\b[Ll]orem ipsum\b")
HIDDEN = re.compile("[\u200b\u200e\u200f\u202a-\u202e\u2060-\u2069\U000e0000-\U000e007f]")
CITATION = r"\[(S\d{3,}(?:#\d+)?(?:\s*[,;]\s*S\d{3,}(?:#\d+)?)*)\]"
BLOCK = re.compile(r"(?:^[ \t]*>[^\n]*(?:\n|\Z))+", re.M)
LINE = r"(?:[^{0}\n]|\n(?!\s*\n))"  # any character except the ones named, within one paragraph
INLINE = re.compile(
    "(?:\"(" + LINE.replace("{0}", '"') + "{3,}?)\""
    "|“((?:" + LINE.replace("{0}", "“”") + "|“[^“”]*”){3,}?)”"
    r"|(?<!\w)['‘]([^\n]{3,}?)['’])"
    r"[.,;:]?\s*(?:[(—–-]\s*)?(?:(?:see|from|in|cf\.?)\s+)?" + CITATION)
MARKER = re.compile(r"^\[\[(S\d+(?:#\d+)?)\]\]$", re.M)


class Report:
    def __init__(self) -> None:
        self.errors: list[str] = []
        self.warnings: list[str] = []
        self.quotes = 0

    def error(self, message: str) -> None:
        self.errors.append(message)

    def warn(self, message: str) -> None:
        self.warnings.append(message)


def unquote(value: str) -> str:
    value = value.strip()
    if len(value) >= 2 and value[0] == value[-1] == '"':
        try:
            return json.loads(value)
        except ValueError:
            return value[1:-1]
    if len(value) >= 2 and value[0] == value[-1] == "'":
        return value[1:-1].replace("''", "'")
    return re.sub(r"\s+#.*$", "", value)


def parse_frontmatter(text: str) -> tuple[dict, str, list[str]]:
    """Read the small part of YAML that skill frontmatter uses."""
    match = re.match(r"---[ \t]*\n(.*?)\n---[ \t]*(?:\n|\Z)", text, re.S)
    if not match:
        raise ValueError("SKILL.md must start with YAML frontmatter between two --- lines")
    data: dict = {}
    problems: list[str] = []
    lines = match.group(1).split("\n")
    index = 0
    while index < len(lines):
        line = lines[index]
        index += 1
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        entry = re.match(r"([\w-]+):(?:[ \t]+(.*)|)$", line)
        if not entry:
            problems.append(f"cannot read frontmatter line: {line[:80]}")
            continue
        key, value = entry.group(1), (entry.group(2) or "").strip()
        nested = []
        while index < len(lines) and (not lines[index].strip() or lines[index][0] in " \t"):
            nested.append(lines[index])
            index += 1
        if key in data:
            problems.append(f"frontmatter repeats '{key}'")
        if re.fullmatch(r"[>|][+-]?", value):
            joiner = "\n" if value[0] == "|" else " "
            data[key] = joiner.join(part.strip() for part in nested).strip()
        elif not value and any(part.strip() for part in nested):
            children = {}
            for part in filter(str.strip, nested):
                child = re.match(r"\s+([\w.-]+):\s*(.*)$", part)
                if child:
                    children[child.group(1)] = unquote(child.group(2))
                else:
                    problems.append(f"cannot read frontmatter line: {part.strip()[:80]}")
            data[key] = children
        else:
            if value[:1] not in "\"'" and re.search(r":\s", value):
                problems.append(f"'{key}' contains a colon, so YAML needs it in double quotes")
            if value[:1] in "\"'" and (len(value) < 2 or value[-1] != value[0]):
                problems.append(f"'{key}' has an unclosed quote")
            data[key] = " ".join([unquote(value), *(p.strip() for p in nested if p.strip())])
    return data, text[match.end():], problems


def check_frontmatter(folder: Path, data: dict, report: Report) -> None:
    for key in sorted(set(data) - ALLOWED):
        report.error(f"frontmatter field '{key}' is not in the Agent Skills spec, so claude.ai rejects the upload")
    name, description = data.get("name", ""), data.get("description", "")
    if not isinstance(name, str) or not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", name) or len(name) > 64:
        report.error("name must be 1 to 64 characters: lowercase letters, digits and single hyphens")
    else:
        if name != folder.name:
            report.error(f"name '{name}' must match the folder name '{folder.name}'")
        if re.search(r"claude|anthropic", name):
            report.error("name cannot contain 'claude' or 'anthropic' (reserved on claude.ai)")
        if "-" not in name:
            report.warn("one-word name. Recent Codex versions choose skills by name alone, so say what it does")
    if not isinstance(description, str) or not description.strip():
        report.error("description is missing")
    else:
        if len(description) > 1024:
            report.error(f"description is {len(description)} characters. The limit is 1024")
        if re.search(r"[<>]", description):
            report.error("description cannot contain < or >")
        if not re.search(r"\b(?:use|when|whenever|for)\b", description, re.I) or len(description) < 60:
            report.warn("description should say what the skill does and when to use it")
        if re.match(r"\s*(?:I|You|This skill)\b", description):
            report.warn("start the description with a verb, for example 'Write ...'")
    if len(str(data.get("compatibility", ""))) > 500:
        report.error("compatibility is over 500 characters")
    if "metadata" in data and not isinstance(data["metadata"], dict):
        report.error("metadata must be a map of keys and values")


def bundle_files(folder: Path) -> list[Path]:
    return [p for p in sorted(folder.rglob("*")) if p.is_file() and p.name != ".DS_Store"
            and not p.name.endswith(".pyc") and not SKIP_PARTS & set(p.relative_to(folder).parts)]


def without_code(text: str) -> str:
    return re.sub(r"^(`{3,}|~{3,}).*?^\1[`~]*[ \t]*$", "", text, flags=re.S | re.M)


def linked_paths(text: str) -> set[str]:
    links = set(re.findall(r"\]\((?!https?:|mailto:|#)([^)\s#]+)", without_code(text)))
    links |= set(re.findall(r"(?<![\w/.-])((?:references|scripts|assets|agents)/[\w./-]*\w\.\w+)", text))
    return {link[2:] if link.startswith("./") else link for link in links}


def check_files(folder: Path, body: str, report: Report) -> dict[str, str]:
    texts: dict[str, str] = {}
    root = folder.resolve()
    for path in bundle_files(folder):
        relative = path.relative_to(folder).as_posix()
        if path.is_symlink() or root not in path.resolve().parents:
            report.error(f"{relative}: links to a file outside the skill")
            continue
        if path.suffix.lower() not in TEXT_SUFFIXES:
            continue
        try:
            text = path.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            report.error(f"{relative}: not UTF-8 text")
            continue
        texts[relative] = text
        if SECRETS.search(text):
            report.error(f"{relative}: contains something that looks like a password or API key")
        if HOME_PATH.search(text):
            report.error(f"{relative}: contains a path from your computer. Use a path relative to the skill")
        hidden = HIDDEN.search(text)
        if hidden:
            label = unicodedata.name(hidden.group(), f"U+{ord(hidden.group()):04X}")
            report.error(f"{relative}: contains a hidden character ({label})")
        if path.suffix == ".md":
            found = PLACEHOLDER.search(re.sub(r"`[^`\n]+`", "", without_code(text)))
            if found:
                report.error(f"{relative}: leftover placeholder '{found.group()}'")
        if path.suffix == ".py":
            try:
                ast.parse(text)
            except SyntaxError as error:
                report.error(f"{relative}: Python syntax error on line {error.lineno}")
        if path.suffix == ".json":
            try:
                json.loads(text)
            except ValueError as error:
                report.error(f"{relative}: invalid JSON ({error})")
    for link in sorted(linked_paths(body)):
        if ".." in Path(link).parts or not (folder / link).exists():
            report.error(f"SKILL.md points to {link}, which does not exist")
    for relative in texts:
        if relative.startswith("references/") and relative not in body:
            report.warn(f"{relative} is never mentioned in SKILL.md, so agents will not find it")
    lines, words = len(body.splitlines()), len(body.split())
    if lines > 500 or words > 3700:
        report.warn(f"SKILL.md is long ({lines} lines, {words} words). Move detail into references/")
    return texts


def check_openai(texts: dict[str, str], name: str, report: Report) -> None:
    text = texts.get("agents/openai.yaml")
    if text is None:
        return
    prompt = re.search(r"^\s+default_prompt:\s*(.+)$", text, re.M)
    if prompt and not re.search(rf"\${re.escape(str(name))}(?![\w-])", prompt.group(1)):
        report.warn(f"agents/openai.yaml: default_prompt should mention ${name}")
    short = re.search(r"^\s+short_description:\s*(.+)$", text, re.M)
    if short and not 25 <= len(unquote(short.group(1))) <= 64:
        report.warn("agents/openai.yaml: short_description should be 25 to 64 characters")


def normal(text: str) -> str:
    text = unicodedata.normalize("NFKC", text)
    text = text.translate({0x2018: "'", 0x2019: "'", 0x201C: '"', 0x201D: '"', 0x2014: "-", 0x2013: "-"})
    return " ".join(re.sub(r"-{2,}", "-", text).split())


def read_corpus(folder: Path) -> dict[str, str]:
    pieces: dict[str, str] = {}
    for path in sorted(folder.glob("S*.txt")):
        parts = MARKER.split(path.read_text(encoding="utf-8"))
        for label, text in zip(parts[1::2], parts[2::2]):
            pieces[label] = normal(text)
    return pieces


def find_quotes(text: str) -> tuple[list[tuple[str, str]], int, str]:
    """Return (quote, citation) pairs, the count of uncited block quotes, and the text without quotes.

    A citation may name several pieces: "S002, S007".
    """
    text = re.sub(r"^```.*?^```", "", text, flags=re.S | re.M)
    quotes: list[tuple[str, str]] = []
    uncited = 0

    def block(match: re.Match) -> str:
        nonlocal uncited
        content = " ".join(re.sub(r"^[ \t]*>[ \t]?", "", line) for line in match.group().splitlines()).strip()
        parts = re.split(CITATION, content)
        for quote, label in zip(parts[0::2], parts[1::2]):
            quote = quote.strip(" \t—–-(),.;:*_")
            if quote[:1] in "\"“" :
                quote = quote[1:]
            if quote[-1:] in "\"”":
                quote = quote[:-1]
            if quote.strip():
                quotes.append((quote.strip(), label))
        if len(parts) == 1 and content[:1] in "\"“":
            uncited += 1
        return "\n"

    rest = BLOCK.sub(block, text)
    quotes += [(m.group(1) or m.group(2) or m.group(3), m.group(4)) for m in INLINE.finditer(rest)]
    return quotes, uncited, INLINE.sub(" ", rest)


def split_labels(labels: str) -> list[str]:
    return re.findall(r"S\d+(?:#\d+)?", labels)


def source_text(corpus: dict[str, str], label: str) -> str | None:
    if label in corpus:
        return corpus[label]
    if "#" in label:
        return None
    return " \n ".join(text for key, text in corpus.items() if key.split("#")[0] == label) or None


def contains(source: str, quote: str) -> bool:
    """True when every part of the quote, split at [...], appears in order."""
    position = 0
    for fragment in re.split(r"\s*(?:\[\.\.\.\]|\[…\])\s*", normal(quote)):
        fragment = fragment.rstrip(".,;:")
        found = source.find(fragment, position)
        if found < 0:
            return False
        position = found + len(fragment)
    return True


def check_quotes(texts: dict[str, str], corpus: dict[str, str], report: Report) -> None:
    quoted_words: dict[str, int] = {}
    shingles = set()
    size = 12
    for text in corpus.values():
        words = re.findall(r"\w+", text.casefold())
        shingles.update(tuple(words[i:i + size]) for i in range(len(words) - size + 1))
    counted = set()
    for relative, text in texts.items():
        if not relative.endswith(".md"):
            continue
        quotes, uncited, rest = find_quotes(text)
        # Citations without a quote still have to name a real piece.
        for match in re.finditer(CITATION, rest):
            for label in split_labels(match.group(1)):
                if source_text(corpus, label) is None:
                    report.error(f"{relative}: cites [{label}], which is not in the corpus (held-out pieces cannot be cited)")
            before = re.split(CITATION, rest[:match.start()].rsplit("\n", 1)[-1])[-1]
            if re.search(r"[\"“”]", before):
                report.warn(f"{relative}: could not check the quote before [{match.group(1)}]. "
                            'Write it as "exact words" [S001], with the citation right after the quote')
        for quote, labels in quotes:
            sources = {label: source_text(corpus, label) for label in split_labels(labels)}
            unknown = [label for label, source in sources.items() if source is None]
            for label in unknown:
                report.error(f"{relative}: cites [{label}], which is not in the corpus (held-out pieces cannot be cited)")
            if unknown:
                continue
            missing = [label for label, source in sources.items() if not contains(source, quote)]
            if missing:
                report.error(f'{relative}: quote not found in [{", ".join(missing)}]: "{quote[:90]}"')
                continue
            label = next(iter(sources))
            report.quotes += 1
            if (label, normal(quote)) not in counted:
                counted.add((label, normal(quote)))
                base = label.split("#")[0]
                quoted_words[base] = quoted_words.get(base, 0) + len(quote.split())
        if uncited:
            report.warn(f"{relative}: {uncited} quoted block(s) without a source ID like [S001]")
        words = re.findall(r"\w+", normal(rest).casefold())
        copied = next((i for i in range(len(words) - size + 1) if tuple(words[i:i + size]) in shingles), None)
        if copied is not None:
            report.warn(f'{relative}: copies the source without citing it: "{" ".join(words[copied:copied + size])}"')
    for base, count in quoted_words.items():
        total = sum(len(t.split()) for key, t in corpus.items() if key.split("#")[0] == base)
        if count > 100 and count > total * 0.25:
            report.warn(f"{base}: the skill quotes {count} of its {total} words. Quote less and describe more")
    if not report.quotes:
        report.warn("no cited quotes found, so nothing ties this skill to its sources")


def write_zip(folder: Path, target: Path) -> Path:
    target.mkdir(parents=True, exist_ok=True)
    output = target / f"{folder.name}.zip"
    with zipfile.ZipFile(output, "w", zipfile.ZIP_DEFLATED) as archive:
        for path in bundle_files(folder):
            relative = path.relative_to(folder)
            if relative.parts[0] == "evals":
                continue
            info = zipfile.ZipInfo((Path(folder.name) / relative).as_posix(), (2020, 1, 1, 0, 0, 0))
            info.compress_type = zipfile.ZIP_DEFLATED
            info.external_attr = (0o755 if path.suffix in {".py", ".sh"} else 0o644) << 16
            archive.writestr(info, path.read_bytes())
    return output


def validate(folder: Path, corpus: Path | None = None) -> Report:
    report = Report()
    if "SKILL.md" not in {p.name for p in folder.iterdir()}:
        report.error("no SKILL.md in this folder (the name is case-sensitive)")
        return report
    try:
        data, body, problems = parse_frontmatter((folder / "SKILL.md").read_text(encoding="utf-8").replace("\r\n", "\n"))
    except (ValueError, UnicodeDecodeError) as error:
        report.error(str(error))
        return report
    for problem in problems:
        report.error(problem)
    check_frontmatter(folder, data, report)
    if len(body.split()) < 40:
        report.error("SKILL.md has almost no instructions")
    texts = check_files(folder, body, report)
    check_openai(texts, data.get("name", ""), report)
    if corpus:
        check_quotes(texts, read_corpus(corpus), report)
    return report


def main() -> int:
    parser = argparse.ArgumentParser(description="Validate a skill folder and optionally zip it.")
    parser.add_argument("skill", help="Folder that contains SKILL.md")
    parser.add_argument("--corpus", help="Corpus folder from collect.py, to verify quotes")
    parser.add_argument("--zip", metavar="FOLDER", help="Write NAME.zip here if there are no errors")
    parser.add_argument("--json", action="store_true", help="Print machine-readable output")
    args = parser.parse_args()
    folder = Path(args.skill).expanduser().resolve()
    if not folder.is_dir():
        parser.error(f"{args.skill} is not a folder")
    corpus = Path(args.corpus).expanduser() if args.corpus else None
    if corpus and not any(corpus.glob("S*.txt")):
        parser.error(f"no corpus text in {args.corpus}")
    report = validate(folder, corpus)
    archive = write_zip(folder, Path(args.zip).expanduser()) if args.zip and not report.errors else None
    if args.json:
        print(json.dumps({"pass": not report.errors, "errors": report.errors, "warnings": report.warnings,
                          "verified_quotes": report.quotes, "zip": str(archive) if archive else None}, indent=2, ensure_ascii=False))
    else:
        for message in report.errors:
            print(f"ERROR  {message}")
        for message in report.warnings:
            print(f"WARN   {message}")
        if corpus:
            print(f"Quotes found in their source: {report.quotes}")
        if archive:
            print(f"Zip: {archive}")
        print(f"Result: {len(report.errors)} error(s), {len(report.warnings)} warning(s)")
    return 1 if report.errors else 0


if __name__ == "__main__":
    sys.exit(main())
