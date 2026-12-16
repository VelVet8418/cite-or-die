"""Bench A grader: HTTP pre-pass, blind GLM-5.4 grading of (sentence, url) pairs, Claude Sonnet 10% audit.

The grader runs in a neutral working directory and sees only pid / sentence / url / http_hint, so it cannot tell
which arm wrote a sentence. Tools: WebFetch only.
"""
from __future__ import annotations

import json
import math
import os
import random
import subprocess
import time
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from bench.lib.runner import CLAUDE_EXE, EFFORT, Config, build_env
from bench.lib.streamlog import parse_log

HERE = Path(__file__).resolve().parent
BENCH = HERE.parent
GRADE_PROMPT = HERE / "prompts" / "grade.md"
AUDIT_PROMPT = HERE / "prompts" / "audit.md"
NEUTRAL_CWD = BENCH / ".data" / "grade-cwd"
LABELS = {"supported", "partial", "unsupported", "dead-link"}
GRADER = Config("G", "glm", "glm-5.4", True)
AUDITOR = Config("AU", "claude", "sonnet", True)
CHUNK = 30
SESSION_CAP_S = 45 * 60
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36"


def _status(url: str) -> int | str:
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept-Language": "zh-CN,zh;q=0.9,en;q=0.8"})
    try:
        with urllib.request.urlopen(req, timeout=20) as r:
            return r.status
    except urllib.error.HTTPError as e:
        return e.code
    except Exception as e:  # noqa: BLE001 — any network failure is just a hint for the grader
        return type(e).__name__


def prepass(urls: list[str]) -> dict[str, int | str]:
    uniq = sorted(set(u for u in urls if u))
    with ThreadPoolExecutor(8) as ex:
        return dict(zip(uniq, ex.map(_status, uniq)))


def parse_grader_lines(text: str, pids: list[str]) -> tuple[dict[str, dict], list[str]]:
    want, got = set(pids), {}
    for line in (text or "").splitlines():
        line = line.strip()
        if not line.startswith("{"):
            continue
        try:
            v = json.loads(line)
        except ValueError:
            continue
        if isinstance(v, dict) and v.get("pid") in want and v.get("label") in LABELS:
            got[v["pid"]] = {"label": v["label"], "quote": str(v.get("quote") or "")[:400],
                             "reason": str(v.get("reason") or "")[:300]}
    return got, [p for p in pids if p not in got]


def _cmd(cfg: Config, prompt: Path) -> list[str]:
    return [CLAUDE_EXE, "-p", "--model", cfg.model, "--tools", "WebFetch", "--allowedTools", "WebFetch",
            "--append-system-prompt-file", str(prompt), "--setting-sources", "", "--strict-mcp-config",
            "--no-session-persistence", "--effort", EFFORT, "--output-format", "stream-json", "--verbose"]


def _session(items: list[dict], log: Path, model: str, prompt: Path) -> tuple[str, dict]:
    cfg = AUDITOR if model == AUDITOR.model else GRADER
    NEUTRAL_CWD.mkdir(parents=True, exist_ok=True)
    t0 = time.time()
    log.parent.mkdir(parents=True, exist_ok=True)
    with open(log, "w", encoding="utf-8") as lf:
        try:
            p = subprocess.run(_cmd(cfg, prompt), input=json.dumps(items, ensure_ascii=False, indent=1), stdout=lf,
                               stderr=subprocess.PIPE, text=True, encoding="utf-8", env=build_env(cfg, os.environ),
                               timeout=SESSION_CAP_S, cwd=str(NEUTRAL_CWD))
            exit_code = p.returncode
        except subprocess.TimeoutExpired:
            exit_code = "timeout"
    s = parse_log(log)
    ev = s["result_event"] or {}
    return s["final_text"], {"wall_s": round(time.time() - t0, 1), "models": s["models"], "usage": ev.get("usage") or {},
                             "exit": exit_code, "num_turns": ev.get("num_turns")}


