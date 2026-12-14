"""Run one headless Claude Code session against GLM (Zhipu Anthropic endpoint) or Claude (gateway).

The GLM key is only ever read from ZHIPU_API_KEY and passed to the child process env; it is never
printed, logged or written.
"""
from __future__ import annotations

import os
import subprocess
import time
from pathlib import Path
from typing import Literal, Mapping, NamedTuple

ZHIPU_ANTHROPIC_URL = "https://open.bigmodel.cn/api/anthropic"
GLM_FETCH_MODEL = "glm-5.3-flash"
CLAUDE_EXE = str(Path(os.environ.get("APPDATA", "")) / "npm/node_modules/@anthropic-ai/claude-code/bin/claude.exe")
STRIP = ("CLAUDECODE", "CLAUDE_CODE_CHILD_SESSION", "CLAUDE_CODE_SESSION_ID", "CLAUDE_CODE_MESSAGING_SOCKET",
         "CLAUDE_CODE_MESSAGING_TOKEN", "CLAUDE_CODE_CHILD_NOTES_DIR", "CLAUDE_CODE_SESSION_ATTENDED",
         "CLAUDE_CODE_ENTRYPOINT", "CLAUDE_EFFORT")
EFFORT = "high"


class Config(NamedTuple):
    id: str
    provider: Literal["glm", "claude"]
    model: str
    web: bool


CONFIGS: dict[str, Config] = {
    "B1": Config("B1", "glm", "glm-5.4", True),
    "B2": Config("B2", "glm", "glm-5.3", True),
    "B3": Config("B3", "glm", "glm-5.3-flash", True),
    "B4": Config("B4", "claude", "opus", True),
    "B5": Config("B5", "glm", "glm-5.4", False),
    # amendment 4 — identical to B3 in every way except the prompt file.
    "B6": Config("B6", "glm", "glm-5.3-flash", True),
}


class RunOutcome(NamedTuple):
    exit: int | str
    wall_s: float
    stderr_tail: str


def build_env(cfg: Config, base: Mapping[str, str]) -> dict[str, str]:
    env = {k: v for k, v in base.items() if k not in STRIP}
    if cfg.provider == "glm":
        key = base.get("ZHIPU_API_KEY")
        if not key:
            raise SystemExit("ZHIPU_API_KEY is not set")
        env.pop("ANTHROPIC_AUTH_TOKEN", None)
        env["ANTHROPIC_API_KEY"] = key
        env["ANTHROPIC_BASE_URL"] = ZHIPU_ANTHROPIC_URL
        for k in ("ANTHROPIC_MODEL", "ANTHROPIC_DEFAULT_OPUS_MODEL", "ANTHROPIC_DEFAULT_SONNET_MODEL",
                  "ANTHROPIC_DEFAULT_FABLE_MODEL", "CLAUDE_CODE_SUBAGENT_MODEL"):
            env[k] = cfg.model
        env["ANTHROPIC_DEFAULT_HAIKU_MODEL"] = GLM_FETCH_MODEL
    return env


def build_cmd(cfg: Config, prompt_file: Path, settings_file: Path) -> list[str]:
    tools = "WebSearch,WebFetch" if cfg.web else ""
    cmd = [CLAUDE_EXE, "-p", "--model", cfg.model, "--tools", tools]
    if cfg.web:
        cmd += ["--allowedTools", "WebSearch,WebFetch"]
    return cmd + ["--append-system-prompt-file", str(prompt_file), "--setting-sources", "",
                  "--settings", str(settings_file), "--strict-mcp-config", "--no-session-persistence",
                  "--effort", EFFORT, "--output-format", "stream-json", "--verbose"]


def run_claim(cfg: Config, user_text: str, log_path: Path, prompt_file: Path, settings_file: Path,
              timeout_s: int = 1500) -> RunOutcome:
    """Run one session; stream stdout to log_path, feed user_text on stdin."""
    t0 = time.time()
    log_path.parent.mkdir(parents=True, exist_ok=True)
    with open(log_path, "w", encoding="utf-8") as lf:
        try:
            p = subprocess.run(build_cmd(cfg, prompt_file, settings_file), input=user_text, stdout=lf,
                               stderr=subprocess.PIPE, text=True, encoding="utf-8",
                               env=build_env(cfg, os.environ), timeout=timeout_s, cwd=str(log_path.parent))
        except subprocess.TimeoutExpired:
            return RunOutcome("timeout", round(time.time() - t0, 1), "")
    return RunOutcome(p.returncode, round(time.time() - t0, 1), (p.stderr or "")[-800:])
