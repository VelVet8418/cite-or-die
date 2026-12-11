"""Parse a Claude Code stream-json log into the fields the bench records."""
from __future__ import annotations

import json
from pathlib import Path

LABELS = {"SUPPORTED", "CONTRADICTORY", "INCONCLUSIVE"}


def parse_verdict(final_text: str | None) -> dict | None:
    for line in reversed((final_text or "").strip().splitlines()):
        try:
            v = json.loads(line.strip())
        except ValueError:
            continue
        if isinstance(v, dict) and v.get("label") in LABELS:
            return v
    return None


def parse_log(log_path: Path) -> dict:
    s = {"result_event": None, "final_text": "", "models": [], "fallback": False, "api_retries": 0, "n_tool_calls": 0}
    for line in Path(log_path).read_text(encoding="utf-8", errors="replace").splitlines():
        try:
            e = json.loads(line)
        except ValueError:
            continue
        t, sub = e.get("type"), e.get("subtype")
        if t == "system" and sub == "api_retry":
            s["api_retries"] += 1
        elif t == "system" and sub == "model_refusal_fallback":
            s["fallback"] = True
        elif t == "assistant":
            s["n_tool_calls"] += sum(1 for b in e.get("message", {}).get("content", []) if b.get("type") == "tool_use")
        elif t == "result":
            s["result_event"] = e
            s["final_text"] = e.get("result") or ""
            s["models"] = list((e.get("modelUsage") or {}).keys())
    return s
