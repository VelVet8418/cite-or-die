from bench.e2e.normalize import normalize, split_sentences


A1_REPORT = """# 入境旅游

2025 年入境游客 1.31 亿人次。[1] 国际旅游收入 942 亿美元 [2][3]。

## 我们毙掉了什么
- 某说法 1.5 亿 [1]

## What we killed
- killed 99 [2]

## Still unknown
- 2026 data 12

## 背景
官网 https://www.mct.gov.cn/a/3.5.html 提到增长 3.5%。[1]
没有引用但有数字 42 的句子。
No digits and no citation here.

## Sources
1. 文旅部 — https://www.mct.gov.cn/a/1.html
2. 国家统计局 — https://www.stats.gov.cn/b.html
3. 外管局 — https://www.safe.gov.cn/c.html
"""


def test_strips_newsroom_sections_zh_en():
    text, pairs = normalize("A1", A1_REPORT)
    for s in ("我们毙掉了什么", "What we killed", "Still unknown", "killed 99", "2026 data 12", "## Sources"):
        assert s not in text
    assert all("99" not in p["sentence"] for p in pairs)


def test_multi_citation_sentence_makes_two_pairs():
    _, pairs = normalize("A1", A1_REPORT)
    two = [p for p in pairs if "942" in p["sentence"]]
    assert sorted(p["n"] for p in two) == [2, 3]
    assert {p["url"] for p in two} == {"https://www.stats.gov.cn/b.html", "https://www.safe.gov.cn/c.html"}
    assert len({p["sid"] for p in two}) == 1


def test_zh_split_keeps_decimal_and_url():
    ss = split_sentences("官网 https://x.cn/a/3.5.html 提到增长 3.5%。[1] Revenue rose 2.5% in 2025 [2]. Next one.")
    assert ss[0].startswith("官网 https://x.cn/a/3.5.html") and ss[0].endswith("[1]")
    assert "2.5%" in ss[1] and ss[1].endswith("[2].")
    assert ss[2] == "Next one."


def test_uncited_numeric_sentence_recorded():
    _, pairs = normalize("A1", A1_REPORT)
    unc = [p for p in pairs if p["n"] is None]
    assert len(unc) == 1 and "42" in unc[0]["sentence"] and unc[0]["url"] is None
    assert not any("No digits" in p["sentence"] for p in pairs)


def test_a3_ids_mapped_and_renumbered(tmp_path):
    nd = tmp_path / "2026-12-13-x"
    (nd / "tracks").mkdir(parents=True)
    (nd / "tracks" / "01-a.md").write_text(
        "# Track 1\n\n## Claims\n\n[T1-01] A is 5. — Source: Org | https://a.org/p | accessed 2026-12-13 | quote: \"A is 5\"\n"
        "[T1-02] B is 6. — Source: Org | https://a.org/q | accessed 2026-12-13 | quote: \"B is 6\"\n", encoding="utf-8")
    (nd / "ledger.md").write_text(
        "| ID | Claim | Verdict | Why | Source |\n|---|---|---|---|---|\n"
        "| T1-01 | A is 5. | KEEP | ok | [Org](https://a.org/p) |\n"
        "| T1-02 | ~~B is 7.~~ → B is 6. | FIX | x | [Org2](https://b.org/fixed) |\n", encoding="utf-8")
    report = "# T\n\nA is 5 [T1-01]. B is 6 [T1-02][T1-01].\n\n## What we killed\n- C [T1-03]\n\n## Sources\n- [T1-01] Org\n"
    text, pairs = normalize("A3", report, run_dir=tmp_path)
    assert "[T1-" not in text and "[1]" in text and "[2]" in text
    by = {(p["sentence"][:4], p["n"]): p["url"] for p in pairs}
    assert by[("A is", 1)] == "https://a.org/p"
    assert by[("B is", 2)] == "https://b.org/fixed"   # ledger (FIX source) wins over track
    assert by[("B is", 1)] == "https://a.org/p"


def test_no_split_after_abbreviations():
    ss = split_sentences("Added under NIA Announcement No. 4 of 2026 [1]. The U.S. rate is 5% [2]. Done.")
    assert ss == ["Added under NIA Announcement No. 4 of 2026 [1].", "The U.S. rate is 5% [2].", "Done."]
