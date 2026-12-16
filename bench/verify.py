"""Offline consistency checks for the published benchmarks. No model calls or output files.

Run python -m bench.verify from a checkout. Add --with-data to rescore the
DeepFact records using the two hash-pinned files in bench/.data/deepfact.
"""
from __future__ import annotations

import argparse
import json
import math
from collections import Counter, defaultdict
from pathlib import Path

from bench.deepfact import data, score, verdict
from bench.e2e import score as e2e
from bench.e2e.normalize import split_sentences

BENCH = Path(__file__).resolve().parent
RESULTS = BENCH / "results"


def read(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))


def check(name, actual, expected):
    """Compare native scorer output with JSON, allowing tuple CIs and float noise."""
    if isinstance(actual, dict) and isinstance(expected, dict):
        if actual.keys() != expected.keys():
            raise ValueError(f"{name}: different keys {sorted(actual.keys() ^ expected.keys())}")
        for key, value in actual.items():
            check(f"{name}.{key}", value, expected[key])
        return
    if isinstance(actual, (tuple, list)) and isinstance(expected, list):
        if len(actual) != len(expected):
            raise ValueError(f"{name}: expected {len(expected)} values, got {len(actual)}")
        for i, (left, right) in enumerate(zip(actual, expected)):
            check(f"{name}[{i}]", left, right)
        return
    if isinstance(actual, float) and isinstance(expected, (int, float)):
        if math.isclose(actual, expected, rel_tol=1e-12, abs_tol=1e-12):
            return
    if actual != expected:
        raise ValueError(f"{name}: got {actual!r}, expected {expected!r}")


def diagnostic(arm_dir: Path) -> dict:
    """Reconstruct the published post-hoc exclusions without changing any grades.

    Z6's 信源 heading slipped past the original normalizer. Match graded text to
    that actual bibliography, including a URL split at its question mark. Do
    not classify other lines that merely begin with a claim ID as references.
    """
    sentences = defaultdict(list)
    references = Counter()
    for path in sorted(arm_dir.glob("*/grades.json")):
        qid = path.parent.name
        for pair in read(path)["pairs"]:
            sentences[qid, pair["sid"]].append(pair)
        if arm_dir.name == "A3" and qid == "Z6":
            report = (path.parent / "report.md").read_text(encoding="utf-8")
            _, heading, end = report.partition("\n## 信源\n")
            if not heading:
                raise ValueError("A3/Z6: missing bibliography heading")
            for line in end.splitlines():
                if line.startswith("## "):
                    break
                if line.startswith("- "):
                    references.update(split_sentences(line[2:].strip()))

    supported = bibliography = dead = 0
    for (qid, _), pairs in sentences.items():
        labels = {p["label"] for p in pairs}
        supported += "supported" in labels
        if labels == {"dead-link"}:
            dead += 1
        elif qid == "Z6" and labels == {"uncited"}:
            text = pairs[0]["sentence"]
            if references[text] > 0:
                references[text] -= 1
                bibliography += 1
    if sum(references.values()):
        raise ValueError("A3/Z6: bibliography and uncited grades do not match")
    n = len(sentences)
    retained = n - bibliography - dead
    if retained <= 0:
        raise ValueError(f"{arm_dir.name}: no sentences left in diagnostic")
    return {
        "preregistered_n": n, "preregistered_sup": supported,
        "preregistered": round(100 * supported / n, 1),
        "fair_n": retained, "fair_sup": supported, "fair": round(100 * supported / retained, 1),
        "excluded_bibliography": bibliography, "excluded_all_dead": dead,
    }


def verify_a(root: Path):
    summary = e2e.summarize(root)
    check("Bench A", summary, read(root / "SUMMARY.json"))
    posthoc = {arm: diagnostic(root / arm) for arm in e2e.ARMS}
    check("Bench A diagnostic", posthoc, read(root / "_fair_diagnostic.json"))
    for arm in e2e.ARMS:
        r = posthoc[arm]
        minutes = summary["cost"][arm]["mean_wall_min"]
        print(f"{arm}: {r['preregistered_sup']}/{r['preregistered_n']} supported "
              f"({r['preregistered']:.1f}%), {minutes:.1f} min; post-hoc {r['fair']:.1f}%")


def verify_b(root: Path, with_data: bool):
    """Check the stored matrices and adoption decision, optionally every score field."""
    sample = read(BENCH / "deepfact" / "sample_ids.json")
    if with_data:
        if not data.HASH_FILE.is_file() or not all((data.DATA_DIR / f).is_file() for f in data.FILES):
            raise ValueError("Missing pinned DeepFact data. Omit --with-data for the offline summary check.")
        claims, _ = data.load(offline=True)
        gold = {c["uid"]: c["human_verdict"] for c in claims}
        adversarial = {c["uid"] for c in claims if c["sampled"] == "adversarial"}

    check("Stage 1 unique IDs", len(set(sample)), 150)
    full = {}
    runs = [(f"B{i}", "stage1") for i in range(1, 6)] + [("B3", "all"), ("B6", "all")]
    for cfg, stage in runs:
        name = f"{cfg}/{stage}"
        result = read(root / cfg / f"score_{stage}.json")
        matrix = result["confusion_3way"]
        n = sum(sum(row.values()) for row in matrix.values())
        hits = sum(row[p] for g, row in matrix.items() for p in score.LABELS
                   if (g == "supported") == (p == "supported"))
        check(f"{name}.n", n, result["n"])
        check(f"{name}.sample_size", n, len(sample) if stage == "stage1" else 621)
        check(f"{name}.acc_binary", hits / n, result["acc_binary"])
        if with_data:
            records = score.records_in(root / cfg)
            ids = sample if stage == "stage1" else sorted(gold)
            check(f"{name}.unique_ids", len({r["uid"] for r in records}), len(records))
            check(name, score.score(records, gold, ids, adversarial), result)
        if stage == "all":
            full[cfg] = result
        print(f"{name}: {hits}/{n} binary correct ({hits / n:.1%}), timeouts={result['n_timeout']}")

    decision = verdict.grade(full["B3"], full["B6"])
    saved = read(root / "B6" / "VERDICT.json")
    for tag in ("3", "6"):
        check(f"B{tag}.inconclusive_recall", decision["r" + tag], saved[f"b{tag}_inconclusive_recall"])
        check(f"B{tag}.danger", [decision["d" + tag], decision["n" + tag]], saved[f"b{tag}_danger"])
    check("B6.binary_drop_pts", decision["drop_pts"], saved["binary_drop_pts"])
    for key in ("H1", "H2", "H3", "H4", "adopt"):
        check(f"B6.{key}", decision[key], saved[key])
    print("B6 adoption:", "yes" if decision["adopt"] else "no")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--with-data", action="store_true", help="also rescore from locally cached DeepFact data")
    args = parser.parse_args()
    try:
        verify_a(RESULTS / "e2e")
        verify_b(RESULTS / "deepfact", args.with_data)
    except (OSError, ValueError, KeyError, TypeError) as e:
        parser.exit(1, f"Verification failed: {e}\n")
    mode = "DeepFact record-level scores" if args.with_data else "DeepFact aggregate accuracy"
    print(f"Verified Bench A grades and diagnostic, {mode}, and B6 decision.")


if __name__ == "__main__":
    main()
