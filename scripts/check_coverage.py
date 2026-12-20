"""Check a reviewer's itemized evidence against a saved run, offline.

    python scripts/check_coverage.py --demo
    python scripts/check_coverage.py RUN --prompt
    python scripts/check_coverage.py RUN [--answers answers.txt] [--json]

Only --prompt prints the run's claim and excerpt text. No API, fetch or writes.
"""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
import sys

if __package__:
    from . import check_run as reader
    from .claim_atoms import atomize
    from .evidence_coverage import assess, parse_answers, prompt
    from .quote_locator import unframe
else:
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    import check_run as reader
    from claim_atoms import atomize
    from evidence_coverage import assess, parse_answers, prompt
    from quote_locator import unframe


def review_rows(claims, verdicts):
    """Bind keys to the cited source, original and publishable text, and split."""
    rows = {}
    for cid, entry in claims.items():
        decision = verdicts[cid]
        if decision.verdict == "KILL":
            continue
        wording = decision.correction if decision.verdict == "FIX" else entry.text
        evidence = unframe(entry.quote)
        if not evidence:
            raise ValueError(f"{cid}: missing excerpt")
        parts = atomize(wording)
        binding = [entry.text, entry.source, entry.detail, decision.verdict, wording, evidence, parts]
        tag = hashlib.sha256(json.dumps(binding, sort_keys=True).encode()).hexdigest()[:12]
        rows[f"{cid}-{tag}"] = (wording, evidence, parts)
    return rows


def load_rows(root):
    root = root.resolve()
    rows = {}
    for name in reader.track_names(root, reader.lines(root, "brief.md")):
        path = "tracks/" + name
        claims = reader.entries(reader.lines(root, path), path, int(name[:2]))
        if not claims:
            if (root / "verdicts" / name).exists():
                raise ValueError(f"{name}: unexpected verdict for an empty track")
            continue
        path = "verdicts/" + name
        verdicts = reader.entries(reader.lines(root, path), path, int(name[:2]), strict=True)
        reader.same_ids(claims, verdicts, path)
        rows.update(review_rows(claims, verdicts))
    if not rows:
        raise ValueError("no KEEP or FIX claims to check")
    return rows


def evaluate(rows, answers):
    if not rows:
        raise ValueError("no KEEP or FIX claims to check")
    mapped, bad = parse_answers(answers, rows)
    results = []
    for key, (_, excerpt, parts) in rows.items():
        audit = assess(parts, excerpt, mapped[key])
        # Positions stay in separate coordinate systems. Never add an offset
        # from a normalized excerpt directly to a page-text position.
        spans = [{k: p[k] for k in ("id", "start", "end", "kind")} for p in parts]
        results.append(dict(key=key, parts=spans, **audit))
    problems = [row["key"] for row in results if row["status"] != "covered"]
    return dict(format="cite-or-die/coverage-v1", rows=results, invalid_lines=bad,
                needs_review=problems, complete=not bad and not problems)


def read_answers(path):
    if not path.is_file():
        raise ValueError("expected coverage.txt or a local answers file")
    with path.open("rb") as src:
        raw = src.read(16 * 1024 * 1024 + 1)
    if len(raw) > 16 * 1024 * 1024:
        raise ValueError("coverage file exceeds 16 MiB")
    try:
        return raw.decode("utf-8-sig"), hashlib.sha256(raw).hexdigest()
    except UnicodeError as exc:
        raise ValueError("expected UTF-8 coverage text") from exc


def local_answers(root):
    path = root / "coverage.txt"
    if path.is_symlink() or not path.resolve().is_relative_to(root):
        raise ValueError("coverage.txt must be local to the run")
    return read_answers(path) if path.exists() else None


def demo():
    cases = [
        ("The pass covers bus and rail.", "The pass covers bus and rail."),
        ("The pass covers bus and ferry.", "The pass covers bus and rail."),
        ("Sales rose because fares fell.", "Sales rose. Fares fell."),
        ("Entry costs $30.", "Entry costs $20."),
    ]
    rows = {f"T1-0{i}": (c, e, atomize(c)) for i, (c, e) in enumerate(cases, 1)}
    answers = """T1-01.1 S The pass covers bus
T1-01.2 S The pass covers bus and rail.
T1-02.1 S The pass covers bus
T1-02.2 I
T1-03.1 S Sales rose.
T1-03.2 I
T1-04.1 S Entry costs $30."""
    return evaluate(rows, answers)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path, nargs="?")
    parser.add_argument("--demo", action="store_true", help="show four fictional decisions")
    parser.add_argument("--prompt", action="store_true", help="print review instructions and source text")
    parser.add_argument("--answers", type=Path, help="inspect this file without binding it to the ledger")
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args()
    if args.demo and (args.folder or args.prompt or args.answers):
        parser.error("--demo takes no input")
    if not args.demo and not args.folder:
        parser.error("supply a run folder or use --demo")
    if args.prompt and (args.answers or args.json):
        parser.error("--prompt cannot be combined with --answers or --json")
    try:
        if args.demo:
            result = demo()
        else:
            root = args.folder.resolve()
            rows = load_rows(root)
            if args.prompt:
                print(prompt(rows))
                return
            source = read_answers(args.answers) if args.answers else local_answers(root)
            if source is None:
                raise ValueError("no coverage.txt, supply --answers or use --prompt")
            result = evaluate(rows, source[0])
    except (OSError, ValueError, RuntimeError) as exc:
        parser.exit(1, f"Cannot check coverage: {exc}\n")
    if args.json:
        print(json.dumps(result, ensure_ascii=True, indent=2))
    else:
        if args.demo:
            print("Fictional cases: bus and rail, missing ferry, inferred cause, wrong price.")
        for row in result["rows"]:
            print(row["key"], row["status"], *row["issues"])
            for item in row["items"]:
                part = row["parts"][item["id"] - 1]
                span = f"[{item['start']}:{item['end']}]" if item["start"] is not None else "-"
                print(f"  {item['id']} claim[{part['start']}:{part['end']}] "
                      f"{item['label']} excerpt{span} {item['status']}")
        if result["invalid_lines"]:
            print("Invalid or unknown answer lines:", *result["invalid_lines"])
        print("Coverage checks structure and location only. No claim was approved.")
    if not args.demo and not result["complete"]:
        parser.exit(1)


if __name__ == "__main__":
    main()
