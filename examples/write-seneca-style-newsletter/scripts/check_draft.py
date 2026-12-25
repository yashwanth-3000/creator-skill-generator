#!/usr/bin/env python3
"""Check a draft against the measured style limits in style.json.

Usage:
  python3 scripts/check_draft.py draft.txt
  python3 scripts/check_draft.py - < draft.txt
  python3 scripts/check_draft.py --style path/to/style.json --json draft.txt

Exit codes: 0 = no failures (warnings may be printed), 1 = failures, 2 = bad input.

FAIL means the draft does something the creator does not do: a phrase on the
avoid list, or a habit that never appears in the measured sample.
WARN means a number is outside the creator's usual range, or the draft repeats
six or more words from this skill's own examples. Keep it if the task calls for
it (for example, the user asked for a specific length).

Python 3.9+, standard library only.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

URL = re.compile(r"https?://\S+")
WORD = re.compile(r"[^\W_]+(?:['’\-][^\W_]+)*")
SENTENCE_END = re.compile(r"(?<=[.!?…])[\"'”’)\]]*\s+|(?<=[。！？])|\n+")
ABBREVIATION = re.compile(r"\b(?:Mr|Mrs|Ms|Dr|Prof|St|vs|etc|e\.g|i\.e|No|Inc|Jr|Sr)\.$", re.I)
EMOJI = re.compile("[\U0001F1E6-\U0001F1FF\U0001F300-\U0001FAFF\u2600-\u27BF\u2B50\u2B55]")
CONTRACTION = re.compile(r"\b\w+['’](?:t|s|re|ve|ll|d|m)\b", re.I)

# Habits counted per 100 words. A habit measured at zero in the sample is a hard rule.
HABITS = {
    "emoji": EMOJI,
    "hashtags": re.compile(r"(?<!\w)#[^\W\d_]\w*"),
    "exclamation_marks": re.compile(r"!"),
    "em_dashes": re.compile(r"—|(?<=\w) ?-- ?(?=\w)"),
    "semicolons": re.compile(r";"),
    "questions": re.compile(r"\?"),
    "all_caps_words": re.compile(r"\b[A-Z]{4,}\b"),
}


def sentences(text: str) -> list[str]:
    parts: list[str] = []
    for piece in SENTENCE_END.split(URL.sub("", text)):
        piece = (piece or "").strip()
        if not WORD.search(piece):
            continue
        if parts and ABBREVIATION.search(parts[-1]):
            parts[-1] += " " + piece
        else:
            parts.append(piece)
    return parts


def paragraphs(text: str) -> list[str]:
    return [p.strip() for p in re.split(r"\n\s*\n", text) if p.strip()]


def measure(text: str) -> dict[str, float]:
    """Every number used for profiling creators and checking drafts comes from here."""
    clean = URL.sub("", text)
    words = WORD.findall(clean)
    count = len(words)
    per_100 = 100 / count if count else 0
    sents = sentences(text)
    paras = paragraphs(clean)
    lengths = [len(WORD.findall(s)) for s in sents]
    result = {
        "words": count,
        "characters": len(text.strip()),
        "sentences": len(sents),
        "words_per_sentence": count / len(sents) if sents else 0,
        "longest_sentence": max(lengths, default=0),
        "words_per_paragraph": count / len(paras) if paras else 0,
        "links": len(URL.findall(text)),
        "contractions_per_100": len(CONTRACTION.findall(clean)) * per_100,
        "first_person_per_100": len(re.findall(r"\b(?:I|me|my|mine|we|us|our)\b|\bI['’]", clean)) * per_100,
        "second_person_per_100": len(re.findall(r"\b(?:you|your|yours)\b", clean, re.I)) * per_100,
    }
    for name, pattern in HABITS.items():
        result[f"{name}_per_100"] = len(pattern.findall(clean)) * per_100
    return {key: round(value, 2) for key, value in result.items()}


def check(text: str, style: dict) -> tuple[list[str], list[str]]:
    fails: list[str] = []
    warns: list[str] = []
    folded = " ".join(text.replace("’", "'").casefold().split())
    for phrase in style.get("avoid", []):
        needle = " ".join(str(phrase).replace("’", "'").casefold().split())
        if needle and re.search(r"(?<!\w)" + re.escape(needle) + r"(?!\w)", folded):
            fails.append(f'avoided phrase: "{phrase}"')
    measured = measure(text)
    for name in style.get("never", []):
        value = measured.get(f"{name}_per_100", 0)
        if value:
            fails.append(f"{name.replace('_', ' ')}: used here, never used in the sample")
    for name, limits in style.get("ranges", {}).items():
        value = measured.get(name)
        if value is None:
            continue
        low, high = limits
        if value < low or value > high:
            warns.append(f"{name.replace('_', ' ')}: {value} (usual range {low} to {high})")
    return fails, warns


def borrowed(text: str, folder: Path, size: int = 6) -> list[str]:
    """Runs of words the draft shares with this skill's own examples."""
    known = set()
    for name in ("SKILL.md", "references/examples.md"):
        path = folder / name
        if path.is_file():
            words = [w.casefold().replace("’", "'") for w in WORD.findall(path.read_text(encoding="utf-8"))]
            known.update(tuple(words[i:i + size]) for i in range(len(words) - size + 1))
    words = [w.casefold().replace("’", "'") for w in WORD.findall(text)]
    found, index = [], 0
    while index <= len(words) - size:
        if tuple(words[index:index + size]) not in known:
            index += 1
            continue
        end = index + size
        while end < len(words) and tuple(words[end - size + 1:end + 1]) in known:
            end += 1
        found.append(" ".join(words[index:end]))
        index = end
    return found


def main() -> int:
    parser = argparse.ArgumentParser(description="Check a draft against style.json.")
    parser.add_argument("draft", help="Draft file, or - for standard input")
    default = Path(__file__).resolve().parent.parent / "assets" / "style.json"
    parser.add_argument("--style", default=str(default), help="Path to style.json")
    parser.add_argument("--json", action="store_true", help="Print machine-readable output")
    args = parser.parse_args()
    try:
        style = json.loads(Path(args.style).read_text(encoding="utf-8"))
        text = sys.stdin.read() if args.draft == "-" else Path(args.draft).read_text(encoding="utf-8")
    except (OSError, ValueError) as error:
        print(f"error: {error}", file=sys.stderr)
        return 2
    if not WORD.search(text):
        print("error: the draft has no words to check", file=sys.stderr)
        return 2
    fails, warns = check(text, style)
    warns += [f'repeats this skill\'s own examples: "{run}"' for run in borrowed(text, Path(__file__).resolve().parent.parent)]
    if args.json:
        print(json.dumps({"pass": not fails, "failures": fails, "warnings": warns}, indent=2, ensure_ascii=False))
    else:
        for line in fails:
            print(f"FAIL  {line}")
        for line in warns:
            print(f"WARN  {line}")
        print("Result: " + ("fix the failures and run again" if fails else "pass"))
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main())
