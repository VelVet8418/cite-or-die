"""Offline checks of the saved-run reader and public first-run instructions."""
from __future__ import annotations

import json
from pathlib import Path
import re
import shutil
import subprocess
import sys

import pytest
import yaml

from scripts.check_run import DEMO, check_run

ROOT = Path(__file__).resolve().parents[2]
SCRIPT = ROOT / "scripts/check_run.py"


def cli(cwd, *args):
    # Run from outside the repository, without site-packages or bytecode writes.
    return subprocess.run([sys.executable, "-I", "-B", "-S", "-X", "utf8", SCRIPT, *args],
                          cwd=cwd, capture_output=True, text=True, encoding="utf-8", timeout=15)


def test_demo_traces_the_recorded_decision_without_an_install(tmp_path):
    result = cli(tmp_path, "--demo")
    assert result.returncode == 0 and not result.stderr
    assert not list(tmp_path.iterdir())
    assert "58 claims | 53 KEEP | 3 FIX | 2 KILL" in result.stdout
    assert "T3-11 KILL" in result.stdout
    assert "更新至2026年5月29日" in result.stdout and "not-supported" in result.stdout
    for f in ("tracks/03-mutual-exemption.md", "verdicts/03-mutual-exemption.md",
              "ledger.md", "report.md"):
        where = re.search(rf"{re.escape(f)}:\s*(\d+)", result.stdout)
        assert where and "T3-11" in (DEMO / f).read_text(encoding="utf-8").splitlines()[int(where[1]) - 1]


@pytest.mark.parametrize("count", [1, 2])
def test_short_brief_explains_blocked_export_before_dispatch(tmp_path, count):
    brief = tmp_path / "brief.md"
    brief.write_text("".join(f"tracks/{i:02d}-topic.md\n" for i in range(1, count + 1)), encoding="utf8")
    out = tmp_path / "review.json"
    for opts in ([], ["--review-out", out]):
        result = cli(tmp_path, tmp_path, *opts)
        assert result.returncode == 1 and f"found {count} track" in result.stderr
        assert "review export require 3 to 5" in result.stderr
        assert "before dispatch" in result.stderr and not out.exists()
    assert list(tmp_path.iterdir()) == [brief]


def test_cli_has_no_silent_fallback(tmp_path):
    assert cli(tmp_path).returncode == 2
    assert cli(tmp_path, "--demo", DEMO).returncode == 2
    assert cli(tmp_path, "--demo", "--claim", "bad").returncode == 2
    unknown = cli(tmp_path, "--demo", "--claim", "T5-99")
    assert unknown.returncode == 1 and "no such claim" in unknown.stderr
    assert cli(tmp_path, "missing").returncode == 1


def test_all_published_runs_and_known_unknowns():
    cases = sorted((ROOT / "examples").glob("bench-a-*"))
    assert len(cases) == 6
    for path in cases:
        output = check_run(path)
        if path.name.startswith("bench-a-e1-"):
            # The archived report explicitly discusses two rejected claims as open questions.
            assert output[0].startswith("REVIEW")
            assert [s.split("review ")[1].split()[0] for s in output if "review " in s] == ["T3-06", "T3-04"]
        else:
            assert output[0].startswith("OK")
    z5, = (p for p in cases if p.name.startswith("bench-a-z5-"))
    assert "T3-12 FIX" in check_run(z5, "T3-12")
    e2, = (p for p in cases if p.name.startswith("bench-a-e2-"))
    assert "72,000 | 70,000" in "\n".join(check_run(e2, "T3-08"))


@pytest.fixture
def run(tmp_path):
    return shutil.copytree(DEMO, tmp_path / "试跑 with spaces")


def replace(run, file, old, new):
    path = run / file
    text = path.read_text(encoding="utf-8")
    assert old in text
    path.write_text(text.replace(old, new, 1), encoding="utf-8")


def test_own_run_summary_is_read_only_and_tracing_is_opt_in(tmp_path, run):
    def contents():
        return {p.relative_to(run): p.read_bytes() for p in run.rglob("*") if p.is_file()}

    before = contents()
    result = cli(tmp_path, run)
    assert result.returncode == 0 and "58 claims" in result.stdout
    assert "http" not in result.stdout and "Azerbaijan" not in result.stdout
    fix = cli(tmp_path, run, "--claim", "T4-01")
    assert fix.returncode == 0 and "Correction:" in fix.stdout and "Hainan" in fix.stdout
    assert contents() == before


