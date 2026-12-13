"""Bench A case gallery: copy the pre-chosen A3 newsroom runs to examples/ unedited (after scrubbing local paths and
presigned URLs) with a README of facts recounted from each ledger.

python -m bench.e2e.gallery [--examples DIR]
"""
from __future__ import annotations

import argparse
import json
import re
import shutil
from pathlib import Path

from bench.e2e.questions import GALLERY

TEXT_EXT = {".md", ".json", ".jsonl", ".txt"}
PATH_RE = re.compile(r"[A-Za-z]:[\\/]+Users[\\/]+[^\\/\s\"'`]+(?:[\\/]+[^\s\"'`|)\]]*)?")
PRESIGNED_RE = re.compile(r"(https?://[^\s\"'`)\]]+?)\?[^\s\"'`)\]]*(?:Signature|X-Amz-|Expires=|OSSAccessKeyId|token=)[^\s\"'`)\]]*", re.I)


def scrub(text: str) -> str:
    text = PRESIGNED_RE.sub(r"\1?<presigned-query-removed>", text)
    return PATH_RE.sub("<workdir>", text)


def ledger_header_and_rows(ledger: str) -> dict[str, int]:
    """Recount the verdict rows (never trust the header)."""
    c = {"claims": 0, "keep": 0, "fix": 0, "kill": 0}
    for line in ledger.splitlines():
        cells = [x.strip() for x in line.strip().strip("|").split("|")]
        if len(cells) >= 3 and re.fullmatch(r"T\d+-\d+", cells[0]) and cells[2] in ("KEEP", "FIX", "KILL"):
            c["claims"] += 1
            c[cells[2].lower()] += 1
    return c


def _rows(ledger: str, verdict: str, k: int = 3) -> list[str]:
    out = []
    for line in ledger.splitlines():
        cells = [x.strip() for x in line.strip().strip("|").split("|")]
        if len(cells) >= 4 and cells[2] == verdict:
            out.append(f"- **{verdict}** `{cells[0]}` — {cells[1]} — *{cells[3]}*")
    return out[:k]


def _copy_scrubbed(src: Path, dst: Path) -> None:
    for p in src.rglob("*"):
        if p.is_dir():
            continue
        q = dst / p.relative_to(src)
        q.parent.mkdir(parents=True, exist_ok=True)
        if p.suffix.lower() in TEXT_EXT:
            q.write_text(scrub(p.read_text(encoding="utf-8", errors="replace")), encoding="utf-8", newline="\n")
        else:
            shutil.copy2(p, q)


def build_gallery(results: Path, examples: Path, qids: list[str] = GALLERY) -> list[Path]:
    made = []
    for qid in qids:
        d = Path(results) / "A3" / qid
        rp = d / "record.json"
        runs = sorted(p for p in (d / "newsroom").glob("*") if p.is_dir())
        if not rp.exists() or not runs:
            continue
        rec = json.loads(rp.read_text(encoding="utf-8"))
        run = runs[-1]
        dst = Path(examples) / f"bench-a-{qid.lower()}-{run.name}"
        _copy_scrubbed(run, dst)
        led = (run / "ledger.md").read_text(encoding="utf-8", errors="replace") if (run / "ledger.md").exists() else ""
        c = ledger_header_and_rows(led)
        head = re.search(r"Claims:\s*(\d+).*?KEEP:\s*(\d+).*?FIX:\s*(\d+).*?KILL:\s*(\d+)", led, re.S)
        mismatch = head and [int(x) for x in head.groups()] != [c["claims"], c["keep"], c["fix"], c["kill"]]
        u = rec.get("usage") or {}
        tin = sum(u.get(k) or 0 for k in ("input_tokens", "cache_read_input_tokens", "cache_creation_input_tokens"))
        g = d / "grades.json"
        graded = ""
        if g.exists():
            pairs = json.loads(g.read_text(encoding="utf-8"))["pairs"]
            sids = {p["sid"] for p in pairs}
            sup = {p["sid"] for p in pairs if p["label"] == "supported"}
            graded = f"- Bench A grade (glm-5.4, blind): {len(sup)} of {len(sids)} report sentences supported by their cited page\n"
        went_wrong = []
        if rec.get("attempts", 1) > 1:
            went_wrong.append(f"first attempt ended `{rec.get('status')}` and was re-run once")
        if rec.get("api_retries"):
            went_wrong.append(f"{rec['api_retries']} API retries")
        if mismatch:
            went_wrong.append("ledger header counts differ from its rows (rows recounted below)")
        if not (run / "report.md").exists():
            went_wrong.append("no report.md in the run directory; the report was taken from the final message")
        txt = [f"# Bench A case {qid} — unedited cite-or-die run", "",
               f"**Question:** {rec.get('question', '')}", "",
               f"- Date: {rec.get('date', '')} · Model: GLM-5.3 via Claude Code (every role) · Plugin: cite-or-die v0.1.1 prompts",
               f"- Status: {rec.get('status')} · Wall time: {round((rec.get('wall_s') or 0) / 60, 1)} min · "
               f"Tokens in: {tin:,} · out: {(u.get('output_tokens') or 0):,}",
               f"- Ledger (recounted from rows): Claims: {c['claims']} · KEEP: {c['keep']} · FIX: {c['fix']} · KILL: {c['kill']}",
               graded.rstrip("\n"), "", "## Notable FIX / KILL rows (quoted from the ledger)", "",
               *(_rows(led, "FIX") + _rows(led, "KILL") or ["- none"]), "",
               "## What went wrong", "", *(f"- {w}" for w in went_wrong or ["- nothing recorded"]), "",
               "Files are copied unedited except that local paths and presigned URL queries are replaced by placeholders."]
        (dst / "README.md").write_text("\n".join(t for t in txt if t is not None) + "\n", encoding="utf-8", newline="\n")
        made.append(dst)
    return made


def main() -> None:
    from bench.e2e.run import REPO, RESULTS
    ap = argparse.ArgumentParser()
    ap.add_argument("--examples", type=Path, default=REPO / "examples")
    for p in build_gallery(RESULTS, ap.parse_args().examples):
        print(p)


if __name__ == "__main__":
    main()
