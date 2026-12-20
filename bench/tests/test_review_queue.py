"""Offline tests for the desk-to-ledger review queue. No provider access."""
import json
from pathlib import Path
import re
import subprocess
import sys

import pytest
import yaml

from scripts.check_run import DEMO, export_review, locate_gap, reconcile

ROOT = Path(__file__).resolve().parents[2]


@pytest.fixture
def review(tmp_path):
    path = tmp_path / "checked.json"
    assert export_review(DEMO, path, None) == 58
    return path, {r["id"]: r for r in json.loads(path.read_bytes())["items"]}


def put(path, rows):
    obj = {"format": "cite-or-die/review-v1", "items": rows}
    path.write_text(json.dumps(obj, ensure_ascii=False), encoding="utf-8-sig")


def test_blind_review_prioritizes_conflicts_and_does_not_echo_notes(review):
    path, rows = review
    cases = [
        dict(rows["T4-01"], verdict="support"),
        dict(rows["T1-02"], verdict="partial", note="do not echo"),
        dict(rows["T1-01"], verdict="conflict", gap="30"),
        dict(rows["T3-11"], verdict="partial"),
        rows["T1-03"],
    ]
    put(path, cases)
    before = path.read_bytes()
    proc = subprocess.run(
        [sys.executable, "-I", "-B", "-S", str(ROOT / "scripts/check_run.py"),
         "--demo", "--reconcile", str(path)],
        capture_output=True, text=True, encoding="utf-8", cwd=path.parent, timeout=20,
    )
    assert proc.returncode == 0 and not proc.stderr
    assert "Reviewed: 4 | Pending: 1 | Outside file: 53" in proc.stdout
    assert "Review queue: 3" in proc.stdout
    assert re.findall(r"^T\d-\d\d", proc.stdout, re.M) == ["T1-01", "T1-02", "T4-01"]
    assert "claim[" in proc.stdout and "gap not uniquely located" in proc.stdout
    assert "do not echo" not in proc.stdout and "T3-11" not in proc.stdout
    assert path.read_bytes() == before


def test_partial_and_unreviewed_are_not_negative_votes(review):
    path, rows = review
    put(path, [dict(rows["T4-01"], verdict="partial"), rows["T1-01"],
               dict(rows["T3-11"], verdict="support")])
    text = "\n".join(reconcile(DEMO, path))
    assert "Review queue: 1" in text and "T3-11 KILL / support" in text
    assert "T4-01" not in text
    assert "T1-01" not in text


@pytest.mark.parametrize("field,value", [
    ("id", "M-01"), ("id", "T5-99"), ("claim", "changed"), ("quote", "changed"),
    ("verdict", "KEEP"), ("verdict", []), ("gap", 5), ("gap", "🎼" * 251),
    ("note", "x" * 3001),
])
def test_mismatched_reviews_fail_before_returning_rows(review, field, value):
    path, rows = review
    put(path, [dict(rows["T1-02"], verdict="conflict"), {**rows["T1-01"], field: value}])
    with pytest.raises(ValueError):
        reconcile(DEMO, path)


def test_duplicate_and_bad_payloads(review):
    path, rows = review
    put(path, [rows["T1-01"]] * 2)
    with pytest.raises(ValueError, match="duplicate"):
        reconcile(DEMO, path)
    for payload in (b"{}", b"[", b"\xff", b"x" * (4 * 1024 * 1024 + 1)):
        path.write_bytes(payload)
        with pytest.raises(ValueError):
            reconcile(DEMO, path)


def test_location_is_exact_and_unambiguous():
    assert locate_gap("🎼仅周一开放", "周一") == (2, 4)
    for text, gap in (("aaa", "aa"), ("two two", "two"), ("first", "First"),
                      ("内容", ""), ("why?", "?"), ("fifty", "50")):
        assert locate_gap(text, gap) is None


def test_skill_role_cards_and_invocation_form_are_consistent():
    skill = ROOT / "skills/research"
    raw = (skill / "SKILL.md").read_text(encoding="utf8")
    meta = yaml.safe_load(raw.split("---\n", 2)[1])
    assert meta["name"] == "research" and meta["disable-model-invocation"] is True
    assert "argument-hint" in meta
    for target in re.findall(r"\]\((references/[\w.-]+)\)", raw):
        assert (skill / target).is_file()
    for role in ("fact-checker", "reporter", "editor"):
        header, body = (ROOT / "agents" / f"{role}.md").read_text(encoding="utf8").split("---\n\n", 1)
        assert body.strip() == (skill / "references" / f"{role}.md").read_text(encoding="utf8").strip()
        if role == "fact-checker":
            assert set(yaml.safe_load(header)["tools"].replace(" ", "").split(",")) == {"WebSearch", "WebFetch", "Read"}
