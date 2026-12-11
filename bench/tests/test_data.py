from collections import Counter
from bench.deepfact.data import load, stage1_sample


def test_dataset_shape():
    claims, reports = load()
    assert len(claims) == 621 and len(reports) == 15
    assert Counter(c["human_verdict"] for c in claims) == {"supported": 381, "contradictory": 157, "inconclusive": 83}
    assert len({c["uid"] for c in claims}) == 621


def test_stage1_sample_deterministic_and_stratified():
    claims, _ = load()
    a, b = stage1_sample(claims), stage1_sample(claims)
    assert a == b and len(a) == 150 and len(set(a)) == 150 and a == sorted(a)
    by = {c["uid"]: c for c in claims}
    got = Counter(by[u]["human_verdict"] for u in a)
    for lab, n in {"supported": 381, "contradictory": 157, "inconclusive": 83}.items():
        assert abs(got[lab] - 150 * n / 621) <= 1.5


def test_different_seed_changes_sample():
    claims, _ = load()
    assert stage1_sample(claims, seed=1) != stage1_sample(claims)
