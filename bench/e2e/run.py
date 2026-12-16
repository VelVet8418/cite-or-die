"""Bench A producer: one headless session per (arm, question), resumable.

out/<arm>/<qid>/{stream.jsonl, report.md, record.json}; A3 also keeps its newsroom files in out/A3/<qid>/newsroom/.
The GLM key is only read by bench.lib.runner.build_env from ZHIPU_API_KEY.
"""
from __future__ import annotations

import json
import os
import shutil
import subprocess
import time
from pathlib import Path
from typing import Literal

from bench.deepfact.run import is_infra_failure
from bench.lib.runner import CLAUDE_EXE, EFFORT, Config, RunOutcome, build_env
from bench.lib.streamlog import parse_log

HERE = Path(__file__).resolve().parent
BENCH = HERE.parent
REPO = BENCH.parent
PROMPTS = HERE / "prompts"
RESULTS = BENCH / "results" / "e2e"
PRODUCER = Config("A", "glm", "glm-5.3", True)
TOOLS = "WebSearch,WebFetch,Read,Write"
# No Bash anywhere: answers read untrusted web pages under bypassPermissions, and the env holds the key.
PLUGIN_TOOLS = "WebSearch,WebFetch,Read,Write,Edit,Glob,Grep,Task,Skill"
CAP_S = {"A1": 60 * 60, "A2": 60 * 60, "A3": 120 * 60}
Arm = Literal["A1", "A2", "A3"]
_TAIL = ["--setting-sources", "", "--strict-mcp-config", "--no-session-persistence", "--effort", EFFORT,
         "--output-format", "stream-json", "--verbose"]


def model_ok(models: list[str]) -> bool:
    ms = set(models)
    return PRODUCER.model in ms and ms <= {PRODUCER.model, "glm-5.3-flash"}


def build_cmd_single(prompt_file: Path) -> list[str]:
    return [CLAUDE_EXE, "-p", "--model", PRODUCER.model, "--tools", TOOLS, "--allowedTools", TOOLS,
            "--permission-mode", "bypassPermissions", "--append-system-prompt-file", str(prompt_file), *_TAIL]


def build_cmd_plugin(repo: Path) -> list[str]:
    return [CLAUDE_EXE, "-p", "--model", PRODUCER.model, "--plugin-dir", str(repo), "--tools", PLUGIN_TOOLS,
            "--allowedTools", PLUGIN_TOOLS, "--permission-mode", "bypassPermissions", *_TAIL]


def prompt_file(arm: Arm) -> Path:
    if arm == "A1":
        return PROMPTS / "single.md"
    p = BENCH / ".data" / "e2e-A2-prompt.md"
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text((PROMPTS / "single.md").read_text(encoding="utf-8") + (PROMPTS / "selfcheck.md").read_text(encoding="utf-8"),
                 encoding="utf-8", newline="\n")
    return p


def extract_a3_report(run_dir: Path, final_text: str) -> str:
    """report.md written by the newsroom editor, else the final message if it looks like a report, else ''."""
    for p in sorted(Path(run_dir).glob("cite-or-die-runs/*/report.md")) + sorted(Path(run_dir).glob("newsroom/*/report.md")):
        t = p.read_text(encoding="utf-8", errors="replace").strip()
        if t:
            return t
    return final_text.strip() if "## " in (final_text or "") else ""


def extract_single_report(run_dir: Path, final_text: str) -> str:
    p = Path(run_dir) / "work" / "report.md"
    if p.exists() and p.read_text(encoding="utf-8", errors="replace").strip():
        return p.read_text(encoding="utf-8", errors="replace").strip()
    return final_text.strip() if "## Sources" in (final_text or "") else ""


def producer_env(base) -> dict[str, str]:
    """[A-6] Headless -p stops background subagents 10 min after the main turn ends; the newsroom's reporters
    run longer, so wait indefinitely and let CAP_S be the only clock."""
    env = build_env(PRODUCER, base)
    env["CLAUDE_CODE_PRINT_BG_WAIT_CEILING_MS"] = "0"
    return env


