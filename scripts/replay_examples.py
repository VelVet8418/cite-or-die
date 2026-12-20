"""Replay the six hand-authored community examples without a model or network."""
from __future__ import annotations

import json
from pathlib import Path
import sys

if __package__:
    from .claim_atoms import atomize
    from .disagreement import resolve
else:
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    from claim_atoms import atomize
    from disagreement import resolve

COMMUNITY = Path(__file__).resolve().parents[1] / "community"


def read_data(name):
    """Only read the JSON literal. Never evaluate browser code."""
    source = (COMMUNITY / (name.lower() + ".js")).read_text(encoding="utf-8").strip()
    prefix = "const " + name + " = "
    if not source.startswith(prefix) or not source.endswith(";"):
        raise ValueError(f"Invalid fixture: {name}")
    return json.loads(source[len(prefix):-1])


def example_inputs():
    """Prepare the two independent passes before any review is applied."""
    cases = {case["id"]: case for case in read_data("CASES")}
    proofs = read_data("PROOFS")
    if set(proofs) != {"C09", "C10", "C11", "C12", "C13", "C14"}:
        raise ValueError("Expected the six fictional comparison exercises")
    rows, whole, parts, review = {}, [], [], []
    for key, mock in proofs.items():
        case = cases[key]
        rows[key] = (case["claim"], case["a"], atomize(case["claim"]))
        whole.append(key + " " + mock["whole"])
        parts.extend(f"{key}.{i} {label}" for i, label in enumerate(mock["parts"], 1))
        if mock["review"] is not None:
            review.append(key + " " + mock["review"])
    return rows, "\n".join(whole), "\n".join(parts), "\n".join(review), cases, proofs


def replay():
    rows, whole, parts, review, cases, proofs = example_inputs()
    result = resolve(rows, whole, parts, review)
    if not result["complete"]:
        raise ValueError("Incomplete fixture replies")
    for key, row in result["rows"].items():
        fixture = proofs[key]
        if row["route"] != fixture["route"] or row["label"] != fixture["outcome"]:
            raise ValueError(f"{key}: route or replay outcome changed")
        supports = cases[key]["answer"] in ("A", "both")
        row["editor_supports_a"] = supports
        row["editor_disagrees"] = supports != (row["label"] == "S")
    return result


if __name__ == "__main__":
    result = replay()
    print("Fictional replies for excerpt A. No model was evaluated.")
    for key, row in result["rows"].items():
        note = " | editor disagrees" if row["editor_disagrees"] else ""
        print(f"{key} {row['route']} -> {row['label']}{note}")
    print("Review queue:", ", ".join(result["review_keys"]))
