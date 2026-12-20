"""The web examples and command-line replay share only fictional data."""
import json
from pathlib import Path
import subprocess
import sys

from scripts.replay_examples import read_data, replay

ROOT = Path(__file__).resolve().parents[2]


def test_shared_examples_and_addresses():
    out = replay()
    assert out["review_keys"] == ["C09", "C10", "C11"]
    assert [key for key, r in out["rows"].items() if r["editor_disagrees"]] == ["C12", "C14"]
    cases = {case["id"]: case for case in read_data("CASES")}
    for key in out["rows"]:
        assert not cases[key]["url"] and "虚构" in cases[key]["source"]
    assert [x["id"] for x in out["rows"]["C10"]["passages"]] == [1, 2]
    missing = out["rows"]["C09"]["gap"]
    assert "接驳车" in cases["C09"]["claim"][missing["start"]:missing["end"]]
    assert out["rows"]["C11"]["gap"]["id"] == 2
    assert out["rows"]["C11"]["passages"][0]["id"] == 2
    assert out["rows"]["C12"]["passages"] == []
    assert out["rows"]["C13"]["label"] == "S"
    assert out["rows"]["C14"]["label"] == "I"
    assert out["rows"]["C14"]["editor_disagrees"]


def test_replay_runs_offline(tmp_path):
    run = subprocess.run([sys.executable, "-B", "-I", "-S", str(ROOT/"scripts/replay_examples.py")],
                         cwd=tmp_path, capture_output=True, timeout=25)
    assert run.returncode == 0 and b"C12 agree -> S | editor disagrees" in run.stdout
    assert not list(tmp_path.iterdir())


def test_plugin_version_is_consistent():
    metadata = ROOT / ".claude-plugin"
    version = json.loads((metadata/"plugin.json").read_text(encoding="utf8"))["version"]
    market = json.loads((metadata/"marketplace.json").read_text(encoding="utf8"))
    assert market["plugins"][0]["version"] == version
    for name in ["README.md", "README.zh-CN.md"]:
        assert f'badge/version-{version}-' in (ROOT/name).read_text(encoding="utf8")
