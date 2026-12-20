"""Selection is blind, reproducible, bounded and separate from verdicts."""
from itertools import product
import json
from pathlib import Path
import subprocess
import sys

import pytest

from scripts.check_coverage import load_rows
from scripts.disagreement import check_selected, compare
from scripts.plan_review import allocate, plan
from scripts.replay_examples import example_inputs

ROOT = Path(__file__).resolve().parents[2]


def sample(d, yes, no):
    out = {f"D{i}": dict(route="support_split", whole="I") for i in range(d)}
    out.update({f"S{i}": dict(route="agree", whole="S") for i in range(yes)})
    out.update({f"H{i}": dict(route="agree", whole="C") for i in range(no)})
    out["X"] = dict(route="repair", whole="X")
    return out


@pytest.mark.parametrize("policy", ["random", "splits", "mixed"])
def test_capacity_exhaustive(policy):
    for d, yes, no, budget in product(range(4), range(4), range(4), range(1, 8)):
        rows = sample(d, yes, no)
        for reserve in range(1, budget + 1) if policy == "mixed" else [0]:
            out = plan(rows, budget, policy, 7, reserve)
            picked = set(out["selected"])
            size = min(budget, d if policy == "splits" else d + yes + no)
            assert len(picked) == len(out["selected"]) == size
            assert out["unused"] == budget - size
            assert out["unselected"] == len(rows) - size - 1
            assert out["repairs"] == ["X"] and "X" not in picked
            assert sum(g["selected"] for g in out["strata"].values()) == size
            expected = 0
            for g in out["strata"].values():
                if g["eligible"]:
                    assert 0 <= g["probability"] <= 1
                    expected += g["probability"] * g["eligible"]
                else:
                    assert g["probability"] is None
            assert expected == pytest.approx(size)
            if policy == "mixed":
                assert sum(k[0] in "SH" for k in picked) >= min(reserve, yes + no)


def test_odd_slot_is_random_and_order_invariant():
    rows = sample(7, 15, 5)
    assert allocate(7, 15, 5, 5, "mixed", 3) == (2, 1.5, 1.5)
    assert allocate(7, 15, 1, 6, "mixed", 5) == (1, 4, 1)
    totals = set()
    for seed in range(25):
        out = plan(rows, 5, "mixed", seed, 3)
        assert plan(dict(reversed(rows.items())), 5, "mixed", seed, 3) == out
        totals.add(out["strata"]["both_hold"]["selected"])
    assert totals == {1, 2}


@pytest.mark.parametrize("budget,policy,reserve", [
    (0, "mixed", 0), (2, "other", 0), (3, "mixed", -1), (1, "mixed", 2),
    (2, "random", 1), (1, "splits", 1), (1.5, "mixed", 1), (True, "random", 0)
])
def test_invalid_settings(budget, policy, reserve):
    with pytest.raises(ValueError):
        plan(sample(1, 1, 1), budget, policy, 7, reserve)


def test_reviewer_can_challenge_agreement_without_editing_prior_votes():
    rows, w, p = example_inputs()[:3]
    decisions, _ = compare(rows, w, p)
    assert decisions["C12"]["route"] == "agree"
    selected = {"C12": rows["C12"]}
    before = repr(selected)
    assert check_selected(selected, "C12 I - 1")["C12"]["label"] == "I"
    assert repr(selected) == before
    assert decisions["C12"]["whole"] == "S"
    for bad in ["", "C12 S 9 -", "C11 C 2 2", "C12 I - 1\nC12 I - 2"]:
        with pytest.raises(ValueError):
            check_selected(selected, bad)


def cli(tmp_path, *args):
    return subprocess.run([sys.executable, "-I", "-B", "-S", "-X", "utf8",
                           ROOT / "scripts/plan_review.py", *args],
                          cwd=tmp_path, capture_output=True, timeout=25)


def test_demo_and_blind_prompt(tmp_path):
    args = ["--demo", "--budget", "2", "--policy", "mixed", "--reserve", "1"]
    resp = cli(tmp_path, *args, "--json")
    assert resp.returncode == 0
    keys = json.loads(resp.stdout)["selected"]
    assert len(keys) == 2 and len(set(keys) & {"C12", "C13", "C14"}) == 1
    text = cli(tmp_path, *args, "--prompt").stdout.decode()
    assert [json.loads(s)[0] for s in text.splitlines() if s.startswith("[")] == keys
    assert not any(t in text for t in ["S MATCH", "both_support", "agree", "editor", "C09.1"])
    assert not list(tmp_path.iterdir())
    assert cli(tmp_path, *args, "--json", "--prompt").returncode != 0
    assert cli(tmp_path, "--demo", "--budget", "1", "--policy", "mixed").returncode != 0


def test_saved_run_and_selection_binding(tmp_path):
    root = tmp_path / "run"
    for folder in ("tracks", "verdicts"):
        (root / folder).mkdir(parents=True)
    brief = "# Brief — Tickets\nDate: 2026-12-20\n"
    for n in (1, 2, 3):
        name = f"0{n}-desk.md"
        brief += f"tracks/{name}\n"
        (root / "tracks" / name).write_text(
            f'## Claims\n[T{n}-01] Bus is free. — Source: Desk | https://example.org/desk | '
            'accessed 2026-12-20 | quote: "Bus is free."\n', encoding="utf8")
        (root / "verdicts" / name).write_text(f"| T{n}-01 | KEEP | — | found | — |\n", encoding="utf8")
    (root / "brief.md").write_text(brief, encoding="utf8")
    a, b, c = load_rows(root)
    w, p, ans = [tmp_path / name for name in ("w", "p", "a")]
    w.write_text(f"{a} S MATCH\n{b} I LINK", encoding="utf8")
    p.write_text(f"{a}.1 S\n{b}.1 I\n{c}.1 S", encoding="utf8")
    args = [root, "--budget", "2", "--policy", "mixed", "--reserve", "1",
            "--whole", w, "--parts", p, "--seed", "2"]
    ans.write_text(f"{a} S 1 -\n{b} I - 1", encoding="utf8")
    def snapshot():
        return {f: f.read_bytes() for f in tmp_path.rglob("*") if f.is_file()}
    before = snapshot()
    r = cli(tmp_path, *args, "--answers", ans, "--json")
    assert r.returncode == 0 and b"Bus" not in r.stdout
    result = json.loads(r.stdout)
    assert result["repairs"] == [c] and result["readings"][a]["passages"][0]["id"] == 1
    assert snapshot() == before
    ans.write_text(f"{c} S 1 -", encoding="utf8")
    assert cli(tmp_path, *args, "--answers", ans).returncode != 0
    w.write_text("stale S MATCH", encoding="utf8")
    r = cli(tmp_path, *args, "--prompt")
    assert r.returncode != 0 and not r.stdout


def test_website_presets_replay_with_the_cli_sampler():
    source = (ROOT / "community/shift.js").read_text(encoding="utf8")
    presets = json.loads(source.split("const SHIFT_DRAWS = ", 1)[1].split(";", 1)[0])
    comparison, _ = compare(*example_inputs()[:3])
    assert set(presets) == {"random", "splits", "mixed"}
    for policy, expected in presets.items():
        assert plan(comparison, 2, policy, 7, int(policy == "mixed"))["selected"] == expected
