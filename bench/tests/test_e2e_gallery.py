import json
import re

from bench.e2e import gallery as Gal

LEDGER = """# Ledger — t

Run: 2026-12-13 · Tracks: 2 · Claims: 3 · KEEP: 1 · FIX: 1 · KILL: 1

| ID | Claim | Verdict | Why | Source |
|---|---|---|---|---|
| T1-01 | A. | KEEP | quote found | [O](https://a.org) |
| T1-02 | ~~B 7.~~ → B 6. | FIX | page says 6 | [O](https://a.org) |
| T2-01 | ~~C.~~ | KILL | quote-not-found | [O](https://c.org) |
"""


def test_scrub_paths_and_presigned():
    t = (r"see C:\Users\someone\Desktop\x\file.md and C:/Users/someone/a/b "
         "https://glm-file.example.com/f.png?X-Amz-Signature=abc&Expires=1 ok https://a.org/p?id=3")
    s = Gal.scrub(t)
    assert "someone" not in s and "<workdir>" in s
    assert "X-Amz-Signature" not in s and "https://a.org/p?id=3" in s


def test_gallery_readmes_counts_match_ledgers(tmp_path):
    res, ex = tmp_path / "res", tmp_path / "examples"
    d = res / "A3" / "Z1"
    nd = d / "newsroom" / "2026-12-13-inbound-tourism"
    nd.mkdir(parents=True)
    (nd / "ledger.md").write_text(LEDGER, encoding="utf-8")
    (nd / "report.md").write_text("# R\n\n" + r"C:\Users\someone\x", encoding="utf-8")
    (d / "record.json").write_text(json.dumps({"qid": "Z1", "question": "Q?", "status": "ok", "wall_s": 600, "attempts": 1,
                                               "date": "2026-12-13 23:00", "models": ["glm-5.3"], "api_retries": 0,
                                               "usage": {"input_tokens": 5, "output_tokens": 7}}), encoding="utf-8")
    made = Gal.build_gallery(res, ex, ["Z1"])
    readme = (made[0] / "README.md").read_text(encoding="utf-8")
    for k, v in Gal.ledger_header_and_rows(LEDGER).items():
        assert re.search(rf"{k}\D+{v}\b", readme, re.I)
    assert "B 6." in readme and "quote-not-found" in readme
    assert "someone" not in (made[0] / "report.md").read_text(encoding="utf-8")
