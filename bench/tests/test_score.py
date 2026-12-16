import pytest
from bench.deepfact.score import score


def rec(uid, label, status="ok", contaminated=None, fallback=False, usage=None, wall=10.0):
    return {"uid": uid, "status": status, "verdict": {"label": label} if label else None,
            "contaminated": contaminated or [], "fallback": fallback,
            "usage": usage or {"input_tokens": 100, "output_tokens": 10}, "wall_s": wall}


def test_binary_merge_and_failures_count_wrong():
    gold = {"a": "supported", "b": "contradictory", "c": "inconclusive", "d": "supported"}
    recs = [rec("a", "SUPPORTED"), rec("b", "INCONCLUSIVE"), rec("c", "SUPPORTED"), rec("d", None, status="timeout")]
    s = score(recs, gold, list(gold))
    assert s["acc_binary"] == 0.5
    assert s["n_timeout"] == 1 and s["acc_completed_only"] == pytest.approx(2 / 3)
    assert s["confusion_3way"]["supported"]["NONE"] == 1


def test_missing_record_counts_wrong():
    s = score([rec("a", "SUPPORTED")], {"a": "supported", "b": "supported"}, ["a", "b"])
    assert s["n"] == 2 and s["acc_binary"] == 0.5 and s["n_missing"] == 1


def test_contaminated_is_wrong():
    s = score([rec("a", "SUPPORTED", contaminated=["https://arxiv.org/abs/2603.05912"])], {"a": "supported"}, ["a"])
    assert s["acc_binary"] == 0 and s["n_contaminated"] == 1


def test_supported_class_prf_and_macro_f1():
    gold = {"a": "supported", "b": "supported", "c": "contradictory", "d": "inconclusive"}
    recs = [rec("a", "SUPPORTED"), rec("b", "CONTRADICTORY"), rec("c", "SUPPORTED"), rec("d", "INCONCLUSIVE")]
    s = score(recs, gold, list(gold))
    assert s["sup_precision"] == 0.5 and s["sup_recall"] == 0.5 and s["sup_f1"] == 0.5
    # per-class F1: supported 0.5, contradictory 0 (tp 0), inconclusive 1.0
    assert s["macro_f1_3way"] == pytest.approx(0.5)


def test_fallback_excluded_metric():
    gold = {"a": "supported", "b": "supported"}
    s = score([rec("a", "SUPPORTED"), rec("b", "CONTRADICTORY", fallback=True)], gold, list(gold))
    assert s["n_fallback"] == 1 and s["acc_excl_fallback"] == 1.0 and s["acc_binary"] == 0.5


def test_ci_brackets_point_estimate():
    gold = {str(i): "supported" for i in range(100)}
    recs = [rec(str(i), "SUPPORTED" if i < 70 else "CONTRADICTORY") for i in range(100)]
    s = score(recs, gold, list(gold))
    lo, hi = s["acc_binary_ci"]
    assert lo < 0.70 < hi and hi - lo < 0.25
