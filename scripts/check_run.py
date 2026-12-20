"""Trace a claim or check one saved cite-or-die run without a model or network.

    python scripts/check_run.py --demo
    python scripts/check_run.py "cite-or-die-runs/2026-12-10-my-topic" --claim T1-01

Reads the Markdown layout in skills/research/references/formats.md.
A pass establishes structural consistency only. No pages are fetched or judged.
"""
from __future__ import annotations

import argparse
import json
from collections import Counter
from dataclasses import dataclass
from datetime import date
from pathlib import Path
import re
import sys

DEMO = Path(__file__).resolve().parents[1] / "examples" / "visa-free-china-2026"
CLAIM = r"T[1-5]-[0-9]{2}"
MENTION = re.compile(r"(?<![A-Za-z0-9_])T[0-9]+-[0-9]+(?![A-Za-z0-9_])")
EVIDENCE = re.compile(
    r"(?P<claim>.+?)\s+— Source:\s*(?P<org>.+?)\s*\|\s*(?P<url>https?://\S+)"
    r"\s*\|\s*accessed\s+(?P<date>[0-9]{4}-[0-9]{2}-[0-9]{2})\s*\|\s*quote:\s*(?P<quote>.+)"
)
ROW = re.compile(r"^\|\s*\[?(T[0-9]+-[0-9]+)\]?\s*\|")
TRACK = re.compile(r"(?<![\w./-])tracks/([\w.-]+\.md)\b")
TRACK_FILE = re.compile(r"0[1-5]-[a-z0-9]+(?:-[a-z0-9]+)*\.md")
# One saved run (Z5) has Chinese labels in a verbatim verdict table.
LABELS = {"KEEP": "KEEP", "FIX": "FIX", "KILL": "KILL",
          "保留": "KEEP", "修正": "FIX", "删除": "KILL"}


@dataclass(frozen=True)
class Entry:
    location: str
    text: str
    verdict: str = ""
    detail: str = ""
    quote: str = ""


def lines(root: Path, name: str) -> list[str]:
    path = root / name
    if not path.resolve().is_relative_to(root) or not path.is_file():
        raise ValueError(f"{name}: missing or outside the run folder")
    try:
        text = path.read_text(encoding="utf-8-sig")
    except (OSError, UnicodeError) as exc:
        raise ValueError(f"{name}: cannot read as UTF-8") from exc
    if not text.strip():
        raise ValueError(f"{name}: empty file")
    return text.splitlines()


def same_ids(expected, actual, name: str) -> None:
    for label, diff in (("missing", set(expected) - set(actual)),
                        ("unexpected", set(actual) - set(expected))):
        if diff:
            raise ValueError(f"{name}: {label} {', '.join(sorted(diff))}")


def entries(content: list[str], name: str, number: int | None = None) -> dict[str, Entry]:
    """Read a track, its verdicts or the ledger. Keep source line numbers."""
    track = name.startswith("tracks/")
    result = {}
    in_claims = False
    for n, line in enumerate(content, 1):
        line = line.strip()
        if track and line.startswith("## "):
            in_claims = line[3:].strip() == "Claims"
            continue
        if track and (not in_claims or not line):
            continue
        match = re.match(r"^\[(T[0-9]+-[0-9]+)\]", line) if track else ROW.match(line)
        if not match:
            if track or re.match(r"^\|\s*\[?T[0-9]", line):
                raise ValueError(f"{name}:{n}: malformed claim ID or row")
            continue
        cid = match[1]
        location = f"{name}:{n}"
        if not re.fullmatch(CLAIM, cid) or (number is not None and not cid.startswith(f"T{number}-")):
            raise ValueError(f"{location}: invalid or misplaced ID {cid}")
        if cid in result:
            raise ValueError(f"{location}: duplicate {cid}")
        if track:
            text = line[match.end():].strip()
            evidence = EVIDENCE.fullmatch(text)
            if not evidence or not evidence["org"].strip() or not evidence["quote"].strip(' "\'“”'):
                raise ValueError(f"{location}: {cid} needs a source, URL, access date and quote")
            try:
                date.fromisoformat(evidence["date"])
            except ValueError as exc:
                raise ValueError(f"{location}: invalid access date for {cid}") from exc
            detail = (f'Quote: {evidence["quote"]}\n  '
                      f'Source: {evidence["org"]} ({evidence["date"]})\n  {evidence["url"]}')
            result[cid] = Entry(location, evidence["claim"], detail=detail, quote=evidence["quote"])
        else:
            # Some evidence quotes contain unescaped table pipes (case E2).
            cells = [c.strip() for c in re.split(r"(?<!\\)\|", line.strip("|"))]
            if len(cells) < 5 or not cells[1] or not cells[3] or not cells[-1]:
                raise ValueError(f"{location}: incomplete row for {cid}")
            if name == "ledger.md":
                label = LABELS.get(cells[2])
                if label == "FIX" and not re.search(r"~~.+?~~\s*(?:→|->|=>)\s*\S", cells[1]):
                    raise ValueError(f"{location}: missing ledger correction for {cid}")
                if label == "KILL" and not re.search(r"~~.+?~~", cells[1]):
                    raise ValueError(f"{location}: missing strike-through for {cid}")
                detail = cells[3]
            else:
                label = LABELS.get(cells[1])
                detail = " | ".join(cells[3:-1])
                if label == "KILL":
                    if cells[2] in ("", "-", "—"):
                        raise ValueError(f"{location}: missing KILL reason for {cid}")
                    detail = f"{cells[2]} — {detail}"
                if label == "FIX":
                    if cells[-1] in ("", "-", "—"):
                        raise ValueError(f"{location}: missing correction for {cid}")
                    detail += f"\n  Correction: {cells[-1]}"
            if not label:
                raise ValueError(f"{location}: invalid verdict for {cid}")
            result[cid] = Entry(location, detail, label)
    if not result:
        raise ValueError(f"{name}: no claim IDs found")
    return result


