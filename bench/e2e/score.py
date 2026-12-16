"""Bench A scoring: sentence-level citation support per arm, cluster bootstrap over questions, SUMMARY.md/json.

python -m bench.e2e.score [--out DIR]
"""
from __future__ import annotations

import argparse
import json
import random
import re
from pathlib import Path

ARMS = ["A1", "A2", "A3"]
ARM_NAMES = {"A1": "single agent", "A2": "single + self-check", "A3": "cite-or-die newsroom"}


def _sentences(graded: list[dict]) -> dict[tuple, list[dict]]:
    by: dict[tuple, list[dict]] = {}
    for p in graded:
        by.setdefault((p["qid"], p["sid"]), []).append(p)
    return by


def _rate(sents: list[list[dict]]) -> tuple[int, int]:
    return sum(any(p["label"] == "supported" for p in s) for s in sents), len(sents)


def score_arm(graded: list[dict], empty_qids: list[str] = (), n_boot: int = 10_000, seed: int = 0) -> dict:
    by = _sentences(graded)
    sents = list(by.values())
    sup, n = _rate(sents)
    labels = lambda s: {p["label"] for p in s}
    not_sup = [s for s in sents if "supported" not in labels(s)]
    perq: dict[str, list] = {}
    for (q, _), s in by.items():
        perq.setdefault(q, []).append(s)
    per_question = {}
    for q, ss in sorted(perq.items()):
        a, b = _rate(ss)
        per_question[q] = {"n_sentences": b, "n_supported": a, "rate": a / b if b else None}
    for q in empty_qids:
        per_question.setdefault(q, {"n_sentences": 0, "n_supported": 0, "rate": None, "empty": True})
    qs = sorted(perq)
    rng = random.Random(seed)
    boots = []
    if qs:
        for _ in range(n_boot):
            pick = [rng.choice(qs) for _ in qs]
            a = sum(per_question[q]["n_supported"] for q in pick)
            b = sum(per_question[q]["n_sentences"] for q in pick)
            boots.append(a / b if b else 0.0)
        boots.sort()
    ci = (boots[int(0.025 * len(boots))], boots[min(len(boots) - 1, int(0.975 * len(boots)))]) if boots else (None, None)
    allq = sorted(set(qs) | set(empty_qids))
    macro = [per_question[q]["rate"] or 0.0 for q in allq]
    return {"n_sentences": n, "n_supported": sup, "support_rate": sup / n if n else None, "support_rate_ci": ci,
            "macro_rate_empty_as_zero": sum(macro) / len(macro) if macro else None,
            "n_partial": sum("partial" in labels(s) for s in not_sup),
            "n_unsupported": sum(bool(labels(s) & {"unsupported", "no-url", "ungraded"}) for s in not_sup),
            "n_dead": sum(p["label"] == "dead-link" for p in graded),
            "n_uncited": sum(labels(s) == {"uncited"} for s in sents),
            "n_ungraded_pairs": sum(p["label"] == "ungraded" for p in graded),
            "n_empty": len(list(empty_qids)), "per_question": per_question}


def ledger_counts(answer_dir: Path) -> dict | None:
    for led in sorted(Path(answer_dir).glob("newsroom/*/ledger.md")):
        head = led.read_text(encoding="utf-8", errors="replace")[:2000]
        m = {k: re.search(rf"{k}:\s*(\d+)", head) for k in ("Claims", "KEEP", "FIX", "KILL")}
        if all(m.values()):
            return {k.lower(): int(v.group(1)) for k, v in m.items()}
    return None


