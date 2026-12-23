"""Plan a partial cite-or-die run or compile an immutable first ledger offline."""
from __future__ import annotations

import argparse
from collections import Counter
from datetime import date
from pathlib import Path
import re
import sys

if __package__:
    from . import check_run as reader
    from .verify_sources import local_sources
    from . import check_coverage as coverage
else:
    # Load sibling scripts even under python -I from another directory.
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    import check_run as reader
    from verify_sources import local_sources
    import check_coverage as coverage


def cell(value: str) -> str:
    return re.sub(r"(?<!\\)\|", r"\\|", value)


def render_rows(claims, verdicts):
    result = []
    for cid in sorted(claims):
        claim = claims[cid]
        verdict = verdicts[cid]
        wording = claim.text
        if verdict.verdict != "KEEP":
            wording = f"~~{wording}~~"
        if verdict.verdict == "FIX":
            wording += " → " + verdict.correction
        why = verdict.reason or verdict.text.split("\n", 1)[0]
        fields = (cid, wording, verdict.verdict, why, claim.source)
        result.append("| " + " | ".join(map(cell, fields)) + " |")
    return result


def unfinished(track: list[str], number: int) -> list[str]:
    inside = False
    notes = []
    for line in track:
        if line.startswith("## "):
            inside = line.strip() == "## Not found / unsure"
        elif inside and line.strip():
            notes.append(f"- [T{number}] " + re.sub(r"^[-*]\s*", "", line.strip()))
    return notes


