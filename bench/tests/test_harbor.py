"""Offline regression for an invented report. No live retrieval or model use."""
from itertools import combinations
import json
from pathlib import Path
import shutil
import subprocess
import sys

import pytest

from scripts import check_coverage, check_run, compile_ledger, source_map, verify_sources

ROOT = Path(__file__).resolve().parents[2]
RUN = ROOT / "examples" / "harbor-night"
SCRIPT = ROOT / "scripts" / "source_map.py"


def cli(tmp, *args):
    return subprocess.run([sys.executable, "-I", "-B", "-S", "-X", "utf8", SCRIPT, *args],
                          cwd=tmp, capture_output=True, encoding="utf-8", timeout=30)


def test_rebuild_ledger_without_generated_files(tmp_path):
    for name in ("tracks", "verdicts"):
        shutil.copytree(RUN / name, tmp_path / name)
    for name in ("brief.md", "pages.json", "coverage.txt"):
        shutil.copyfile(RUN / name, tmp_path / name)
    _, output = compile_ledger.prepare(tmp_path)
    assert output and output == (RUN / "ledger.md").read_text("utf-8")
    tasks = check_coverage.load_rows(tmp_path)
    audit = check_coverage.evaluate(tasks, (tmp_path / "coverage.txt").read_text("utf-8"))
    assert len(tasks) == 8 and sum(len(t[2]) for t in tasks.values()) == 12 and audit["complete"]


def test_all_quotes_present_but_one_fix_and_one_removal():
    _, claims, ledger = check_run._checked(RUN, None)
    archived = verify_sources.local_sources(RUN.resolve())
    assert len(claims) == 9
    assert all(archived.inspect(k, row)["count"] == 1 for k, row in claims.items())
    assert ledger["T1-02"].verdict == "FIX"
    assert ledger["T3-03"].verdict == "KILL"
    data = source_map.read_run(RUN)
    assert not any(k == "T3-03" for k, *_ in data["sources"])
    assert [n for n, _ in data["lines"]] == [4, 7, 9, 12, 15, 18]


def test_web_quotes_and_final_wording_are_bound_to_the_example():
    js = (ROOT / "community/switchboard.js").read_text("utf-8")
    excerpts = json.loads(js.split("const CLIPPINGS = ", 1)[1].split(";", 1)[0])
    titles = json.loads(js.split("const headlines = ", 1)[1].split(";", 1)[0])
    _, claims, _ = check_run._checked(RUN, None)
    assert set(excerpts) == set(claims) - {"T3-03"}
    for cid, (name, excerpt) in excerpts.items():
        assert excerpt == claims[cid].quote and name in claims[cid].source
    lines = (RUN / "report.md").read_text("utf-8").splitlines()
    expected = [lines[n-1].split(" [T", 1)[0] for n, _ in source_map.demo()["lines"]]
    assert titles == expected


@pytest.mark.parametrize("unit,col", [("host", 2), ("page", 1)])
def test_every_line_and_switch_setting(unit, col):
    data = source_map.demo()
    groups = {row[0]: row[col] for row in data["sources"]}
    choices = sorted(set(groups.values()))
    for size in range(len(choices) + 1):
        for drop in combinations(choices, size):
            for line, ids in data["lines"]:
                result = source_map.trace_line(data, line, unit, set(drop))
                assert result == dict(line=line, unit=unit, removed=list(drop),
                                     refs=[dict(id=k, group=groups[k], available=groups[k] not in drop)
                                           for k in ids])


@pytest.mark.parametrize("args", [
    ("--line", "1"), ("--line", "22"), ("--line", "0"), ("--line", "-1"),
    ("--excerpts",), ("--against", "missing.json"), ("--line", "7", "--against", "missing.json"),
    ("--line", "7", "--excerpts", "--json"), ("--line", "7", "--out", "partial.json"),
    ("--line", "4", "--remove", "8"), ("--line", "7", "--unit", "host", "--remove", "4"),
])
def test_invalid_switches_leave_nothing(tmp_path, args):
    p = cli(tmp_path, "--demo", *args)
    assert p.returncode and not p.stdout and not list(tmp_path.iterdir())
    assert "Traceback" not in p.stderr


def test_prints_only_remaining_quotes_by_request(tmp_path):
    command = ["--demo", "--unit", "host", "--line", "18", "--remove", "1", "2"]
    _, claims, _ = check_run._checked(RUN, None)
    for flag in ([], ["--json"], ["--excerpts"]):
        p = cli(tmp_path, *command, *flag)
        assert p.returncode == 0 and not p.stderr
        for cid, entry in claims.items():
            assert (entry.quote in p.stdout) == (cid == "T3-02" and flag == ["--excerpts"])
            assert entry.url not in p.stdout
        if flag == ["--json"]:
            assert json.loads(p.stdout) == source_map.trace_line(source_map.demo(), 18, "host", {1, 2})
        if not flag:
            assert "tracks/" not in p.stdout and "ledger.md" not in p.stdout
    p = cli(tmp_path, "--demo", "--line", "7", "--remove", "2", "3", "--excerpts")
    assert p.returncode == 0 and "Quote:" not in p.stdout and p.stdout.count("disconnected") == 2


def test_require_export_and_stop_if_row_shifted(tmp_path):
    dst = tmp_path / "report"
    shutil.copytree(RUN, dst)
    export = tmp_path / "check map.json"
    assert cli(tmp_path, dst, "--out", export).returncode == 0
    args = [dst, "--line", "7", "--against", export, "--excerpts"]
    assert "Quote:" in cli(tmp_path, *args).stdout
    report = dst / "report.md"
    report.write_text("\n" + report.read_text("utf-8"), encoding="utf-8")
    p = cli(tmp_path, *args)
    assert p.returncode and "different map" in p.stderr and not p.stdout
    assert export.read_bytes() == source_map.encode_map(source_map.demo())


@pytest.mark.parametrize("bad", [b"{}", b"\xff", b"oversize", b"bool", b"extra"])
def test_reject_edited_exports_before_excerpts(tmp_path, bad):
    path = tmp_path / "test.json"
    data = source_map.demo()
    raw = source_map.encode_map(data)
    if bad == b"oversize":
        bad = b" " * (source_map.MAX_BYTES + 1)
    elif bad == b"bool":
        bad = raw.replace(b",1,1", b",true,1", 1)
    elif bad == b"extra":
        bad = raw + b" "
    assert bad != raw
    path.write_bytes(bad)
    with pytest.raises(ValueError):
        source_map.require_map(data, path)
