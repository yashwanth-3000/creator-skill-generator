#!/usr/bin/env python3
"""Turn a creator's files and links into a clean, numbered corpus.

Usage:
  python3 scripts/collect.py SOURCE [SOURCE ...] --out WORK/corpus

SOURCE can be:
  a text file        .txt .md .html .srt .vtt .docx .json .jsonl .csv
  a folder           every supported file inside it
  an X/Twitter archive   the unzipped folder, or its data/tweets.js
  a YouTube link     video, playlist or channel (needs yt-dlp, or uvx)
  a web link         an article, or an RSS/Atom feed

Output:
  WORK/corpus/S001.txt ...    source text, each piece marked [[S001]] or [[S001#3]]
  WORK/corpus/manifest.json   titles, origins and word counts
  WORK/holdout/               pieces set aside for testing. Do not read these
                              while writing the skill.

Short posts: put a line holding only ===== between posts in a .txt file and each
one becomes its own piece.

Exit codes: 0 = done (some sources may have been skipped, see output), 1 = nothing
collected, 2 = bad arguments. Python 3.9+, standard library only.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import html
import io
import json
import re
import shutil
import subprocess
import sys
import tempfile
import urllib.error
import urllib.request
import xml.etree.ElementTree as ET
import zipfile
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import parse_qs, urlparse

MAX_BYTES = 20_000_000
TEXT_KEYS = ("full_text", "text", "content", "body", "caption", "transcript", "post", "tweet")
SUFFIXES = {".txt", ".md", ".markdown", ".html", ".htm", ".srt", ".vtt", ".docx", ".json", ".jsonl", ".js", ".csv"}
SEPARATOR = re.compile(r"^\s*={5,}\s*$", re.M)
MARKER = re.compile(r"\[\[(S\d+(?:#\d+)?)\]\]")


class Skip(Exception):
    """This source cannot be used. The message is shown to the user."""


class Source:
    def __init__(self, title: str, origin: str, kind: str, pieces: list[str]):
        self.title, self.origin, self.kind = title, origin, kind
        self.pieces = [p for p in (tidy(piece) for piece in pieces) if p]


def tidy(text: str) -> str:
    text = text.replace("\r\n", "\n").replace("\r", "\n").replace("\u00a0", " ").replace("\ufeff", "")
    # Corpus text must not be able to forge its own citation markers.
    text = MARKER.sub(r"(\1)", text)
    text = re.sub("[\u200b\u200e\u200f\u202a-\u202e\u2060-\u2069\U000e0000-\U000e007f]", "", text)
    text = re.sub(r"[ \t]+", " ", text)
    text = re.sub(r" ?\n ?", "\n", text)
    return re.sub(r"\n{3,}", "\n\n", text).strip()


class PageText(HTMLParser):
    """Readable text from HTML. Prefers <article>, then <main>, then <body>.

    Blocks that are mostly links (menus, tag lists, "related posts") are dropped.
    """

    DROP = {"script", "style", "noscript", "nav", "footer", "aside", "form", "svg", "template", "button", "iframe"}
    BLOCK = {"p", "div", "li", "h1", "h2", "h3", "h4", "h5", "h6", "blockquote", "pre", "section", "tr", "td", "ul",
             "ol", "dd", "dt", "article", "main", "header"}

    HIDDEN_ROLES = {"navigation", "contentinfo", "search", "banner"}
    HIDDEN_CLASSES = {"noprint", "reference", "references", "reflist", "footnotes", "catlinks", "mw-editsection"}
    VOID = {"area", "base", "br", "col", "embed", "hr", "img", "input", "link", "meta", "source", "track", "wbr"}

    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.inside: list[str] = []  # open tags of the same name inside a dropped element
        self.drop = self.link = 0
        self.in_title = False
        self.title = ""
        self.depth = {"article": 0, "main": 0}
        self.blocks: list[tuple[str, bool, bool]] = []
        self.current: list[str] = []
        self.linked = 0

    def _close_block(self) -> None:
        text = tidy("".join(self.current))
        if text and self.linked < len(text) * 0.6:
            self.blocks.append((text, self.depth["article"] > 0, self.depth["main"] > 0))
        self.current, self.linked = [], 0

    def _is_clutter(self, tag, attrs) -> bool:
        found = dict(attrs)
        classes = set((found.get("class") or "").lower().split())
        return tag not in self.VOID | {"html", "body", "main", "article"} and (
            "hidden" in found or found.get("aria-hidden") == "true"
            or found.get("role") in self.HIDDEN_ROLES or bool(classes & self.HIDDEN_CLASSES))

    def handle_starttag(self, tag, attrs):
        if self.inside:
            if tag == self.inside[0]:
                self.inside.append(tag)
            return
        if self._is_clutter(tag, attrs):
            if tag in self.BLOCK:
                self._close_block()
            self.inside.append(tag)
            return
        if tag in self.BLOCK:
            self._close_block()
        if tag in self.DROP:
            self.drop += 1
        elif tag == "title" and not self.title:
            self.in_title = True
        elif tag in self.depth:
            self.depth[tag] += 1
        elif tag == "a":
            self.link += 1
        elif tag == "br":
            self.current.append("\n")

    def handle_endtag(self, tag):
        if self.inside:
            if tag == self.inside[0]:
                self.inside.pop()
            return
        if tag in self.BLOCK:
            self._close_block()
        if tag in self.DROP:
            self.drop = max(0, self.drop - 1)
        elif tag == "title":
            self.in_title = False
        elif tag in self.depth:
            self.depth[tag] = max(0, self.depth[tag] - 1)
        elif tag == "a":
            self.link = max(0, self.link - 1)

    def handle_data(self, data):
        if self.inside:
            return
        if self.in_title:
            self.title += data
        elif not self.drop:
            value = re.sub(r"\s+", " ", data)
            self.current.append(value)
            if self.link:
                self.linked += len(value.strip())

    def result(self) -> str:
        self._close_block()
        for column in (1, 2):
            chosen = "\n\n".join(block[0] for block in self.blocks if block[column])
            if len(chosen.split()) >= 50:
                return chosen
        return "\n\n".join(block[0] for block in self.blocks)


def from_html(markup: str) -> tuple[str, str]:
    parser = PageText()
    parser.feed(markup)
    parser.close()
    return " ".join(parser.title.split()), parser.result()


def from_captions(text: str) -> str:
    """Plain text from .srt or .vtt, without timings or rolling duplicates."""
    lines: list[str] = []
    skipping = False
    for raw in text.splitlines():
        line = raw.strip()
        if not line:
            skipping = False
            continue
        if re.match(r"(NOTE|STYLE|REGION)\b", line):
            skipping = True
        if skipping or line.isdigit() or "-->" in line or re.match(r"(WEBVTT|Kind:|Language:)", line):
            continue
        line = html.unescape(re.sub(r"<[^>]+>", "", line)).strip()
        if line and (not lines or lines[-1] != line):
            lines.append(line)
    return " ".join(lines)


def from_docx(path: Path) -> str:
    try:
        with zipfile.ZipFile(path) as archive:
            info = archive.getinfo("word/document.xml")
            if info.file_size > MAX_BYTES:
                raise Skip("document is too large")
            root = ET.fromstring(archive.read(info))
    except (zipfile.BadZipFile, KeyError, ET.ParseError) as error:
        raise Skip(f"not a readable .docx file ({error})") from error
    space = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
    return "\n\n".join("".join(node.text or "" for node in p.iter(f"{space}t")) for p in root.iter(f"{space}p"))


def pick_text(row: object) -> str:
    if isinstance(row, str):
        return row
    if not isinstance(row, dict):
        return ""
    row = row.get("tweet") if isinstance(row.get("tweet"), dict) else row
    lowered = {str(key).lower(): value for key, value in row.items()}
    for key in TEXT_KEYS:
        if isinstance(lowered.get(key), str):
            return lowered[key]
    return ""


def posts_from_rows(rows: list, replies: bool) -> list[str]:
    posts = []
    for row in rows:
        tweet = row.get("tweet", row) if isinstance(row, dict) else row
        text = html.unescape(pick_text(row))
        if text.startswith("RT @"):
            continue
        if not replies and isinstance(tweet, dict) and tweet.get("in_reply_to_status_id"):
            continue
        posts.append(text)
    return posts


def from_json(text: str, replies: bool) -> list[str]:
    text = re.sub(r"^\s*window\.YTD\.\w+\.part\d+\s*=\s*", "", text)
    try:
        data = json.loads(text)
    except ValueError:
        try:
            data = [json.loads(line) for line in text.splitlines() if line.strip()]
        except ValueError as error:
            raise Skip(f"not valid JSON ({error})") from error
    if isinstance(data, dict):
        lists = [value for value in data.values() if isinstance(value, list)]
        data = max(lists, key=len) if lists and not pick_text(data) else [data]
    if not isinstance(data, list):
        raise Skip("no list of posts found in this JSON")
    posts = posts_from_rows(data, replies)
    if not any(p.strip() for p in posts):
        raise Skip("no post text found. Expected one of these keys: " + ", ".join(TEXT_KEYS))
    return posts


def from_csv(text: str, replies: bool) -> list[str]:
    csv.field_size_limit(MAX_BYTES)
    rows = list(csv.DictReader(io.StringIO(text)))
    posts = posts_from_rows(rows, replies)
    if not any(p.strip() for p in posts):
        raise Skip("no text column found. Name it one of: " + ", ".join(TEXT_KEYS))
    return posts


def read_file(path: Path, replies: bool) -> Source:
    if path.stat().st_size > MAX_BYTES:
        raise Skip("file is over 20 MB. Split it or export only the text")
    suffix = path.suffix.lower()
    if suffix == ".docx":
        return Source(path.stem, path.name, "document", [from_docx(path)])
    text = path.read_text(encoding="utf-8-sig", errors="replace")
    if suffix in {".json", ".jsonl", ".js"}:
        return Source(path.stem, path.name, "posts", from_json(text, replies))
    if suffix == ".csv":
        return Source(path.stem, path.name, "posts", from_csv(text, replies))
    if suffix in {".srt", ".vtt"}:
        return Source(path.stem, path.name, "transcript", [from_captions(text)])
    if suffix in {".html", ".htm"}:
        title, body = from_html(text)
        return Source(title or path.stem, path.name, "article", [body])
    pieces = SEPARATOR.split(text)
    return Source(path.stem, path.name, "posts" if len(pieces) > 1 else "text", pieces)


def read_folder(folder: Path, replies: bool, log) -> list[Source]:
    archive = [p for p in (folder / "data" / "tweets.js", folder / "tweets.js") if p.is_file()]
    if archive:
        parts = sorted(archive[0].parent.glob("tweets*.js"))
        return [read_file(p, replies) for p in parts if re.fullmatch(r"tweets(-part\d+)?\.js", p.name)]
    sources = []
    for path in sorted(folder.rglob("*")):
        hidden = any(part.startswith(".") for part in path.relative_to(folder).parts)
        if path.is_file() and not hidden and path.suffix.lower() in SUFFIXES - {".js"}:
            try:
                sources.append(read_file(path, replies))
            except (Skip, OSError) as error:
                log(f"skipped {path.name}: {error}")
    if not sources:
        raise Skip("no supported files in this folder")
    return sources


def is_youtube(url: str) -> bool:
    host = (urlparse(url).hostname or "").lower()
    return host == "youtu.be" or host == "youtube.com" or host.endswith(".youtube.com")


def from_youtube(url: str, limit: int, language: str, log) -> list[Source]:
    if shutil.which("yt-dlp"):
        command = ["yt-dlp"]
    elif shutil.which("uvx"):
        command = ["uvx", "yt-dlp"]
    else:
        raise Skip("yt-dlp is not installed. Install it, or paste the transcript into a .txt file")
    query = parse_qs(urlparse(url).query)
    with tempfile.TemporaryDirectory() as folder:
        languages = ",".join([language, f"{language}-orig", f"{language}-US", f"{language}-GB"])
        command += [
            "--skip-download", "--write-subs", "--write-auto-subs", "--sub-langs", languages,
            "--sub-format", "json3", "--write-info-json", "--no-write-playlist-metafiles",
            "--ignore-errors", "--no-warnings", "--quiet", "--sleep-subtitles", "1",
            "--playlist-end", str(limit), "--output", str(Path(folder) / "%(id)s.%(ext)s"),
        ]
        if query.get("v"):
            command.append("--no-playlist")
        try:
            run = subprocess.run([*command, "--", url], capture_output=True, text=True, timeout=900)
        except subprocess.TimeoutExpired as error:
            raise Skip("yt-dlp took longer than 15 minutes") from error
        sources = []
        for info_path in sorted(Path(folder).glob("*.info.json")):
            info = json.loads(info_path.read_text(encoding="utf-8"))
            video = info.get("id", info_path.name.split(".")[0])
            title = info.get("title", video)
            captions = sorted(Path(folder).glob(f"{glob_escape(video)}.*.json3"), key=lambda p: len(p.name))
            if not captions:
                log(f'skipped video "{title}": no {language} captions')
                continue
            events = json.loads(captions[0].read_text(encoding="utf-8")).get("events", [])
            text = "".join(seg.get("utf8", "") for event in events for seg in event.get("segs", []) or [])
            sources.append(Source(title, f"https://www.youtube.com/watch?v={video}", "transcript", [re.sub(r"\s+", " ", text)]))
        if not sources:
            reason = (run.stderr.strip().splitlines() or ["no captions found"])[-1]
            raise Skip(f"no transcripts from this link ({reason[:200]})")
        return sources


def glob_escape(value: str) -> str:
    return re.sub(r"([*?\[])", r"[\1]", value)


def fetch(url: str) -> tuple[str, str]:
    request = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (compatible; creator-skill-generator)"})
    try:
        with urllib.request.urlopen(request, timeout=30) as response:
            body = response.read(MAX_BYTES + 1)
            kind = response.headers.get_content_type()
            charset = response.headers.get_content_charset() or "utf-8"
    except (urllib.error.URLError, OSError, ValueError) as error:
        raise Skip(f"could not fetch it ({error}). Open the page yourself and save the text to a file") from error
    if len(body) > MAX_BYTES:
        raise Skip("page is over 20 MB")
    try:
        return kind, body.decode(charset, errors="replace")
    except LookupError:
        return kind, body.decode("utf-8", errors="replace")


def from_feed(markup: str, limit: int) -> list[Source]:
    if "<!ENTITY" in markup:
        raise Skip("feed declares XML entities, which this script does not load")
    try:
        root = ET.fromstring(markup.encode("utf-8"))
    except ET.ParseError as error:
        raise Skip(f"not a readable feed ({error})") from error

    def local(node) -> str:
        return node.tag.rsplit("}", 1)[-1].lower() if isinstance(node.tag, str) else ""

    sources = []
    for entry in [node for node in root.iter() if local(node) in {"item", "entry"}][:limit]:
        fields: dict[str, str] = {}
        for child in entry:
            value = (child.text or child.get("href") or "").strip()
            if value:
                fields.setdefault(local(child), value)
        body = max((fields.get(k, "") for k in ("encoded", "content", "description", "summary")), key=len)
        source = Source(fields.get("title", "Untitled"), fields.get("link", "feed"), "article", [from_html(body)[1]])
        if source.pieces:
            sources.append(source)
    if not sources:
        raise Skip("the feed has no entries with text")
    return sources


def from_link(url: str, limit: int, language: str, log) -> list[Source]:
    if is_youtube(url):
        return from_youtube(url, limit, language, log)
    host = (urlparse(url).hostname or "").lower()
    if host in {"x.com", "twitter.com"} or host.endswith((".x.com", ".twitter.com", "instagram.com", "tiktok.com", "linkedin.com")):
        raise Skip("this site blocks scripts. See references/collecting.md for ways to export posts")
    kind, markup = fetch(url)
    head = markup.lstrip()[:600].lower()
    if "xml" in kind and "html" not in kind or head.startswith("<?xml") and ("<rss" in head or "<feed" in head):
        return from_feed(markup, limit)
    if kind == "text/plain":
        return [Source(urlparse(url).path.rsplit("/", 1)[-1] or host, url, "text", SEPARATOR.split(markup))]
    title, body = from_html(markup)
    if len(body.split()) < 80:
        raise Skip("page has almost no text without JavaScript. Open it yourself and save the text to a file")
    return [Source(title or url, url, "article", [body])]


def split_holdout(total: int, share: float) -> set[int]:
    """Evenly spaced piece indexes to hold out, so early and late work are both covered."""
    if share <= 0 or total < 5:
        return set()
    step = max(2, round(1 / share))
    return set(range(step - 1, total, step))


def write_corpus(sources: list[Source], out: Path, share: float) -> dict:
    holdout_dir = out.parent / "holdout"
    seen: set[str] = set()
    for source in sources:
        unique = []
        for piece in source.pieces:
            digest = hashlib.sha256(" ".join(piece.casefold().split()).encode()).hexdigest()
            if digest not in seen:
                seen.add(digest)
                unique.append(piece)
        source.pieces = unique
    sources = [s for s in sources if s.pieces]
    if not sources:
        return {}
    held = split_holdout(sum(len(s.pieces) for s in sources), share)
    out.mkdir(parents=True)
    if held:
        holdout_dir.mkdir()
    manifest = {"version": 1, "sources": []}
    index = 0
    for number, source in enumerate(sources, 1):
        source_id = f"S{number:03d}"
        kept, tested = [], []
        for position, piece in enumerate(source.pieces, 1):
            label = f"{source_id}#{position}" if len(source.pieces) > 1 else source_id
            (tested if index in held else kept).append(f"[[{label}]]\n{piece}\n")
            index += 1
        if kept:
            (out / f"{source_id}.txt").write_text("\n".join(kept), encoding="utf-8")
        if tested:
            (holdout_dir / f"{source_id}.txt").write_text("\n".join(tested), encoding="utf-8")
        manifest["sources"].append({
            "id": source_id, "title": source.title, "origin": source.origin, "kind": source.kind,
            "pieces": len(kept), "held_out": len(tested), "words": sum(len(p.split()) for p in kept),
        })
    (out / "manifest.json").write_text(json.dumps(manifest, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    return manifest


def main() -> int:
    parser = argparse.ArgumentParser(description="Build a numbered corpus from a creator's files and links.")
    parser.add_argument("sources", nargs="+", metavar="SOURCE")
    parser.add_argument("--out", required=True, help="New folder for the corpus, for example work/corpus")
    parser.add_argument("--holdout", type=float, default=0.2, help="Share of pieces kept for testing (default 0.2, 0 turns it off)")
    parser.add_argument("--limit", type=int, default=20, help="Most videos or feed entries to take per link (default 20)")
    parser.add_argument("--language", default="en", help="Caption language for YouTube (default en)")
    parser.add_argument("--drop", action="append", default=[], metavar="REGEX",
                        help="Delete every match from all pieces, corpus and holdout alike. Can be repeated")
    parser.add_argument("--include-replies", action="store_true", help="Keep replies from an X/Twitter archive")
    args = parser.parse_args()
    if not 0 <= args.holdout <= 0.5:
        parser.error("--holdout must be between 0 and 0.5")
    try:
        unwanted = [re.compile(pattern, re.M) for pattern in args.drop]
    except re.error as error:
        parser.error(f"--drop is not a valid regular expression: {error}")
    out = Path(args.out).expanduser().resolve()
    for folder in (out, out.parent / "holdout"):
        if folder.exists():
            parser.error(f"{folder} already exists. Choose a new --out folder")

    def log(message: str) -> None:
        print(message, file=sys.stderr)

    found: list[Source] = []
    for item in args.sources:
        try:
            if re.match(r"https?://", item):
                found += from_link(item, args.limit, args.language, log)
                continue
            path = Path(item).expanduser()
            if path.is_dir():
                found += read_folder(path, args.include_replies, log)
            elif path.is_file() and path.suffix.lower() in SUFFIXES:
                found.append(read_file(path, args.include_replies))
            elif path.is_file():
                raise Skip("file type not supported. Convert it to .txt first")
            else:
                raise Skip("no such file or folder")
        except (Skip, OSError) as error:
            log(f"skipped {item}: {error}")
    for source in found:
        for pattern in unwanted:
            source.pieces = [pattern.sub("", piece) for piece in source.pieces]
        source.pieces = [piece for piece in map(tidy, source.pieces) if piece]
    found = [source for source in found if source.pieces]
    manifest = write_corpus(found, out, args.holdout)
    if not manifest:
        log("error: nothing was collected")
        return 1
    for source in manifest["sources"]:
        held = f", {source['held_out']} held out" if source["held_out"] else ""
        print(f"{source['id']}  {source['words']:>6} words  {source['pieces']} piece(s){held}  {source['title'][:70]}")
    words = sum(s["words"] for s in manifest["sources"])
    print(f"\nCorpus: {out}\nTotal: {words} words from {len(manifest['sources'])} source(s)")
    if words < 1500:
        print("Note: under 1,500 words. Patterns will be weak. Ask for more material, or label rules as tentative.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
