import json
from bench.lib.streamlog import parse_log, parse_verdict


def test_parse_verdict_takes_last_valid_json_line():
    t = 'blah\n{"label":"SUPPORTED","native":"KEEP"}\nnote\n{"label": "CONTRADICTORY", "native": "FIX"}'
    assert parse_verdict(t)["label"] == "CONTRADICTORY"
    assert parse_verdict('{"label":"TRUE"}') is None and parse_verdict("") is None and parse_verdict(None) is None


def test_parse_verdict_ignores_trailing_text():
    assert parse_verdict('{"label":"INCONCLUSIVE"}\nThanks!')["label"] == "INCONCLUSIVE"


def test_parse_log_flags_fallback_and_retries(tmp_path):
    ev = [{"type": "system", "subtype": "init", "model": "claude-opus-5-5"},
          {"type": "system", "subtype": "api_retry", "error_status": 429},
          {"type": "system", "subtype": "api_retry", "error_status": 429},
          {"type": "system", "subtype": "model_refusal_fallback", "fallback_model": "claude-opus-5"},
          {"type": "assistant", "message": {"content": [{"type": "tool_use", "name": "WebSearch", "input": {}}]}},
          {"type": "result", "subtype": "success", "result": 'x\n{"label":"SUPPORTED"}',
           "modelUsage": {"claude-opus-5-5": {}, "claude-opus-5": {}}, "usage": {"input_tokens": 5}}]
    p = tmp_path / "a.stream.jsonl"
    p.write_text("\n".join(json.dumps(e) for e in ev) + "\nnot json\n", encoding="utf-8")
    s = parse_log(p)
    assert s["fallback"] and s["api_retries"] == 2 and s["n_tool_calls"] == 1
    assert set(s["models"]) == {"claude-opus-5-5", "claude-opus-5"}
    assert s["final_text"].endswith('{"label":"SUPPORTED"}') and s["result_event"]["usage"] == {"input_tokens": 5}


def test_parse_log_without_result(tmp_path):
    p = tmp_path / "b.stream.jsonl"
    p.write_text('{"type":"system","subtype":"init"}\n', encoding="utf-8")
    s = parse_log(p)
    assert s["result_event"] is None and s["final_text"] == "" and s["models"] == []
