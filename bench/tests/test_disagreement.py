"""Exercise blind queues, provenance and the local reviewer interface."""
import json
from pathlib import Path
import subprocess
import sys

import pytest

from scripts.check_coverage import load_rows
from scripts.claim_atoms import atomize
from scripts.disagreement import compare, disputed, make_prompt, passages, resolve
from scripts.triage_claims import demo


def row(c="Bus and rail are included.", q="Bus is included. Rail is covered."):
    return c, q, atomize(c)


ROWS = {"K": row()}
WHOLE = "K S MATCH"
PARTS = "K.1 S\nK.2 I"


def test_demo_routes():
    result = demo()
    assert result["complete"]
    assert result["review_keys"] == ["K2", "K3", "K4"]
    assert [v["label"] for v in result["rows"].values()] == ["S", "I", "S", "C"]
    assert result["rows"]["K1"]["passages"] == []


@pytest.mark.parametrize("text", [
    "🎫 欢迎。第二段！\r\n  第三段？", "It costs $9.50. It costs $9.50.",
    "　A single line without a final stop  ", "First.\n\nSecond! “OK?”\r\n", "甲。甲。"
])
def test_passages_original_coordinates(text):
    parts = passages(text)
    cursor = 0
    for i, item in enumerate(parts, 1):
        assert item["id"] == i
        assert cursor <= item["start"] < item["end"]
        assert item["text"] == text[item["start"]:item["end"]]
        assert not text[cursor:item["start"]].strip()
        cursor = item["end"]
    assert not text[cursor:].strip()


@pytest.mark.parametrize("d,a,route", [
    ("S MATCH", "S", "agree"), ("I LINK", "I", "agree"), ("C TIME", "C", "agree"),
    ("I SCOPE", "C", "reason_split"), ("C NUMBER", "I", "reason_split"),
    ("S MATCH", "C", "support_split"), ("I OTHER", "S", "support_split"),
    ("S MATCH", "I", "support_split"), ("C SCOPE", "S", "support_split"),
])
def test_compare_route_matrix(d, a, route):
    results, bad = compare(ROWS, "K " + d, "K.2 " + a + "\nK.1 S")
    assert not any(bad.values())
    assert results["K"]["route"] == route
    assert bool(disputed(ROWS, results)) == (route != "agree")


def test_no_prior_votes_in_prompts_or_unrelated_claims():
    rows = {**ROWS, "Z": row("Private wording.", "Unrelated example.")}
    whole, parts = WHOLE + "\nZ I OTHER", PARTS + "\nZ.1 I"
    comp, _ = compare(rows, whole, parts)
    selected = disputed(rows, comp)
    assert list(selected) == ["K"]
    out = make_prompt(selected, "review")
    key, claim, snippets, spans = json.loads(out.splitlines()[-1])
    assert key == "K" and claim == ROWS["K"][0]
    assert snippets == [[1, "Bus is included."], [2, "Rail is covered."]]
    assert spans[1][0] == 2 and len(spans) == 2
    for private in (WHOLE, "K.2 I", "Unrelated", "Private wording"):
        assert private not in out
    assert len(json.loads(make_prompt(ROWS, "whole").splitlines()[-1])) == 3
    assert len(json.loads(make_prompt(ROWS, "parts").splitlines()[-1])) == 4


@pytest.mark.parametrize("d,a", [
    ("", PARTS), (WHOLE + "\n" + WHOLE, PARTS), ("K S SCOPE", PARTS),
    ("K I MATCH", PARTS), ("K KILL", PARTS), ("K S MATCH\nbogus", PARTS),
    (WHOLE, "K.1 S"), (WHOLE, "K.1 S\nK.1 I"), (WHOLE, "K.01 S\nK.2 I"),
    (WHOLE, "K.2 S\nK.1 X"), (WHOLE, PARTS + "\nP.1 I"),
    (WHOLE, "K.1 S copied\nK.2 I"), (WHOLE, ""),
])
def test_repair_never_decides(d, a):
    result = resolve(ROWS, d, a, "K S 1 -")
    assert not result["complete"] and not result["review_keys"]
    assert result["rows"]["K"]["route"] == "repair"
    assert result["rows"]["K"]["label"] == "X"


@pytest.mark.parametrize("text", [
    "K S 3 -", "K S 1,1 -", "K S - -", "K S 0 -", "K S 01 -", "K S 1,2 1",
    "K C 1 -", "K C 4 1", "K I - 3", "K I 2 1", "K I - 0", "K U - 1", "",
    "K S 1 -\nK I - 1", "K S 1 -\nZ S 1 -", "K S 1 - extra",
])
def test_review_requires_correct_type_and_real_local_ids(text):
    out = resolve(ROWS, WHOLE, PARTS, text)
    assert not out["complete"] and out["rows"]["K"]["label"] == "X"


