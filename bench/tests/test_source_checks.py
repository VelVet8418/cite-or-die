"""Offline tests of conservative text matching, routing and ledger provenance."""
from __future__ import annotations

import json
from pathlib import Path
import subprocess
import sys

import pytest

from scripts.quote_locator import PageIndex, locate, unframe
from scripts.review_router import route
from scripts.verify_sources import inspect_run, Sources
from scripts.compile_ledger import prepare
from scripts.check_run import check_run


@pytest.mark.parametrize("excerpt,page", [
    ("See “Chapter 2”", "Intro. See “Chapter 2”."),
    ("价格为 50 元", "开始。价格为 50 元。"),
    ("café", "A café in winter."),
    ("1.5%", "Rate: 1.5% or less."),
])
def test_exact(excerpt, page):
    hit = locate(excerpt, page)
    assert hit["status"] == "exact" and hit["count"] == 1
    assert page[hit["start"]:hit["end"]] == excerpt


def test_normalized_positions_are_in_original_text():
    source = '🎫 Desk: “Cafe\u0301”\r\n   open\u00a0today. Done.'
    hit = locate('"Café" open today', source)
    assert hit["status"] == "normalized"
    assert source[hit["start"]:hit["end"]] == '“Cafe\u0301”\r\n   open\u00a0today'
    assert unframe('“周末开放。”') == "周末开放。"
    assert unframe('"A" "B"') == 'A" "B'


@pytest.mark.parametrize("excerpt,page", [
    ("50", "150"), ("15", "15.3"), ("5", "3.5"), ("40", "−40"),
    ("10", "10%"), ("team", "steam"), ("cafe", "café"),
    ("may", "May"), ("150", "1 50"), ("AB", "A B"), ("10 km", "10 mi"),
    ("从周一开放", "从周二开放"), ("open all days", "open on all days"),
    ("in 2025", "in 20250"), ("5 people", "45 people"),
])
def test_do_not_smooth_material_changes(excerpt, page):
    assert locate(excerpt, page)["status"] == "missing"


@pytest.mark.parametrize("excerpt", ["", "   ", "…", None, "a\u200bb"])
def test_invalid(excerpt):
    assert locate(excerpt, "a b")["status"] == "invalid"


def test_ambiguity_even_across_typography():
    hit = locate("only Monday", "only Monday, only\n Monday")
    assert hit == {"status": "ambiguous", "count": 2, "start": None, "end": None}
    assert PageIndex("哈哈哈").find("哈哈")["count"] == 2


@pytest.mark.parametrize("claim,evidence,signal", [
    ("通票价格为 20 元", "通票价格为 30 元", "quantity_or_unit"),
    ("It ran for 10 km", "The race took 10 minutes.", "quantity_or_unit"),
    ("The fare applies to everyone", "A student discount is available", "scope"),
    ("费用下降是因为销量上升", "销量上升，费用下降", "causal"),
    ("The policy took effect in 2025.", "Last updated 2025", "date_or_event"),
    ("Bookings doubled due to the holiday.", "Bookings doubled.", "causal"),
    ("Sales fell below last year.", "Sales are level.", "comparison"),
    ("Children can enter.", "Children cannot enter.", "negation"),
    ("Admission is free.", "Free if required by local rules.", "condition"),
])
def test_risk_reasons(claim, evidence, signal):
    decision = route(claim, evidence, locate(evidence, evidence))
    assert decision["lane"] == "deep" and signal in decision["reasons"]


def test_fast_does_not_mean_verified():
    assert route("A ticket costs $1,200 [3].", "A ticket costs $1200.", {"status": "exact"}) == {
        "lane": "fast", "reasons": []}
    for status in ["ambiguous", "invalid", "missing", "unavailable", "unknown"]:
        assert route("5", "5", {"status": status})["lane"] == "manual"


@pytest.fixture
def sample(tmp_path):
    root = tmp_path / "demo"
    (root / "tracks").mkdir(parents=True)
    (root / "verdicts").mkdir()
    names = [f"0{n}-demo.md" for n in range(1, 4)]
    (root / "brief.md").write_text("# Brief — Transit\nDate: 2026-12-20\n" +
        "\n".join("tracks/" + name for name in names), encoding="utf8")
    for n, name in enumerate(names, 1):
        (root / "tracks" / name).write_text(
            f'## Claims\n[T{n}-01] Entry is free. — Source: Transit | https://example.org/desk | '
            'accessed 2026-12-20 | quote: "Entry is free."\n', encoding="utf8")
        (root / "verdicts" / name).write_text(
            f"| T{n}-01 | KEEP | — | found | — |\n", encoding="utf8")
    return root


def snapshots(root, text, url="https://example.org/desk"):
    manifest = {"format": "cite-or-die/pages-v1",
                "pages": [{"url": url, "text": text, "captured": "2026-12-20"}]}
    path = root / "pages.json"
    path.write_text(json.dumps(manifest), encoding="utf8")
    return path


