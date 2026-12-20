"""Offline regression tests for the shared case library and blind review hand-off."""
from datetime import date
import json
from pathlib import Path
import re
import subprocess
import sys
from urllib.parse import urlsplit

import pytest
import yaml

ROOT = Path(__file__).resolve().parents[2]
WEB = ROOT / "community"
DEMO = ROOT / "examples/visa-free-china-2026"


def invoke(cwd, *args):
    return subprocess.run(
        [sys.executable, "-I", "-S", "-B", "-X", "utf8", str(ROOT / "scripts/check_run.py"), *args],
        cwd=cwd, capture_output=True, text=True, encoding="utf8", timeout=20,
    )


def test_plain_case_data():
    script = (WEB / "cases.js").read_text(encoding="utf8").strip()
    assert script.startswith("const CASES = ") and script.endswith(";")
    cases = json.loads(script[len("const CASES = "):-1])
    assert len(cases) >= 8 and len({r["id"] for r in cases}) == len(cases)
    assert {r["answer"] for r in cases} == {"A", "B", "both", "none"}
    fields = {"title", "claim", "focus", "a", "b", "why", "source"}
    for c in cases:
        assert set(c) <= fields | {"id", "answer", "url", "accessed", "issue"}
        assert all(c[k].strip() and len(c[k]) <= 800 for k in fields)
        assert re.fullmatch(r"C[0-9]{2,4}", c["id"])
        assert c["claim"].count(c["focus"]) == 1
        assert c["a"].casefold() != c["b"].casefold()
        if c["url"]:
            link = urlsplit(c["url"])
            assert link.scheme == "https" and link.hostname and not link.username and not link.password
            assert not link.query
            date.fromisoformat(c["accessed"])
        else:
            assert "虚构" in c["source"] or "fiction" in c["source"].lower()
        if c.get("issue"):
            assert re.fullmatch(r"https://github[.]com/VelVet8418/cite-or-die/issues/[1-9][0-9]*", c["issue"])


def test_links_and_forms():
    html = (WEB / "index.html").read_text(encoding="utf-8")
    js = (WEB / "desk.js").read_text(encoding="utf-8")
    assert "connect-src 'none'" in html and "form-action 'none'" in html
    assert all(s not in js for s in ("fetch(", "XMLHttpRequest", "localStorage", "innerHTML"))
    ids = re.findall(r' id="([^"]+)"', html)
    assert len(ids) == len(set(ids))
    assert set(re.findall(r"el\('([a-z-]+)'\)", js)).issubset(ids)
    for name in ("citation-pair.yml", "verdict-review.yml"):
        assert name in html+js
        form = yaml.safe_load((ROOT/".github/ISSUE_TEMPLATE"/name).read_text(encoding="utf8"))
        assert form["name"] and form["description"] and form["title"]
        fields = [b["id"] for b in form["body"] if b["type"] != "markdown"]
        assert len(fields) == len(set(fields))
        assert all(re.fullmatch("[a-z_]+", field) for field in fields)
        if name == "verdict-review.yml":
            assert "case_id" in fields
        else:
            assert "permission" in fields and "sources" in fields


@pytest.mark.parametrize("folder", [DEMO]+sorted((ROOT/"examples").glob("bench-a-*")), ids=lambda p:p.name)
def test_blind_export_on_published_runs(tmp_path, folder):
    out = tmp_path / "复核 test.json"
    result = invoke(tmp_path, str(folder), "--review-out", str(out))
    assert result.returncode == 0, result.stderr
    obj = json.loads(out.read_text(encoding="utf-8"))
    assert set(obj) == {"format", "items"} and obj["format"] == "cite-or-die/review-v1"
    entries = obj["items"]
    count = re.search(r"Claims: (\d+)", (folder/"ledger.md").read_text(encoding="utf-8"))
    assert len(entries) == len(set(r["id"] for r in entries)) == int(count[1])
    assert all(set(r) == {"id", "claim", "quote"} and r["claim"] and r["quote"] for r in entries)
    assert "KEEP" not in result.stdout and "Quote:" not in result.stdout


def test_single_item_and_no_overwrite(tmp_path):
    path = tmp_path/"review.json"
    run = invoke(tmp_path, "--demo", "--claim", "T4-01", "--review-out", str(path))
    assert run.returncode == 0
    original = path.read_bytes()
    row, = json.loads(original)["items"]
    assert row["id"] == "T4-01" and "61 countries" in row["claim"]
    assert "30 days" in row["quote"] and "61 countries" not in row["quote"]
    repeat = invoke(tmp_path, "--demo", "--review-out", str(path))
    assert repeat.returncode == 1 and "already exists" in repeat.stderr
    assert path.read_bytes() == original
    for filename, cid in (("wrong.md","T4-01"),("missing.json","T4-99")):
        result = invoke(tmp_path, "--demo", "--claim", cid, "--review-out", filename)
        assert result.returncode == 1 and not (tmp_path/filename).exists()
