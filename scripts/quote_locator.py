"""Conservative quote alignment in an already extracted plain-text snapshot.

Offsets refer to the *original* Python string (Unicode points, half-open).
A hit proves presence in that snapshot only, never entailment or freshness.
"""
from __future__ import annotations

from array import array
import re
import unicodedata as ud

FOLD = {"“": '"', "”": '"', "‘": "'", "’": "'"}
INVALID = re.compile(r"[\x00-\x08\x0b\x0e-\x1f\u200b\u202a-\u202e\u2066-\u2069\ufffd]")


def _normalized(text: str):
    chars = []
    offsets = array("I")
    space = False
    for pos, char in enumerate(text):
        if char.isspace():
            if not space:
                chars.append(" ")
                offsets.append(pos)
            space = True
            continue
        space = False
        # Canonical decomposition handles e + accent. Do not use compatibility
        # folding, case folding, punctuation deletion or fuzzy substitution.
        for part in ud.normalize("NFD", FOLD.get(char, char)):
            chars.append(part)
            offsets.append(pos)
    offsets.append(len(text))
    return "".join(chars), offsets


def _word(c: str) -> bool:
    # Chinese text has no compulsory spaces between words.
    return c == "_" or (c.isalnum() and not "\u3400" <= c <= "\u9fff")


def _valid_edges(text: str, a: int, b: int) -> bool:
    left, right = text[max(a - 6, 0):a], text[b:b + 6]
    if left and _word(left[-1]) and _word(text[a]):
        return False
    if right and _word(right[0]) and _word(text[b - 1]):
        return False
    if right and ud.category(right[0]).startswith("M"):
        return False
    if text[a].isdecimal() and re.search(r"(?:[+\-−<>≤≥±] *|\d[.,，:/]|[.])$", left):
        return False
    if text[b - 1].isdecimal() and re.match(r"(?:[.,，:/]\d| *[%％‰])", right):
        return False
    return True


def _result(status, count=0, start=None, end=None):
    return dict(status=status, start=start, end=end, count=count)


class PageIndex:
    """Normalize once per page. Count overlapping and normalization-equivalent hits."""

    def __init__(self, page: str):
        self.text = page if isinstance(page, str) else ""
        self.canonical, self.offsets = _normalized(self.text)

    def find(self, quote: str) -> dict:
        if not self.text.strip() or not isinstance(quote, str) or INVALID.search(quote):
            return _result("invalid")
        needle, _ = _normalized(quote.strip())
        if not needle or not any(c.isalnum() for c in needle):
            return _result("invalid")
        count, cursor = 0, 0
        while (at := self.canonical.find(needle, cursor)) >= 0:
            cursor = at + 1
            end = at + len(needle)
            # Never return a partial decomposition of one original character.
            if at and self.offsets[at] == self.offsets[at - 1]:
                continue
            if self.offsets[end] == self.offsets[end - 1]:
                continue
            if not _valid_edges(self.canonical, at, end):
                continue
            a, b = self.offsets[at], self.offsets[end]
            count += 1
        if count != 1:
            return _result("ambiguous" if count else "missing", count)
        return _result("exact" if self.text[a:b] == quote else "normalized", 1, a, b)


def locate(quote: str, page: str) -> dict:
    return PageIndex(page).find(quote)


def unframe(value: str) -> str:
    """Remove one pair of track-format delimiters, not punctuation within a quote."""
    value = value.strip()
    if len(value) >= 2 and (value[0], value[-1]) in {('"', '"'), ("“", "”"), ("'", "'"), ("‘", "’")}:
        return value[1:-1].strip()
    return value
