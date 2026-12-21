"""Map body citations to shared pages and hosts. Offline structure only."""
from __future__ import annotations

import argparse
import json
import re
from pathlib import Path
import sys
from urllib.parse import urlsplit

if __package__:
    from . import check_run as reader
else:
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    import check_run as reader

FORMAT = "cite-or-die/source-map-v1"
MAX_BYTES = 4 * 1024 * 1024
MAX_ROWS = 10000
MAX_MENTIONS = 50000


def identity(url: str) -> tuple[str, str]:
    """Drop literal fragments only for pages. Group hosts separately across ports."""
    if not isinstance(url, str) or not url or any(c.isspace() or ord(c) < 32 for c in url):
        raise ValueError("invalid source address")
    try:
        parts = urlsplit(url)
        host = (parts.hostname or "").rstrip(".").casefold()
        _ = parts.port
    except ValueError:
        raise ValueError("invalid source address") from None
    if (parts.scheme not in ("http", "https") or not host or "@" in parts.netloc
            or "\\" in parts.netloc or "%" in host):
        raise ValueError("invalid source address")
    return url.partition("#")[0], host


def make_map(body: dict[int, list[str]], urls: dict[str, str]) -> dict:
    """First mention assigns local ordinal IDs. Never serialize source addresses."""
    if not body:
        raise ValueError("no cited body lines to map")
    if len(body) > MAX_ROWS:
        raise ValueError("source map exceeds 10000 cited body lines")
    pages, hosts, claims, lines = {}, {}, {}, []
    mentions = 0
    for n, group in body.items():
        if type(n) is not int or not 1 <= n <= 2**31-1 or (lines and n <= lines[-1][0]):
            raise ValueError("expected increasing report line numbers")
        if not isinstance(group, list) or not group:
            raise ValueError("expected cited IDs on each line")
        ids = list(dict.fromkeys(group))
        mentions += len(ids)
        if mentions > MAX_MENTIONS:
            raise ValueError("source map exceeds 50000 line-ID pairs")
        for cid in ids:
            if (not isinstance(cid, str) or not re.fullmatch(reader.CLAIM, cid) or cid not in urls):
                raise ValueError("missing or invalid citation ID")
            if cid not in claims:
                try:
                    page, host = identity(urls[cid])
                except ValueError:
                    raise ValueError(f"review source address for {cid}") from None
                claims[cid] = [pages.setdefault(page, len(pages)+1), hosts.setdefault(host, len(hosts)+1)]
        lines.append([n, ids])
    return dict(format=FORMAT, sources=[[k, *v] for k, v in claims.items()], lines=lines)


DEMO = Path(__file__).resolve().parents[1] / "examples" / "harbor-night"


def _load(root: Path):
    body = {}
    _, claims, ledger = reader._checked(root, None, body=body)
    return make_map(body, {cid: row.url for cid, row in claims.items()}), claims, ledger


def read_run(root: Path) -> dict:
    return _load(root)[0]


def demo() -> dict:
    """Use the same three-track fictional bulletin as the browser."""
    return read_run(DEMO)


def require_map(data: dict, path: Path) -> None:
    """Compare only the structural map, never use it to load external text."""
    if path.suffix.lower() != ".json" or not path.is_file() or path.is_symlink():
        raise ValueError("expected a local source map from --out")
    try:
        with path.open("rb") as src:
            raw = src.read(MAX_BYTES + 1)
    except OSError:
        raise ValueError("cannot read the source map") from None
    if len(raw) > MAX_BYTES:
        raise ValueError("source map exceeds 4 MiB")
    # Exact serialization distinguishes true from 1 and rejects extra fields.
    if raw != encode_map(data):
        raise ValueError("different map or edited export, regenerate with --out and review the switches again")


def trace_line(data: dict, line: int, unit: str, remove: set[int] | None = None) -> dict:
    """Return only ordinals and IDs, never excerpts or page addresses."""
    if unit not in ("page", "host"):
        raise ValueError("choose page or host")
    groups = {row[0]: row[1 if unit == "page" else 2] for row in data["sources"]}
    off = remove or set()
    if not off <= set(groups.values()):
        raise ValueError("choose existing group numbers for this unit")
    ids = dict(data["lines"]).get(line)
    if not ids:
        raise ValueError("choose a cited body line in the current report")
    refs = [dict(id=cid, group=groups[cid], available=groups[cid] not in off) for cid in ids]
    return dict(line=line, unit=unit, removed=sorted(off), refs=refs)


def describe_line(trace, claims, ledger, *, excerpts: bool) -> str:
    """Only explicitly requested, still available excerpts are shown."""
    prefix = "P" if trace["unit"] == "page" else "H"
    result = [f"report.md line {trace['line']} | {trace['unit']} simulation"]
    if excerpts:
        result.append("Private local excerpts. Compare each with the final wording in report.md.")
    for row in trace["refs"]:
        cid = row["id"]
        state = "available" if row["available"] else "disconnected"
        result.append(f"{cid} {prefix}{row['group']:02} {state}")
        if excerpts and row["available"]:
            result.extend([f"  {claims[cid].location} | {ledger[cid].location} | {ledger[cid].verdict}",
                           f"  Quote: {claims[cid].quote}"])
    result.append("Only cited IDs on this line are considered. No judgment of support or live availability.")
    return "\n".join(result)


