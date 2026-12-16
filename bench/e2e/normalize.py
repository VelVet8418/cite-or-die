"""Turn any arm's final report into blind (sentence, [n], url) pairs for grading.

Removes newsroom-only sections so the grader cannot tell the arms apart, maps A3 `[T#-##]` IDs to URLs
(ledger first, because a FIX may cite a replacement source; then the track file) and renumbers them to `[n]`.
"""
from __future__ import annotations

import re
from pathlib import Path

STRIP_RE = re.compile(r"what we killed|still unknown|我们毙掉了什么|毙掉|仍未知|ledger|账本", re.I)
SOURCES_RE = re.compile(r"^(sources|references|来源|参考|参考资料|信息来源)\b", re.I)
HEAD_RE = re.compile(r"^(#{1,6})\s+(.*)$")
URL_RE = re.compile(r"https?://[^\s<>\"'`)\]|，。]+")
NUM_CITE = re.compile(r"\[(\d{1,3}(?:\s*[,，、]\s*\d{1,3})*)\]")
TID = r"T\d+-\d+"
T_CITE = re.compile(rf"\[({TID}(?:\s*[,，、;；]\s*{TID})*)\]")
END_RE = re.compile(r"(?:[。！？!?]|\.(?=\s|$))(?:\s*\[[^\[\]\s]{1,60}\])*")


ABBR_RE = re.compile(r"(?<![A-Za-z])(?:No|Nos|e\.g|i\.e|U\.S|U\.K|vs|Art|Arts|Dr|Mr|Ms|Mrs|St|Inc|Ltd|Co|approx|"
                     r"Jan|Feb|Mar|Apr|Jun|Jul|Aug|Sep|Sept|Oct|Nov|Dec|Fig|pp|para|Reg|Vol|etc|[A-Z])\.$")


def split_sentences(text: str) -> list[str]:
    out, start = [], 0
    for m in END_RE.finditer(text):
        if m.group(0) == "." and ABBR_RE.search(text[start:m.end()]):
            continue
        piece = text[start:m.end()].strip()
        if piece:
            out.append(piece)
        start = m.end()
    tail = text[start:].strip()
    if tail:
        if NUM_CITE.fullmatch(tail) and out:
            out[-1] += " " + tail
        else:
            out.append(tail)
    return out


def _sections(md: str) -> tuple[list[str], list[str]]:
    """Return (body lines without stripped/sources sections, source-section lines)."""
    body, sources, skip_level, in_sources = [], [], None, False
    for line in md.splitlines():
        h = HEAD_RE.match(line.strip())
        if h:
            level, title = len(h.group(1)), h.group(2).strip()
            if skip_level is not None and level <= skip_level:
                skip_level, in_sources = None, False
            if skip_level is None:
                if STRIP_RE.search(title):
                    skip_level = level
                elif SOURCES_RE.match(title):
                    skip_level, in_sources = level, True
            if skip_level is None:
                body.append(line)
            continue
        if skip_level is None:
            body.append(line)
        elif in_sources:
            sources.append(line)
    return body, sources


def _numeric_sources(lines: list[str]) -> dict[int, str]:
    m: dict[int, str] = {}
    for line in lines:
        k = re.match(r"^\s*(?:[-*]\s*)?\[?(\d{1,3})\]?[.):：]?\s", line)
        u = URL_RE.search(line)
        if k and u:
            m.setdefault(int(k.group(1)), u.group(0).rstrip(".,;"))
    return m


def _a3_urls(run_dir: Path | None) -> dict[str, str]:
    urls: dict[str, str] = {}
    if run_dir is None:
        return urls
    for led in sorted(Path(run_dir).rglob("ledger.md")):
        for line in led.read_text(encoding="utf-8", errors="replace").splitlines():
            cells = [c.strip() for c in line.strip().strip("|").split("|")]
            if len(cells) >= 2 and re.fullmatch(TID, cells[0]):
                link = re.search(r"\]\((https?://[^)\s]+)\)", cells[-1]) or URL_RE.search(cells[-1])
                if link:
                    urls.setdefault(cells[0], link.group(1) if link.re.groups else link.group(0))
    for tr in sorted(Path(run_dir).rglob("tracks/*.md")):
        for line in tr.read_text(encoding="utf-8", errors="replace").splitlines():
            m = re.match(rf"^\s*\[({TID})\]", line)
            u = URL_RE.search(line)
            if m and u:
                urls.setdefault(m.group(1), u.group(0).rstrip(".,;"))
    return urls


def normalize(arm: str, report_md: str, run_dir: Path | None = None) -> tuple[str, list[dict]]:
    body, src_lines = _sections(report_md or "")
    text = "\n".join(body)
    if arm == "A3":
        tmap = _a3_urls(run_dir)
        order: dict[str, int] = {}

        def renum(m: re.Match) -> str:
            ids = re.findall(TID, m.group(1))
            return "".join(f"[{order.setdefault(i, len(order) + 1)}]" for i in ids)

        text = T_CITE.sub(renum, text)
        urls = {n: tmap.get(i) for i, n in order.items()}
    else:
        urls = _numeric_sources(src_lines)
    pairs: list[dict] = []
    k = 0
    in_code = False
    for line in text.splitlines():
        s = line.strip()
        if s.startswith("```"):
            in_code = not in_code
            continue
        if in_code or not s or HEAD_RE.match(s) or re.fullmatch(r"\|?[\s:|-]+\|?", s):
            continue
        s = re.sub(r"^([-*+>]|\d{1,2}[.)])\s+", "", s)
        pieces = [s] if s.startswith("|") else split_sentences(s)
        for sent in pieces:
            ns = [int(x) for g in NUM_CITE.findall(sent) for x in re.split(r"[,，、]", g)]
            clean = re.sub(r"\s+", " ", NUM_CITE.sub("", sent)).strip(" |")
            if not clean:
                continue
            k += 1
            sid = f"s{k:03d}"
            if ns:
                for n in dict.fromkeys(ns):
                    pairs.append({"sid": sid, "sentence": clean, "n": n, "url": urls.get(n)})
            elif re.search(r"\d", URL_RE.sub("", clean)):
                pairs.append({"sid": sid, "sentence": clean, "n": None, "url": None})
    return text, pairs
