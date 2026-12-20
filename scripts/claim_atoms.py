"""Conservative bilingual review spans. Always read a span in its full claim.

A span marks an obligation to check. It is not an independent sentence.
No inferred subjects, added qualifiers, translation or automatic judgments.
"""
from __future__ import annotations

import re

# Boundaries are hints. Keep connective words on the right so the
# relationship, exception or qualification also has to be checked.
_SPLIT = re.compile(
    r"(?P<causal>\b(?:because(?: of)?|due to|caused by|causes?|caused|leads? to|led to|"
    r"result(?:s|ed)? in|therefore|so that|as a result of)\b|"
    r"是因为|因为|由于|因此|所以|使得|从而|导致|造成|归因于|促使)"
    r"|(?P<condition>\b(?:only if|if|unless|except(?: for)?|provided that|"
    r"subject to|limited to|when|excluding|but not)\b|仅限|仅当|只有|除非|"
    r"前提是|不含|不包括|不适用于|适用于|方可|才能|除外)"
    r"|(?P<example>\b(?:such as|including|for example|for instance|namely)\b|"
    r"例如|比如|其中包括|包括|包含)"
    r"|(?P<alternative>\b(?:and/or|or|nor)\b|或者|或是|或(?!许))"
    r"|(?P<joint>\b(?:and|but|as well as|whereas|while|together with)\b|"
    r"以及|并且|而且|同时|但(?:是)?|(?<![合兼吞])并(?!不|非|列|发|行|购)|"
    r"(?<![共饱缓温调联])和(?!平|谐|尚)|(?<!参)与(?!会)|(?<![涉提普波触遍危顾])及(?!时|格|其|至))"
    r"|(?P<list>[、，；;。]|,|\.(?=\s|$))", re.I)
# Do not split a numeric quantity, calendar date or common abbreviation.
_PROTECTED = re.compile(
    r"\d(?:[,，]\d{3})+(?:\.\d+)?"
    r"|\b(?:Jan(?:uary)?|Feb(?:ruary)?|Mar(?:ch)?|Apr(?:il)?|May|Jun(?:e)?|"
    r"Jul(?:y)?|Aug(?:ust)?|Sep(?:tember)?|Oct(?:ober)?|Nov(?:ember)?|"
    r"Dec(?:ember)?)\.? \d{1,2},\s*\d{4}\b"
    r"|\b(?:e\.g|i\.e|Dr|Prof|Mrs?|Ms|St|Jr|Sr|vs|etc|Inc)\."
    r"|\b(?:[A-Z]\.){2,}"
    r"|\b(?:between|from)\s+[$€£¥]?\d[\d,.]*\s*(?:%|[a-z]+)?\s+(?:and|to)\s+[$€£¥]?\d"
    r"|\((?-i:[A-Z][A-Z0-9.-]{1,9})(?: (?:or|and) (?-i:[A-Z][A-Z0-9.-]{1,9})){1,3}\)"
    r'|“[^”]*”|「[^」]*」|《[^》]*》|"[^"]*"|\[[^\]]*\]', re.I)


# Discourse markers and detached modifiers qualify the next span. Retain
# their original text, but never ask a reviewer to cite "However," alone.
_PREFIX = re.compile(
    r"(?:(?:and|but|or)\s+)?(?:for example|for instance|namely|however|also|"
    r"therefore|moreover|in addition|nevertheless|in contrast|in particular|"
    r"generally|typically|in general|on the other hand)|"
    r"例如|比如|因此|其中|但是|然而|此外|同时|通常|一般而言|总体而言|尽管如此", re.I)


def atomize(claim: str) -> list[dict]:
    """Return ordered, original Unicode offsets, preserving all nonspace text."""
    if not isinstance(claim, str) or not any(c.isalnum() for c in claim):
        raise ValueError("expected a nonempty factual claim")
    spans = []
    first, kind = 0, "main"
    protected = iter(_PROTECTED.finditer(claim))
    guard = next(protected, None)
    for m in _SPLIT.finditer(claim):
        while guard and guard.end() <= m.start():
            guard = next(protected, None)
        if guard and guard.start() <= m.start():
            continue
        cut = m.end() if m.lastgroup == "list" else m.start()
        prefix = claim[first:m.start()].strip().rstrip(",，").strip()
        if prefix and _PREFIX.fullmatch(prefix):
            continue
        if not any(c.isalnum() for c in claim[first:cut]):
            # A comma followed immediately by "and" or "because" is one break.
            if spans and m.lastgroup != "list":
                kind = m.lastgroup
            continue
        spans.append((first, cut, kind))
        first, kind = cut, m.lastgroup
    if not any(c.isalnum() for c in claim[first:]):
        first, _, kind = spans.pop()
    spans.append((first, len(claim), kind))
    rows = []
    for left, right, kind in spans:
        start = left + len(claim[left:right]) - len(claim[left:right].lstrip())
        end = left + len(claim[left:right].rstrip())
        rows.append(dict(id=len(rows) + 1, start=start, end=end,
                         text=claim[start:end], kind=kind))
    return rows