def report(data: dict, unit: str, remove: set[int] | None = None) -> dict:
    """Compute all single failures in one pass. Optionally remove a union of groups."""
    if unit not in ("page", "host"):
        raise ValueError("choose page or host")
    column = 1 if unit == "page" else 2
    codes = {s[0]: s[column] for s in data["sources"]}
    groups = {key: dict(number=key, ids=[], all=[], some=[]) for key in sorted(set(codes.values()))}
    for cid, group in codes.items():
        groups[group]["ids"].append(cid)
    if remove is not None and (not remove or not remove <= groups.keys()):
        raise ValueError("choose existing group numbers for this unit")
    scenario = dict(all=[], some=[], unaffected=0)
    restored = {k: [] for k in sorted(remove or ())}
    for n, ids in data["lines"]:
        keys = {codes[cid] for cid in ids}
        for key in keys:
            groups[key]["all" if len(keys)==1 else "some"].append(n)
        if remove is not None:
            if keys <= remove:
                scenario["all"].append(n)
                for key in keys:
                    restored[key].append(n)
            elif keys & remove:
                scenario["some"].append(n)
            else:
                scenario["unaffected"] += 1
    ranked = sorted(groups.values(), key=lambda item: (-len(item["all"]), -len(item["some"]), item["number"]))
    # Count a recovered line once, even if it has several IDs from this group.
    recovery = [dict(number=k, lines=lines) for k, lines in restored.items() if lines]
    recovery.sort(key=lambda item: (-len(item["lines"]), item["number"]))
    return dict(unit=unit, groups=ranked, removed=sorted(remove or ()), lines=len(data["lines"]),
                restore_one=recovery,
                affected=scenario if remove is not None else None)


def encode_map(data: dict) -> bytes:
    return (json.dumps(data, separators=(",", ":")) + "\n").encode("utf-8")


def save_map(data: dict, path: Path) -> None:
    if path.suffix.lower() != ".json":
        raise ValueError("use a new .json file")
    raw = encode_map(data)
    if len(raw) > MAX_BYTES:
        raise ValueError("source map exceeds 4 MiB")
    try:
        with path.open("xb") as out:
            out.write(raw)
    except FileExistsError:
        raise ValueError("destination already exists") from None
    except OSError:
        raise ValueError("cannot create the source map") from None


def describe(info: dict) -> str:
    prefix = "P" if info["unit"] == "page" else "H"
    def numbers(ids):
        return ", ".join(map(str, ids)) or "-"
    output = [f"{info['lines']} cited body lines | {len(info['groups'])} {info['unit']} groups",
              "All / some IDs unavailable by report line. Remaining IDs do not prove support."]
    for g in info["groups"]:
        output.append(f"{prefix}{g['number']:02}  {numbers(g['ids'])}  |  all: {numbers(g['all'])}"
                      f"  |  some: {numbers(g['some'])}")
    if info["affected"]:
        a = info["affected"]
        output.extend(["", "Together: " + ", ".join(f"{prefix}{k:02}" for k in info["removed"]),
                       f"All: {numbers(a['all'])} | Some: {numbers(a['some'])} | Unaffected: {a['unaffected']} lines"])
        for g in info["restore_one"]:
            output.append(f"Reconnect {prefix}{g['number']:02} alone: {len(g['lines'])} lines regain an ID"
                          f" | lines: {numbers(g['lines'])}")
    return "\n".join(output)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path, nargs="?")
    parser.add_argument("--demo", action="store_true", help="use the fictional bulletin")
    parser.add_argument("--unit", choices=("page", "host"), default="page")
    parser.add_argument("--remove", type=int, nargs="+", help="simulate loss of these group numbers together")
    parser.add_argument("--out", type=Path, help="create a private browser map for both units, no URLs or text")
    parser.add_argument("--json", action="store_true", help="print the scenario report as JSON, separate from --out")
    parser.add_argument("--line", type=int, metavar="N", help="focus on one cited report.md line")
    parser.add_argument("--against", type=Path, metavar="MAP.json",
                        help="require an unchanged --out map before tracing a line")
    parser.add_argument("--excerpts", action="store_true",
                        help="also print private local quotes for the still-connected IDs on --line")
    args = parser.parse_args()
    if bool(args.folder) == args.demo:
        parser.error("give a saved run folder or --demo")
    if args.line is None and (args.excerpts or args.against):
        parser.error("--against and --excerpts require --line")
    if args.line is not None and args.out:
        parser.error("--out saves the full map, omit --line")
    if args.excerpts and args.json:
        parser.error("private excerpts are for local text only, omit --json")
    try:
        data, claims, ledger = _load(DEMO if args.demo else args.folder)
        remove = set(args.remove) if args.remove else None
        if args.line is None:
            info = report(data, args.unit, remove)
            if args.out:
                save_map(data, args.out)
        else:
            if args.against:
                require_map(data, args.against)
            info = trace_line(data, args.line, args.unit, remove)
    except (OSError, ValueError) as exc:
        parser.exit(1, f"Source map stopped: {exc}\n")
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(errors="backslashreplace")
    if args.json:
        print(json.dumps(info, indent=2))
    elif args.line is not None:
        print(describe_line(info, claims, ledger, excerpts=args.excerpts))
    else:
        print(describe(info))


if __name__ == "__main__":
    main()
