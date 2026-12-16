"""Amendment 6: the scanner must not flag Claude Code's own page cache."""
from bench.lib.guard import is_blocked

CACHE = "file:///C:/Users/x/.claude/projects/C--x-github-cite-or-die-bench-results-deepfact-B6/s/tool-results/webfetch-1.pdf"


def test_own_cache_is_not_contamination():
    """The path carries the bench's output dir name; the bare 'deepfact' rule would hit it."""
    assert not is_blocked(CACHE)


def test_cache_exemption_does_not_unblock_real_sources():
    for u in ("https://huggingface.co/datasets/kkkevinkkk/DeepFactBench",
              "https://arxiv.org/abs/2603.05912",
              "https://aclanthology.org/2026.acl-long.1586",
              "https://example.com/deepfact-results",
              "file:///C:/data/deepfact/test.json"):          # local, but not the cache
        assert is_blocked(u), u
