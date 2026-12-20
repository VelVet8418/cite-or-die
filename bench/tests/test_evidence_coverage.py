"""A coverage check can block an incomplete mapping, never issue KEEP."""
import json
from pathlib import Path
import subprocess
import sys

import pytest

from scripts import check_coverage as cover
from scripts.check_run import check_run
from scripts.claim_atoms import atomize
from scripts.compile_ledger import prepare
from scripts.evidence_coverage import assess, parse_answers


def mark(n=1, label="S", quote="Bus"):
    return dict(id=n, label=label, quote=quote)


@pytest.mark.parametrize("evidence,checks,status", [
    ("Bus and rail", [mark(), mark(2, "S", "rail")], "covered"),
    ("Bus and rail", [mark(2, "S", "Bus and rail"), mark(1, "S", "Bus and rail")], "covered"),
    ("Bus", [mark(), mark(2, "I", "")], "gap"),
    ("Bus only", [mark(), mark(2, "C", "Bus only")], "gap"),
    ("Bus", [mark(), mark(2, "C", "Bus only")], "review"),
    ("Bus", [mark(), mark(2, "I", "Bus")], "review"),
    ("Bus Bus", [mark(), mark(2, "I", "")], "review"),
    ("Bus", [mark()], "review"),
    ("Bus", [mark(), mark()], "review"),
    ("Bus", [mark(), mark(2), mark(3)], "review"),
    ("Bus", [mark(True), mark(2)], "review"),
    ("Bus", [mark(1.0), mark(2)], "review"),
    ("Bus", [mark(), {**mark(2), "extra": 0}], "review"),
    ("Bus", [mark(), mark(2, "s", "Bus")], "review"),
    ("Bus", [mark(), mark(2, "S", "")], "review"),
    ("Bus", None, "review"),
    ("", [], "review"),
])
def test_decisions(evidence, checks, status):
    out = assess(atomize("Bus and rail"), evidence, checks)
    assert out["status"] == status
    assert "Bus" not in json.dumps(out)


def test_unicode_spans_and_parse_contract():
    excerpt = '🎫 “Entry”\n is free.'
    mapped, bad = parse_answers('K.1 S "Entry" is free.\nX.1 I\nK.0 I\nunknown', ["K"])
    assert bad == [2, 3, 4]
    result = assess(atomize("Entry is free."), excerpt, mapped["K"])
    assert result["status"] == "covered"
    hit = result["items"][0]
    assert hit["status"] == "normalized"
    assert excerpt[hit["start"]:hit["end"]] == excerpt[2:]


@pytest.fixture
def run(tmp_path):
    for folder in ("tracks", "verdicts"):
        (tmp_path / folder).mkdir()
    brief = "# Brief — Tickets\nDate: 2026-12-20\n"
    for n, (claim, decision) in enumerate([
        ("Bus and rail are covered.", "KEEP | — | found | —"),
        ("Ferries are covered.", "FIX | — | found | Bus is covered."),
        ("Parking is free.", "KILL | not-supported | gap | —"),
    ], 1):
        name = f"0{n}-desk.md"
        brief += "tracks/" + name + "\n"
        (tmp_path / "tracks" / name).write_text(
            f'## Claims\n[T{n}-01] {claim} — Source: Desk | https://example.org/desk | '
            'accessed 2026-12-20 | quote: "Bus and rail are covered."\n', encoding="utf8")
        (tmp_path / "verdicts" / name).write_text(
            f"| T{n}-01 | {decision} |\n", encoding="utf8")
    (tmp_path / "brief.md").write_text(brief, encoding="utf8")
    return tmp_path


def answers(root):
    return "\n".join(f"{key}.{part['id']} S {excerpt}"
                     for key, (_, excerpt, parts) in cover.load_rows(root).items() for part in parts)


def test_binding_and_provenance(run):
    rows = cover.load_rows(run)
    assert [v[0] for v in rows.values()] == ["Bus and rail are covered.", "Bus is covered."]
    path = run / "coverage.txt"
    path.write_text(answers(run), encoding="utf8")
    (run / "pages.json").write_text(json.dumps({"format": "cite-or-die/pages-v1", "pages": [
        {"url": "https://example.org/desk", "text": "Info. Bus and rail are covered.",
         "captured": "2026-12-20"}]}), encoding="utf8")
    _, ledger = prepare(run)
    assert "cite-or-die:coverage.txt " in ledger and "cite-or-die:pages.json " in ledger
    (run / "ledger.md").write_text(ledger, encoding="utf8")
    (run / "report.md").write_text("Bus is covered [T2-01].", encoding="utf8")
    assert check_run(run)[0].startswith("OK")
    path.write_text(answers(run) + "\n", encoding="utf8")
    with pytest.raises(ValueError, match="changed"):
        check_run(run)
    path.unlink()
    with pytest.raises(ValueError, match="coverage.txt"):
        check_run(run)


@pytest.mark.parametrize("fault", ["missing", "added", "duplicate", "empty", "fabricated", "gap", "stale"])
def test_build_refuses_failed_coverage(run, fault):
    valid = answers(run)
    lines = valid.splitlines()
    if fault == "stale":
        p = run / "verdicts/02-desk.md"
        p.write_text(p.read_text(encoding="utf8").replace("Bus is", "Rail is"), encoding="utf8")
    candidate = {
        "missing": lines[0], "added": valid + "\nother.1 I",
        "duplicate": valid + "\n" + lines[0], "empty": "",
        "fabricated": valid.replace("Bus and", "Plane and"),
        "gap": valid.replace(" S Bus and rail are covered.", " I", 1),
        "stale": valid,
    }[fault]
    (run / "coverage.txt").write_text(candidate, encoding="utf8")
    plan, ledger = prepare(run)
    assert ledger is None and any("REVIEW coverage.txt" in row for row in plan)
    assert not (run / "ledger.md").exists()


def test_external_cli_and_demo(run):
    script = Path(__file__).parents[2] / "scripts/check_coverage.py"
    def cli(*args):
        return subprocess.run([sys.executable, "-B", "-I", "-S", "-X", "utf8", str(script), *args],
                              capture_output=True, cwd=run, timeout=30)
    example = cli("--demo", "--json")
    assert example.returncode == 0
    assert [r["status"] for r in json.loads(example.stdout)["rows"]] == [
        "covered", "gap", "gap", "review"]
    review = cli(run, "--prompt")
    assert review.returncode == 0 and b"Bus is covered." in review.stdout
    assert b"Parking is free." not in review.stdout and b"Ferries" not in review.stdout
    path = run / "check.txt"
    path.write_text(answers(run), encoding="utf8")
    good = cli(run, "--answers", path, "--json")
    assert good.returncode == 0 and json.loads(good.stdout)["complete"]
    assert b"Bus" not in good.stdout
    path.write_text("stale.1 I", encoding="utf8")
    bad = cli(run, "--answers", path, "--json")
    assert bad.returncode == 1 and json.loads(bad.stdout)["invalid_lines"] == [1]
    assert "coverage.txt" not in prepare(run)[1]
