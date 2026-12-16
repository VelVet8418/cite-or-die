"""Post-hoc descriptive analysis of published DeepFact scores.

Not part of the pre-registered protocol. It selects nothing and changes no
reported primary number: it re-reads the committed `score_*.json` confusion
matrices and derives descriptive statistics that the binary metric hides.

python -m bench.deepfact.analyze
"""
from __future__ import annotations

import json
import math
from pathlib import Path


def wilson(k: int, n: int, z: float = 1.96) -> tuple[float, float]:
    """95% Wilson interval — honest at the small counts these rates produce."""
    if n == 0:
        return (0.0, 0.0)
    p, d = k / n, 1 + z * z / n
    c = p + z * z / (2 * n)
    m = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n))
    return ((c - m) / d, (c + m) / d)


def pearson(xs: list[float], ys: list[float]) -> float | None:
    n = len(xs)
    if n < 3:
        return None
    mx, my = sum(xs) / n, sum(ys) / n
    den = math.sqrt(sum((a - mx) ** 2 for a in xs) * sum((b - my) ** 2 for b in ys))
    return (sum((a - mx) * (b - my) for a, b in zip(xs, ys)) / den) if den else None

RESULTS = Path(__file__).resolve().parent.parent / "results" / "deepfact"
LABELS = ("supported", "contradictory", "inconclusive")
PRED = (*LABELS, "NONE")

# (config, score file, human-readable label)
RUNS = [
    ("B1", "score_stage1.json", "GLM-5.4 · 联网"),
    ("B2", "score_stage1.json", "GLM-5.3 · 联网"),
    ("B3", "score_stage1.json", "GLM-5.3-Flash · 联网"),
    ("B4", "score_stage1.json", "海外旗舰模型 · 联网"),
    ("B5", "score_stage1.json", "GLM-5.4 · 闭卷"),
    ("B3", "score_all.json", "GLM-5.3-Flash · 联网 · 全量"),
]


def derive(conf: dict) -> dict:
    """Everything below follows from the published 3-way confusion matrix."""
    n = sum(conf[g][p] for g in LABELS for p in PRED)
    gold = {g: sum(conf[g][p] for p in PRED) for g in LABELS}
    pred = {p: sum(conf[g][p] for g in LABELS) for p in PRED}

    # 1. 弃权使用率：模型说「无法确认」的次数 vs 真实占比
    abstain_used = pred["inconclusive"] / n
    abstain_true = gold["inconclusive"] / n

    # 2. 危险错误：真·矛盾或真·证据不足，却被判成「支持」
    #    这是本项目唯一真正在意的错误方向——声称有据，实际无据。
    danger = conf["contradictory"]["supported"] + conf["inconclusive"]["supported"]

    # 3. 二元指标的盲区：三分类判错、但二元合并后仍算对的条目
    #    （真矛盾判成无法确认、真无法确认判成矛盾，都落在这里）
    blind = sum(conf[g][p] for g in ("contradictory", "inconclusive")
                for p in ("contradictory", "inconclusive") if p != g)

    recall = {g: (conf[g][g] / gold[g] if gold[g] else None) for g in LABELS}
    return {
        "n": n,
        "gold": gold,
        "pred": {k: pred[k] for k in PRED},
        "recall_3way": recall,
        "abstain_used_rate": abstain_used,
        "abstain_true_rate": abstain_true,
        "abstain_underuse_x": (abstain_true / abstain_used) if abstain_used else None,
        "danger_n": danger,
        "danger_rate": danger / n,
        "binary_blindspot_n": blind,
        "binary_blindspot_rate": blind / n,
    }