def _chunks(items: list[dict]) -> list[list[dict]]:
    """Keep all items of one URL together; ≤ CHUNK items per session where possible."""
    by: dict[str, list[dict]] = {}
    for it in items:
        by.setdefault(it["url"], []).append(it)
    out, cur = [], []
    for grp in by.values():
        if cur and len(cur) + len(grp) > CHUNK:
            out.append(cur)
            cur = []
        cur = cur + grp
    if cur:
        out.append(cur)
    return out


def grade_items(items: list[dict], logdir: Path, model: str, prompt: Path, tag: str) -> tuple[dict, list[dict]]:
    """Grade blind items (pid, sentence, url, http_hint); missing pids get one retry session."""
    got, sessions = {}, []
    for ci, chunk in enumerate(_chunks(items)):
        text, meta = _session(chunk, logdir / f"{tag}-{ci:02d}.stream.jsonl", model, prompt)
        g, missing = parse_grader_lines(text, [i["pid"] for i in chunk])
        sessions.append(meta | {"chunk": ci, "n": len(chunk), "missing": len(missing)})
        got.update(g)
        if missing:
            retry = [i for i in chunk if i["pid"] in missing]
            text, meta = _session(retry, logdir / f"{tag}-{ci:02d}-retry.stream.jsonl", model, prompt)
            g, still = parse_grader_lines(text, missing)
            sessions.append(meta | {"chunk": ci, "retry": True, "n": len(retry), "missing": len(still)})
            got.update(g)
    return got, sessions


def grade_report(pairs: list[dict], statuses: dict, logdir: Path, model: str = GRADER.model) -> dict:
    graded, items = [], []
    for p in pairs:
        pid = f"{p['sid']}-{p['n'] if p['n'] is not None else 'x'}"
        q = dict(p, pid=pid)
        if p["n"] is None:
            q.update(label="uncited", quote="", reason="factual sentence without a citation")
        elif not p.get("url"):
            q.update(label="no-url", quote="", reason="citation marker has no URL in the sources")
        else:
            items.append({"pid": pid, "sentence": p["sentence"], "url": p["url"], "http_hint": statuses.get(p["url"])})
        graded.append(q)
    got, sessions = grade_items(items, Path(logdir), model, GRADE_PROMPT, "grade") if items else ({}, [])
    for q in graded:
        if "label" not in q:
            q.update(got.get(q["pid"]) or {"label": "ungraded", "quote": "", "reason": "grader returned no line"})
    return {"pairs": graded, "sessions": sessions, "prepass": statuses, "model": model}


def audit_sample(graded: list[dict], frac: float = 0.10, seed: int = 20261212) -> list[dict]:
    cited = [p for p in graded if p.get("n") is not None and p.get("label") in LABELS]
    k = math.ceil(len(cited) * frac)
    return random.Random(seed).sample(cited, k) if cited else []


def run_audit(graded: list[dict], logdir: Path) -> dict:
    """Blind Sonnet re-grade of the seeded 10% sample; ids are re-keyed so no arm/question leaks."""
    sample = audit_sample(graded)
    items, back = [], {}
    for i, p in enumerate(sample):
        aid = f"a{i:03d}"
        back[aid] = p
        items.append({"pid": aid, "sentence": p["sentence"], "url": p["url"], "http_hint": None})
    got, sessions = grade_items(items, Path(logdir), AUDITOR.model, AUDIT_PROMPT, "audit") if items else ({}, [])
    table = []
    for aid, p in back.items():
        a = (got.get(aid) or {}).get("label", "ungraded")
        table.append({"arm": p.get("arm"), "qid": p.get("qid"), "pid": p["pid"], "url": p["url"], "grader": p["label"], "audit": a})
    n = len(table)
    same = sum(t["grader"] == t["audit"] for t in table)
    same_bin = sum((t["grader"] == "supported") == (t["audit"] == "supported") for t in table)
    return {"n": n, "agreement": same / n if n else None, "agreement_supported_vs_not": same_bin / n if n else None,
            "table": table, "sessions": sessions, "auditor": AUDITOR.model}
