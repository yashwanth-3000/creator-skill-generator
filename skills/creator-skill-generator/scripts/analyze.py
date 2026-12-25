#!/usr/bin/env python3
"""Measure how a creator writes, and compare drafts with those measurements.

Usage:
  python3 scripts/analyze.py WORK/corpus                     readable report
  python3 scripts/analyze.py WORK/corpus --style style.json  also write limits for check_draft.py
  python3 scripts/analyze.py WORK/corpus --compare a.txt b.txt   score drafts, closest first
  python3 scripts/analyze.py WORK/corpus --json              machine-readable report

--compare also accepts the holdout folder, which shows how the creator's own
unseen work scores. Use that as the target for generated drafts.

Exit codes: 0 = ok, 2 = bad input. Python 3.9+, standard library only.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "assets"))
from check_draft import HABITS, URL, WORD, measure, paragraphs, sentences  # noqa: E402

MARKER = re.compile(r"^\[\[(S\d+(?:#\d+)?)\]\]$", re.M)
STOPWORDS = set("""a about after all also am an and any are as at be because been before being but by can could did do
does for from get go had has have he her here him his how i if in into is it its just like me more most my no not now of
on one only or other our out over she so some than that the their them then there these they this those to too up us was
we were what when which who will with would you your don't it's i'm that's""".split())
RANGED = ("words", "words_per_sentence", "longest_sentence", "words_per_paragraph", "contractions_per_100",
          "first_person_per_100", "second_person_per_100")


def load(folder: Path) -> dict[str, str]:
    """Map piece ID to text for a corpus or holdout folder."""
    pieces: dict[str, str] = {}
    for path in sorted(folder.glob("S*.txt")):
        parts = MARKER.split(path.read_text(encoding="utf-8"))
        for label, text in zip(parts[1::2], parts[2::2]):
            pieces[label] = text.strip()
    return pieces


def percentile(values: list[float], share: float) -> float:
    ordered = sorted(values)
    position = (len(ordered) - 1) * share
    low = int(position)
    high = min(low + 1, len(ordered) - 1)
    return ordered[low] + (ordered[high] - ordered[low]) * (position - low)


def is_unpunctuated(text: str) -> bool:
    """Automatic captions have no sentence marks, so sentence numbers mean nothing."""
    words = len(WORD.findall(text))
    return words > 60 and len(re.findall(r"[.!?。！？]", text)) / words < 0.015


def chunks(pieces: dict[str, str], size: int = 400) -> dict[str, str]:
    """Split long pieces, so one long essay still gives a spread of measurements."""
    result = {}
    for label, text in pieces.items():
        if len(WORD.findall(text)) <= size * 1.5:
            result[label] = text
            continue
        block: list[str] = []
        count = number = 0
        for paragraph in paragraphs(text):
            block.append(paragraph)
            count += len(WORD.findall(paragraph))
            if count >= size:
                number += 1
                result[f"{label}/{number}"] = "\n\n".join(block)
                block, count = [], 0
        if block and (count > size / 3 or not number):
            result[f"{label}/{number + 1}"] = "\n\n".join(block)
    return result


def recurring_phrases(pieces: dict[str, str], limit: int = 40) -> list[dict]:
    where: dict[tuple, set] = defaultdict(set)
    totals: Counter = Counter()
    for label, text in pieces.items():
        for sentence in sentences(text) if not is_unpunctuated(text) else [text]:
            tokens = [t.lower().replace("’", "'") for t in WORD.findall(URL.sub("", sentence))]
            for size in range(2, 7):
                for start in range(len(tokens) - size + 1):
                    gram = tuple(tokens[start:start + size])
                    content = [t for t in gram if t not in STOPWORDS]
                    if not content and size < 4:
                        continue
                    if size == 2 and len(content) < 2:
                        continue
                    where[gram].add(label)
                    totals[gram] += 1
    if len(pieces) == 1:
        found = [g for g in totals if totals[g] >= 3]
    else:
        least = max(2, round(len(pieces) * 0.04))
        found = [g for g in where if len(where[g]) >= least]
    found.sort(key=lambda g: (-len(where[g]) * (len(g) - 1), -totals[g], g))
    chosen: list[tuple] = []
    for gram in found:
        joined = f" {' '.join(gram)} "
        overlaps = any(joined in f" {' '.join(c)} " or f" {' '.join(c)} " in joined for c in chosen)
        if not overlaps:
            chosen.append(gram)
        if len(chosen) == limit:
            break
    return [{"phrase": " ".join(g), "pieces": len(where[g]), "uses": totals[g], "seen_in": sorted(where[g])[:4]} for g in chosen]


def shared_lines(pieces: dict[str, str]) -> list[tuple[str, int]]:
    """Whole lines that many pieces have in common: a sign-off, or page clutter."""
    if len(pieces) < 4:
        return []
    seen = Counter(line for text in pieces.values() for line in {l.strip() for l in text.split("\n")} if WORD.search(line))
    return [(line, count) for line, count in seen.most_common(12) if count >= max(3, len(pieces) * 0.3)]


def reference_marks(pieces: dict[str, str]) -> list[str]:
    """Pieces with footnote marks like [3], or numbers in the middle of a line like "2. What man"."""
    pattern = re.compile(r"\[\d{1,3}\]|(?<=[^\s\d] )\d{1,3}\. (?=[\"“']?[A-Z])")
    return [label for label, text in pieces.items() if len(pattern.findall(text)) >= 2]


def opening_kind(sentence: str) -> str:
    words = [w.lower() for w in WORD.findall(sentence)]
    if sentence.rstrip("\"'”’").endswith("?"):
        return "question"
    if words and words[0][0].isdigit():
        return "number"
    if words and words[0].split("'")[0].split("’")[0] in {"i", "my", "we", "our"}:
        return "first person"
    if words and words[0].split("'")[0].split("’")[0] in {"you", "your"}:
        return "addresses reader"
    return "statement"


def profile(pieces: dict[str, str]) -> dict:
    measured = {label: measure(text) for label, text in pieces.items()}
    raw = [label for label, text in pieces.items() if is_unpunctuated(text)]
    usable = {label: text for label, text in pieces.items() if label not in raw}
    samples = [measure(t) for t in chunks(usable or pieces).values()]
    numbers = {}
    for name in samples[0]:
        values = [s[name] for s in samples]
        numbers[name] = {"low": round(percentile(values, 0.1), 2), "typical": round(percentile(values, 0.5), 2),
                         "high": round(percentile(values, 0.9), 2)}
    for name in ("words", "characters", "sentences"):
        values = [m[name] for m in measured.values()]
        numbers[name] = {"low": round(percentile(values, 0.1), 2), "typical": round(percentile(values, 0.5), 2),
                         "high": round(percentile(values, 0.9), 2)}
    total_words = sum(m["words"] for m in measured.values())
    habits = {}
    for name, pattern in HABITS.items():
        used = [label for label, text in pieces.items() if pattern.search(URL.sub("", text))]
        habits[name] = {"pieces": len(used), "share": round(len(used) / len(pieces), 2)}
    firsts, lasts = {}, {}
    for label, text in usable.items():
        found = sentences(text)
        if found:
            firsts[label], lasts[label] = found[0], found[-1]
    text = "\n".join(pieces.values())
    letters = sum(c.isalpha() for c in text) or 1
    unspaced = len(re.findall(r"[\u3040-\u30ff\u3400-\u9fff\u0e00-\u0e7f]", text)) / letters > 0.2
    return {
        "pieces": len(pieces), "words": total_words, "unpunctuated": raw, "unspaced_script": unspaced,
        "numbers": numbers, "habits": habits,
        "openings": dict(Counter(opening_kind(s) for s in firsts.values()).most_common()),
        "lowercase_starts": round(sum(s[:1].islower() for s in firsts.values()) / len(firsts), 2) if firsts else 0,
        "first_lines": firsts, "last_lines": lasts,
        "phrases": recurring_phrases(pieces),
        "shared_lines": shared_lines(pieces), "reference_marks": reference_marks(pieces),
    }


def scored(result: dict) -> list[str]:
    """Measures that say something about this creator. A punctuation habit counts once most pieces have it."""
    regular = [f"{name}_per_100" for name, use in result["habits"].items() if use["share"] >= 0.6 and result["pieces"] >= 3]
    return [*RANGED, *regular]


def style_limits(result: dict) -> dict:
    ranges = {}
    unreliable = {"words_per_sentence", "longest_sentence", "words_per_paragraph"}
    for name in scored(result):
        if not result["pieces"] > len(result["unpunctuated"]) and name in unreliable:
            continue
        low, high = result["numbers"][name]["low"], result["numbers"][name]["high"]
        # A tenth of slack either side: these are habits, not laws.
        ranges[name] = [round(low * 0.9, 1), round(high * 1.1 + 0.1, 1)]
    enough = result["words"] >= 1500 and not result["unpunctuated"]
    never = [name for name, use in result["habits"].items() if enough and use["pieces"] == 0]
    return {
        "measured_from": f"{result['pieces']} piece(s), {result['words']} words",
        "avoid": [], "never": never, "ranges": ranges,
    }


def distance(text: str, limits: dict, numbers: dict, names: list[str]) -> tuple[float, list[str]]:
    """0 means every number sits inside the creator's usual range."""
    measured, total, notes = measure(text), 0.0, []
    for name in names:
        low, high = numbers[name]["low"], numbers[name]["high"]
        value = measured[name]
        gap = max(low - value, value - high, 0) / max(high - low, numbers[name]["typical"] * 0.25, 1 if name in RANGED else 0.3)
        total += min(gap, 3)
        if gap > 0.25:
            notes.append(f"{name.replace('_', ' ')} {value} (usual {low} to {high})")
    for name in limits["never"]:
        if measured[f"{name}_per_100"]:
            total += 1
            notes.append(f"uses {name.replace('_', ' ')}")
    return round(total / len(names), 2), notes


