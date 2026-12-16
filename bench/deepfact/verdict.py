"""Grade the pre-registered B6 predictions against B3.

Written and committed **before B6 finished**, so the thresholds cannot be
adjusted to whatever the data turned out to be. Everything here is a
transcription of protocol amendment 4; nothing is decided at run time.

    python -m bench.deepfact.verdict
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

RESULTS = Path(__file__).resolve().parent.parent / "results" / "deepfact"
LABELS = ("supported", "contradictory", "inconclusive")

# --- amendment 4, verbatim -------------------------------------------------
H1_MIN_INCONCLUSIVE_RECALL = 0.30     # H1: rises to >= 30%
H2_BINARY_BAND = (0.76, 0.82)         # H2: binary accuracy falls into 76-82%
H4_MIN_MACRO_F1 = 0.600               # H4: 3-way macro-F1 rises above 0.600
MAX_BINARY_DROP_PTS = 6.0             # adoption: <= 6.0 points, B3's own CI width
# H3 (dangerous-error rate falls) and the H1/H3 adoption gate are below.


def danger(conf: dict) -> tuple[int, int]:
    """True contradictory or inconclusive, called SUPPORTED. (hits, n)"""
    n = sum(conf[g][p] for g in LABELS for p in conf[g])
    return conf["contradictory"]["supported"] + conf["inconclusive"]["supported"], n


def inconclusive_recall(conf: dict) -> float:
    got = sum(conf["inconclusive"][p] for p in conf["inconclusive"])
    return conf["inconclusive"]["inconclusive"] / got if got else 0.0


def mcnemar(a: list[int], b: list[int]) -> tuple[int, int, float]:
    """Exact two-sided McNemar on paired per-claim hits. Not part of the adoption
    rule — amendment 4 did not pre-register it. Reported as description only."""
    from math import comb

    n01 = sum(1 for x, y in zip(a, b) if x == 1 and y == 0)
    n10 = sum(1 for x, y in zip(a, b) if x == 0 and y == 1)
    n = n01 + n10
    if n == 0:
        return n01, n10, 1.0
    k = min(n01, n10)
    p = min(1.0, 2 * sum(comb(n, i) for i in range(k + 1)) / 2 ** n)
    return n01, n10, p


def grade(b3: dict, b6: dict) -> dict:
    """Pure: the four hypotheses and the adoption gate, from two score dicts."""
    d3, n3 = danger(b3["confusion_3way"])
    d6, n6 = danger(b6["confusion_3way"])
    r3, r6 = inconclusive_recall(b3["confusion_3way"]), inconclusive_recall(b6["confusion_3way"])
    drop_pts = (b3["acc_binary"] - b6["acc_binary"]) * 100
    h1 = r6 >= H1_MIN_INCONCLUSIVE_RECALL
    h2 = H2_BINARY_BAND[0] <= b6["acc_binary"] <= H2_BINARY_BAND[1]
    h3 = (d6 / n6) < (d3 / n3)
    h4 = b6["macro_f1_3way"] > H4_MIN_MACRO_F1
    return {"H1": h1, "H2": h2, "H3": h3, "H4": h4,
            "adopt": h1 and h3 and drop_pts <= MAX_BINARY_DROP_PTS,
            "r3": r3, "r6": r6, "d3": d3, "n3": n3, "d6": d6, "n6": n6,
            "drop_pts": drop_pts}


def load(cfg: str) -> dict:
    p = RESULTS / cfg / "score_all.json"
    if not p.exists():
        sys.exit(f"missing {p} — run `python -m bench.deepfact.score {cfg} --ids all` first")
    return json.loads(p.read_text(encoding="utf-8"))


def main() -> None:
    # The report is UTF-8 with ✅/❌ in it; a GBK console would crash on the echo
    # *after* both result files are already written. Never let the display kill it.
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except (AttributeError, OSError):
        pass
    b3, b6 = load("B3"), load("B6")
    g = grade(b3, b6)
    d3, n3, d6, n6 = g["d3"], g["n3"], g["d6"], g["n6"]
    r3, r6, drop_pts = g["r3"], g["r6"], g["drop_pts"]
    h1, h2, h3, h4, adopt = g["H1"], g["H2"], g["H3"], g["H4"], g["adopt"]

    m = "—"
    try:                                        # paired test needs both record sets
        from bench.deepfact.data import load as load_claims
        from bench.deepfact.run import resolve_ids
        from bench.deepfact.score import _bin, _pred, records_in

        claims, _ = load_claims()
        gold = {c["uid"]: c["human_verdict"] for c in claims}
        ids = resolve_ids("all")
        hits = {}
        for cfg in ("B3", "B6"):
            by = {r["uid"]: r for r in records_in(RESULTS / cfg)}
            hits[cfg] = [int(_bin(_pred(by.get(u))) == _bin(gold[u])) for u in ids]
        n01, n10, p = mcnemar(hits["B3"], hits["B6"])
        m = f"B3 对 B6 错 {n01} 条，B6 对 B3 错 {n10} 条，精确 McNemar p = {p:.4g}"
    except Exception as e:                      # never let the extra test block the verdict
        m = f"（配对检验跳过：{e}）"

    tick = lambda ok: "✅ 成立" if ok else "❌ 不成立"
    pct = lambda x: f"{x * 100:.1f}%"
    out = [
        "# B6 验收：对照预注册的四条预测", "",
        "> 判定阈值全部来自协议修正案 4，并在 B6 跑完之前就已提交。",
        "> 本文件由 `python -m bench.deepfact.verdict` 生成，不含任何事后调整。", "",
        "| 预测 | 阈值 | B3 基线 | B6 实测 | 结果 |", "|---|---|---|---|---|",
        f'| **H1** 「证据不足」类召回 | ≥ {pct(H1_MIN_INCONCLUSIVE_RECALL)} | {pct(r3)} | **{pct(r6)}** | {tick(h1)} |',
        f'| **H2** 二元准确率落入区间 | {pct(H2_BINARY_BAND[0])}–{pct(H2_BINARY_BAND[1])} | {pct(b3["acc_binary"])} | **{pct(b6["acc_binary"])}** | {tick(h2)} |',
        f'| **H3** 危险错误率下降 | < {pct(d3 / n3)} | {d3}/{n3} = {pct(d3 / n3)} | **{d6}/{n6} = {pct(d6 / n6)}** | {tick(h3)} |',
        f'| **H4** 三分类 macro-F1 | > {H4_MIN_MACRO_F1:.3f} | {b3["macro_f1_3way"]:.3f} | **{b6["macro_f1_3way"]:.3f}** | {tick(h4)} |',
        "", "## 采纳判定", "",
        f"规则（修正案 4）：**H1 与 H3 同时成立，且二元准确率下降不超过 {MAX_BINARY_DROP_PTS} 点**"
        f"（B3 自身 95% CI 的宽度）。", "",
        f"- H1：{tick(h1)}",
        f"- H3：{tick(h3)}",
        f"- 二元准确率：**{pct(b3['acc_binary'])} → {pct(b6['acc_binary'])}**，"
        f"{'下降' if drop_pts >= 0 else '上升'} {abs(drop_pts):.1f} 点，"
        f"门槛 ≤ {MAX_BINARY_DROP_PTS} 点 → {tick(drop_pts <= MAX_BINARY_DROP_PTS)}", "",
        f"### 结论：{'**采纳** —— 该规则成为插件 fact-checker 的默认提示词' if adopt else '**不采纳** —— 保持现有默认提示词'}",
        "",
        "无论采纳与否，B6 的全部记录与分数都照常公布。" if not adopt else
        "采纳后，原提示词与本次对照一并保留在仓库中。", "",
        "## 附：配对比较（非预注册，仅作描述）", "",
        f"- {m}", "",
        f"- 协议失败计数：超时 {b6['n_timeout']}、失败 {b6['n_failed']}、"
        f"污染 {b6['n_contaminated']}、回退 {b6['n_fallback']}", "",
    ]
    (RESULTS / "B6" / "VERDICT.md").write_text("\n".join(out), encoding="utf-8", newline="\n")
    json.dump({"H1": h1, "H2": h2, "H3": h3, "H4": h4, "adopt": adopt,
               "b6_inconclusive_recall": r6, "b3_inconclusive_recall": r3,
               "b6_danger": [d6, n6], "b3_danger": [d3, n3],
               "binary_drop_pts": drop_pts, "mcnemar": m},
              open(RESULTS / "B6" / "VERDICT.json", "w", encoding="utf-8"),
              indent=1, ensure_ascii=False)
    print("\n".join(out[:14]))
    print(f"\n→ {RESULTS / 'B6' / 'VERDICT.md'}")


if __name__ == "__main__":
    main()