def main() -> None:
    rows = []
    for cfg, fn, label in RUNS:
        p = RESULTS / cfg / fn
        if not p.exists():
            continue
        s = json.loads(p.read_text(encoding="utf-8"))
        d = derive(s["confusion_3way"])
        d.update(cfg=cfg, stage="all" if fn.endswith("all.json") else "stage1",
                 label=label, acc_binary=s["acc_binary"], macro_f1_3way=s["macro_f1_3way"])
        rows.append(d)

    pct = lambda x: "—" if x is None else f"{x * 100:.1f}%"
    out = ["# 事后描述性分析：二元指标盖住了什么", "",
           "> 不属于预注册协议。它不筛选、不改动任何已公布的主指标，只是把已提交的",
           "> 三分类混淆矩阵换个口径重新读一遍。所有数字都可由 `score_*.json` 复算。", "",
           "## 1. 弃权标签的使用率", "",
           "「无法确认」是这套方法唯一的认怂出口。用得太少 = 不敢说不知道；用得太多 = 不敢下判断。", "",
           "| 配置 | 阶段 | 二元准确率 | 三分类 macro-F1 | 说「无法确认」 | 真实占比 | 偏差 |",
           "|---|---|---|---|---|---|---|"]
    for r in rows:
        x = r["abstain_underuse_x"]
        bias = "—" if x is None else (f"少用 {x:.1f}×" if x > 1.05 else (f"多用 {1 / x:.1f}×" if x < 0.95 else "基本持平"))
        out.append(f'| {r["cfg"]} {r["label"]} | {r["stage"]} | {pct(r["acc_binary"])} | '
                   f'{r["macro_f1_3way"]:.3f} | {pct(r["abstain_used_rate"])} | '
                   f'{pct(r["abstain_true_rate"])} | **{bias}** |')

    out += ["", "## 2. 危险错误率", "",
            "真·矛盾或真·证据不足，却被判成「支持」——**声称有据，实际无据**。",
            "这是本项目唯一真正在意的错误方向，而二元指标里它只是普通的一次判错。", "",
            "| 配置 | 阶段 | 危险错误 | 占比 | 95% CI |", "|---|---|---|---|---|"]
    for r in rows:
        lo, hi = wilson(r["danger_n"], r["n"])
        out.append(f'| {r["cfg"]} {r["label"]} | {r["stage"]} | {r["danger_n"]} / {r["n"]} '
                   f'| **{pct(r["danger_rate"])}** | {pct(lo)} – {pct(hi)} |')

    out += ["", "## 3. 二元指标的盲区", "",
            "二元口径把「矛盾」和「无法确认」合并成同一类。于是把真·矛盾判成「无法确认」、",
            "或把真·证据不足判成「矛盾」，**三分类是错的，二元仍然算对**。", "",
            "| 配置 | 阶段 | 被二元口径放过的判错 | 占比 |", "|---|---|---|---|"]
    for r in rows:
        out.append(f'| {r["cfg"]} {r["label"]} | {r["stage"]} | {r["binary_blindspot_n"]} / {r["n"]} '
                   f'| **{pct(r["binary_blindspot_rate"])}** |')

    out += ["", "## 4. 三分类逐类召回", "", "| 配置 | 阶段 | 支持 | 矛盾 | 证据不足 |", "|---|---|---|---|---|"]
    for r in rows:
        rc = r["recall_3way"]
        out.append(f'| {r["cfg"]} {r["label"]} | {r["stage"]} | {pct(rc["supported"])} '
                   f'| {pct(rc["contradictory"])} | **{pct(rc["inconclusive"])}** |')

    s1 = [r for r in rows if r["stage"] == "stage1"]
    r_acc = pearson([r["abstain_used_rate"] for r in s1], [r["acc_binary"] for r in s1])
    r_dng = pearson([r["abstain_used_rate"] for r in s1], [r["danger_rate"] for r in s1])
    out += ["", "## 5. 弃权率与两个指标的关系（Stage 1，n=5 个配置）", "",
            f"- 弃权率 vs **二元准确率**：Pearson r = **{r_acc:+.2f}**",
            f"- 弃权率 vs **危险错误率**：Pearson r = **{r_dng:+.2f}**", "",
            "**这组数字说明什么：** 越敢说「无法确认」的配置，二元准确率越低。",
            "机制是明摆着的——把一条真·支持判成「无法确认」，二元口径直接算错。",
            "**也就是说，这个主指标在奖励「不认怂」。** 这是古德哈特定律在我自己的基准上的直接证据：",
            "Stage 1 的二元冠军 B3，恰好是五个配置里最不肯弃权的那个（4.0%，真实占比 13.3%）。", "",
            "**这组数字不能说明什么：** 弃权率和危险错误率只是中等负相关，",
            "五个配置的危险错误率置信区间互相重叠，**B1 还是明确的反例**",
            "（弃权只有 6.7%，危险错误率却只有 4.0%，和最保守的 B5 没有显著差别）。",
            "所以不能把它讲成一条干净的「调高弃权就更安全」的旋钮曲线——",
            "弃权率解释得了二元准确率，解释不了安全性。", ""]

    (RESULTS / "ANALYSIS.md").write_text("\n".join(out) + "\n", encoding="utf-8", newline="\n")
    summary = {"runs": rows, "corr_abstain_vs_acc_binary": r_acc, "corr_abstain_vs_danger": r_dng}
    (RESULTS / "ANALYSIS.json").write_text(json.dumps(summary, indent=1, ensure_ascii=False),
                                           encoding="utf-8", newline="\n")
    print(f"wrote {RESULTS / 'ANALYSIS.md'}  ({len(rows)} runs)")
    for r in rows:
        print(f'  {r["cfg"]:3} {r["stage"]:7} danger={r["danger_rate"] * 100:5.1f}%  '
              f'blind={r["binary_blindspot_rate"] * 100:5.1f}%  '
              f'abstain={r["abstain_used_rate"] * 100:5.1f}% (true {r["abstain_true_rate"] * 100:.1f}%)')


if __name__ == "__main__":
    main()
