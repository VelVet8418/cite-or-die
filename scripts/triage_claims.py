"""Read-only disagreement review for the KEEP and FIX claims of a saved run.

    python scripts/triage_claims.py --demo
    python scripts/triage_claims.py RUN --prompt whole
    python scripts/triage_claims.py RUN --prompt parts
    python scripts/triage_claims.py RUN --whole w.txt --parts a.txt --prompt review
    python scripts/triage_claims.py RUN --whole w.txt --parts a.txt --review r.txt --json

Prompts print local source material. Only share them with authorized reviewers.
This command never calls a model, fetches pages, writes files or changes verdicts.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path
import sys

if __package__:
    from .claim_atoms import atomize
    from .check_coverage import load_rows, read_answers
    from .disagreement import disputed, make_prompt, passages, resolve
else:
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    from claim_atoms import atomize
    from check_coverage import load_rows, read_answers
    from disagreement import disputed, make_prompt, passages, resolve


def demo():
    fixtures = [
        ("The desk is open.", "The desk is open."),
        ("The pass covers bus and ferry.", "The pass covers bus and rail."),
        ("The pass covers bus and rail.", "Bus travel is included. Rail is also covered."),
        ("The fee is $20.", "The fee is $30."),
    ]
    rows = {f"K{i}": (c, e, atomize(c)) for i, (c, e) in enumerate(fixtures, 1)}
    whole = "K1 S MATCH\nK2 S MATCH\nK3 I SCOPE\nK4 I NUMBER"
    parts = "K1.1 S\nK2.1 S\nK2.2 I\nK3.1 S\nK3.2 S\nK4.1 C"
    review = "K2 I - 2\nK3 S 1,2 -\nK4 C 1 1"
    return resolve(rows, whole, parts, review)


def repair_hints(rows, result):
    """Identify the failing pass and its legal IDs without echoing source text."""
    hints = []
    for key, item in result["rows"].items():
        if item["label"] != "X":
            continue
        _, excerpt, parts = rows[key]
        if item["route"] == "repair":
            stages = [name for name in ("whole", "parts") if item[name] == "X"]
        else:
            stages = ["review"]
        hint = dict(key=key, stages=stages)
        if "review" in stages:
            hint["passage_count"] = len(passages(excerpt))
        if "review" in stages or "parts" in stages:
            hint["part_count"] = len(parts)
        hints.append(hint)
    return hints


def display(result):
    for key, item in result["rows"].items():
        print(f"{key} whole={item['whole']} parts={item['parts']} "
              f"{item['route']} -> {item['label']}")
        for p in item["passages"]:
            print(f"  passage {p['id']} excerpt[{p['start']}:{p['end']}]")
        gap = item["gap"]
        if gap:
            print(f"  disputed part {gap['id']} claim[{gap['start']}:{gap['end']}]")
    for hint in result.get("repairs", []):
        limits = []
        for kind in ("passage", "part"):
            if kind + "_count" in hint:
                limits.append(f"{kind} IDs 1..{hint[kind + '_count']}")
        print("  Repair", hint["key"], ",".join(hint["stages"]), *limits)
    for stage, lines in result["invalid_lines"].items():
        if lines:
            print(f"Unassigned {stage} lines:", *lines)
    print(f"Disagreements: {len(result['review_keys'])} / {len(result['rows'])}")
    print("S supported, I insufficient, C contradicted, X repair. Advisory only.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", nargs="?", type=Path)
    parser.add_argument("--demo", action="store_true")
    parser.add_argument("--prompt", choices=["whole", "parts", "review"])
    for stage in ("whole", "parts", "review"):
        parser.add_argument("--" + stage, type=Path, metavar="FILE")
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args()
    if args.demo:
        if args.folder or args.prompt or args.whole or args.parts or args.review:
            parser.error("--demo takes no inputs")
        result = demo()
        result["repairs"] = []
    else:
        if not args.folder:
            parser.error("supply a saved run or --demo")
        if args.prompt and (args.json or args.review):
            parser.error("do not mix --prompt with --json or --review")
        initial = args.prompt in ("whole", "parts")
        if initial and (args.whole or args.parts):
            parser.error("initial prompts must be generated without answers")
        if not initial and not (args.whole and args.parts):
            parser.error("provide both --whole and --parts")
        try:
            rows = load_rows(args.folder)
            if initial:
                print(make_prompt(rows, args.prompt))
                return
            whole, parts = read_answers(args.whole)[0], read_answers(args.parts)[0]
            review = read_answers(args.review)[0] if args.review else None
            result = resolve(rows, whole, parts, review)
            result["repairs"] = repair_hints(rows, result)
            if args.prompt == "review":
                if result["repairs"]:
                    keys = ", ".join(h["key"] for h in result["repairs"])
                    print(f"Excluded incomplete first passes. Repair separately: {keys}", file=sys.stderr)
                tasks = disputed(rows, result["rows"])
                if tasks:
                    print(make_prompt(tasks, "review"))
                elif result["repairs"]:
                    parser.exit(1, "No valid disagreements to review.\n")
                else:
                    print("No disagreements. Skip the review call.", file=sys.stderr)
                return
        except (ValueError, RuntimeError, OSError) as exc:
            parser.exit(1, f"Cannot triage claims: {exc}\n")
    if args.json:
        print(json.dumps(result, ensure_ascii=True, indent=2))
    else:
        display(result)
    if not result["complete"]:
        parser.exit(1)


if __name__ == "__main__":
    main()
