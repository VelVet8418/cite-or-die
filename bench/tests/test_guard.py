import json
import subprocess
import sys
import pytest
from bench.lib.guard import is_blocked, touched_sources, contaminated, write_settings, HOOK


@pytest.mark.parametrize("t", ["https://huggingface.co/datasets/kkkevinkkk/DeepFactBench",
                               "https://arxiv.org/html/2603.05912v2", "deepfact claims",
                               "https://aclanthology.org/2026.acl-long.1586.pdf",
                               "https://github.com/kkkevinkkkkk/DeepFact"])
def test_blocked(t):
    assert is_blocked(t)


@pytest.mark.parametrize("t", ["https://www.nature.com/articles/x", "Elliot McGregor 2001 achievement goals",
                               "https://arxiv.org/abs/2603.05913"])
def test_allowed(t):
    assert not is_blocked(t)


def _log(tmp_path, events):
    p = tmp_path / "x.stream.jsonl"
    p.write_text("\n".join(json.dumps(e) for e in events), encoding="utf-8")
    return p


def test_scan_sees_server_side_webreader(tmp_path):
    log = _log(tmp_path, [
        {"type": "assistant", "message": {"content": [{"type": "text", "text":
            '**Z.ai Built-in Tool: webReader** ```json {"url":"https://arxiv.org/abs/2603.05912"}```'}]}},
        {"type": "assistant", "message": {"content": [{"type": "tool_use", "name": "WebFetch",
                                                       "input": {"url": "https://ok.org/a", "prompt": "p"}}]}},
        {"type": "assistant", "message": {"content": [{"type": "tool_use", "name": "WebSearch",
                                                       "input": {"query": "goal theory meta-analysis"}}]}},
        {"type": "assistant", "message": {"content": [{"type": "text", "text": "see https://not-a-reader.org"}]}}])
    assert touched_sources(log) == ["https://arxiv.org/abs/2603.05912", "https://ok.org/a", "goal theory meta-analysis"]
    assert contaminated(log) == ["https://arxiv.org/abs/2603.05912"]


def test_hook_exit_codes():
    run = lambda d: subprocess.run([sys.executable, "-I", str(HOOK)], input=json.dumps(d), text=True,
                                   capture_output=True).returncode
    assert run({"tool_input": {"query": "DeepFactBench"}}) == 2
    assert run({"tool_input": {"url": "https://ok.org"}}) == 0


def test_write_settings_points_at_hook(tmp_path):
    s = json.loads(write_settings(tmp_path / "s.json").read_text(encoding="utf-8"))
    h = s["hooks"]["PreToolUse"][0]
    assert h["matcher"] == "WebSearch|WebFetch" and str(HOOK) in h["hooks"][0]["command"]


def _run_bytes(payload: bytes) -> int:
    return subprocess.run([sys.executable, "-I", str(HOOK)], input=payload, capture_output=True).returncode


def test_hook_blocks_with_utf8_non_ascii_payload():
    # Claude Code sends UTF-8 JSON; cwd/transcript paths contain non-ASCII (e.g. 个人发展) on this machine.
    d = {"cwd": "C:/Users/x/个人发展", "tool_input": {"query": "DeepFactBench claims dataset"}}
    assert _run_bytes(json.dumps(d, ensure_ascii=False).encode("utf-8")) == 2


def test_hook_fails_closed_on_garbage():
    assert _run_bytes(b"\xff\xfe not json") == 2
