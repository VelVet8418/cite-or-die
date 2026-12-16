import json
from pathlib import Path

from bench.lib.runner import RunOutcome
from bench.e2e import run as R


def test_a3_report_fallback(tmp_path):
    assert R.extract_a3_report(tmp_path, "## What we killed\n- x") == "## What we killed\n- x"
    assert R.extract_a3_report(tmp_path, "") == ""
    assert R.extract_a3_report(tmp_path, "no heading here") == ""
    d = tmp_path / "cite-or-die-runs" / "2026-12-13-x"
    d.mkdir(parents=True)
    (d / "report.md").write_text("# Real\n\nA [T1-01].", encoding="utf-8")
    assert R.extract_a3_report(tmp_path, "## other") == "# Real\n\nA [T1-01]."


def test_cmd_plugin_tools_no_bash(tmp_path):
    cmd = R.build_cmd_plugin(Path("C:/repo"))
    assert cmd[cmd.index("--plugin-dir") + 1] == str(Path("C:/repo"))
    assert cmd[cmd.index("--permission-mode") + 1] == "bypassPermissions"
    assert cmd[cmd.index("--model") + 1] == "glm-5.3"
    assert cmd[cmd.index("--tools") + 1] == "WebSearch,WebFetch,Read,Write,Edit,Glob,Grep,Task,Skill"
    single = R.build_cmd_single(tmp_path / "p.md")
    assert single[single.index("--tools") + 1] == "WebSearch,WebFetch,Read,Write"


def test_no_bash_in_any_e2e_command(tmp_path):
    for cmd in (R.build_cmd_plugin(Path("C:/repo")), R.build_cmd_single(tmp_path / "p.md")):
        for flag in ("--tools", "--allowedTools"):
            assert flag in cmd and "Bash" not in cmd[cmd.index(flag) + 1].split(",")
        assert cmd[cmd.index("--setting-sources") + 1] == "" and "--strict-mcp-config" in cmd


def test_model_ok_glm53():
    assert R.model_ok(["glm-5.3", "glm-5.3-flash"])
    assert not R.model_ok(["glm-5.4", "glm-5.3"])
    assert not R.model_ok([])


def _fake(report_text, calls):
    def fake_exec(cmd, stdin_text, log, cwd, timeout_s):
        calls.append(cwd)
        (Path(cwd) / "report.md").write_text(report_text, encoding="utf-8")
        log.write_text(json.dumps({"type": "result", "subtype": "success", "result": report_text,
                                   "modelUsage": {"glm-5.3": {}}, "usage": {"output_tokens": 5}, "num_turns": 3}) + "\n",
                       encoding="utf-8")
        return RunOutcome(0, 2.0, "")
    return fake_exec


def test_resume_skip(tmp_path, monkeypatch):
    calls = []
    monkeypatch.setattr(R, "_exec", _fake("# R\n\nA fact [1].\n\n## Sources\n1. Org — https://a.b/c", calls))
    rec = R.run_answer("A1", "Z4", tmp_path, question="Q?")
    assert rec["status"] == "ok" and rec["report_chars"] > 0
    assert (tmp_path / "A1" / "Z4" / "report.md").exists()
    assert R.run_answer("A1", "Z4", tmp_path, question="Q?")["status"] == "ok"
    assert len(calls) == 1


def test_empty_report_status(tmp_path, monkeypatch):
    calls = []
    monkeypatch.setattr(R, "_exec", _fake("", calls))
    rec = R.run_answer("A2", "Z4", tmp_path, question="Q?")
    assert rec["status"] == "empty" and len(calls) == 2  # retried once


def test_producer_env_waits_for_background_subagents(monkeypatch):
    # headless -p kills background subagents 10 min after the main turn ends; the newsroom's reporters run longer
    monkeypatch.setenv("ZHIPU_API_KEY", "x")
    env = R.producer_env({"ZHIPU_API_KEY": "x"})
    assert env["CLAUDE_CODE_PRINT_BG_WAIT_CEILING_MS"] == "0"


def test_exec_uses_producer_env(tmp_path, monkeypatch):
    seen = {}

    class P:
        returncode, stderr = 0, ""

    def fake_run(cmd, **kw):
        seen.update(kw["env"])
        return P()

    monkeypatch.setattr(R.subprocess, "run", fake_run)
    monkeypatch.setenv("ZHIPU_API_KEY", "x")
    R._exec(["x"], "", tmp_path / "log", tmp_path, 5)
    assert seen.get("CLAUDE_CODE_PRINT_BG_WAIT_CEILING_MS") == "0"
