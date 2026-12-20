"""Offline quote locations and review queues for a saved run.

Usage: python scripts/verify_sources.py RUN [--pages snapshots.json] [--json]
       python scripts/verify_sources.py --demo [--json]
No automatic fetching, agent calls, verdict changes or writes.
"""
from __future__ import annotations

import argparse
from collections import Counter
from datetime import date
import hashlib
import json
from pathlib import Path
import sys
from urllib.parse import urlsplit

if __package__:
    from . import check_run as reader
    from .quote_locator import PageIndex, unframe
    from .review_router import route
else:
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    import check_run as reader
    from quote_locator import PageIndex, unframe
    from review_router import route

LIMIT = 16 * 1024 * 1024


def _digest(s: str) -> str:
    return hashlib.sha256(s.encode("utf-8")).hexdigest()


class Sources:
    """Bind one exact URL to one snapshot. Reuse the index for identical text."""

    def __init__(self, path: Path | bytes):
        if isinstance(path, bytes):
            raw = path
        else:
            if path.suffix.lower() != ".json" or not path.is_file():
                raise ValueError("expected a pages.json file containing extracted text")
            with path.open("rb") as file:
                raw = file.read(LIMIT + 1)
        if len(raw) > LIMIT:
            raise ValueError("pages.json exceeds 16 MiB")
        self.digest = hashlib.sha256(raw).hexdigest()
        try:
            data = json.loads(raw.decode("utf-8-sig"))
        except (ValueError, RecursionError) as exc:
            raise ValueError("invalid UTF-8 page snapshot JSON") from exc
        if not isinstance(data, dict) or data.get("format") != "cite-or-die/pages-v1":
            raise ValueError("expected cite-or-die/pages-v1")
        pages = data.get("pages")
        if not isinstance(pages, list) or not 1 <= len(pages) <= 500:
            raise ValueError("expected 1 to 500 page snapshots")
        self.pages = {}
        self.indexes = {}
        for i, page in enumerate(pages, 1):
            if not isinstance(page, dict):
                raise ValueError(f"invalid snapshot {i}")
            url, text, captured = (page.get(k) for k in ("url", "text", "captured"))
            if not isinstance(url, str) or not isinstance(text, str) or not text.strip():
                raise ValueError(f"snapshot {i}: expected URL and nonempty page text")
            parsed = urlsplit(url)
            if parsed.scheme not in ("http", "https") or not parsed.hostname or parsed.username is not None:
                raise ValueError(f"invalid URL in snapshot {i}")
            if url in self.pages:
                raise ValueError(f"duplicate URL in snapshot {i}")
            try:
                if not isinstance(captured, str) or date.fromisoformat(captured).isoformat() != captured:
                    raise ValueError
            except ValueError:
                raise ValueError(f"invalid capture date in snapshot {i}") from None
            self.pages[url] = (_digest(text), text, captured)

    def inspect(self, cid, entry):
        page = self.pages.get(entry.url)
        quote = unframe(entry.quote)
        item = dict(id=cid, source=entry.location, claim_sha256=_digest(entry.text),
                    quote_sha256=_digest(quote))
        if page is None:
            loc = dict(status="unavailable", count=0, start=None, end=None)
        else:
            digest, text, captured = page
            if digest not in self.indexes:
                self.indexes[digest] = PageIndex(text)
            loc = self.indexes[digest].find(quote)
            item.update(page_sha256=digest, captured=captured)
        return {**item, **loc, **route(entry.text, quote, loc)}

    def blockers(self, claims, verdicts):
        # No automatic KEEP, FIX or KILL. Insufficient evidence is a review task.
        issues = []
        for cid, claim in claims.items():
            decision = verdicts[cid]
            result = self.inspect(cid, claim)
            if decision.verdict in ("KEEP", "FIX") and result["lane"] == "manual":
                issues.append(f"{cid} {decision.verdict} with {result['status']} quote")
            if decision.verdict == "KILL" and decision.reason == "quote-not-found" and result["count"]:
                issues.append(f"{cid} quote-not-found conflicts with {result['count']} hit(s)")
        return issues


def local_sources(root):
    path = root / "pages.json"
    if path.is_symlink() or not path.resolve().is_relative_to(root):
        raise ValueError("pages.json must be a local file in the run")
    return Sources(path) if path.exists() else None


def inspect_run(folder, pages=None):
    root = folder.resolve()
    sources = Sources(pages) if pages is not None else local_sources(root)
    if sources is None:
        raise ValueError("no pages.json, supply a plain text snapshot via --pages")
    names = reader.track_names(root, reader.lines(root, "brief.md"))
    rows = []
    for name in names:
        track = "tracks/" + name
        claims = reader.entries(reader.lines(root, track), track, int(name[:2]))
        rows.extend(sources.inspect(cid, claim) for cid, claim in claims.items())
    return summary(sources, rows)


def summary(sources, rows):
    return dict(format="cite-or-die/locations-v1", pages_sha256=sources.digest,
                indexed_texts=len(sources.indexes), items=rows,
                status_counts=dict(Counter(row["status"] for row in rows)),
                lane_counts=dict(Counter(row["lane"] for row in rows)))


def demo():
    """Use one fictional snapshot and real routing, with no filesystem access."""
    url = "https://example.org/desk"
    page = ("Visitor guide\nEntry is free.\nTours cost $20.\n"
            "Open today.\nTickets are\nrequired.\nOpen today.")
    data = {"format": "cite-or-die/pages-v1",
            "pages": [{"url": url, "text": page, "captured": "2026-12-20"}]}
    sources = Sources(json.dumps(data).encode("utf-8"))
    cases = [
        ("Entry is free.", "Entry is free."),
        ("Tours cost $30.", "Tours cost $20."),
        ("The desk is open today.", "Open today."),
        ("Parking is free.", "Parking is free."),
        ("Tickets are required.", "Tickets are required."),
    ]
    rows = []
    for i, (claim, quote) in enumerate(cases, 1):
        entry = reader.Entry(f"demo:{i}", claim, quote=quote, url=url)
        rows.append(sources.inspect(f"T1-{i:02}", entry))
    return {**summary(sources, rows), "demo": True}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", nargs="?", type=Path)
    parser.add_argument("--demo", action="store_true", help="inspect five fictional examples")
    parser.add_argument("--pages", type=Path, help="external snapshot for inspection only")
    parser.add_argument("--json", action="store_true", help="machine-readable locations and reasons")
    args = parser.parse_args()
    if args.demo and (args.folder or args.pages):
        parser.error("--demo cannot be combined with a folder or --pages")
    if not args.demo and not args.folder:
        parser.error("supply a run folder or use --demo")
    try:
        result = demo() if args.demo else inspect_run(args.folder, args.pages)
    except (ValueError, OSError, RuntimeError) as exc:
        parser.exit(1, f"Cannot verify sources: {exc}\n")
    if args.json:
        print(json.dumps(result, ensure_ascii=True, indent=2))
        return
    if args.demo:
        print("Fictional visitor guide. T1-02 claims $30 but quotes $20.")
    for item in result["items"]:
        span = f"[{item['start']}:{item['end']}]" if item["start"] is not None else "-"
        why = ",".join(item["reasons"]) or "standard"
        print(f"{item['id']} {item['status']} {span} hits={item['count']} {item['lane']} {why}")
    print("Locations in supplied text only. No claim was approved or removed.")


if __name__ == "__main__":
    main()