def prepare(root: Path, *, expected_limit: int | None = None) -> tuple[list[str], str | None]:
    """Read each track once. Missing or inconsistent artifacts block compilation."""
    root = root.resolve()
    brief = reader.lines(root, "brief.md")
    names = reader.track_names(root, brief)
    limit = reader.claim_limit(brief, expected_limit)
    topic = re.fullmatch(r"# Brief — (.+)", brief[0])
    stamp = re.search(r"^Date: (\d{4}-\d\d-\d\d)\b", "\n".join(brief), re.M)
    if not topic or not stamp:
        raise ValueError("brief.md: use '# Brief — <topic>' and 'Date: YYYY-MM-DD'")
    day = date.fromisoformat(stamp[1])
    sources = local_sources(root)
    answers = coverage.local_answers(root)
    obligations = {}
    existing = (root / "ledger.md").exists()
    previous = reader.lines(root, "ledger.md") if existing else []
    prior = dict(re.findall(r"^<!-- cite-or-die:(\S+) ([0-9a-f]{64}) -->$", "\n".join(previous), re.M))
    notes, plan, rows = [], [], []
    if limit is not None:
        plan.append(f"LIMIT Max claims per track: {limit}")
    counts, killed, stamps = Counter(), Counter(), {}
    blocked = False
    if prior and prior.get("brief.md") != reader.fingerprint(brief):
        plan.append("REVIEW brief.md changed. Reconfirm the track scope before reusing evidence.")
        blocked = True
    if prior and prior.get("ledger.md") != reader.fingerprint(
            [line for line in previous if not line.startswith("<!-- cite-or-die:")]):
        plan.append("REVIEW ledger.md | generated content was edited")
        blocked = True
    for name in names:
        n = int(name[:2])
        action = "REPORT"
        try:
            track = reader.lines(root, f"tracks/{name}")
            claims = reader.entries(track, f"tracks/{name}", n)
            action = "REVIEW"
            reader.check_claim_count(name, len(claims), limit)
            action = "CHECK"
            notes.extend(unfinished(track, n))
            if not claims:
                if (root / "verdicts" / name).exists():
                    raise ValueError(f"verdicts/{name}: unexpected verdict for an empty track")
                stamps[name] = reader.fingerprint(track, [])
                if prior and prior.get(name) != stamps[name]:
                    plan.append(f"REVIEW {name} | empty track changed since compilation")
                    blocked = True
                    continue
                plan.append(f"EMPTY {name} | unresolved questions retained, no checker needed")
                continue
            content = reader.lines(root, f"verdicts/{name}")
            verdicts = reader.entries(content, f"verdicts/{name}", n, strict=True)
            reader.same_ids(claims, verdicts, f"verdicts/{name}")
            stamps[name] = reader.fingerprint(track, content)
            if prior and prior.get(name) != stamps[name]:
                plan.append(f"REVIEW {name} | track or verdict changed since compilation")
                blocked = True
                continue
            if sources is not None:
                problems = sources.blockers(claims, verdicts)
                if problems:
                    plan.append(f"REVIEW {name} | " + ", ".join(problems))
                    blocked = True
                    continue
            if answers is not None:
                obligations.update(coverage.review_rows(claims, verdicts))
            rows.extend(render_rows(claims, verdicts))
            counts.update(v.verdict for v in verdicts.values())
            killed.update(v.reason for v in verdicts.values() if v.verdict == "KILL")
            unit = "decision" if len(claims) == 1 else "decisions"
            plan.append(f"READY {name} | {len(claims)} {unit}")
        except ValueError as exc:
            plan.append(f"{action} {name} | {exc}")
            blocked = True
    if sources is not None:
        stamps["pages.json"] = sources.digest
    if prior.get("pages.json") != stamps.get("pages.json") and prior:
        plan.append("REVIEW pages.json | snapshot changed or missing since compilation")
        blocked = True
    if answers is not None:
        stamps["coverage.txt"] = answers[1]
        if not blocked:
            report = coverage.evaluate(obligations, answers[0])
            if not report["complete"]:
                problems = list(report["needs_review"])
                problems.extend(f"line {n}" for n in report["invalid_lines"])
                plan.append("REVIEW coverage.txt | " + ", ".join(problems))
                blocked = True
    if prior and prior.get("coverage.txt") != stamps.get("coverage.txt"):
        plan.append("REVIEW coverage.txt | answers changed or missing since compilation")
        blocked = True
    if existing:
        plan.append("PRESERVE ledger.md | no overwrite. Use check_run.py for a completed run.")
        blocked = True
    if (root / "report.md").exists() and not existing:
        plan.append("REVIEW report.md predates the ledger. Preserve it and resume in a sibling folder.")
        blocked = True
    if blocked:
        return plan, None
    if not rows:
        return plan + ["NO EVIDENCE | report the unanswered questions without publishing a ledger."], None
    header = (f"Run: {day} · Tracks: {len(names)} · Claims: {len(rows)} · KEEP: {counts['KEEP']} "
              f"· FIX: {counts['FIX']} · KILL: {counts['KILL']}")
    body = [f"# Ledger — {topic[1]}", "", header, "", "| ID | Claim | Verdict | Why | Source |",
            "|---|---|---|---|---|", *rows, "", "## Killed, by reason"]
    body.extend(f"- {k}: {n}" for k, n in sorted(killed.items()))
    body.extend(["", "## Not found / unsure (from reporters)", *notes, ""])
    body.extend(reader.stamps_for(brief, stamps, body))
    # Reject text that cannot be read back using the shared ledger format.
    parsed = reader.entries(body, "ledger.md")
    if len(parsed) != len(rows) or Counter(r.verdict for r in parsed.values()) != counts:
        raise ValueError("generated ledger did not round-trip")
    return plan + ["COMPILE " + header], "\n".join(body) + "\n"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--plan", action="store_true", help="print track status, write nothing")
    mode.add_argument("--build", action="store_true", help="create ledger.md only if complete and absent")
    parser.add_argument("--expect-claim-limit", type=int, metavar="N",
                        help="require the brief to record this maximum per track (1 to 99)")
    args = parser.parse_args()
    try:
        plan, content = prepare(args.folder, expected_limit=args.expect_claim_limit)
        print("\n".join(plan))
        if args.build:
            if content is None:
                parser.exit(1, "No ledger written. Resolve the listed items first.\n")
            with (args.folder / "ledger.md").open("x", encoding="utf-8", newline="\n") as out:
                out.write(content)
            print("Created ledger.md. Verify the report after editing.")
    except (ValueError, OSError) as exc:
        parser.exit(1, f"Compilation stopped: {exc}\n")


if __name__ == "__main__":
    main()