@pytest.mark.parametrize("file,old,new,error", [
    ("brief.md", "tracks/02-", "tracks/01-", "numbered tracks"),
    ("ledger.md", "KEEP: 53", "KEEP: 54", "expected KEEP: 53"),
    ("ledger.md", "KEEP: 53", "KEEP: 53.5", "expected KEEP: 53"),
    ("ledger.md", "~~Azerbaijan:", "Azerbaijan:", "strike-through"),
    ("ledger.md", "~~ → Hainan", "~~ Hainan", "missing ledger correction"),
    ("ledger.md", "Claims: 58", "Claims: 59", "expected Claims: 58"),
    ("ledger.md", "| T1-01 |", "| T1-02 |", "duplicate T1-02"),
    ("ledger.md", "| T1-01 |", "| T1-87 |", "missing T1-01"),
    ("verdicts/03-mutual-exemption.md", "| T3-11 | KILL |", "| T3-11 | KEEP |", "verdict differs"),
    ("verdicts/03-mutual-exemption.md", "| T3-11 |", "| T3-10 |", "duplicate T3-10"),
    ("verdicts/03-mutual-exemption.md", "| T3-11 |", "| T3-88 |", "missing T3-11"),
    ("verdicts/03-mutual-exemption.md", "| T3-11 | KILL |", "| T3-11 | MAYBE |", "invalid verdict"),
    ("tracks/03-mutual-exemption.md", "[T3-11]", "[T2-11]", "misplaced ID"),
    ("tracks/03-mutual-exemption.md", "[T3-11]", "[T3-10]", "duplicate T3-10"),
    ("tracks/03-mutual-exemption.md", "[T3-11]", "[T3-xx]", "malformed claim ID"),
    ("tracks/03-mutual-exemption.md", "accessed 2026-12-10", "accessed 2026-02-30", "access date"),
    ("tracks/03-mutual-exemption.md", "quote:", "omitted:", "URL, access date and quote"),
    ("report.md", "[T1-03]", "[T3-11]", "KILL in the body"),
    ("report.md", "## What we killed", "## What we killed over time", "KILL in the body"),
    ("report.md", "[T1-03]", "[T1-88]", "unknown ID T1-88"),
    ("report.md", "## Sources", "## Sources\n- [T3-11]", "KILL in the sources"),
])
def test_inconsistent_runs_give_actionable_errors(run, file, old, new, error):
    replace(run, file, old, new)
    with pytest.raises(ValueError, match=error):
        check_run(run)


@pytest.mark.parametrize("file", ["report.md", "ledger.md", "brief.md",
                                   "tracks/03-mutual-exemption.md", "verdicts/03-mutual-exemption.md"])
def test_missing_file_is_named(run, file):
    (run / file).unlink()
    with pytest.raises(ValueError, match=re.escape(file)):
        check_run(run)


def test_missing_body_citations_cannot_hide_behind_sources(run):
    (run / "report.md").write_text("# Answer\n\nNo citation.\n\n## Sources\n- T1-01\n", encoding="utf-8")
    with pytest.raises(ValueError, match="no claim IDs in the report body"):
        check_run(run)


def test_chinese_section_headings_and_later_body(run):
    replace(run, "report.md", "## What we killed", "## 我们毙掉了什么")
    assert check_run(run)[0].startswith("OK")
    replace(run, "report.md", "## Still unknown", "## 结论\n引用[T3-11]\n## 仍未知")
    with pytest.raises(ValueError, match="KILL in the body"):
        check_run(run)


def test_extra_track_and_unreadable_report_do_not_pass(run):
    extra = run / "tracks/06-other.md"
    extra.write_text("# Extra", encoding="utf-8")
    with pytest.raises(ValueError, match="unexpected numbered file"):
        check_run(run)
    extra.unlink()
    (run / "report.md").write_bytes(b"\xff\xfe")
    with pytest.raises(ValueError, match="cannot read as UTF-8"):
        check_run(run)


def test_readme_commands_match_manifests_and_feedback_form():
    def load(name):
        return json.loads((ROOT / ".claude-plugin" / name).read_text(encoding="utf-8"))

    plugin = load("plugin.json")
    market = load("marketplace.json")
    entry, = market["plugins"]
    assert entry["name"] == plugin["name"] and entry["source"] == "./"
    assert entry["version"] == plugin["version"]
    plugin_id = f"{plugin['name']}@{market['name']}"
    template = ROOT / ".github/ISSUE_TEMPLATE/first-run.yml"
    form = yaml.safe_load(template.read_text(encoding="utf-8"))
    fields = {item["id"]: item for item in form["body"] if "id" in item}
    assert set(fields) == {"host", "stage", "outcome", "version"}
    assert all(fields[key]["validations"]["required"] for key in ("host", "stage", "outcome"))
    assert "public" in form["body"][0]["attributes"]["value"]
    for fn in ("README.md", "README.zh-CN.md"):
        text = (ROOT / fn).read_text(encoding="utf-8")
        assert f'version-{plugin["version"]}-' in text
        blocks = re.findall(r"^```(?:text|bash)\n(.*?)^```", text, re.M | re.S)
        assert f"/plugin marketplace add {market['owner']['name']}/{market['name']}" in text
        assert f"/plugin install {plugin_id}" in text
        assert f"codebuddy plugin install {plugin_id}" in text
        assert f"claude plugin details {plugin_id}" in text
        assert f"{plugin['repository']}/issues/new?template={template.name}" in text
        assert all("/cite-or-die:research " not in block for block in blocks if "plugin install " in block)
        assert any(block.startswith("/cite-or-die:research ") for block in blocks)
        assert any(block.startswith(f"codebuddy -p --channels plugin:{plugin_id} ") for block in blocks)
        assert any(block.strip() == "python scripts/check_run.py --demo" for block in blocks)
