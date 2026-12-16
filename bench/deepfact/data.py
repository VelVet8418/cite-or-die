"""DeepFact-Bench v1.0.0: download (not re-hosted), hash-pin, load, and draw the Stage-1 sample."""
from __future__ import annotations

import hashlib
import json
import random
import urllib.request
from collections import defaultdict
from pathlib import Path

BENCH = Path(__file__).resolve().parent.parent
DATA_DIR = BENCH / ".data" / "deepfact"
HASH_FILE = Path(__file__).resolve().parent / "DATA_SHA256.txt"
FILES = ("test.json", "test_reports.json")
URL = "https://huggingface.co/datasets/kkkevinkkk/DeepFactBench/resolve/main/{}"
SEED = 20261211


def _sha(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def fetch(dest: Path = DATA_DIR) -> None:
    dest.mkdir(parents=True, exist_ok=True)
    for f in FILES:
        if not (dest / f).exists():
            urllib.request.urlretrieve(URL.format(f), dest / f)
    if HASH_FILE.exists():
        _check_hashes(dest)
    else:
        HASH_FILE.write_text("".join(f"{_sha(dest / f)}  {f}\n" for f in FILES), encoding="utf-8", newline="\n")


def _check_hashes(dest: Path) -> None:
    pinned = dict(line.split("  ")[::-1] for line in HASH_FILE.read_text(encoding="utf-8").splitlines() if line)
    got = {f: _sha(dest / f) for f in FILES}
    if pinned != got:
        raise SystemExit(f"DeepFact data hash mismatch: {got} != {pinned}")


def load(dest: Path = DATA_DIR, *, offline: bool = False) -> tuple[list[dict], dict[str, dict]]:
    """Offline verification must never fetch data or create a new hash pin."""
    if offline:
        _check_hashes(dest)
    else:
        fetch(dest)
    rows = json.loads((dest / "test.json").read_text(encoding="utf-8"))
    claims = []
    for i, r in enumerate(rows):
        claims.append({"uid": f"{r['report_id']}#{r['sentence_idx']}#{i}", "sentence": r["sentence"],
                       "sentence_idx": r["sentence_idx"], "report_id": r["report_id"], "domain": r["domain"],
                       "human_verdict": r["human_verdict"].strip().lower(), "sampled": r.get("sampled", "")})
    reports = json.loads((dest / "test_reports.json").read_text(encoding="utf-8"))
    return claims, reports


def stage1_sample(claims: list[dict], n: int = 150, seed: int = SEED) -> list[str]:
    """Largest-remainder proportional allocation over (label, domain) cells, seeded sampling within cells."""
    cells: dict[tuple, list[str]] = defaultdict(list)
    for c in claims:
        cells[(c["human_verdict"], c["domain"])].append(c["uid"])
    keys = sorted(cells)
    total = len(claims)
    quotas = {k: n * len(cells[k]) / total for k in keys}
    alloc = {k: int(q) for k, q in quotas.items()}
    for k in sorted(keys, key=lambda k: (-(quotas[k] - alloc[k]), k))[: n - sum(alloc.values())]:
        alloc[k] += 1
    rng = random.Random(seed)
    out = []
    for k in keys:
        out += rng.sample(sorted(cells[k]), alloc[k])
    return sorted(out)
