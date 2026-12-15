"""Re-evaluate the contamination field of existing records with the current scanner.

A record stores the contamination hits found when it was written. When the scanner
itself is corrected (protocol amendment 6), the stored field is stale: it was
produced by the old instrument. This re-reads each record's stream log and
rewrites the field, so one scanner verdict covers every claim in a configuration
rather than "whatever the scanner said on the day it ran".

It never changes a label, a status or a timing — only `contaminated`.

    python -m bench.deepfact.rescan B6            # rewrite
    python -m bench.deepfact.rescan B1 --check    # report only, exit 1 if stale
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from bench.lib.guard import contaminated

RESULTS = Path(__file__).resolve().parent.parent / "results" / "deepfact"


def rescan(cfg_dir: Path, check: bool = False) -> tuple[int, list[tuple[str, list[str], list[str]]]]:
    changed: list[tuple[str, list[str], list[str]]] = []
    n = 0
    for p in sorted(cfg_dir.glob("*.json")):
        if p.name.startswith("score_"):
            continue
        rec = json.loads(p.read_text(encoding="utf-8"))
        log = p.with_suffix("").with_suffix(".stream.jsonl")
        if not log.exists():
            log = cfg_dir / f"{p.stem}.stream.jsonl"
        if not log.exists():
            continue
        n += 1
        was = rec.get("contaminated") or []
        now = contaminated(log)
        if was != now:
            changed.append((rec.get("uid", p.stem), was, now))
            if not check:
                rec["contaminated"] = now
                p.write_text(json.dumps(rec, ensure_ascii=False, indent=1), encoding="utf-8", newline="\n")
    return n, changed


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("cfg")
    ap.add_argument("--check", action="store_true")
    a = ap.parse_args()
    n, changed = rescan(RESULTS / a.cfg, a.check)
    verb = "would change" if a.check else "updated"
    print(f"{a.cfg}: {n} records scanned, {len(changed)} {verb}")
    for uid, was, now in changed[:10]:
        print(f"  {uid}\n      was: {was}\n      now: {now}")
    if a.check and changed:
        sys.exit(1)


if __name__ == "__main__":
    main()
