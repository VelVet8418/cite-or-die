"""Score DeepFact records: the paper's binary metric plus 3-way, with failure accounting and bootstrap CIs.

python -m bench.deepfact.score <CFG> [--ids stage1|all]
"""
from __future__ import annotations

import argparse
import json
import random
from pathlib import Path

LABELS = ("supported", "contradictory", "inconclusive")


def _pred(rec: dict | None) -> str | None:
    """Predicted lower-case label, or None when the item must count as wrong."""
    if not rec or rec.get("status") != "ok" or rec.get("contaminated") or not rec.get("verdict"):
        return None
    return rec["verdict"]["label"].lower()


def _bin(label: str | None) -> str | None:
    return None if label is None else ("sup" if label == "supported" else "unsup")


def _f1(tp: int, fp: int, fn: int) -> tuple[float, float, float]:
    p = tp / (tp + fp) if tp + fp else 0.0
    r = tp / (tp + fn) if tp + fn else 0.0
    return p, r, (2 * p * r / (p + r) if p + r else 0.0)


def _boot(hits: list[int], n_boot: int = 10_000) -> tuple[float, float]:
    rng = random.Random(0)
    n = len(hits)
    accs = sorted(sum(hits[rng.randrange(n)] for _ in range(n)) / n for _ in range(n_boot))
    return accs[int(0.025 * n_boot)], accs[int(0.975 * n_boot) - 1]


def score(records: list[dict], gold: dict[str, str], ids: list[str], adversarial: set[str] | None = None) -> dict:
    by = {r["uid"]: r for r in records}
    preds = {u: _pred(by.get(u)) for u in ids}
    hits = [int(_bin(preds[u]) == _bin(gold[u])) for u in ids]
    n = len(ids)
    status = lambda u: (by.get(u) or {}).get("status")
    completed = [u for u in ids if preds[u] is not None]
    nofb = [u for u in ids if not (by.get(u) or {}).get("fallback")]
    conf = {g: {p: 0 for p in (*LABELS, "NONE")} for g in LABELS}
    for u in ids:
        conf[gold[u]][preds[u] or "NONE"] += 1
    tp = sum(1 for u in ids if preds[u] == "supported" and gold[u] == "supported")
    fp = sum(1 for u in ids if preds[u] == "supported" and gold[u] != "supported")
    fn = sum(1 for u in ids if preds[u] != "supported" and gold[u] == "supported")
    sp, sr, sf = _f1(tp, fp, fn)
    per_class = []
    for c in LABELS:
        ctp = conf[c][c]
        cfp = sum(conf[g][c] for g in LABELS if g != c)
        cfn = sum(conf[c][p] for p in (*LABELS, "NONE") if p != c)
        per_class.append(_f1(ctp, cfp, cfn)[2])
    acc = lambda us: (sum(int(_bin(preds[u]) == _bin(gold[u])) for u in us) / len(us)) if us else None
    ok_recs = [by[u] for u in ids if u in by]
    mean = lambda f: (sum(f(r) for r in ok_recs) / len(ok_recs)) if ok_recs else None
    tok_in = lambda r: sum((r.get("usage") or {}).get(k) or 0 for k in
                           ("input_tokens", "cache_read_input_tokens", "cache_creation_input_tokens"))
    adv = [u for u in ids if adversarial and u in adversarial]
    return {
        "n": n, "n_ok": sum(status(u) == "ok" for u in ids), "n_timeout": sum(status(u) == "timeout" for u in ids),
        "n_failed": sum(status(u) in ("failed", "invalid_model") for u in ids),
        "n_missing": sum(u not in by for u in ids),
        "n_contaminated": sum(bool((by.get(u) or {}).get("contaminated")) for u in ids),
        "n_fallback": sum(bool((by.get(u) or {}).get("fallback")) for u in ids),
        "acc_binary": sum(hits) / n if n else None, "acc_binary_ci": _boot(hits) if n else None,
        "sup_precision": sp, "sup_recall": sr, "sup_f1": sf, "macro_f1_3way": sum(per_class) / 3,
        "acc_adversarial": acc(adv), "n_adversarial": len(adv),
        "acc_completed_only": acc(completed), "acc_excl_fallback": acc(nofb),
        "confusion_3way": conf,
        "mean_tokens_in": mean(tok_in), "mean_tokens_out": mean(lambda r: (r.get("usage") or {}).get("output_tokens") or 0),
        "mean_wall_s": mean(lambda r: r.get("wall_s") or 0),
    }


def records_in(d: Path) -> list[dict]:
    """Every per-claim record in a configuration directory.

    A record is identified by its shape — a dict carrying a ``uid`` — and not by
    its filename. The directory also holds ``score_*.json`` and ``VERDICT.json``,
    and will hold whatever a later tool decides to write beside them; a filename
    prefix is a guess about names that do not exist yet. An unreadable file is
    skipped rather than fatal: the claim it should have carried then shows up in
    ``n_missing``, which is reported.
    """
    out = []
    for p in sorted(d.glob("*.json")):
        try:
            r = json.loads(p.read_text(encoding="utf-8"))
        except (ValueError, OSError):
            continue
        if isinstance(r, dict) and "uid" in r:
            out.append(r)
    return out


def main() -> None:
    from bench.deepfact.data import load
    from bench.deepfact.run import RESULTS, resolve_ids
    ap = argparse.ArgumentParser()
    ap.add_argument("cfg")
    ap.add_argument("--ids", default="stage1", choices=["stage1", "all"])
    a = ap.parse_args()
    claims, _ = load()
    gold = {c["uid"]: c["human_verdict"] for c in claims}
    adversarial = {c["uid"] for c in claims if c["sampled"] == "adversarial"}
    d = RESULTS / a.cfg
    recs = records_in(d)
    s = score(recs, gold, resolve_ids(a.ids), adversarial)
    out = d / f"score_{a.ids}.json"
    out.write_text(json.dumps(s, indent=1), encoding="utf-8", newline="\n")
    print(json.dumps({k: s[k] for k in ("n", "n_ok", "n_timeout", "n_failed", "n_missing", "n_contaminated",
                                         "n_fallback")}, ensure_ascii=False))


if __name__ == "__main__":
    main()
