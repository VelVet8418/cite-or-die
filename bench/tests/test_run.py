import json
from pathlib import Path

import pytest

from bench.lib.runner import CONFIGS, RunOutcome
from bench.deepfact import run as R


@pytest.fixture(autouse=True)
def _isolate_runner_settings(tmp_path, monkeypatch):
    # Even a mocked run writes its tool configuration before dispatch.
    monkeypatch.setattr(R, "SETTINGS", tmp_path / "settings.json")


def test_model_ok():
    assert R.model_ok(CONFIGS["B2"], ["glm-5.3", "glm-5.3-flash"])
    assert not R.model_ok(CONFIGS["B2"], ["glm-5.4", "glm-5.3-flash"])
    assert not R.model_ok(CONFIGS["B1"], [])
    assert R.model_ok(CONFIGS["B4"], ["claude-opus-5-5", "claude-opus-5", "claude-haiku-5-5"], fallback=True)
    assert not R.model_ok(CONFIGS["B4"], ["claude-opus-5-5", "claude-opus-5"], fallback=False)
    assert not R.model_ok(CONFIGS["B4"], ["claude-opus-5"], fallback=True)


def _fake_claims():
    claims = [{"uid": u, "sentence": "s", "sentence_idx": "1", "report_id": "r", "domain": "d",
               "human_verdict": "supported", "sampled": "sampled"} for u in ("r#1#0", "r#2#1", "r#3#2")]
    return claims, {"r": {"topic": "T", "response": "R"}}


def test_resume_skips_records_and_reruns_orphans(tmp_path, monkeypatch):
    calls = []

    def fake_run(cfg, text, log, prompt_file, settings_file, timeout_s=1500):
        calls.append(log.name)
        log.write_text(json.dumps({"type": "result", "subtype": "success", "result": '{"label":"SUPPORTED"}',
                                   "modelUsage": {"glm-5.4": {}}, "usage": {}}) + "\n", encoding="utf-8")
        return RunOutcome(0, 1.0, "")

    monkeypatch.setattr(R, "run_claim", fake_run)
    out = tmp_path / "B1"
    out.mkdir()
    (out / "r_1_0.json").write_text(json.dumps({"status": "ok"}), encoding="utf-8")      # done
    (out / "r_2_1.stream.jsonl").write_text("partial", encoding="utf-8")                   # orphan log
    R.run_config(CONFIGS["B1"], ["r#1#0", "r#2#1", "r#3#2"], out, conc=1, data=_fake_claims())
    assert sorted(calls) == ["r_2_1.stream.jsonl", "r_3_2.stream.jsonl"]
    rec = json.loads((out / "r_2_1.json").read_text(encoding="utf-8"))
    assert rec["status"] == "ok" and rec["verdict"]["label"] == "SUPPORTED" and rec["model_ok"] and rec["attempts"] == 1


def test_failed_run_retried_once_then_recorded(tmp_path, monkeypatch):
    n = {"k": 0}

    def bad_run(cfg, text, log, prompt_file, settings_file, timeout_s=1500):
        n["k"] += 1
        log.write_text("", encoding="utf-8")
        return RunOutcome(1, 1.0, "boom")

    monkeypatch.setattr(R, "run_claim", bad_run)
    out = tmp_path / "B1"
    R.run_config(CONFIGS["B1"], ["r#1#0"], out, conc=1, data=_fake_claims())
    rec = json.loads((out / "r_1_0.json").read_text(encoding="utf-8"))
    assert n["k"] == 2 and rec["status"] == "failed" and rec["attempts"] == 2


def test_timeout_not_retried(tmp_path, monkeypatch):
    n = {"k": 0}

    def slow(cfg, text, log, prompt_file, settings_file, timeout_s=1500):
        n["k"] += 1
        log.write_text("", encoding="utf-8")
        return RunOutcome("timeout", 1500.0, "")

    monkeypatch.setattr(R, "run_claim", slow)
    R.run_config(CONFIGS["B1"], ["r#1#0"], tmp_path / "B1", conc=1, data=_fake_claims())
    assert n["k"] == 1 and json.loads((tmp_path / "B1" / "r_1_0.json").read_text())["status"] == "timeout"


def test_closed_book_config_gets_closed_book_prompt():
    web, cb = R.prompt_for(CONFIGS["B1"]), R.prompt_for(CONFIGS["B5"])
    assert web.name == "prompt.md" and cb.name == "prompt-closedbook.md"
    base = web.read_bytes()
    assert cb.read_bytes().startswith(base)          # frozen prompt unchanged, note appended
    assert b"NO tools" in cb.read_bytes()[len(base):]


def test_infra_failure_detection(tmp_path):
    log = tmp_path / "x.stream.jsonl"
    log.write_text(json.dumps({"type": "result", "subtype": "success", "is_error": True,
                               "result": "API Error: Connection refused (ECONNREFUSED)"}) + "\n", encoding="utf-8")
    assert R.is_infra_failure({"status": "failed", "models": []}, log)
    assert not R.is_infra_failure({"status": "failed", "models": ["glm-5.4"]}, log)   # model produced output
    assert not R.is_infra_failure({"status": "ok", "models": []}, log)
    log.write_text(json.dumps({"type": "result", "result": "no JSON line"}) + "\n", encoding="utf-8")
    assert not R.is_infra_failure({"status": "failed", "models": []}, log)              # not a connection error


def test_clear_infra_failures_once_and_backup_not_json(tmp_path):
    out = tmp_path / "B4"; out.mkdir()
    (out / "a.json").write_text(json.dumps({"uid": "a", "status": "failed", "models": []}), encoding="utf-8")
    (out / "a.stream.jsonl").write_text('{"type":"result","result":"API Error: ECONNREFUSED"}\n', encoding="utf-8")
    assert R.clear_infra_failures(out) == ["a"]
    assert not (out / "a.json").exists() and not list(out.glob("*.infra-failed.json"))
    (out / "a.json").write_text(json.dumps({"uid": "a", "status": "failed", "models": []}), encoding="utf-8")
    assert R.clear_infra_failures(out) == []          # already re-run once
