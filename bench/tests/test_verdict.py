"""Amendment 4's grading logic, tested before B6 produced any data.

The point of these tests is that the thresholds are checked against synthetic
cases now, so they cannot be quietly adjusted once the real numbers land.
"""
from bench.deepfact.verdict import danger, grade, inconclusive_recall, mcnemar

# B3's published full-set confusion matrix (bench/results/deepfact/B3/score_all.json).
B3_CONF = {
    "supported": {"supported": 334, "contradictory": 30, "inconclusive": 17, "NONE": 0},
    "contradictory": {"supported": 27, "contradictory": 125, "inconclusive": 4, "NONE": 1},
    "inconclusive": {"supported": 32, "contradictory": 38, "inconclusive": 13, "NONE": 0},
}
B3 = {"confusion_3way": B3_CONF, "acc_binary": 0.8276972624798712, "macro_f1_3way": 0.5998523440383906}


def _conf(sup_row, con_row, inc_row):
    k = ("supported", "contradictory", "inconclusive", "NONE")
    return {"supported": dict(zip(k, sup_row)),
            "contradictory": dict(zip(k, con_row)),
            "inconclusive": dict(zip(k, inc_row))}


def test_b3_baselines_match_the_published_numbers():
    assert danger(B3_CONF) == (59, 621)                     # 27 + 32
    assert round(inconclusive_recall(B3_CONF), 3) == 0.157   # 13 / 83


def test_adopted_when_recall_and_safety_improve_at_acceptable_cost():
    """H1 and H3 hold, binary accuracy drops 4.8 points (< 6.0)."""
    b6 = {"confusion_3way": _conf([300, 30, 51, 0], [20, 120, 17, 0], [15, 18, 50, 0]),
          "acc_binary": 0.78, "macro_f1_3way": 0.65}
    g = grade(B3, b6)
    assert g["H1"] and g["H3"] and g["adopt"]
    assert round(g["drop_pts"], 1) == 4.8


def test_rejected_when_binary_cost_exceeds_the_ci_width():
    """Recall and safety improve, but accuracy falls 12.8 points — over the 6.0 gate."""
    b6 = {"confusion_3way": _conf([250, 30, 101, 0], [15, 120, 22, 0], [10, 18, 55, 0]),
          "acc_binary": 0.70, "macro_f1_3way": 0.66}
    g = grade(B3, b6)
    assert g["H1"] and g["H3"]
    assert not g["adopt"], "a 12.8-point drop must not be adopted"


def test_rejected_when_recall_target_missed():
    """Cheap and safe, but H1 fails: 25% < 30%."""
    b6 = {"confusion_3way": _conf([330, 30, 22, 0], [25, 125, 7, 0], [30, 32, 21, 0]),
          "acc_binary": 0.825, "macro_f1_3way": 0.61}
    g = grade(B3, b6)
    assert not g["H1"] and not g["adopt"]


def test_rejected_when_dangerous_errors_rise():
    """H1 holds and accuracy is fine, but more claims are called SUPPORTED wrongly."""
    b6 = {"confusion_3way": _conf([320, 20, 41, 0], [40, 105, 12, 0], [40, 15, 28, 0]),
          "acc_binary": 0.81, "macro_f1_3way": 0.62}
    g = grade(B3, b6)
    assert g["H1"] and not g["H3"] and not g["adopt"]


def test_h2_is_a_prediction_not_a_gate():
    """H2 can fail while the rule is still adopted — it is not in the adoption gate."""
    b6 = {"confusion_3way": _conf([310, 30, 41, 0], [20, 120, 17, 0], [15, 18, 50, 0]),
          "acc_binary": 0.826, "macro_f1_3way": 0.65}       # above the 76-82% band
    g = grade(B3, b6)
    assert not g["H2"] and g["adopt"]


def test_mcnemar_exact_two_sided():
    a = [1, 1, 1, 0, 0, 1]
    b = [0, 0, 0, 1, 1, 1]
    n01, n10, p = mcnemar(a, b)
    assert (n01, n10) == (3, 2)
    assert 0 < p <= 1
    assert mcnemar([1, 1], [1, 1]) == (0, 0, 1.0)            # no discordant pairs
