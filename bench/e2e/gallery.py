"""Bench A case gallery: copy the pre-chosen A3 newsroom runs to examples/ unedited (after scrubbing local paths and
presigned URLs) with a README of facts recounted from each ledger.

python -m bench.e2e.gallery [--examples DIR]
"""
from __future__ import annotations

import argparse
import json
import re
from pathlib import Path

from bench.lib.scrub import scrub  # one definition, shared with `python -m bench.lib.scrub`

from bench.e2e.questions import GALLERY


def ledger_header_and_rows(ledger: str) -> dict[str, int]:
    """Recount the verdict rows (never trust the header)."""
    c = {"claims": 0, "keep": 0, "fix": 0, "kill": 0}
    for line in ledger.splitlines():
        cells = [x.strip() for x in line.strip().strip("|").split("|")]
        if len(cells) >= 3 and re.fullmatch(r"T\d+-\d+", cells[0]) and cells[2] in ("KEEP", "FIX", "KILL"):
            c["claims"] += 1
            c[cells[2].lower()] += 1
    return c


def _rows(ledger: str, verdict: str, k: int = 3) -> list[str]:
    out = []
    for line in ledger.splitlines():
        cells = [x.strip() for x in line.strip().strip("|").split("|")]
        if len(cells) >= 4 and cells[2] == verdict:
            out.append(f"- **{verdict}** `{cells[0]}` — {cells[1]} — *{cells[3]}*")
    return out[:k]


def _graded_run(case: Path, runs: list[Path]) -> Path:
    """A retry can leave multiple directories. Pair the ledger with the graded answer."""
    final = case / "report.md"
    candidates = [p for p in runs if (p / "ledger.md").is_file()]
    if final.exists():
        text = final.read_text(encoding="utf-8").strip()
        matched = [p for p in candidates if (p / "report.md").is_file()
                   and (p / "report.md").read_text(encoding="utf-8").strip() == text]
        if len(matched) == 1:
            return matched[0]
        # The editor can return its report as text. Only one ledger can be paired safely.
        if len(candidates) == 1 and not (candidates[0] / "report.md").exists() and text:
            return candidates[0]
    elif len(candidates) == 1 and (candidates[0] / "report.md").is_file():
        return candidates[0]
    raise ValueError(f"{case.name}: no unique newsroom run matches the graded report")


def _write_copy(src: Path, dst: Path) -> None:
    if src.is_symlink():
        raise ValueError(f"Unexpected link in gallery input: {src.name}")
    dst.parent.mkdir(parents=True, exist_ok=True)
    dst.write_text(scrub(src.read_text(encoding="utf-8")), encoding="utf-8", newline="\n")


def _copy_scrubbed(src: Path, dst: Path) -> None:
    """Only the public run artifacts belong in the gallery."""
    for name in ("brief.md", "ledger.md", "report.md"):
        if (src / name).is_file():
            _write_copy(src / name, dst / name)
    for folder in ("tracks", "verdicts"):
        if (src / folder).is_symlink():
            raise ValueError(f"Unexpected link in gallery input: {folder}")
        for p in sorted((src / folder).glob("[0-9][0-9]-*.md")):
            _write_copy(p, dst / folder / p.name)


