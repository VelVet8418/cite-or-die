"""Regression cases for deterministic compilation and scoped resumption."""
from pathlib import Path
import shutil
import subprocess
import sys

import pytest

from scripts.check_run import DEMO, check_run, entries, validate_cells
from scripts.compile_ledger import prepare

SCRIPT = DEMO.parents[1] / "scripts/compile_ledger.py"


def cli(root, option):
    return subprocess.run(
        [sys.executable, "-I", "-B", "-S", "-X", "utf8", str(SCRIPT), str(root), option],
        cwd=root.parent, capture_output=True, text=True, encoding="utf-8", timeout=20,
    )


@pytest.fixture
def ready(tmp_path):
    root = tmp_path / "local run"
    for sub in ("tracks", "verdicts"):
        shutil.copytree(DEMO / sub, root / sub)
    shutil.copyfile(DEMO / "brief.md", root / "brief.md")
    return root


def test_build_reuses_every_decision_and_preserves_original_run(ready):
    path = ready / "ledger.md"
    plan = cli(ready, "--plan")
    assert plan.returncode == 0 and plan.stdout.count("READY ") == 5 and not path.exists()
    assert cli(ready, "--build").returncode == 0
    before = path.read_bytes()
    assert cli(ready, "--build").returncode == 1 and path.read_bytes() == before
    actual = entries(path.read_text(encoding="utf8").splitlines(), "ledger.md")
    saved = entries((DEMO / "ledger.md").read_text(encoding="utf8").splitlines(), "ledger.md")
    assert {cid: v.verdict for cid, v in actual.items()} == {cid: v.verdict for cid, v in saved.items()}
    shutil.copyfile(DEMO / "report.md", ready / "report.md")
    assert check_run(ready)[0].startswith("OK")
    assert "~~Hainan" in before.decode("utf8")
    assert "144 hours" in before.decode("utf8")


@pytest.mark.parametrize("name", [
    "brief.md", "ledger.md", "tracks/03-mutual-exemption.md", "verdicts/03-mutual-exemption.md",
])
def test_detects_same_id_changed_words(ready, name):
    _, ledger = prepare(ready)
    (ready / "ledger.md").write_text(ledger, encoding="utf8")
    shutil.copyfile(DEMO / "report.md", ready / "report.md")
    path = ready / name
    path.write_text(path.read_text(encoding="utf8") + "\nChanged wording.\n", encoding="utf8")
    with pytest.raises(ValueError, match="changed"):
        check_run(ready)
    plan, text = prepare(ready)
    assert text is None and any(s.startswith("REVIEW") for s in plan)


def test_resume_only_affected_tracks(ready):
    (ready / "tracks/03-mutual-exemption.md").unlink()
    (ready / "verdicts/04-regional-special.md").unlink()
    plan, text = prepare(ready)
    assert text is None
    assert [p.split()[0] for p in plan] == ["READY", "READY", "REPORT", "CHECK", "READY"]
    assert cli(ready, "--build").returncode == 1 and not (ready / "ledger.md").exists()


def test_empty_track_needs_unanswered_question_not_a_fabricated_claim(ready):
    name = "03-mutual-exemption.md"
    track = ready / "tracks" / name
    (ready / "verdicts" / name).unlink()
    track.write_text("## Claims\n", encoding="utf8")
    assert prepare(ready)[1] is None
    track.write_text("## Claims\n\n## Not found / unsure\n\n- No accessible official list.", encoding="utf8")
    plan, text = prepare(ready)
    assert plan[2].startswith("EMPTY") and "[T3] No accessible official list." in text
    (ready / "ledger.md").write_text(text, encoding="utf8")
    (ready / "report.md").write_text("Example [T1-01].", encoding="utf8")
    assert check_run(ready)[0].startswith("OK")


@pytest.mark.parametrize("label,reason,correction", [
    ("KILL", "not-supported", "silently substituted text"),
    ("KEEP", "quote-not-found", "—"), ("FIX", "—", "—"),
    ("KILL", "invented", "—"), ("UNSURE", "—", "—"),
])
def test_rejects_mixed_decisions(label, reason, correction):
    with pytest.raises(ValueError):
        validate_cells(["T1-01", label, reason, "found", correction], "row")


def test_existing_report_blocks_resynthesis(ready):
    (ready / "report.md").write_text("already edited", encoding="utf8")
    assert prepare(ready)[1] is None