def test_unreviewed_is_not_a_rejection_and_agreements_are_not_overridden():
    result = resolve(ROWS, WHOLE, PARTS)
    assert not result["complete"] and result["rows"]["K"]["label"] == "pending"
    result = resolve(ROWS, WHOLE, "K.1 S\nK.2 S", "K I - 1")
    assert result["rows"]["K"]["label"] == "S"
    assert not result["complete"] and result["invalid_lines"]["review"] == [1]


def test_chinese_spans_and_repeated_evidence():
    claim = "东门和西门都开放。"
    evidence = "东门开放。东门开放。西门仍关闭。"
    result = resolve({"K": row(claim, evidence)}, WHOLE, PARTS, "K C 3 2")
    assert result["complete"]
    reviewed = result["rows"]["K"]
    span, gap = reviewed["passages"][0], reviewed["gap"]
    assert evidence[span["start"]:span["end"]] == "西门仍关闭。"
    assert claim[gap["start"]:gap["end"]] == "和西门都开放。"
    assert "开放" not in str(result)


def test_saved_run_cli(tmp_path):
    root = tmp_path / "saved"
    for folder in ("tracks", "verdicts"):
        (root / folder).mkdir(parents=True)
    brief = "# Brief — Tickets\nDate: 2026-12-20\n"
    for n, verdict in enumerate(["KEEP | — | found | —", "FIX | — | found | Bus is free.",
                                 "KILL | not-supported | gap | —"], 1):
        name = f"0{n}-desk.md"
        brief += f"tracks/{name}\n"
        (root / "tracks" / name).write_text(
            f'## Claims\n[T{n}-01] Bus and rail are free. — Source: Desk | https://example.org/desk | '
            'accessed 2026-12-20 | quote: "Only bus is free."\n', encoding="utf8")
        (root / "verdicts" / name).write_text(f"| T{n}-01 | {verdict} |\n", encoding="utf8")
    (root / "brief.md").write_text(brief, encoding="utf8")
    keys = list(load_rows(root))
    assert len(keys) == 2
    k, m = keys
    def cli(*options):
        script = Path(__file__).parents[2] / "scripts/triage_claims.py"
        return subprocess.run([sys.executable, "-B", "-I", "-S", "-X", "utf8", str(script),
                               root, *options], cwd=tmp_path, capture_output=True, timeout=30)
    def snapshot():
        return [(p.name, p.read_bytes()) for p in sorted(root.rglob("*")) if p.is_file()]
    before = snapshot()
    whole, parts, review = [tmp_path / f"{n}.txt" for n in range(3)]
    opts = ["--whole", whole, "--parts", parts]
    whole.write_text(f"{k} S MATCH\n{m} S MATCH", encoding="utf8")
    parts.write_text(f"{k}.1 S\n{k}.2 I\n{m}.1 S", encoding="utf8")
    review.write_text(f"{k} I - 2", encoding="utf8")
    initial = cli("--prompt", "whole")
    assert initial.returncode == 0 and b"Bus is free." in initial.stdout
    assert b"T3-01" not in initial.stdout
    prompt = cli(*opts, "--prompt", "review")
    assert prompt.returncode == 0 and k.encode() in prompt.stdout and m.encode() not in prompt.stdout
    result = cli(*opts, "--review", review, "--json")
    assert result.returncode == 0 and json.loads(result.stdout)["rows"][k]["label"] == "I"
    assert b"Bus" not in result.stdout
    whole.write_text(f"{k} I SCOPE\n{m} S MATCH", encoding="utf8")
    skip = cli(*opts, "--prompt", "review")
    assert skip.returncode == 0 and not skip.stdout
    assert before == snapshot()
    p = root / "verdicts/02-desk.md"
    p.write_text(p.read_text(encoding="utf8").replace("Bus is", "Rail is"), encoding="utf8")
    assert cli(*opts, "--json").returncode == 1


def test_repair_hints_for_missing_row_and_wrong_reference_namespace():
    from scripts.triage_claims import repair_hints
    rows = {"K": row(), "Z": row("Entry is free.", "Only students enter free.")}
    out = resolve(rows, WHOLE, PARTS + "\nZ.1 S", "K S 1,2,3 -")
    assert out["review_keys"] == ["K"]
    assert repair_hints(rows, out) == [
        {"key": "K", "stages": ["review"], "passage_count": 2, "part_count": 2},
        {"key": "Z", "stages": ["whole"]},
    ]
    assert not out["complete"]


def test_one_passage_cannot_be_cited_by_three_part_ids():
    from scripts.triage_claims import repair_hints
    rows = {"E": row("甲、乙和丙可以入场。", "只有甲可以入场。")}
    out = resolve(rows, "E S MATCH", "E.1 S\nE.2 I\nE.3 I", "E S 1,2,3 -")
    assert repair_hints(rows, out) == [
        {"key": "E", "stages": ["review"], "passage_count": 1, "part_count": 3}
    ]
