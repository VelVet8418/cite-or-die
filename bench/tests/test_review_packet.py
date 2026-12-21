"""Round-trip blind review packets. Only invented fixture text is used."""
from __future__ import annotations

import json
from pathlib import Path
import subprocess
import sys

import pytest

from scripts.claim_atoms import atomize
from scripts.disagreement import check_selected, compare
from scripts.plan_review import plan
from scripts.replay_examples import example_inputs
from scripts.review_packet import LIMIT, RETURN, make_packet, read_return, write_packet

ROOT = Path(__file__).resolve().parents[2]
WEB = ROOT / "community"
DEMO = ["--demo", "--budget", "2", "--policy", "mixed", "--reserve", "1", "--seed", "7"]


def cli(folder, *args):
    return subprocess.run([sys.executable, "-I", "-S", "-B", "-X", "utf8",
                           ROOT / "scripts/plan_review.py", *DEMO, *args],
                          cwd=folder, capture_output=True, timeout=20)


def example():
    rows, w, p = example_inputs()[:3]
    draws = plan(compare(rows, w, p)[0], 2, "mixed", 7, 1)
    return {key: rows[key] for key in draws["selected"]}


def response(selected):
    return dict(format=RETURN, fingerprint=make_packet(selected)["fingerprint"], items=[
        dict(id=1, label="S", passages=[1], gap=None),
        dict(id=2, label="I", passages=[], gap=3)
    ])


def test_practice_is_identical_to_cli_packet(tmp_path):
    out = tmp_path/"校样.json"
    created = cli(tmp_path, "--packet-out", out)
    assert created.returncode == 0
    obj = json.loads(out.read_bytes())
    js = (WEB/"proof.js").read_text(encoding="utf-8")
    fixture = js.split("const PRACTICE = ", 1)[1].split(";\n", 1)[0]
    assert obj == json.loads(fixture) == make_packet(example())
    assert set(obj) == {"format", "batch", "fingerprint", "items"}
    for i, row in enumerate(obj["items"], 1):
        assert set(row) == {"id", "claim", "parts", "passages"} and row["id"] == i
        assert row["claim"].encode() not in created.stdout+created.stderr
    assert not any(k in fixture for k in ("C09", "C14", "route", "whole", "editor", "S MATCH"))
    assert len(list(tmp_path.iterdir())) == 1
    data = out.read_bytes()
    assert cli(tmp_path, "--packet-out", out).returncode != 0
    assert data == out.read_bytes()


def test_exact_return_matches_plain_answers(tmp_path):
    rows = example()
    out = tmp_path/"return.json"
    out.write_text(json.dumps(response(rows)), encoding="utf-8-sig")
    expected = check_selected(rows, "C14 S 1 -\nC09 I - 3")
    assert read_return(out, rows) == expected
    result = cli(tmp_path, "--return-in", out, "--json")
    assert result.returncode == 0 and json.loads(result.stdout)["readings"] == expected
    assert all(r[0].encode() not in result.stdout + result.stderr for r in rows.values())
    assert len(list(tmp_path.iterdir())) == 1


def test_mark_contradiction_with_evidence_and_gap(tmp_path):
    selected = example()
    data = response(selected)
    data["items"][1].update(label="C", passages=[1, 2], gap=3)
    out = tmp_path/"answer.json"
    out.write_text(json.dumps(data), encoding="utf-8")
    result = read_return(out, selected)["C09"]
    assert result["label"] == "C" and result["gap"]["id"] == 3
    assert [p["id"] for p in result["passages"]] == [1, 2]


@pytest.mark.parametrize("bad", [
    {"id": True}, {"id": 2}, {"label": "s"}, {"label": None}, {"label": ["I"]},
    {"passages": [0]}, {"passages": [True]}, {"passages": [2]},
    {"passages": [1.0]}, {"passages": [1, 1]}, {"passages": []}, {"passages": None},
    {"label": "I", "gap": 1}, {"label": "I", "passages": []},
    {"label": "C", "gap": 1, "passages": []}, {"label": "C", "gap": True},
    {"label": "C", "gap": 2}, {"label": "C"}, {"gap": 1}, {"extra": "ignore me"}
])
def test_wrong_fields_rejected(tmp_path, bad):
    rows = example()
    data = response(rows)
    data["items"][0].update(bad)
    file = tmp_path / "answer.json"
    file.write_text(json.dumps(data), encoding="utf8")
    with pytest.raises(ValueError):
        read_return(file, rows)


def test_changed_text_order_or_key_rejected(tmp_path):
    selected = example()
    out = tmp_path / "return.json"
    out.write_text(json.dumps(response(selected)), encoding="utf8")
    c, p, parts = selected["C14"]
    for changed in (dict(reversed(selected.items())), {"D1": selected["C14"], "C09": selected["C09"]},
                    {**selected, "C14": (c, p + " Longer.", parts)},
                    {**selected, "C14": (c+"!", p, atomize(c+"!"))}):
        with pytest.raises(ValueError, match="does not match"):
            read_return(out, changed)


def test_corrupt_or_incomplete_return_rejected(tmp_path):
    rows = example()
    data = response(rows)
    out = tmp_path / "responses.json"
    raw = json.dumps(data)
    for wrong in [b"\xff", b"{", b"["*2500, b"x"*(LIMIT+1), raw.replace('"id": 1', '"id":1, "id": 1').encode(),
                  json.dumps(make_packet(rows)).encode(), b"null", b"[]", b'{"items":[]}']:
        out.write_bytes(wrong)
        with pytest.raises(ValueError):
            read_return(out, rows)
    for wrong in [None, data["items"][1:], data["items"][::-1], data["items"]*2, [data["items"][0]]*2]:
        out.write_text(json.dumps({**data, "items": wrong}), encoding="utf8")
        with pytest.raises(ValueError):
            read_return(out, rows)


def test_packet_limits_before_writing(tmp_path):
    out = tmp_path / "packet.json"
    row = ("A", "A", atomize("A"))
    for bad in [{}, {str(i): row for i in range(501)},
                {"A": ("X", "x"*LIMIT, atomize("X"))},
                {"A": ("X", "x. "*501, atomize("X"))},
                {"A": ("X", "y", [])}]:
        with pytest.raises(ValueError):
            write_packet(out, bad)
        assert not out.exists()
    with pytest.raises(ValueError):
        write_packet(out.with_suffix(".txt"), example())


@pytest.mark.parametrize("extra", [["--json"], ["--prompt"], ["--answers", "a"], ["--return-in", "a"]])
def test_mutually_exclusive_output(tmp_path, extra):
    result = cli(tmp_path, "--packet-out", "packet.json", *extra)
    assert result.returncode == 2 and not list(tmp_path.iterdir())


def test_proof_room_stays_local():
    page = (WEB/"proof.html").read_text(encoding="utf8")
    js = (WEB/"proof.js").read_text(encoding="utf8")
    assert "connect-src 'none'" in page and "form-action 'none'" in page
    for operation in ("fetch(", "XMLHttpRequest", "localStorage", "sessionStorage", "innerHTML"):
        assert operation not in js