def check_report(root: Path, ledger: dict[str, Entry]) -> tuple[dict[str, list[int]], list[str]]:
    section = "body"
    hits: dict[str, list[int]] = {}
    notes = []
    cited = False
    for n, line in enumerate(lines(root, "report.md"), 1):
        if re.match(r"^#{1,2}\s", line.strip()):
            heading = line.strip().lstrip("# ").strip()
            heading = re.sub(r"\s*[(（][^()（）]+[)）]\s*$", "", heading).casefold()
            if heading in ("what we killed", "我们毙掉了什么", "被否决的论断"):
                section = "killed"
            elif heading in ("still unknown", "仍未知", "仍不确定"):
                section = "unknown"
            elif heading in ("sources", "来源", "信源", "来源列表"):
                section = "sources"
            else:
                section = "body"
        for cid in dict.fromkeys(MENTION.findall(line)):
            if cid not in ledger:
                raise ValueError(f"report.md:{n}: unknown ID {cid}")
            if ledger[cid].verdict == "KILL":
                if section == "unknown":
                    notes.append(f"report.md:{n}: review {cid} (KILL) in 'Still unknown'")
                elif section != "killed":
                    raise ValueError(f"report.md:{n}: {cid} is KILL in the {section}")
            if section == "body":
                cited = True
            hits.setdefault(cid, []).append(n)
    if not cited and any(item.verdict != "KILL" for item in ledger.values()):
        raise ValueError("report.md: no claim IDs in the report body")
    return hits, notes


