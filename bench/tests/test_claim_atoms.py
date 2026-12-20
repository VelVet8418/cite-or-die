"""All original wording remains available to the reviewer."""
import re

import pytest

from scripts.claim_atoms import atomize


@pytest.mark.parametrize("text,count,kind", [
    ("The desk covers bus, rail and ferry.", 3, "joint"),
    ("Entry is free only if booked.", 2, "condition"),
    ("There are buses or trams.", 2, "alternative"),
    ("Costs fell because service stopped.", 2, "causal"),
    ("Supplies include tools such as pens and rulers.", 3, "example"),
    ("For example, A or B may occur.", 2, "alternative"),
    ("东门、西门和南门均开放。", 3, "joint"),
    ("价格上升，因此客流下降。", 2, "causal"),
    ("通票包含游船以及观光车。", 3, "example"),
    ("可申请退款，仅限已预约的游客。", 2, "condition"),
    ("收入上涨是因为游客增加。", 2, "causal"),
    ("🎫 票价可选人民币或者美元。  ", 2, "alternative"),
])
def test_review_spans(text, count, kind):
    parts = atomize(text)
    assert len(parts) == count
    assert kind in [part["kind"] for part in parts]
    end = 0
    for n, part in enumerate(parts, 1):
        assert part["id"] == n and part["start"] >= end
        assert part["text"] == text[part["start"]:part["end"]]
        assert not text[end:part["start"]].strip()
        end = part["end"]
    assert not text[end:].strip()
    assert re.sub(r"\s", "", "".join(r["text"] for r in parts)) == re.sub(r"\s", "", text)


@pytest.mark.parametrize("text", [
    "Entry costs $1,250.50.", "The trip takes between 10 and 20 minutes.",
    "The launch was June 4, 2026.", "Dr. Green reached the U.S. office.",
    "The exhibit is called “Rails and Roads”.", "票价为1，200元。",
    "《山和水》入选。", "参与人数达1,300人。", "两家公司合并。",
    "中华人民共和国和平发展。", "Opening time is 9 a.m.",
])
def test_do_not_split_protected_text(text):
    assert [p["text"] for p in atomize(text)] == [text]


@pytest.mark.parametrize("bad", [None, "", "  ", "—", {}, False])
def test_no_empty_obligations(bad):
    with pytest.raises(ValueError):
        atomize(bad)


@pytest.mark.parametrize("text,first", [
    ("However, the hall admits bus and rail passengers.", "However, the hall admits bus"),
    ("此外，参加者可选步行或骑车。", "此外，参加者可选步行"),
    ("例如，车票包括餐费和住宿费。", "例如，车票"),
    ("The bus (AB or CD) runs on Friday and Monday.", "The bus (AB or CD) runs on Friday"),
    ("The gallery opens, but generally, it closes at sunset.", "The gallery opens,"),
])
def test_detached_modifiers_stay_in_context(text, first):
    parts = atomize(text)
    assert parts[0]["text"] == first
    assert len(parts) == (3 if text.startswith("例如") else 2)
    if "generally" in text:
        assert parts[1]["text"] == "but generally, it closes at sunset."


@pytest.mark.parametrize("text", ["本次涉及交通补贴。", "天气温和且干燥。", "报告提及赛事。"])
def test_lexical_connectors(text):
    assert [p["text"] for p in atomize(text)] == [text]
