"""Plan a capped, blind second reading without changing the saved run.

    python scripts/plan_review.py --demo --budget 2 --policy mixed --reserve 1
    python scripts/plan_review.py RUN --whole w.txt --parts p.txt --budget 4 --policy random --seed 7

Only --prompt and --packet-out include claims and excerpts. Share only with authorized reviewers.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path
from random import Random
import sys

if __package__:
    from .check_coverage import load_rows, read_answers
    from .disagreement import check_selected, compare, make_prompt
    from .replay_examples import example_inputs
    from .review_packet import read_return, write_packet
else:
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    from check_coverage import load_rows, read_answers
    from disagreement import check_selected, compare, make_prompt
    from replay_examples import example_inputs
    from review_packet import read_return, write_packet


def allocate(split, support, hold, budget, policy, reserve=0):
    """Expected seats per group. Half seats mean one fair draw across the two groups."""
    if type(budget) is not int or budget < 1:
        raise ValueError("budget must be a positive number of claims")
    if policy not in ("random", "splits", "mixed"):
        raise ValueError("unknown policy")
    if type(reserve) is not int or not 0 <= reserve <= budget:
        raise ValueError("reserve must be between zero and the budget")
    if policy != "mixed" and reserve:
        raise ValueError("only mixed uses a reserve")
    sizes = split, support, hold
    total = sum(sizes)
    if policy == "random":
        return tuple(n * min(budget, total) / max(1, total) for n in sizes)
    if policy == "splits":
        return min(split, budget), 0, 0
    # Reserve seats for agreements. Backfill any shortage from the other pool.
    agreements = min(support + hold, max(reserve, budget - split))
    yes = min(support, max(agreements - hold, agreements / 2))
    return min(split, budget - agreements), yes, agreements - yes


def plan(comparison, budget, policy, seed, reserve=0):
    """Sample without replacement. No review, truth label or text enters selection."""
    groups = {"split": [], "both_support": [], "both_hold": []}
    repairs = []
    for key in sorted(comparison):
        item = comparison[key]
        if item["route"] == "repair":
            repairs.append(key)
        elif item["route"] in ("support_split", "reason_split"):
            groups["split"].append(key)
        elif item["route"] == "agree":
            groups["both_support" if item["whole"] == "S" else "both_hold"].append(key)
        else:
            raise ValueError("unknown comparison route")
    sizes = [len(keys) for keys in groups.values()]
    expected = allocate(*sizes, budget, policy, reserve)
    rng = Random(seed)
    if policy == "random":
        pool = sorted(k for keys in groups.values() for k in keys)
        chosen = rng.sample(pool, min(len(pool), budget))
    else:
        counts = list(map(int, expected))
        if expected[1] != counts[1]:
            counts[rng.choice([1, 2])] += 1
        chosen = [k for keys, n in zip(groups.values(), counts) for k in rng.sample(keys, n)]
    # Do not reveal the strata to a reviewer through ordering.
    rng.shuffle(chosen)
    picked = set(chosen)
    strata = {}
    for (name, keys), seats in zip(groups.items(), expected):
        strata[name] = dict(eligible=len(keys), selected=sum(k in picked for k in keys),
                            probability=seats / len(keys) if keys else None)
    return dict(format="cite-or-die/review-plan-v1", policy=policy, seed=seed,
                budget=budget, reserve=reserve, selected=chosen, unused=budget - len(chosen),
                unselected=sum(sizes) - len(chosen), repairs=repairs, strata=strata)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("folder", nargs="?", type=Path)
    p.add_argument("--demo", action="store_true")
    p.add_argument("--whole", type=Path)
    p.add_argument("--parts", type=Path)
    p.add_argument("--budget", type=int, required=True)
    p.add_argument("--policy", choices=["mixed", "random", "splits"], required=True)
    p.add_argument("--reserve", type=int, default=0)
    p.add_argument("--seed", type=int)
    p.add_argument("--json", action="store_true")
    mode = p.add_mutually_exclusive_group()
    mode.add_argument("--prompt", action="store_true")
    mode.add_argument("--answers", type=Path)
    mode.add_argument("--packet-out", type=Path, help="write a new blind JSON packet for community/proof.html")
    mode.add_argument("--return-in", type=Path, help="check a completed browser return against this sample")
    args = p.parse_args()
    if args.json and (args.prompt or args.packet_out):
        p.error("use --prompt or --packet-out separately from --json")
    if args.policy == "mixed" and args.reserve < 1:
        p.error("mixed requires a positive --reserve")
    try:
        if args.demo:
            if args.folder or args.whole or args.parts:
                p.error("--demo cannot use a run or initial answers")
            rows, whole, parts = example_inputs()[:3]
        else:
            if not (args.folder and args.whole and args.parts and args.seed is not None):
                p.error("supply a saved run, --whole, --parts and --seed or use --demo")
            rows = load_rows(args.folder)
            whole, parts = read_answers(args.whole)[0], read_answers(args.parts)[0]
        comparison, bad = compare(rows, whole, parts)
        if any(bad.values()):
            raise ValueError("unknown first-pass keys or stray lines, repair before sampling")
        result = plan(comparison, args.budget, args.policy,
                      args.seed if args.seed is not None else 7, args.reserve)
        selected = {key: rows[key] for key in result["selected"]}
        if result["repairs"]:
            print("Incomplete first passes excluded:", *result["repairs"], file=sys.stderr)
        if args.prompt or args.answers or args.packet_out or args.return_in:
            if not selected:
                raise ValueError("no selected claims, skip this review")
            if args.prompt:
                print(make_prompt(selected, "review"))
                return
            if args.packet_out:
                write_packet(args.packet_out, selected)
                print(f"Created a blind packet with {len(selected)} items for community/proof.html.")
                print("Contains claims and excerpts. Keep the file private.")
                return
            if args.return_in:
                result["readings"] = read_return(args.return_in, selected)
            else:
                result["readings"] = check_selected(selected, read_answers(args.answers)[0])
    except (ValueError, RuntimeError, OSError) as exc:
        p.exit(1, f"Cannot plan review: {exc}\n")
    if args.json:
        print(json.dumps(result, indent=2))
        return
    if args.demo:
        print("Fictional excerpts A and prefilled judgments. No model was evaluated.")
    print(f"{args.policy}, seed {result['seed']}. Selected {len(selected)}/{args.budget}:",
          *selected)
    for name, group in result["strata"].items():
        print(f"  {name}: {group['selected']} of {group['eligible']}")
    print("Unused seats:", result["unused"], "| Unselected claims:", result["unselected"])
    for key, reading in result.get("readings", {}).items():
        print(key, reading["label"])
    print("Advisory only. Unselected claims remain unchecked. No verdict was changed.")


if __name__ == "__main__":
    main()
