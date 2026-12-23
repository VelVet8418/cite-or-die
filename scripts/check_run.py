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
from hashlib import sha256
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
    source: str = ""
    url: str = ""
    reason: str = ""
    correction: str = ""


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


def validate_cells(cells: list[str], location: str) -> None:
    """Require the current role contract for newly compiled runs only."""
    if len(cells) != 5 or cells[1] not in ("KEEP", "FIX", "KILL"):
        raise ValueError(f"{location}: expected five columns and KEEP, FIX or KILL")
    _, verdict, reason, evidence, correction = cells
    blank = {"", "—", "-"}
    reasons = {"no-source", "quote-not-found", "dead-link", "not-supported", "outdated"}
    allowed = reasons if verdict == "KILL" else blank
    if reason not in allowed:
        raise ValueError(f"{location}: exactly KILL needs a reason code")
    if (correction not in blank) != (verdict == "FIX"):
        raise ValueError(f"{location}: exactly FIX needs a correction")
    if evidence in blank:
        raise ValueError(f"{location}: missing evidence")


def honest_empty(content: list[str]) -> bool:
    text = "\n".join(content)
    return bool(re.search(r"^## Claims\s+## Not found / unsure\s+[-*]\s+\S", text, re.M))


def fingerprint(*parts: list[str]) -> str:
    # Ignore platform line endings, preserve field boundaries.
    return sha256(json.dumps(parts, ensure_ascii=False).encode("utf-8")).hexdigest()


def stamps_for(brief: list[str], stamps: dict[str, str], body: list[str]) -> list[str]:
    refs = {"brief.md": fingerprint(brief), **stamps, "ledger.md": fingerprint(body)}
    return [f"<!-- cite-or-die:{name} {stamp} -->" for name, stamp in refs.items()]


def claim_limit(brief: list[str], expected: int | None = None) -> int | None:
    """Read the optional brief field. Never infer a limit from the topic or claim IDs."""
    fields = [line.strip() for line in brief
              if re.match(r"^\s*[*`_>-]*\s*max\s+claims\s+per\s+track\s*[:：=]", line, re.I)]
    limit = None
    if fields:
        match = re.fullmatch(r"Max claims per track: *([1-9][0-9]?)", fields[0])
        if len(fields) != 1 or not match:
            raise ValueError("brief.md: use one plain 'Max claims per track: N' line with N from 1 to 99")
        limit = int(match[1])
    if expected is not None:
        if not 1 <= expected <= 99:
            raise ValueError("--expect-claim-limit must be from 1 to 99")
        if limit != expected:
            actual = "no recorded limit" if limit is None else str(limit)
            raise ValueError(f"brief.md: expected 'Max claims per track: {expected}', found {actual}. "
                             "Confirm the requested limit before dispatch. Preserve previous files.")
    return limit


def check_claim_count(name: str, count: int, limit: int | None) -> None:
    if limit is not None and count > limit:
        raise ValueError(f"tracks/{name}: found {count} claims, limit {limit} per track. "
                         "Stop before fact-checking. Preserve the file and confirm the scope.")


def track_names(root: Path, brief: list[str]) -> list[str]:
    names = TRACK.findall("\n".join(brief))
    numbered = all(TRACK_FILE.fullmatch(n) for n in names) and (
        sorted(int(n[:2]) for n in names) == list(range(1, len(names) + 1))
    )
    if numbered and len(names) in (1, 2):
        unit = "track" if len(names) == 1 else "tracks"
        raise ValueError(
            f"brief.md: found {len(names)} {unit}. Checking and review export require 3 to 5. "
            "Confirm the scope before dispatch. Keep existing files and use a new run for a revised scope."
        )
    if not numbered or not 3 <= len(names) <= 5:
        raise ValueError("brief.md: expected 3 to 5 distinct, numbered tracks/NN-name.md paths")
    for folder in ("tracks", "verdicts"):
        if not (root / folder).resolve().is_relative_to(root):
            raise ValueError(f"{folder}/: outside the run folder")
        if any(p.name not in names for p in (root / folder).glob("[0-9][0-9]-*.md")):
            raise ValueError(f"{folder}/: unexpected numbered file not listed in brief.md")
    return sorted(names)


def entries(content: list[str], name: str, number: int | None = None, *,
            strict: bool = False) -> dict[str, Entry]:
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
            source = f'[{evidence["org"]}]({evidence["url"]})'
            result[cid] = Entry(location, evidence["claim"], detail=detail,
                                quote=evidence["quote"], source=source, url=evidence["url"])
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
                if strict:
                    validate_cells(cells, location)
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
            result[cid] = Entry(location, detail, label, reason=cells[2] if label == "KILL" else "",
                                correction=cells[-1] if label == "FIX" else "")
    if not result:
        if track and honest_empty(content):
            return {}
        raise ValueError(f"{name}: no claim IDs found")
    return result


