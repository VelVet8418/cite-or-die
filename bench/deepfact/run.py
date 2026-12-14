"""Resumable DeepFact driver: one headless session per claim, one record per claim.

python -m bench.deepfact.run <CFG> [--ids stage1|all] [--conc N] [--limit N] [--out DIR]
"""
from __future__ import annotations

import argparse
import json
import os
import re
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from bench.deepfact.data import load
from bench.lib.guard import contaminated, write_settings
from bench.lib.runner import CONFIGS, Config, run_claim
from bench.lib.streamlog import parse_log, parse_verdict

HERE = Path(__file__).resolve().parent
BENCH = HERE.parent
PROMPT = HERE / "prompt.md"
PROMPT_CLOSED = HERE / "prompt-closedbook.md"
PROMPT_ABSTAIN = HERE / "prompt-abstain.md"
SETTINGS = BENCH / ".data" / "bench-settings.json"
RESULTS = BENCH / "results" / "deepfact"
TIMEOUT_S = 25 * 60
CLAUDE_OK_EXTRA = {"claude-haiku-5-5"}


def safe(uid: str) -> str:
    return re.sub(r"[^A-Za-z0-9_.-]", "_", uid)


def model_ok(cfg: Config, models: list[str], fallback: bool = False) -> bool:
    ms = set(models)
    if cfg.provider == "glm":
        return cfg.model in ms and ms <= {cfg.model, "glm-5.3-flash"}
    if "claude-opus-5-5" not in ms:
        return False
    extra = ms - {"claude-opus-5-5"} - CLAUDE_OK_EXTRA
    return not extra or (extra == {"claude-opus-5"} and fallback)


def prompt_for(cfg: Config) -> Path:
    if cfg.id == "B6":          # amendment 4: B3 + the evidence-sufficiency check
        return PROMPT_ABSTAIN
    return PROMPT if cfg.web else PROMPT_CLOSED


INFRA_ERRORS = ("ECONNREFUSED", "ECONNRESET", "ETIMEDOUT", "ENOTFOUND", "Connection refused", "Connection dropped")


def is_infra_failure(rec: dict, log: Path) -> bool:
    """Protocol amendment 3: failed before the model produced anything, because of a connection-level error."""
    if rec.get("status") != "failed" or rec.get("models"):
        return False
    text = Path(log).read_text(encoding="utf-8", errors="replace") if Path(log).exists() else ""
    return any(e in text for e in INFRA_ERRORS)


def clear_infra_failures(out: Path) -> list[str]:
    """Delete records (and logs) of infra failures so the next run re-runs them once; returns their uids."""
    cleared = []
    for rp in sorted(out.glob("*.json")):
        if rp.name.startswith("score_"):
            continue
        rec = json.loads(rp.read_text(encoding="utf-8"))
        log = out / (rp.stem + ".stream.jsonl")
        backup = out / (rp.stem + ".infra-failed.bak")
        if is_infra_failure(rec, log) and not backup.exists():
            cleared.append(rec["uid"])
            backup.write_text(rp.read_text(encoding="utf-8"), encoding="utf-8")
            rp.unlink()
    return cleared


def user_text(claim: dict, report: dict) -> str:
    return (f"Topic: {report['topic'].strip()}\n\n=== REPORT (context only, not evidence) ===\n{report['response']}\n"
            f"=== END REPORT ===\n\nTARGET CLAIM (sentence {claim['sentence_idx']}):\n\"{claim['sentence']}\"\n\n"
            "Judge only the target claim. End with the single JSON line.")


def _attempt(cfg: Config, claim: dict, report: dict, log: Path) -> dict:
    o = run_claim(cfg, user_text(claim, report), log, prompt_for(cfg), SETTINGS, timeout_s=TIMEOUT_S)
    s = parse_log(log)
    verdict = parse_verdict(s["final_text"])
    mok = model_ok(cfg, s["models"], s["fallback"])
    if o.exit == "timeout":
        status = "timeout"
    elif o.exit != 0 or verdict is None:
        status = "failed"
    elif not mok:
        status = "invalid_model"
    else:
        status = "ok"
    ev = s["result_event"] or {}
    return {"uid": claim["uid"], "cfg": cfg.id, "model_cfg": cfg.model, "exit": o.exit, "wall_s": o.wall_s,
            "verdict": verdict, "models": s["models"], "fallback": s["fallback"], "model_ok": mok,
            "api_retries": s["api_retries"], "n_tool_calls": s["n_tool_calls"], "usage": ev.get("usage") or {},
            "num_turns": ev.get("num_turns"), "contaminated": contaminated(log), "status": status,
            "stderr_tail": o.stderr_tail}


def run_one(cfg: Config, claim: dict, report: dict, out: Path) -> str:
    rec_path = out / f"{safe(claim['uid'])}.json"
    if rec_path.exists():
        return "skip"
    log = out / f"{safe(claim['uid'])}.stream.jsonl"
    rec = _attempt(cfg, claim, report, log)
    attempts = 1
    if rec["status"] in ("failed", "invalid_model"):
        rec = _attempt(cfg, claim, report, log)
        attempts = 2
    rec["attempts"] = attempts
    tmp = rec_path.with_suffix(".tmp")
    tmp.write_text(json.dumps(rec, ensure_ascii=False, indent=1), encoding="utf-8", newline="\n")
    os.replace(tmp, rec_path)
    return rec["status"]


def run_config(cfg: Config, ids: list[str], out: Path, conc: int = 3, data=None) -> None:
    claims, reports = data if data is not None else load()
    by = {c["uid"]: c for c in claims}
    out.mkdir(parents=True, exist_ok=True)
    write_settings(SETTINGS)
    with ThreadPoolExecutor(conc) as ex:
        futs = [ex.submit(run_one, cfg, by[u], reports[by[u]["report_id"]], out) for u in ids]
        for u, f in zip(ids, futs):
            print(cfg.id, u, f.result(), flush=True)


def resolve_ids(which: str) -> list[str]:
    if which == "stage1":
        return json.loads((HERE / "sample_ids.json").read_text(encoding="utf-8"))
    return sorted(c["uid"] for c in load()[0])


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("cfg", choices=sorted(CONFIGS))
    ap.add_argument("--ids", default="stage1", choices=["stage1", "all"])
    ap.add_argument("--conc", type=int, default=3)
    ap.add_argument("--limit", type=int, default=0)
    ap.add_argument("--out", type=Path, default=None)
    ap.add_argument("--rerun-infra", action="store_true", help="protocol amendment 3: re-run connection-level failures once")
    a = ap.parse_args()
    ids = resolve_ids(a.ids)
    if a.limit:
        ids = ids[: a.limit]
    out = a.out or RESULTS / a.cfg
    if a.rerun_infra:
        print("re-running infra failures:", clear_infra_failures(out), flush=True)
    run_config(CONFIGS[a.cfg], ids, out, conc=a.conc)


if __name__ == "__main__":
    main()