def _exec(cmd: list[str], stdin_text: str, log: Path, cwd: Path, timeout_s: int) -> RunOutcome:
    t0 = time.time()
    with open(log, "w", encoding="utf-8") as lf:
        try:
            p = subprocess.run(cmd, input=stdin_text, stdout=lf, stderr=subprocess.PIPE, text=True, encoding="utf-8",
                               env=producer_env(os.environ), timeout=timeout_s, cwd=str(cwd))
        except subprocess.TimeoutExpired:
            return RunOutcome("timeout", round(time.time() - t0, 1), "")
    return RunOutcome(p.returncode, round(time.time() - t0, 1), (p.stderr or "")[-800:])


def _attempt(arm: Arm, qid: str, d: Path, question: str) -> dict:
    work = d / "work"
    if work.exists():
        shutil.rmtree(work)
    work.mkdir(parents=True)
    log = d / "stream.jsonl"
    if arm == "A3":
        cmd, text = build_cmd_plugin(REPO), f"/cite-or-die:research {question}"
    else:
        cmd, text = build_cmd_single(prompt_file(arm)), f"Today's date: {time.strftime('%Y-%m-%d')}.\n\nQuestion: {question}"
    o = _exec(cmd, text, log, work, CAP_S[arm])
    s = parse_log(log) if log.exists() else {"result_event": None, "final_text": "", "models": [], "fallback": False,
                                                 "api_retries": 0, "n_tool_calls": 0}
    if arm == "A3":
        report = extract_a3_report(work, s["final_text"])
        for nd in sorted(work.glob("cite-or-die-runs/*")):  # cite-or-die-runs/ is git-ignored; keep a tracked copy
            if nd.is_dir():
                shutil.copytree(nd, d / "newsroom" / nd.name, dirs_exist_ok=True)
    else:
        report = extract_single_report(d, s["final_text"])
    mok = model_ok(s["models"])
    if o.exit == "timeout":
        status = "timeout"
    elif o.exit != 0:
        status = "failed"
    elif not mok:
        status = "invalid_model"
    elif not report:
        status = "empty"
    else:
        status = "ok"
    ev = s["result_event"] or {}
    (d / "report.md").write_text(report, encoding="utf-8", newline="\n")
    return {"arm": arm, "qid": qid, "question": question, "model_cfg": PRODUCER.model, "status": status, "exit": o.exit,
            "wall_s": o.wall_s, "models": s["models"], "model_ok": mok, "fallback": s["fallback"],
            "api_retries": s["api_retries"], "n_tool_calls": s["n_tool_calls"], "usage": ev.get("usage") or {},
            "num_turns": ev.get("num_turns"), "cost_usd_reported": ev.get("total_cost_usd"),
            "report_chars": len(report), "stderr_tail": o.stderr_tail, "date": time.strftime("%Y-%m-%d %H:%M")}


def run_answer(arm: Arm, qid: str, out: Path, question: str) -> dict:
    d = Path(out) / arm / qid
    rec_path = d / "record.json"
    if rec_path.exists():
        return json.loads(rec_path.read_text(encoding="utf-8"))
    d.mkdir(parents=True, exist_ok=True)
    rec = _attempt(arm, qid, d, question)
    attempts = 1
    if rec["status"] in ("failed", "invalid_model", "empty"):
        if (d / "work").exists():
            prev = d / "attempt1"
            if prev.exists():
                shutil.rmtree(prev)
            shutil.move(str(d / "work"), str(prev))
            if (d / "stream.jsonl").exists():
                shutil.move(str(d / "stream.jsonl"), str(prev / "stream.jsonl"))
        rec = _attempt(arm, qid, d, question)
        attempts = 2
    rec["attempts"] = attempts
    tmp = rec_path.with_suffix(".tmp")
    tmp.write_text(json.dumps(rec, ensure_ascii=False, indent=1), encoding="utf-8", newline="\n")
    os.replace(tmp, rec_path)
    return rec


def clear_infra_failures(out: Path) -> list[str]:
    """Amendment 3 for Bench A: a failed answer with no model output and a connection error is re-run once."""
    cleared = []
    for rp in sorted(Path(out).glob("A*/*/record.json")):
        rec = json.loads(rp.read_text(encoding="utf-8"))
        backup = rp.with_name("record.infra-failed.bak")
        if is_infra_failure(rec, rp.with_name("stream.jsonl")) and not backup.exists():
            backup.write_text(rp.read_text(encoding="utf-8"), encoding="utf-8")
            rp.unlink()
            cleared.append(f"{rec['arm']}/{rec['qid']}")
    return cleared
