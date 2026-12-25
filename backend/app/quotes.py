"""Check that quotes in a generated file really appear in the source text."""

from __future__ import annotations

import re
import unicodedata

_QUOTED = re.compile(r"[\"“]([^\"“”\n]{12,})[\"”]")
_SECTIONS = re.compile(r"^#{2,3}\s+(.+)$", re.MULTILINE)
# These sections list phrases to avoid, so they are not claims about the source.
_NOT_QUOTES = re.compile(r"banned|avoid|never|anti", re.IGNORECASE)


def _normal(text: str) -> str:
    text = unicodedata.normalize("NFKC", text)
    text = text.translate({0x2018: "'", 0x2019: "'", 0x201C: '"', 0x201D: '"', 0x2014: "-", 0x2013: "-"})
    return " ".join(text.split()).casefold()


def unverified_quotes(markdown: str, source: str, limit: int = 10) -> list[str]:
    """Return quoted passages from *markdown* that cannot be found in *source*."""
    haystack = _normal(source)
    parts = _SECTIONS.split(markdown)
    sections = [("", parts[0]), *zip(parts[1::2], parts[2::2])]
    missing: list[str] = []
    for heading, body in sections:
        if _NOT_QUOTES.search(heading):
            continue
        for quote in _QUOTED.findall(body):
            if _normal(quote).rstrip(".,;:!?") not in haystack and quote not in missing:
                missing.append(quote)
    return missing[:limit]