def _checked(root: Path, claim: str | None) -> tuple[list[str], dict[str, Entry]]:
    root = root.resolve()
    if not root.is_dir():
        raise ValueError("Give the run folder containing brief.md, ledger.md and report.md")
    names = TRACK.findall("\n".join(lines(root, "brief.md")))
    if (not 3 <= len(names) <= 5 or not all(TRACK_FILE.fullmatch(n) for n in names)
            or sorted(int(n[:2]) for n in names) != list(range(1, len(names) + 1))):
        raise ValueError("brief.md: expected 3 to 5 distinct, numbered tracks/NN-name.md paths")
    claims, verdicts = {}, {}
    for folder, dest in (("tracks", claims), ("verdicts", verdicts)):
        for name in sorted(names):
            path = f"{folder}/{name}"
            rows = entries(lines(root, path), path, int(name[:2]))
            dest.update(rows)
        extras = [p for p in (root / folder).glob("[0-9][0-9]-*.md") if p.name not in names]
        if extras:
            raise ValueError(f"{folder}/: unexpected numbered file not listed in brief.md")
    same_ids(claims, verdicts, "verdicts/")
    ledger_lines = lines(root, "ledger.md")
    ledger = entries(ledger_lines, "ledger.md")
    same_ids(claims, ledger, "ledger.md")
    for cid, item in ledger.items():
        if item.verdict != verdicts[cid].verdict:
            raise ValueError(f"{item.location}: verdict differs for {cid} from {verdicts[cid].location}")
    counts = Counter(item.verdict for item in ledger.values())
    header = "\n".join(line for line in ledger_lines if line.lstrip().startswith("Run:"))
    for key, value in (("Tracks", len(names)), ("Claims", len(claims)),
                       ("KEEP", counts["KEEP"]), ("FIX", counts["FIX"]), ("KILL", counts["KILL"])):
        declared = re.findall(rf"\b{key}:\s*([0-9]+)(?=\s|[·|]|$)", header)
        if declared != [str(value)]:
            raise ValueError(f"ledger.md: expected {key}: {value} in the header")
    hits, notes = check_report(root, ledger)
    status = "REVIEW" if notes else "OK"
    out = [f"{status}  {len(names)} tracks | {len(claims)} claims | "
           f"{counts['KEEP']} KEEP | {counts['FIX']} FIX | {counts['KILL']} KILL"]
    out.extend(notes)
    if claim:
        if claim not in ledger:
            raise ValueError(f"ledger.md: no such claim {claim}")
        row = ledger[claim]
        reporter = claims[claim]
        where = ", ".join(map(str, hits.get(claim, []))) or "not mentioned"
        out += ["", f"{claim} {row.verdict}", f"  {reporter.location}",
                f"  Claim: {reporter.text}", f"  {reporter.detail}",
                "", f"  {verdicts[claim].location}", f"  {verdicts[claim].text}",
                "", f"  {row.location}", f"  report.md: {where}"]
    out += ["", "Structural checks only. Read the source and the final wording before relying on them."]
    return out, claims


def check_run(root: Path, claim: str | None = None) -> list[str]:
    return _checked(root, claim)[0]


def export_review(root: Path, path: Path, claim: str | None) -> int:
    """Export only the original wording, blind to the recorded verdict. Never overwrite."""
    if path.suffix.lower() != ".json":
        raise ValueError("choose a new .json file for --review-out")
    _, claims = _checked(root, claim)
    rows = [{"id": cid, "claim": row.text, "quote": row.quote}
            for cid, row in claims.items() if claim is None or cid == claim]
    # The browser measures maxlength in UTF-16 code units.
    if any(len(row[key].encode("utf-16-le")) > 24000 for row in rows for key in ("claim", "quote")):
        raise ValueError("claim or excerpt exceeds the review desk limit of 12000 characters")
    payload = json.dumps({"format": "cite-or-die/review-v1", "items": rows},
                         ensure_ascii=False, indent=2) + "\n"
    if len(payload.encode("utf-8")) > 4 * 1024 * 1024:
        raise ValueError("review file exceeds 4 MiB, select a single ID with --claim")
    try:
        with path.open("x", encoding="utf-8", newline="\n") as output:
            output.write(payload)
    except FileExistsError as exc:
        raise ValueError("review file already exists, choose a new filename") from exc
    except OSError as exc:
        raise ValueError("cannot create review file in the selected directory") from exc
    return len(rows)


def main() -> None:
    parser = argparse.ArgumentParser(description="Check saved claim IDs, verdicts and counts offline.")
    source = parser.add_mutually_exclusive_group(required=True)
    source.add_argument("folder", type=Path, nargs="?", help="folder containing brief.md")
    source.add_argument("--demo", action="store_true", help="trace T3-11 in the bundled visa case")
    parser.add_argument("--claim", metavar="ID", help="also display one claim and its verdict, e.g. T1-01")
    parser.add_argument("--review-out", type=Path, metavar="NEW.json",
                        help="export claims and quotes for local review, optionally limited by --claim")
    args = parser.parse_args()
    if args.claim is not None and not re.fullmatch(CLAIM, args.claim):
        parser.error("expected a claim ID such as T1-01")
    try:
        root = DEMO if args.demo else args.folder
        if args.review_out is not None:
            count = export_review(root, args.review_out, args.claim)
            print(f"Exported {count} item(s). Open community/index.html and import the JSON locally.")
            print("Contains original claims and quotes. Keep it private. No verdicts were changed.")
            return
        result = check_run(root, args.claim or ("T3-11" if args.demo else None))
    except ValueError as exc:
        parser.exit(1, f"Check failed: {exc}\n")
    except (OSError, RuntimeError):
        parser.exit(1, "Check failed: cannot access the run folder or one of its files\n")
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(errors="backslashreplace")
    print("\n".join(result))


if __name__ == "__main__":
    main()
