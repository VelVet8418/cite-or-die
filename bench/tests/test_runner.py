from pathlib import Path
import pytest
from bench.lib.runner import CONFIGS, build_env, build_cmd


def test_glm_env_strips_gateway_and_sets_endpoint():
    base = {"ANTHROPIC_AUTH_TOKEN": "gw", "ZHIPU_API_KEY": "k", "CLAUDECODE": "1", "CLAUDE_EFFORT": "max", "PATH": "x"}
    env = build_env(CONFIGS["B2"], base)
    assert "ANTHROPIC_AUTH_TOKEN" not in env and "CLAUDECODE" not in env and "CLAUDE_EFFORT" not in env
    assert env["ANTHROPIC_API_KEY"] == "k"
    assert env["ANTHROPIC_BASE_URL"] == "https://open.bigmodel.cn/api/anthropic"
    assert env["ANTHROPIC_DEFAULT_OPUS_MODEL"] == env["ANTHROPIC_MODEL"] == "glm-5.3"
    assert env["ANTHROPIC_DEFAULT_HAIKU_MODEL"] == "glm-5.3-flash"
    assert env["PATH"] == "x"


def test_claude_env_keeps_gateway():
    env = build_env(CONFIGS["B4"], {"ANTHROPIC_AUTH_TOKEN": "gw", "CLAUDECODE": "1"})
    assert env["ANTHROPIC_AUTH_TOKEN"] == "gw" and "CLAUDECODE" not in env


def test_glm_env_requires_key():
    with pytest.raises(SystemExit):
        build_env(CONFIGS["B1"], {})


def test_cmd_web_vs_closed_book():
    w = build_cmd(CONFIGS["B1"], Path("p.md"), Path("s.json"))
    c = build_cmd(CONFIGS["B5"], Path("p.md"), Path("s.json"))
    assert w[w.index("--tools") + 1] == "WebSearch,WebFetch"
    assert c[c.index("--tools") + 1] == ""
    for flag in ("--strict-mcp-config", "--no-session-persistence", "--verbose"):
        assert flag in w
    assert w[w.index("--setting-sources") + 1] == "" and "--bare" not in w
    assert w[w.index("--effort") + 1] == "high"
    assert w[w.index("--model") + 1] == "glm-5.4"
    assert build_cmd(CONFIGS["B4"], Path("p"), Path("s"))[2:4] == ["--model", "opus"]


def test_configs_are_exactly_b1_to_b6():
    assert sorted(CONFIGS) == ["B1", "B2", "B3", "B4", "B5", "B6"]
    assert (CONFIGS["B3"].model, CONFIGS["B5"].web, CONFIGS["B4"].provider) == ("glm-5.3-flash", False, "claude")


def test_b6_differs_from_b3_only_by_prompt():
    """Protocol amendment 4: B6 is B3 with one appended prompt section, nothing else."""
    from bench.deepfact.run import prompt_for

    b3, b6 = CONFIGS["B3"], CONFIGS["B6"]
    assert (b3.provider, b3.model, b3.web) == (b6.provider, b6.model, b6.web)
    assert prompt_for(b6).name == "prompt-abstain.md"
    assert prompt_for(b3).name == "prompt.md"
    base = prompt_for(b3).read_text(encoding="utf-8")
    variant = prompt_for(b6).read_text(encoding="utf-8")
    assert variant.startswith(base.rstrip("\n")), "B6 prompt must keep the frozen prompt byte-for-byte"
    assert "Evidence-sufficiency check" in variant[len(base.rstrip("\n")):]