def build_gallery(results: Path, examples: Path, qids: list[str] = GALLERY) -> list[Path]:
    made = []
    for qid in qids:
        d = Path(results) / "A3" / qid
        rp = d / "record.json"
        runs = sorted(p for p in (d / "newsroom").glob("*")
                      if not p.name.startswith(".") and not p.is_symlink() and p.is_dir())
        if not rp.exists() or not runs:
            continue
        rec = json.loads(rp.read_text(encoding="utf-8"))
        run = _graded_run(d, runs)
        dst = Path(examples) / f"bench-a-{qid.lower()}-{run.name}"
        _copy_scrubbed(run, dst)
        led = (dst / "ledger.md").read_text(encoding="utf-8")
        c = ledger_header_and_rows(led)
        head = re.search(r"Claims:\s*(\d+).*?KEEP:\s*(\d+).*?FIX:\s*(\d+).*?KILL:\s*(\d+)", led, re.S)
        mismatch = head and [int(x) for x in head.groups()] != [c["claims"], c["keep"], c["fix"], c["kill"]]
        u = rec.get("usage") or {}
        tin = sum(u.get(k) or 0 for k in ("input_tokens", "cache_read_input_tokens", "cache_creation_input_tokens"))
        g = d / "grades.json"
        chinese = qid.startswith("Z")
        links = [("report.md", "报告", "Report"), ("ledger.md", "核查账本", "Ledger"),
                 ("brief.md", "任务书", "Brief"), ("tracks/", "记者稿", "Tracks"),
                 ("verdicts/", "核查表", "Verdicts")]
        issues = []
        attempts = rec.get("attempts", 1)
        if attempts > 1:
            issues.append(f"共运行 {attempts} 次。下方为最终一次运行的记录。" if chinese else
                          f"{attempts} attempts. The figures describe the final attempt.")
        if rec.get("api_retries"):
            issues.append(f"API 重试 {rec['api_retries']} 次。" if chinese else f"{rec['api_retries']} API retries.")
        if mismatch:
            issues.append("表头与账本行数不一致。此处按实际行数统计。" if chinese else
                          "The header counts differ from the ledger rows. The counts here use the rows.")
        if not (run / "report.md").exists():
            _write_copy(d / "report.md", dst / "report.md")
            issues.append("编辑未在运行目录单独保存报告，使用送评的文本。" if chinese else
                          "The run directory lacked a report. This copy uses the submitted answer.")
        nav = " · ".join(f"[{zh if chinese else en}]({path})" for path, zh, en in links if (dst / path).exists())
        model = rec.get("model_cfg") or "—"
        minutes = round((rec.get("wall_s") or 0) / 60, 1)
        models = ", ".join(rec.get("models") or []) or "—"
        title = f"Bench A 案例 {qid}" if chinese else f"Bench A case {qid}"
        txt = [f"# {title}", "", nav, "", f"**{rec.get('question', '')}**", "",
               f"- {rec.get('date', '')} · Claude Code · cite-or-die v0.1.1 · {rec.get('status')}",
               f"- 配置模型 {model}，记录中的模型标识为 {models}。" if chinese else
               f"- Configured model {model}. Recorded model IDs include {models}.",
               f"- {minutes} min · {tin:,} tokens in · {(u.get('output_tokens') or 0):,} tokens out",
               f"- Claims: {c['claims']} · KEEP: {c['keep']} · FIX: {c['fix']} · KILL: {c['kill']}"]
        if g.exists():
            pairs = json.loads(g.read_text(encoding="utf-8"))["pairs"]
            count = len({p["sid"] for p in pairs})
            supported = len({p["sid"] for p in pairs if p["label"] == "supported"})
            if count:
                txt.append(f"- 盲评中有 {supported}/{count} 个计分句得到引文支持（{supported/count:.1%}）。"
                           if chinese else f"- Blind grading found support for {supported}/{count} graded "
                           f"sentences ({supported/count:.1%}).")
        details = _rows(led, "FIX") + _rows(led, "KILL")
        if details:
            txt += ["", "## 账本中的删改节选" if chinese else "## Selected edits from the ledger", "", *details]
        if issues:
            txt += ["", "## 运行记录" if chinese else "## Run notes", "", *(f"- {item}" for item in issues)]
        txt += ["", "这是评测时的原始输出，可能包含错误。使用前请核对来源及适用日期。" if chinese else
                "These research outputs can contain errors. Check the original sources and dates before use."]
        (dst / "README.md").write_text(scrub("\n".join(txt) + "\n"), encoding="utf-8", newline="\n")
        made.append(dst)
    return made


def main() -> None:
    from bench.e2e.run import REPO, RESULTS
    ap = argparse.ArgumentParser()
    ap.add_argument("--examples", type=Path, default=REPO / "examples")
    for p in build_gallery(RESULTS, ap.parse_args().examples):
        print(p)


if __name__ == "__main__":
    main()
