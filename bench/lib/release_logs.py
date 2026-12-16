"""Package the raw session transcripts as release assets (protocol amendment 5).

The transcripts are ~1.6 GB of `*stream.jsonl`, which `.gitignore` keeps out of
the tree. They ship as one gzipped tarball per configuration, so a reader can
take the one arm they care about instead of the lot.

The scrub gate is the point of this script. Transcripts are the rawest thing in
the repository — whatever the model saw, thought and typed — and they are the
one artifact where a leak is irreversible once uploaded. So the pack refuses to
run while `bench.lib.scrub` would still change a byte, and it re-checks each
file's bytes as it writes them into the archive rather than trusting the earlier
directory-level pass.

    python -m bench.lib.release_logs --check     # would it pack cleanly?
    python -m bench.lib.release_logs             # write dist/*.tar.gz + SHA256SUMS
    python -m bench.lib.release_logs --upload v0.2.0-bench
"""
from __future__ import annotations

import argparse
import hashlib
import subprocess
import sys
import tarfile
from pathlib import Path

from bench.lib.scrub import scrub

REPO = Path(__file__).resolve().parent.parent.parent
RESULTS = REPO / "bench" / "results"
DIST = REPO / "dist"


def configs() -> list[Path]:
    out = [p for p in sorted((RESULTS / "deepfact").glob("B*")) if p.is_dir()]
    if (RESULTS / "e2e").is_dir():
        out.append(RESULTS / "e2e")
    return out


def logs_of(d: Path) -> list[Path]:
    return sorted(p for p in d.rglob("*stream.jsonl") if p.is_file())


def unclean(paths: list[Path]) -> list[Path]:
    """Files the scrubber would still change. Read as bytes-in, bytes-out."""
    bad = []
    for p in paths:
        try:
            t = p.read_text(encoding="utf-8")
        except (UnicodeDecodeError, OSError):
            bad.append(p)          # cannot verify it -> do not ship it
            continue
        if scrub(t) != t:
            bad.append(p)
    return bad


def pack(d: Path, check: bool) -> tuple[str, int, int] | None:
    paths = logs_of(d)
    if not paths:
        return None
    dirty = unclean(paths)
    if dirty:
        print(f"  {d.name}: REFUSED — {len(dirty)} file(s) not scrubbed, e.g. {dirty[0].name}")
        return None
    name = f"transcripts-{d.name}.tar.gz"
    if check:
        return name, len(paths), 0
    DIST.mkdir(exist_ok=True)
    out = DIST / name
    with tarfile.open(out, "w:gz") as tf:
        for p in paths:
            tf.add(p, arcname=str(p.relative_to(RESULTS)).replace("\\", "/"))
    return name, len(paths), out.stat().st_size


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true", help="report only; write nothing")
    ap.add_argument("--upload", metavar="TAG", help="gh release upload to this tag")
    a = ap.parse_args()

    rows, refused = [], 0
    for d in configs():
        r = pack(d, a.check)
        if r is None and logs_of(d):
            refused += 1
        elif r:
            rows.append(r)
    if refused:
        sys.exit(f"\n{refused} configuration(s) refused. Run `python -m bench.lib.scrub bench/results` first.")
    if not rows:
        sys.exit("no transcripts found")

    total = sum(size for _, _, size in rows)
    for name, n, size in rows:
        print(f"  {name:<34} {n:>5} logs  {size / 1048576:8.1f} MB" if size else f"  {name:<34} {n:>5} logs")
    print(f"  {'total':<34} {sum(n for _, n, _ in rows):>5} logs  {total / 1048576:8.1f} MB")
    if a.check:
        return

    sums = DIST / "SHA256SUMS"
    sums.write_text("".join(
        f"{hashlib.sha256((DIST / n).read_bytes()).hexdigest()}  {n}\n" for n, _, _ in rows
    ), encoding="utf-8", newline="\n")
    print(f"\n-> {DIST}")

    if a.upload:
        files = [str(DIST / n) for n, _, _ in rows] + [str(sums)]
        subprocess.run(["gh", "release", "upload", a.upload, *files, "--clobber"], check=True)
        print(f"uploaded to {a.upload}")


if __name__ == "__main__":
    main()
