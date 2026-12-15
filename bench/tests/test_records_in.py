"""A config directory is not only claim records.

`score.py` and `verdict.py` both read every `*.json` beside the records. The
first version of each skipped `score_*.json` by filename, which held until
`verdict.py` wrote `VERDICT.json` into the same directory — then re-scoring
crashed on `KeyError: 'uid'` and the paired test in the verdict silently
degraded to "配对检验跳过" and published a report missing its McNemar line.

Filename prefixes are a guess about what a sidecar will be called. A record is
identified by its shape instead, so the next tool that drops a file there
cannot break scoring.
"""
import json

from bench.deepfact.score import records_in


def _put(d, name, obj):
    (d / name).write_text(json.dumps(obj), encoding="utf-8")


def test_records_are_read(tmp_path):
    _put(tmp_path, "a.json", {"uid": "x#1", "verdict": "supported"})
    _put(tmp_path, "b.json", {"uid": "x#2", "verdict": "contradictory"})
    assert sorted(r["uid"] for r in records_in(tmp_path)) == ["x#1", "x#2"]


def test_a_verdict_sidecar_is_not_a_record(tmp_path):
    _put(tmp_path, "a.json", {"uid": "x#1", "verdict": "supported"})
    _put(tmp_path, "VERDICT.json", {"H1": False, "adopt": False})
    assert [r["uid"] for r in records_in(tmp_path)] == ["x#1"]


def test_a_score_file_is_not_a_record(tmp_path):
    _put(tmp_path, "a.json", {"uid": "x#1"})
    _put(tmp_path, "score_all.json", {"n": 621, "acc_binary": 0.82})
    assert [r["uid"] for r in records_in(tmp_path)] == ["x#1"]


def test_an_arbitrary_future_sidecar_is_not_a_record(tmp_path):
    """The point: this must hold for a name nobody has thought of yet."""
    _put(tmp_path, "a.json", {"uid": "x#1"})
    _put(tmp_path, "whatever-comes-next.json", {"something": "else"})
    _put(tmp_path, "a_list.json", [1, 2, 3])
    assert [r["uid"] for r in records_in(tmp_path)] == ["x#1"]


def test_an_unreadable_file_is_skipped_and_shows_up_as_missing(tmp_path):
    """Not silent: the claim it should have carried is counted by n_missing."""
    _put(tmp_path, "a.json", {"uid": "x#1"})
    (tmp_path / "broken.json").write_text("{not json", encoding="utf-8")
    assert [r["uid"] for r in records_in(tmp_path)] == ["x#1"]
