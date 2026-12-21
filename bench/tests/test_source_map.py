"""Offline unit tests using invented addresses and a miniature three-track report."""
from itertools import combinations
import json
from pathlib import Path
import subprocess
import sys

import pytest
from scripts import source_map as sm
from scripts.compile_ledger import prepare

ROOT = Path(__file__).resolve().parents[2]


def cli(cwd, *args):
    return subprocess.run([sys.executable, "-I", "-B", "-S", "-X", "utf8",
                           ROOT / "scripts/source_map.py", *args],
                          cwd=cwd, capture_output=True, text=True, encoding="utf-8", timeout=15)


def test_page_identity():
    url = "https://NEWS.example.:9000/info?day=2#first"
    page, host = sm.identity(url)
    assert page == url.split("#")[0] and host == "news.example"
    assert sm.identity(page+"#second") == (page, host)
    assert sm.identity(page+"%23last")[0] != page
    assert sm.identity(page.replace("2", "3"))[0] != page
    assert sm.identity("http://news.example/info")[1] == host
    assert sm.identity("https://sub.news.example/info")[1] != host


@pytest.mark.parametrize("url", [None, "", "ftp://site.example/a", "https://", "http://bad host/",
                                 "https://x.example:bad/", "http://[broken", "https://x.example\\a/"])
def test_invalid_address_is_not_echoed(url):
    with pytest.raises(ValueError, match="review source address for T1-02") as caught:
        sm.make_map({4: ["T1-02"]}, {"T1-02": url})
    assert "example" not in str(caught.value)


@pytest.mark.parametrize("body", [{}, {5: []}, {0: ["T1-01"]}, {5: ["T1-02"]}, {True: ["T1-01"]},
                                  {2: ["T1-01"], 1: ["T1-01"]}, {1: ["T6-01"]}, {1: ["T1-1"]}])
def test_bad_structure(body):
    with pytest.raises(ValueError):
        sm.make_map(body, {cid: "https://a.example/a" for cid in ["T1-01", "T6-01", "T1-1"]})


def test_ordinal_ids_and_deduplication():
    m = sm.make_map({1: ["T1-01", "T1-01", "T1-02"], 3: ["T1-02"]},
                    {"T1-03": "unused", "T1-02": "https://a.example/#b", "T1-01": "https://a.example/#a"})
    assert m["sources"] == [["T1-01",1,1], ["T1-02",1,1]]
    assert m["lines"] == [[1, ["T1-01", "T1-02"]], [3, ["T1-02"]]]
    assert sm.report(m, "page", {1})["affected"] == dict(all=[1, 3], some=[], unaffected=0)


@pytest.mark.parametrize("unit,col", [("page", 1), ("host", 2)])
def test_all_demo_subsets(unit, col):
    data = sm.demo()
    assign = {r[0]:r[col] for r in data["sources"]}
    groups = {r["number"]:r for r in sm.report(data, unit)["groups"]}
    for n in range(1, len(groups)+1):
        for chosen in combinations(groups, n):
            evaluation = sm.report(data, unit, set(chosen))
            outcome = evaluation["affected"]
            full, partial = [], []
            for line, ids in data["lines"]:
                lost = [assign[cid] in chosen for cid in ids]
                if all(lost):
                    full.append(line)
                elif any(lost):
                    partial.append(line)
            assert outcome == dict(all=full, some=partial, unaffected=len(data["lines"])-len(full)-len(partial))
            expected = []
            for key in chosen:
                regained = [line for line, ids in data["lines"] if line in full and
                            any(assign[cid] == key for cid in ids)]
                if regained:
                    expected.append({"number": key, "lines": regained})
            expected.sort(key=lambda item: (-len(item["lines"]), item["number"]))
            assert evaluation["restore_one"] == expected
            if n == 1:
                assert groups[chosen[0]]["all"] == full and groups[chosen[0]]["some"] == partial


