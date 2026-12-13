import json
from pathlib import Path

from bench.lib.runner import RunOutcome
from bench.e2e import grade as G


def test_parse_grader_lines_missing_pairs_detected():
    text = "\n".join([
        "checking pages...",
        json.dumps({"pid": "s001-1", "label": "supported", "quote": "q", "reason": "r"}),
        json.dumps({"pid": "s002-2", "label": "maybe", "quote": "", "reason": ""}),   # invalid label
        json.dumps({"pid": "s003-1", "label": "dead-link", "quote": "", "reason": "404"}),
        json.dumps({"pid": "zzz", "label": "supported"}),                               # unknown pid
    ])
    got, missing = G.parse_grader_lines(text, ["s001-1", "s002-2", "s003-1"])
    assert set(got) == {"s001-1", "s003-1"} and got["s003-1"]["label"] == "dead-link"
    assert missing == ["s002-2"]


def _graded(n):
    return [{"pid": f"s{i:03d}-1", "qid": "Z1", "arm": "A1", "n": 1, "url": "u", "label": "supported"} for i in range(n)]


def test_audit_sample_deterministic_10pct():
    g = _graded(95) + [{"pid": "x", "n": None, "label": "uncited"}]
    a, b = G.audit_sample(g), G.audit_sample(list(g))
    assert a == b and len(a) == 10                      # ceil(10% of 95 cited)
    assert all(p["n"] is not None for p in a)
    assert G.audit_sample(_graded(95), seed=1) != a


def test_grade_report_labels_and_retry(tmp_path, monkeypatch):
    sessions = []

    def fake_session(items, log, model, prompt):
        sessions.append([i["pid"] for i in items])
        lines = [json.dumps({"pid": i["pid"], "label": "supported", "quote": "", "reason": ""})
                 for i in items if i["pid"] != "s002-1" or len(sessions) > 1]
        log.write_text("", encoding="utf-8")
        return "\n".join(lines), {"wall_s": 1.0, "models": [model], "usage": {}, "exit": 0}

    monkeypatch.setattr(G, "_session", fake_session)
    pairs = [{"sid": "s001", "sentence": "A 1", "n": 1, "url": "https://a"},
             {"sid": "s002", "sentence": "B 2", "n": 1, "url": "https://a"},
             {"sid": "s003", "sentence": "C 3", "n": None, "url": None},
             {"sid": "s004", "sentence": "D 4", "n": 7, "url": None}]
    out = G.grade_report(pairs, {"https://a": 200}, tmp_path)
    lab = {p["pid"]: p["label"] for p in out["pairs"]}
    assert lab == {"s001-1": "supported", "s002-1": "supported", "s003-x": "uncited", "s004-7": "no-url"}
    assert sessions == [["s001-1", "s002-1"], ["s002-1"]]
    assert all("Z1" not in json.dumps(s) for s in sessions)
