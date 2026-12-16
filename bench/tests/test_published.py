"""Offline regression checks for the published numbers, cases and their entry points."""
import json
from pathlib import Path

import pytest

from bench import verify
from bench.deepfact import data
from bench.e2e import gallery
from bench.e2e.questions import GALLERY

ROOT = Path(__file__).resolve().parents[2]
BENCH = ROOT / "bench"
RESULTS = BENCH / "results"


def test_default_verification_uses_only_committed_files(monkeypatch):
    def no_data(*args, **kwargs):
        pytest.fail("the summary check must not load the dataset")

    monkeypatch.setattr(data, "load", no_data)
    verify.verify_a(RESULTS / "e2e")
    verify.verify_b(RESULTS / "deepfact", with_data=False)


def test_missing_cache_never_triggers_a_download_or_creates_a_pin(tmp_path, monkeypatch):
    monkeypatch.setattr(data, "DATA_DIR", tmp_path / "missing")
    monkeypatch.setattr(data, "HASH_FILE", tmp_path / "pin")
    monkeypatch.setattr(data, "fetch", lambda *a: pytest.fail("unexpected download"))
    with pytest.raises(ValueError, match="Missing pinned"):
        verify.verify_b(RESULTS / "deepfact", with_data=True)
    with pytest.raises(FileNotFoundError):
        data.load(tmp_path / "missing", offline=True)
    assert not list(tmp_path.iterdir())


def test_cached_data_must_match_the_pin(tmp_path, monkeypatch):
    pin = tmp_path / "pin"
    monkeypatch.setattr(data, "HASH_FILE", pin)
    pin.write_text("".join(f"wrong  {file}\n" for file in data.FILES), encoding="utf-8")
    for file in data.FILES:
        (tmp_path / file).write_text("[]", encoding="utf-8")
    with pytest.raises(SystemExit, match="hash mismatch"):
        data.load(tmp_path, offline=True)
    assert pin.read_text(encoding="utf-8").startswith("wrong")


def test_diagnostic_counts_sentences_not_pairs_and_preserves_uncertainty(tmp_path):
    d = tmp_path / "A3" / "Z6"
    d.mkdir(parents=True)
    ref = "T1-01 — Source — https://example.org/p?id=9"
    (d / "report.md").write_text(f"# Report\n\n## 信源\n- {ref}\n", encoding="utf-8")
    rows = [
        ("s1", "supported", "A"), ("s1", "dead-link", "A"),
        ("s2", "dead-link", "B"), ("s2", "dead-link", "B"),
        ("s3", "uncited", "T1-02 could not be verified"),
        ("s4", "uncited", ref.split("?")[0] + "?"), ("s5", "uncited", "id=9"),
        ("s6", "partial", "D"), ("s6", "dead-link", "D"),
    ]
    pairs = [{"sid": sid, "label": label, "sentence": s} for sid, label, s in rows]
    (d / "grades.json").write_text(json.dumps({"pairs": pairs}), encoding="utf-8")
    out = verify.diagnostic(d.parent)
    assert (out["preregistered_n"], out["fair_n"], out["fair_sup"]) == (6, 3, 1)
    assert (out["excluded_bibliography"], out["excluded_all_dead"]) == (2, 1)


def test_verification_reports_which_value_changed():
    with pytest.raises(ValueError, match=r"Bench A\.cost\.A2\.mean_wall_min"):
        verify.check("Bench A", {"cost": {"A2": {"mean_wall_min": 9.0}}},
                     {"cost": {"A2": {"mean_wall_min": 13.6}}})


def test_published_time_and_support_comparison():
    summary = verify.read(RESULTS / "e2e" / "SUMMARY.json")
    minutes = {arm: row["mean_wall_min"] for arm, row in summary["cost"].items()}
    ratio = minutes["A3"] / minutes["A2"]
    for f in ("README.md", "README.zh-CN.md"):
        text = (ROOT / f).read_text(encoding="utf-8")
        comparison, = [line for line in text.splitlines() if "145/236" in line and "247/478" in line]
        for arm in ("A2", "A3"):
            assert f"{minutes[arm]:.1f} " in comparison
            assert f"{summary['arms'][arm]['support_rate']:.1%}" in comparison
        assert f"{ratio:.1f}" in comparison
    table = (BENCH / "README.md").read_text(encoding="utf-8").splitlines()
    width = None
    for line in table:
        if not line.startswith("|"):
            width = None
            continue
        if width is None:
            width = line.count("|")
        assert line.count("|") == width, line


def test_gallery_rebuild_matches_all_six_cases(tmp_path):
    paths = gallery.build_gallery(RESULTS / "e2e", tmp_path)
    assert len(paths) == len(GALLERY) == 6
    index = (ROOT / "examples" / "README.md").read_text(encoding="utf-8")
    summary = verify.read(RESULTS / "e2e" / "SUMMARY.json")
    for qid, path in zip(GALLERY, paths):
        actual = {p.relative_to(path): p.read_text(encoding="utf-8") for p in path.rglob("*.md")}
        stored = ROOT / "examples" / path.name
        assert actual == {p.relative_to(stored): p.read_text(encoding="utf-8") for p in stored.rglob("*.md")}
        counts = gallery.ledger_header_and_rows(actual[Path("ledger.md")])
        assert counts == summary["a3_ledgers"][qid]
        row, = [line for line in index.splitlines() if f"({path.name}/)" in line]
        assert f"{counts['keep']} / {counts['fix']} / {counts['kill']}" in row
        grade = summary["arms"]["A3"]["per_question"][qid]
        assert f"{grade['n_supported']}/{grade['n_sentences']}" in row


def test_gallery_pairs_the_graded_text_with_its_own_ledger(tmp_path):
    case = tmp_path / "res" / "A3" / "Z1"
    graded, retry = (case / "newsroom" / n for n in ("a", "z"))
    for run, text in [(graded, "graded answer"), (retry, "other answer")]:
        run.mkdir(parents=True)
        (run / "report.md").write_text(text, encoding="utf-8")
        (run / "ledger.md").write_text("| T1-01 | X | KEEP | found | Y |", encoding="utf-8")
    (graded / "unrelated.txt").write_text("do not copy", encoding="utf-8")
    (case / "record.json").write_text('{"attempts": 2, "status": "ok"}', encoding="utf-8")
    (case / "report.md").write_text("graded answer", encoding="utf-8")
    path, = gallery.build_gallery(tmp_path / "res", tmp_path / "examples", ["Z1"])
    assert (path / "report.md").read_text(encoding="utf-8") == "graded answer"
    assert not (path / "unrelated.txt").exists()
    (case / "report.md").write_text("no matching run", encoding="utf-8")
    with pytest.raises(ValueError, match="no unique"):
        gallery.build_gallery(tmp_path / "res", tmp_path / "second", ["Z1"])
    assert not (tmp_path / "second").exists()
