"""A per-track cap must reach planning, checking and blind export without rewriting a run."""
from pathlib import Path
import json
import subprocess
import sys

import pytest

from scripts.check_run import DEMO, claim_limit, check_run
from scripts.compile_ledger import prepare

ROOT = Path(__file__).resolve().parents[2]


def cli(script, run, *args):
    return subprocess.run(
        [sys.executable, "-I", "-S", "-B", "-X", "utf8", ROOT / "scripts" / script, run, *args],
        cwd=run.parent, capture_output=True, text=True, encoding="utf8", timeout=15,
    )


@pytest.fixture
def capped(tmp_path):
    run = tmp_path / "short run"
    (run / "tracks").mkdir(parents=True)
    (run / "verdicts").mkdir()
    brief = ["# Brief — Short run", "Date: 2026-12-23", "Max claims per track: 1", "", "## Tracks"]
    for i, source in enumerate(sorted((DEMO / "tracks").glob("*.md"))[:3], 1):
        brief.append(f"tracks/{source.name}")
        line = next(s for s in source.read_text(encoding="utf8").splitlines() if s.startswith(f"[T{i}-01]"))
        (run / "tracks" / source.name).write_text("## Claims\n" + line + "\n", encoding="utf8")
        (run / "verdicts" / source.name).write_text(f"| T{i}-01 | KEEP | — | found | — |\n", encoding="utf8")
    (run / "brief.md").write_text("\n".join(brief) + "\n", encoding="utf8")
    return run


@pytest.mark.parametrize("value", ["0", "-1", "100", "one", "1.5", "1 or 2", "", "01", "１"])
def test_invalid_limit_is_never_treated_as_unlimited(value):
    with pytest.raises(ValueError, match="one plain"):
        claim_limit([f"Max claims per track: {value}"])


def test_reserved_field_has_one_unambiguous_value():
    assert claim_limit(["Max claims per track: 99"], 99) == 99
    assert claim_limit(["# Brief — Max claims per track: 1", "Max claims per track in earlier work?"]) is None
    for field in ("Max claims per track: 1", "Max claims per track: 2"):
        with pytest.raises(ValueError, match="one plain"):
            claim_limit(["Max claims per track: 1", field])
    with pytest.raises(ValueError, match="one plain"):
        claim_limit(["**Max claims per track:** 1"])


def test_one_per_track_round_trip(capped):
    args = ["--expect-claim-limit", "1"]
    plan = cli("compile_ledger.py", capped, "--plan", *args)
    assert plan.returncode == 0 and plan.stdout.count("READY ") == 3
    assert "LIMIT Max claims per track: 1" in plan.stdout
    assert cli("compile_ledger.py", capped, "--build", *args).returncode == 0
    (capped / "report.md").write_text("A [T1-01]. B [T2-01]. C [T3-01].", encoding="utf8")
    assert "3 tracks | 3 claims" in check_run(capped, expected_limit=1)[0]
    target = capped.parent / "review.json"
    result = cli("check_run.py", capped, *args, "--review-out", target)
    assert result.returncode == 0 and len(json.loads(target.read_bytes())["items"]) == 3
    assert "Pending: 3" in cli("check_run.py", capped, *args, "--reconcile", target).stdout
    assert cli("check_run.py", capped, "--expect-claim-limit", "2", "--reconcile", target).returncode == 1


def test_check_before_dispatch_and_preserve_legacy_brief(capped):
    brief = capped / "brief.md"
    brief.write_text(brief.read_text(encoding="utf8").replace("Max claims per track: 1\n", ""), encoding="utf8")
    before = brief.read_bytes()
    assert prepare(capped)[1] is not None
    for script, action in (("compile_ledger.py", ["--plan"]), ("compile_ledger.py", ["--build"]),
                           ("check_run.py", ["--review-out", capped.parent / "out.json"])):
        result = cli(script, capped, *action, "--expect-claim-limit", "1")
        assert result.returncode == 1 and "no recorded limit" in result.stderr
    assert brief.read_bytes() == before and not (capped / "ledger.md").exists()
    assert not (capped.parent / "out.json").exists()


@pytest.mark.parametrize("expected", [0, 2, 100])
def test_explicit_limit_must_agree_with_the_brief(capped, expected):
    with pytest.raises(ValueError, match="expect"):
        prepare(capped, expected_limit=expected)


def test_one_overfull_track_cannot_borrow_unused_space_or_hide_behind_a_filtered_export(capped):
    a, b, _ = sorted((capped / "tracks").glob("*.md"))
    extra = next(s for s in (DEMO / "tracks" / a.name).read_text(encoding="utf8").splitlines()
                 if s.startswith("[T1-02]"))
    with a.open("a", encoding="utf8") as f:
        f.write(extra + "\n")
    b.write_text("## Claims\n\n## Not found / unsure\n- Unavailable source.\n", encoding="utf8")
    (capped / "verdicts" / b.name).unlink()
    before = {p: p.read_bytes() for p in capped.rglob("*") if p.is_file()}
    plan, ledger = prepare(capped, expected_limit=1)
    assert ledger is None and any(row.startswith("REVIEW ") and "found 2 claims, limit 1" in row for row in plan)
    assert any(row.startswith("EMPTY ") for row in plan)
    assert cli("compile_ledger.py", capped, "--build").returncode == 1
    out = capped.parent / "review.json"
    for args in ([], ["--review-out", out], ["--claim", "T3-01", "--review-out", out]):
        result = cli("check_run.py", capped, *args)
        assert result.returncode == 1 and "found 2 claims, limit 1" in result.stderr and not out.exists()
    assert before == {p: p.read_bytes() for p in capped.rglob("*") if p.is_file()}


def test_declared_limit_is_bound_to_the_created_ledger(capped):
    plan, text = prepare(capped, expected_limit=1)
    assert text and plan[-1].startswith("COMPILE ")
    (capped / "ledger.md").write_text(text, encoding="utf8")
    brief = capped / "brief.md"
    brief.write_text(brief.read_text(encoding="utf8").replace("per track: 1", "per track: 2"), encoding="utf8")
    with pytest.raises(ValueError, match="changed"):
        check_run(capped)
