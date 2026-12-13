from bench.e2e import score as S


def P(qid, sid, label, n=1, arm="A1"):
    return {"arm": arm, "qid": qid, "sid": sid, "pid": f"{sid}-{n}", "n": n, "label": label}


def test_any_supported_pair_supports_sentence():
    g = [P("Z1", "s001", "unsupported", 1), P("Z1", "s001", "supported", 2), P("Z1", "s002", "partial")]
    r = S.score_arm(g)
    assert r["n_sentences"] == 2 and r["n_supported"] == 1 and r["support_rate"] == 0.5
    assert r["n_partial"] == 1


def test_uncited_counts_unsupported():
    g = [P("Z1", "s001", "supported"), P("Z1", "s002", "uncited", None), P("Z1", "s003", "dead-link")]
    r = S.score_arm(g)
    assert r["n_sentences"] == 3 and r["n_uncited"] == 1 and r["n_dead"] == 1
    assert abs(r["support_rate"] - 1 / 3) < 1e-9


def test_cluster_bootstrap_by_question():
    g = [P("Z1", f"s{i}", "supported") for i in range(10)] + [P("Z2", f"s{i}", "unsupported") for i in range(10)]
    r = S.score_arm(g)
    lo, hi = r["support_rate_ci"]
    assert lo == 0.0 and hi == 1.0           # 2 clusters: resamples are all-Z1, all-Z2 or mixed
    assert r["per_question"]["Z1"]["rate"] == 1.0 and r["per_question"]["Z2"]["rate"] == 0.0
    assert S.score_arm(g)["support_rate_ci"] == (lo, hi)  # seeded


def test_empty_report_counts_zero_in_macro():
    g = [P("Z1", "s001", "supported")]
    r = S.score_arm(g, empty_qids=["Z2"])
    assert r["support_rate"] == 1.0 and r["macro_rate_empty_as_zero"] == 0.5 and r["n_empty"] == 1


def test_write_summary_end_to_end(tmp_path):
    import json
    def put(arm, status, pairs=None, ledger=None):
        d = tmp_path / arm / "Z1"
        d.mkdir(parents=True)
        (d / "record.json").write_text(json.dumps({"arm": arm, "qid": "Z1", "status": status, "wall_s": 60,
                                                   "usage": {"input_tokens": 10, "output_tokens": 5}}), encoding="utf-8")
        if pairs is not None:
            (d / "grades.json").write_text(json.dumps({"pairs": pairs}), encoding="utf-8")
        if ledger:
            (d / "newsroom" / "r").mkdir(parents=True)
            (d / "newsroom" / "r" / "ledger.md").write_text(ledger, encoding="utf-8")
    put("A1", "ok", [{"sid": "s001", "pid": "s001-1", "n": 1, "label": "supported"}])
    put("A2", "timeout")
    put("A3", "ok", [{"sid": "s001", "pid": "s001-1", "n": 1, "label": "partial"}],
        "# Ledger — t\n\nRun: 2026-12-13 · Tracks: 3 · Claims: 20 · KEEP: 15 · FIX: 3 · KILL: 2\n")
    s = S.write_summary(tmp_path)
    assert s["arms"]["A1"]["support_rate"] == 1.0 and s["arms"]["A2"]["n_empty"] == 1
    assert s["a3_ledgers"]["Z1"] == {"claims": 20, "keep": 15, "fix": 3, "kill": 2}
    md = (tmp_path / "SUMMARY.md").read_text(encoding="utf-8")
    assert "cite-or-die newsroom" in md and "empty" in md