def report(result: dict) -> str:
    lines = [f"# Measured style\n\n{result['pieces']} piece(s), {result['words']} words.\n"]
    if result["unspaced_script"]:
        lines.append("WARNING: much of this text does not put spaces between words. Ignore the word counts below and "
                     "use characters and your own reading instead.\n")
    if result["unpunctuated"]:
        lines.append(f"WARNING: {len(result['unpunctuated'])} piece(s) look like automatic captions without punctuation "
                     f"({', '.join(result['unpunctuated'][:6])}). Take word choice from them, not sentence length. "
                     "Names and rare words in them may be misheard.\n")
    if result["shared_lines"]:
        shown = "; ".join(f'"{line[:70]}" ({count} pieces)' for line, count in result["shared_lines"])
        lines.append(f"WARNING: these lines repeat across pieces: {shown}. A sign-off the creator wrote is a habit. "
                     "A menu, byline or page heading is clutter: collect again with --drop before using any number here.\n")
    if result["reference_marks"]:
        lines.append(f"WARNING: {len(result['reference_marks'])} piece(s) contain footnote marks or section numbers inside "
                     f"the text ({', '.join(result['reference_marks'][:6])}). They break sentence counts. Remove them with --drop.\n")
    if result["words"] < 1500:
        lines.append("WARNING: under 1,500 words. Treat every number here as tentative.\n")
    lines += ["## Numbers", "", "Low and high cover the middle 80% of the sample.", "", "| Measure | Low | Typical | High |", "|---|---|---|---|"]
    for name, value in result["numbers"].items():
        lines.append(f"| {name.replace('_', ' ')} | {value['low']} | {value['typical']} | {value['high']} |")
    lines += ["", "## Habits", "", "| Habit | Pieces using it |", "|---|---|"]
    for name, use in result["habits"].items():
        lines.append(f"| {name.replace('_', ' ')} | {use['pieces']} of {result['pieces']} ({use['share']:.0%}) |")
    openings = ", ".join(f"{kind} {count}" for kind, count in result["openings"].items()) or "not measurable"
    lines += ["", f"Openings: {openings}. Lowercase starts: {result['lowercase_starts']:.0%}.", ""]
    for heading, key in (("First lines", "first_lines"), ("Last lines", "last_lines")):
        chosen = list(result[key].items())
        step = max(1, len(chosen) // 15)
        lines += [f"## {heading}", ""]
        lines += [f'- "{text[:220]}{"..." if len(text) > 220 else ""}" [{label}]' for label, text in chosen[::step][:15]]
        lines.append("")
    lines += ["## Recurring phrases", "", "Counted by how many separate pieces use them. Topic words will show up here too; "
              "only the ones that are about manner belong in the skill.", ""]
    lines += [f"- {p['phrase']} ({p['pieces']} pieces, {p['uses']} uses: {', '.join(p['seen_in'])})" for p in result["phrases"]]
    return "\n".join(lines) + "\n"


def main() -> int:
    parser = argparse.ArgumentParser(description="Measure a creator's style from a collected corpus.")
    parser.add_argument("corpus", help="Folder made by collect.py")
    parser.add_argument("--style", metavar="FILE", help="Write limits for check_draft.py to this file")
    parser.add_argument("--compare", nargs="+", metavar="DRAFT", help="Draft files, or a holdout folder, to score")
    parser.add_argument("--json", action="store_true", help="Print JSON instead of a report")
    args = parser.parse_args()
    pieces = {k: v for k, v in load(Path(args.corpus)).items() if WORD.search(v)}
    if not pieces:
        print(f"error: no corpus text in {args.corpus}. Run collect.py first", file=sys.stderr)
        return 2
    result = profile(pieces)
    limits = style_limits(result)
    if args.style:
        target = Path(args.style)
        if target.exists():
            limits["avoid"] = json.loads(target.read_text(encoding="utf-8")).get("avoid", [])
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(json.dumps(limits, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    if args.compare:
        rows, averages = [], []
        names = [name for name in scored(result) if name != "words"]
        for item in args.compare:
            path = Path(item)
            if not path.exists():
                print(f"error: {item} not found", file=sys.stderr)
                return 2
            texts = load(path) if path.is_dir() else {path.name: path.read_text(encoding="utf-8")}
            scores = [(name, *distance(text, limits, result["numbers"], names)) for name, text in chunks(texts).items() if WORD.search(text)]
            rows += scores
            if len(scores) > 1:
                averages.append((item, round(sum(score for _, score, _ in scores) / len(scores), 2)))
        rows.sort(key=lambda row: row[1])
        if args.json:
            print(json.dumps([{"draft": n, "distance": d, "outside": o} for n, d, o in rows], indent=2, ensure_ascii=False))
        else:
            print("Distance from the creator's usual range (0 is inside it on every number):")
            for name, score, notes in rows:
                print(f"{score:>5}  {name}" + (f"\n       {'; '.join(notes)}" if notes else ""))
            for item, average in averages:
                print(f"\nAverage for {item}: {average}. Long pieces are scored in parts, shown as S015/1, S015/2.")
            print("\nThis measures surface style only. A draft can score 0 and still sound wrong, so read it too.")
        return 0
    print(json.dumps(result, indent=2, ensure_ascii=False) if args.json else report(result))
    return 0


if __name__ == "__main__":
    sys.exit(main())