def check_report(root: Path, ledger: dict[str, Entry], *,
                 body: dict[int, list[str]] | None = None) -> tuple[dict[str, list[int]], list[str]]:
    """Optionally collect distinct body IDs in report order during the same read."""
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
                if body is not None:
                    body.setdefault(n, []).append(cid)
            hits.setdefault(cid, []).append(n)
    if not cited and any(item.verdict != "KILL" for item in ledger.values()):
        raise ValueError("report.md: no claim IDs in the report body")
    return hits, notes


def _checked(root: Path, claim: str | None, *, expected_limit: int | None = None,
             body: dict[int, list[str]] | None = None) -> tuple[list[str], dict[str, Entry], dict[str, Entry]]:
    root = root.resolve()
    if not root.is_dir():
        raise ValueError("Give the run folder containing brief.md, ledger.md and report.md")
    brief = lines(root, "brief.md")
    names = track_names(root, brief)
    limit = claim_limit(brief, expected_limit)
    claims, verdicts = {}, {}
    stamps = {}
    for name in names:
        track = lines(root, f"tracks/{name}")
        rows = entries(track, f"tracks/{name}", int(name[:2]))
        check_claim_count(name, len(rows), limit)
        claims.update(rows)
        if not rows:
            if (root / "verdicts" / name).exists():
                raise ValueError(f"verdicts/{name}: unexpected verdict for an empty track")
            stamps[name] = fingerprint(track, [])
            continue
        content = lines(root, f"verdicts/{name}")
        verdicts.update(entries(content, f"verdicts/{name}", int(name[:2])))
        stamps[name] = fingerprint(track, content)
    same_ids(claims, verdicts, "verdicts/")
    ledger_lines = lines(root, "ledger.md")
    if any(line.startswith("<!-- cite-or-die:") for line in ledger_lines):
        for name in ("pages.json", "coverage.txt"):
            snapshot = root / name
            bound = any(line.startswith(f"<!-- cite-or-die:{name} ") for line in ledger_lines)
            if not bound:
                if snapshot.exists() or snapshot.is_symlink():
                    raise ValueError(f"ledger.md: {name} was not bound at compilation")
                continue
            if (snapshot.is_symlink() or not snapshot.is_file()
                    or not snapshot.resolve().is_relative_to(root)):
                raise ValueError(f"ledger.md: missing or invalid {name}")
            with snapshot.open("rb") as file:
                raw = file.read(16 * 1024 * 1024 + 1)
            if len(raw) > 16 * 1024 * 1024:
                raise ValueError(f"{name} exceeds 16 MiB")
            stamps[name] = sha256(raw).hexdigest()
        ledger_body = [line for line in ledger_lines if not line.startswith("<!-- cite-or-die:")]
        if ledger_lines != ledger_body + stamps_for(brief, stamps, ledger_body):
            raise ValueError("ledger.md: ledger or upstream content changed, run compile_ledger.py --plan")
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
    hits, notes = check_report(root, ledger, body=body)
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
    return out, claims, ledger


def check_run(root: Path, claim: str | None = None, *, expected_limit: int | None = None) -> list[str]:
    return _checked(root, claim, expected_limit=expected_limit)[0]


def export_review(root: Path, path: Path, claim: str | None, *,
                  expected_limit: int | None = None) -> int:
    """Export only the original wording, blind to the recorded verdict. Never overwrite."""
    if path.suffix.lower() != ".json":
        raise ValueError("choose a new .json file for --review-out")
    _, claims, _ = _checked(root, claim, expected_limit=expected_limit)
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


def locate_gap(claim: str, gap: str) -> tuple[int, int] | None:
    """Return an unambiguous half-open span, counting Unicode code points."""
    if not gap.strip() or not any(c.isalnum() for c in gap):
        return None
    start = claim.find(gap)
    if start < 0 or claim.find(gap, start + 1) >= 0:
        return None
    return start, start + len(gap)


def review_rows(path: Path) -> list[dict]:
    """Read the same bounded interchange format as the local review desk."""
    if path.suffix.lower() != ".json" or not path.is_file():
        raise ValueError("choose a review .json file")
    with path.open("rb") as handle:
        data = handle.read(4 * 1024 * 1024 + 1)
    if len(data) > 4 * 1024 * 1024:
        raise ValueError("review file exceeds 4 MiB")
    try:
        obj = json.loads(data.decode("utf-8-sig"))
    except (ValueError, RecursionError) as exc:
        raise ValueError("invalid review JSON") from exc
    if not isinstance(obj, dict) or obj.get("format") != "cite-or-die/review-v1":
        raise ValueError("expected cite-or-die/review-v1")
    items = obj.get("items")
    if not isinstance(items, list) or not 1 <= len(items) <= 500:
        raise ValueError("expected 1 to 500 review items")
    seen = set()
    for i, row in enumerate(items, 1):
        cid = row.get("id") if isinstance(row, dict) else None
        if not isinstance(cid, str) or not re.fullmatch(CLAIM, cid):
            raise ValueError(f"review item {i}: use only exported track IDs, no manual rows")
        if cid in seen:
            raise ValueError(f"duplicate review for {cid}")
        seen.add(cid)
        for field, limit in (("claim", 12000), ("quote", 12000), ("gap", 500), ("note", 3000)):
            value = row.get(field, "" if field in ("gap", "note") else None)
            if not isinstance(value, str) or len(value.encode("utf-16-le", errors="surrogatepass")) > 2 * limit:
                raise ValueError(f"{cid}: invalid review {field}")
        if row.get("verdict", "") not in ("", "support", "partial", "conflict", "unclear"):
            raise ValueError(f"{cid}: invalid review verdict")
    return items