def summarize(out: Path) -> dict:
    out = Path(out)
    res = {"arms": {}, "cost": {}, "a3_ledgers": {}}
    for arm in ARMS:
        graded, empty, recs = [], [], []
        for qd in sorted((out / arm).glob("*")):
            rp = qd / "record.json"
            if not rp.exists():
                continue
            rec = json.loads(rp.read_text(encoding="utf-8"))
            recs.append(rec)
            gp = qd / "grades.json"
            if rec["status"] != "ok" or not gp.exists():
                if rec["status"] != "ok":
                    empty.append(rec["qid"])
                continue
            for p in json.loads(gp.read_text(encoding="utf-8"))["pairs"]:
                graded.append(dict(p, arm=arm, qid=rec["qid"]))
            if arm == "A3":
                res["a3_ledgers"][rec["qid"]] = ledger_counts(qd)
        if not recs:
            continue
        res["arms"][arm] = score_arm(graded, empty_qids=empty)
        tok = lambda r: sum((r.get("usage") or {}).get(k) or 0 for k in ("input_tokens", "cache_read_input_tokens",
                                                                           "cache_creation_input_tokens"))
        res["cost"][arm] = {"n_answers": len(recs), "n_ok": sum(r["status"] == "ok" for r in recs),
                            "mean_wall_min": round(sum(r["wall_s"] or 0 for r in recs) / len(recs) / 60, 1),
                            "mean_tokens_in": round(sum(tok(r) for r in recs) / len(recs)),
                            "mean_tokens_out": round(sum((r.get("usage") or {}).get("output_tokens") or 0 for r in recs) / len(recs))}
    ap = out / "audit.json"
    if ap.exists():
        a = json.loads(ap.read_text(encoding="utf-8"))
        res["audit"] = {k: a[k] for k in ("n", "agreement", "agreement_supported_vs_not", "auditor")}
    return res


def _pct(x):
    return "—" if x is None else f"{100 * x:.1f}%"


def write_summary(out: Path) -> dict:
    s = summarize(out)
    (Path(out) / "SUMMARY.json").write_text(json.dumps(s, ensure_ascii=False, indent=1), encoding="utf-8", newline="\n")
    L = ["# Bench A — end-to-end citation support (producer glm-5.3, grader glm-5.4)", "",
         "Small-n (≤ 12 questions). Primary metric: supported sentences ÷ graded sentences, pooled; 95% CI = cluster bootstrap over questions.", "",
         "| Arm | Answers ok | Sentences | Support rate | 95% CI | Per-question mean (empty = 0) | Partial | Unsupported | Dead-link pairs | Uncited |",
         "|---|---|---|---|---|---|---|---|---|---|"]
    for arm, r in s["arms"].items():
        c = s["cost"][arm]
        lo, hi = r["support_rate_ci"]
        L.append(f"| {arm} {ARM_NAMES[arm]} | {c['n_ok']}/{c['n_answers']} | {r['n_sentences']} | {_pct(r['support_rate'])} | "
                 f"{_pct(lo)}–{_pct(hi)} | {_pct(r['macro_rate_empty_as_zero'])} | {r['n_partial']} | {r['n_unsupported']} | "
                 f"{r['n_dead']} | {r['n_uncited']} |")
    qs = sorted({q for r in s["arms"].values() for q in r["per_question"]})
    L += ["", "## Per question (support rate, sentences)", "", "| Q | " + " | ".join(s["arms"]) + " |", "|---|" + "---|" * len(s["arms"])]
    for q in qs:
        cells = []
        for r in s["arms"].values():
            pq = r["per_question"].get(q)
            cells.append("—" if not pq else ("empty" if pq.get("empty") else f"{_pct(pq['rate'])} (n={pq['n_sentences']})"))
        L.append(f"| {q} | " + " | ".join(cells) + " |")
    L += ["", "## Cost per answer", "", "| Arm | Mean wall (min) | Mean tokens in | Mean tokens out |", "|---|---|---|---|"]
    for arm, c in s["cost"].items():
        L.append(f"| {arm} | {c['mean_wall_min']} | {c['mean_tokens_in']:,} | {c['mean_tokens_out']:,} |")
    if s["a3_ledgers"]:
        L += ["", "## A3 newsroom ledgers (not graded)", "", "| Q | Claims | KEEP | FIX | KILL |", "|---|---|---|---|---|"]
        for q, c in sorted(s["a3_ledgers"].items()):
            L.append(f"| {q} | " + (" | ".join(str(c[k]) for k in ("claims", "keep", "fix", "kill")) if c else "no ledger | | |") + " |")
    if "audit" in s:
        a = s["audit"]
        L += ["", f"## Second-model audit ({a['auditor']}, seeded 10%)", "",
              f"n = {a['n']} pairs · label agreement {_pct(a['agreement'])} · supported-vs-not agreement {_pct(a['agreement_supported_vs_not'])}. "
              "The grader is same-family as the producer (GLM); the audit is cross-family."]
    (Path(out) / "SUMMARY.md").write_text("\n".join(L) + "\n", encoding="utf-8", newline="\n")
    return s


def main() -> None:
    from bench.e2e.run import RESULTS
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", type=Path, default=RESULTS)
    write_summary(ap.parse_args().out)


if __name__ == "__main__":
    main()