def test_browser_and_cli_share_invented_data():
    js = (ROOT / "community/switchboard.js").read_text(encoding="utf8")
    head = next(line for line in js.splitlines() if line.startswith("const EXAMPLE = "))
    assert json.loads(head.partition(" = ")[2].removesuffix(";")) == sm.demo()
    html = (ROOT / "community/switchboard.html").read_text(encoding="utf8")
    assert "connect-src 'none'" in html and "form-action 'none'" in html
    for term in ("fetch(", "localStorage", "innerHTML", "XMLHttpRequest", "sendBeacon"):
        assert term not in js


def test_loss_in_combination():
    info = sm.report(sm.demo(), "host", {1,2})
    assert info["affected"] == dict(all=[4, 7, 12, 15], some=[18], unaffected=1)
    assert 7 not in set().union(*(g["all"] for g in info["groups"]))


@pytest.mark.parametrize("args", [(), ("--demo","folder"), ("--demo","--remove","0"),
                                  ("--demo","--unit","host","--remove","4"), ("--demo","--out","bad.csv")])
def test_stops_without_writes(tmp_path, args):
    assert cli(tmp_path, *args).returncode
    assert not list(tmp_path.iterdir())


def test_private_browser_map(tmp_path):
    out = tmp_path / "入口 图.json"
    res = cli(tmp_path, "--demo", "--out", out, "--json", "--remove", "1", "3")
    assert res.returncode == 0 and json.loads(res.stdout) == sm.report(sm.demo(), "page", {1,3})
    original = out.read_bytes()
    assert json.loads(original) == sm.demo() and b"http" not in original
    assert cli(tmp_path, "--demo", "--out", out).returncode == 1
    assert out.read_bytes() == original and len(list(tmp_path.iterdir())) == 1


def test_completed_run(tmp_path):
    f = tmp_path / "final"
    (f / "tracks").mkdir(parents=True)
    (f / "verdicts").mkdir()
    brief = "# Brief — A local concert\nDate: 2026-10-15\n"
    for i in range(1,4):
        name = f"0{i}-event.md"
        brief += f"- tracks/{name}\n"
        source = f"https://hall.example/times?stage=evening#{i}"
        (f / "tracks" / name).write_text(
            f"## Claims\n[T{i}-01] Private line {i} — Source: Club | {source} | accessed 2026-10-15 | quote: Begins at noon.\n",
            encoding="utf-8")
        (f / "verdicts" / name).write_text(f"| T{i}-01 | KEEP | - | Begins at noon. | - |\n", encoding="utf-8")
    (f / "brief.md").write_text(brief, encoding="utf-8")
    _, ledger = prepare(f)
    assert ledger
    (f / "ledger.md").write_text(ledger, encoding="utf-8")
    report = f / "report.md"
    report.write_text("Body [T1-01][T1-01]\n## Still unknown\nT3-01\n## 说明\nT2-01\n## 信源\nT1-01\n"
                      "## What we killed\nT3-01\n", encoding="utf-8")
    before = {x:x.read_bytes() for x in f.rglob("*.md")}
    dest = tmp_path / "map.json"
    p = cli(tmp_path, f, "--out", dest)
    assert p.returncode == 0
    assert json.loads(dest.read_bytes()) == dict(format=sm.FORMAT, sources=[["T1-01",1,1],["T2-01",1,1]],
                                                lines=[[1,["T1-01"]],[5,["T2-01"]]])
    for term in ("Club", "hall.example", "evening", "noon", "Private", "T3-01"):
        assert term not in p.stdout + dest.read_text(encoding="utf8")
    assert all(k.read_bytes() == v for k,v in before.items())
    report.write_text("An unknown reference [T2-99]", encoding="utf-8")
    assert cli(tmp_path, f, "--out", "never.json").returncode != 0
    assert not (tmp_path / "never.json").exists()


def test_browser_limits():
    with pytest.raises(ValueError, match="10000"):
        sm.make_map({i+1:["T1-01"] for i in range(10001)}, {"T1-01":"https://a.example/"})
    ids = [f"T1-{k:02}" for k in range(6)]
    with pytest.raises(ValueError, match="50000"):
        sm.make_map({i+1:ids for i in range(10000)}, {k:"https://a.example/" for k in ids})