def test_end_to_end_binding_and_cli(sample):
    path = snapshots(sample, "Info. Entry is free.")
    out = inspect_run(sample)
    assert out["indexed_texts"] == 1 and out["lane_counts"] == {"fast": 3}
    script = Path(__file__).parents[2] / "scripts/verify_sources.py"
    result = subprocess.run([sys.executable, "-B", "-I", "-S", str(script), str(sample), "--json"],
                            capture_output=True, cwd=sample.parent, check=True, timeout=20)
    assert json.loads(result.stdout) == out
    assert b"Entry is free" not in result.stdout
    _, ledger = prepare(sample)
    (sample / "ledger.md").write_text(ledger, encoding="utf8")
    (sample / "report.md").write_text("Entry is free [T1-01].", encoding="utf8")
    assert check_run(sample)[0].startswith("OK")
    snapshots(sample, "Updated. Entry is free.")
    with pytest.raises(ValueError, match="changed"):
        check_run(sample)
    path.unlink()
    with pytest.raises(ValueError, match="pages.json"):
        check_run(sample)


@pytest.mark.parametrize("page,url,reason", [
    ("Entry is free. Entry is free.", "https://example.org/desk", "ambiguous"),
    ("Entry is free.", "https://example.org/other", "unavailable"),
    ("Parking is free.", "https://example.org/desk", "missing"),
])
def test_local_gate_blocks_unsupported_presence(sample, page, url, reason):
    snapshots(sample, page, url)
    plan, ledger = prepare(sample)
    assert ledger is None and reason in plan[0]
    assert not (sample / "ledger.md").exists()


def test_contradictory_absence_and_duplicate_url(sample):
    path = snapshots(sample, "Entry is free.")
    (sample / "verdicts/01-demo.md").write_text(
        "| T1-01 | KILL | quote-not-found | absent | — |\n", encoding="utf8")
    plan, ledger = prepare(sample)
    assert ledger is None and "conflicts" in plan[0]
    data = json.loads(path.read_bytes())
    data["pages"] *= 2
    path.write_text(json.dumps(data), encoding="utf8")
    with pytest.raises(ValueError, match="duplicate URL"):
        Sources(path)


def test_isolated_demo(tmp_path):
    script = Path(__file__).parents[2] / "scripts/verify_sources.py"
    cmd = [sys.executable, "-B", "-I", "-S", str(script), "--demo"]
    result = subprocess.run(cmd + ["--json"], cwd=tmp_path, capture_output=True, check=True, timeout=20)
    out = json.loads(result.stdout)
    assert out["demo"] and out["indexed_texts"] == 1
    assert out["lane_counts"] == {"fast": 2, "deep": 1, "manual": 2}
    assert out["items"][1]["reasons"] == ["quantity_or_unit"]
    assert [r["status"] for r in out["items"]] == [
        "exact", "exact", "ambiguous", "missing", "normalized"]
    for args in [["--pages", "input.json"], ["my-run"]]:
        bad = subprocess.run(cmd + args, cwd=tmp_path, capture_output=True, timeout=20)
        assert bad.returncode == 2
    assert not list(tmp_path.iterdir())


def test_external_snapshot_inspection_does_not_bind(sample):
    path = snapshots(sample, "Parking is free.")
    external = path.rename(sample.parent / "independent.json")
    assert inspect_run(sample, external)["status_counts"] == {"missing": 3}
    plan, ledger = prepare(sample)
    assert ledger is not None and "cite-or-die:pages.json" not in ledger
    assert all("REVIEW" not in line for line in plan)


def test_fix_cannot_skip_quote_check(sample):
    snapshots(sample, "Parking is free.")
    (sample / "verdicts/01-demo.md").write_text(
        "| T1-01 | FIX | — | found | Only parking is free. |\n", encoding="utf8")
    plan, ledger = prepare(sample)
    assert ledger is None and "FIX with missing quote" in plan[0]


@pytest.mark.parametrize("raw", [
    b"{}", b"[]", b"\xff", b"null", b'{"format":"cite-or-die/pages-v1","pages":[]}',
])
def test_invalid_snapshot_fails_closed(sample, raw):
    (sample / "pages.json").write_bytes(raw)
    with pytest.raises(ValueError):
        prepare(sample)
    assert not (sample / "ledger.md").exists()


def test_new_snapshot_does_not_retroactively_bind_ledger(sample):
    _, ledger = prepare(sample)
    (sample / "ledger.md").write_text(ledger, encoding="utf8")
    (sample / "report.md").write_text("Entry is free [T1-01].", encoding="utf8")
    snapshots(sample, "Entry is free.")
    with pytest.raises(ValueError, match="not bound"):
        check_run(sample)
    assert any("REVIEW pages.json" in row for row in prepare(sample)[0])


def test_bad_capture_date(sample):
    path = snapshots(sample, "Entry is free.")
    path.write_text(path.read_text(encoding="utf8").replace("2026-12-20", "2026-02-30"),
                    encoding="utf8")
    with pytest.raises(ValueError, match="invalid capture date in snapshot 1"):
        inspect_run(sample)
