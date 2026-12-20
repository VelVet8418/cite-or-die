"""Evidence-aware work scheduling. No lane decides a verdict."""
from __future__ import annotations

import re
from collections import Counter
from decimal import Decimal

NUMBER = re.compile(
    r"(?<![A-Za-z0-9])([+\-−]?)\s*([$£€¥]?)"
    r"(\d{1,3}(?:,\d{3})+|\d+)(\.\d+)?"
    r"\s*(%|％|‰|万人次|人次|万亿|百万|公里|千米|分钟|小时|天|个月|万元|亿元|美元|元|万|亿|吨|人|米"
    r"|(?:million|billion|trillion|percent|km|kg|miles?|minutes?|hours?|days?|meters?|years?)\b)?",
    re.I,
)
CITATION = re.compile(r"\[\s*\d+(?:[,\s–-]+\d+)*\s*\]")
DATE = re.compile(
    r"\b(?:19|20)\d{2}\b|(?:19|20)\d{2}年|\d{1,2}月\d{1,2}日|生效|截至|截止|自.*?起|更新于"
    r"|\b(?:as of|effective|since|starting|deadline|expires?|updated|before|after|until)\b", re.I,
)
SIGNALS = {
    "scope": r"\b(?:all|any|only|each|every|always|everyone|exclusively|most|must|at least|up to|exactly|first|last|largest|best)\b|全部|所有|均可|全市|全国|唯一|必须|仅限|至少|最多|每个|一律|首次|最大|主要",
    "causal": r"\b(?:because|causes?|caused|leads? to|led to|due to|result(?:s|ed)? (?:in|from)|driven by|attributed to|responsible for|therefore|thanks to)\b|造成|导致|归因|由于|因为|促使|因此|带来|使得|源于",
    "comparison": r"\b(?:than|more|less|higher|lower|fewer|compared|increased?|decreased?|rose|fell|double[ds]?|decline[ds]?)\b|翻倍|增长|下降|同比|高于|低于|超过|增加|减少|相比",
    "negation": r"\b(?:cannot|not|never|none|no|without|prohibited|neither|except)\b|n['’]t\b|不含|禁止|不能|不得|并非|没有|未曾|从未|无需|不再|尚未",
    "condition": r"\b(?:unless|provided that|subject to|eligible|exempt|if required)\b|除非|前提|符合条件|适用于|限于|例外|方可",
}
PATTERNS = {name: re.compile(pattern, re.I) for name, pattern in SIGNALS.items()}


def quantities(text):
    result = Counter()
    for sign, currency, digits, fraction, unit in NUMBER.findall(CITATION.sub("", text)):
        value = Decimal(sign.replace("−", "-") + digits.replace(",", "") + fraction)
        unit = unit.lower().replace("％", "%").replace("percent", "%")
        result[value, currency, unit] += 1
    return result


def route(claim: str, quote: str, location: dict) -> dict:
    if not isinstance(claim, str) or not claim.strip() or not isinstance(quote, str) or not quote.strip():
        return {"lane": "manual", "reasons": ["empty_input"]}
    status = location.get("status") if isinstance(location, dict) else None
    if status not in ("exact", "normalized"):
        return {"lane": "manual", "reasons": ["quote_" + str(status or "invalid")]}
    reasons = []
    if quantities(claim) - quantities(quote):
        reasons.append("quantity_or_unit")
    if DATE.search(claim):
        reasons.append("date_or_event")
    for name, pattern in PATTERNS.items():
        if pattern.search(claim) or (name in ("condition", "negation", "scope") and pattern.search(quote)):
            reasons.append(name)
    if len(claim) > 280 or len(quote) > 1100:
        reasons.append("long_context")
    return {"lane": "deep" if reasons else "fast", "reasons": reasons}
