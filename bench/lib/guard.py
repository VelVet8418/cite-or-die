"""Keep the checker away from the benchmark itself: a PreToolUse hook plus a post-hoc scan.

The post-hoc scan also reads GLM's server-side webReader calls, which the endpoint reports only as
assistant text and which no local hook can intercept.
"""
from __future__ import annotations

import json
import re
from pathlib import Path

BLOCKLIST = [r"huggingface\.co/datasets/kkkevinkkk", r"github\.com/kkkevinkkkkk", r"arxiv\.org/(abs|pdf|html)/2603\.05912",
             r"aclanthology\.org/2026\.acl-long\.1586", r"deepfact"]
HOOK = Path(__file__).resolve().parent / "block_hook.py"
URL_RE = re.compile(r"https?://[^\s\"'`)\]]+")


def is_blocked(text: str) -> bool:
    t = (text or "").lower()
    return any(re.search(p, t) for p in BLOCKLIST)


def write_settings(path: Path) -> Path:
    s = {"hooks": {"PreToolUse": [{"matcher": "WebSearch|WebFetch",
                                   "hooks": [{"type": "command", "command": f'python -I "{HOOK}"'}]}]}}
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(s, ensure_ascii=False, indent=1), encoding="utf-8", newline="\n")
    return path


def touched_sources(log_path: Path) -> list[str]:
    out: list[str] = []
    for line in Path(log_path).read_text(encoding="utf-8").splitlines():
        try:
            e = json.loads(line)
        except ValueError:
            continue
        if e.get("type") != "assistant":
            continue
        for b in e.get("message", {}).get("content", []):
            if b.get("type") == "tool_use" and b.get("name") == "WebFetch":
                out.append(b.get("input", {}).get("url", ""))
            elif b.get("type") == "tool_use" and b.get("name") == "WebSearch":
                out.append(b.get("input", {}).get("query", ""))
            elif b.get("type") == "text" and "Built-in Tool: webReader" in b.get("text", ""):
                out += URL_RE.findall(b["text"])
    return out


def contaminated(log_path: Path) -> list[str]:
    return [s for s in touched_sources(log_path) if is_blocked(s)]