def reconcile(root: Path, path: Path, *, expected_limit: int | None = None) -> list[str]:
    """Compare the original, blind review to the ledger. Never change a verdict."""
    summary, claims, ledger = _checked(root, None, expected_limit=expected_limit)
    items = review_rows(path)
    pending = 0
    queue = []
    for row in items:
        cid = row["id"]
        entry = claims.get(cid)
        if not entry or (row["claim"], row["quote"]) != (entry.text, entry.quote):
            raise ValueError(f"{cid}: different run or edited text, export again and re-review")
        review = row.get("verdict")
        if not review:
            pending += 1
            continue
        previous = ledger[cid].verdict
        # The desk sees the original quote, not a corrected statement or the live URL.
        # A difference prompts inspection, not a vote on the checker's full decision.
        if (previous == "KEEP") == (review == "support"):
            continue
        gap = row.get("gap", "")
        span = locate_gap(entry.text, gap)
        where = f"claim[{span[0]}:{span[1]}]" if span else "gap not uniquely located"
        if previous == "KEEP":
            priority = {"conflict": 0, "partial": 1, "unclear": 2}[review]
            action = "check the cited wording"
        else:
            priority = 3
            action = "check the correction" if previous == "FIX" else "check source availability and reason"
        queue.append((priority, not bool(span), cid,
                      f"{cid} {previous} / {review} | {entry.location} | {ledger[cid].location} | {where} | {action}"))
    queue.sort()
    return [
        *summary[:-2], "",
        f"Reviewed: {len(items) - pending} | Pending: {pending} | Outside file: {len(claims) - len(items)}",
        f"Review queue: {len(queue)} (original claim vs. ledger, not a correctness score)",
        *(line for *_, line in queue),
        "Spans are zero-based [start:end) in the original claim. No verdicts changed.",
    ]


def main() -> None:
    parser = argparse.ArgumentParser(description="Check saved claim IDs, verdicts and counts offline.")
    source = parser.add_mutually_exclusive_group(required=True)
    source.add_argument("folder", type=Path, nargs="?", help="folder containing brief.md")
    source.add_argument("--demo", action="store_true", help="trace T3-11 in the bundled visa case")
    parser.add_argument("--claim", metavar="ID", help="also display one claim and its verdict, e.g. T1-01")
    outputs = parser.add_mutually_exclusive_group()
    outputs.add_argument("--reconcile", type=Path, metavar="REVIEW.json",
                         help="compare desk judgments with this run, without writing files")
    outputs.add_argument("--review-out", type=Path, metavar="NEW.json",
                        help="export claims and quotes for local review, optionally limited by --claim")
    parser.add_argument("--expect-claim-limit", type=int, metavar="N",
                        help="require the brief to record this maximum per track (1 to 99)")
    args = parser.parse_args()
    if args.reconcile is not None and args.claim is not None:
        parser.error("--reconcile uses the IDs in the review file, omit --claim")
    if args.claim is not None and not re.fullmatch(CLAIM, args.claim):
        parser.error("expected a claim ID such as T1-01")
    try:
        root = DEMO if args.demo else args.folder
        if args.review_out is not None:
            count = export_review(root, args.review_out, args.claim, expected_limit=args.expect_claim_limit)
            print(f"Exported {count} item(s). Open community/index.html and import the JSON locally.")
            print("Contains original claims and quotes. Keep it private. No verdicts were changed.")
            return
        if args.reconcile is not None:
            result = reconcile(root, args.reconcile, expected_limit=args.expect_claim_limit)
        else:
            result = check_run(root, args.claim or ("T3-11" if args.demo else None),
                               expected_limit=args.expect_claim_limit)
    except ValueError as exc:
        parser.exit(1, f"Check failed: {exc}\n")
    except (OSError, RuntimeError):
        parser.exit(1, "Check failed: cannot access the run folder or one of its files\n")
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(errors="backslashreplace")
    print("\n".join(result))


if __name__ == "__main__":
    main()
