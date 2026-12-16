"""Strip the author's local paths and presigned query strings from published records.

Three rules, deliberately narrow:

* **Local paths.** Only absolute Windows paths under ``<drive>:\\Users\\<name>``, in
  both raw and JSON-escaped (``\\\\``) form, become ``<workdir>``. Nothing else.
* **Project slugs.** Claude Code names its session directory after the working
  directory with every separator flattened to ``-``
  (``C--Users-alice-Desktop------github-proj``). That is still an absolute path
  carrying the OS username, but it has no separators left for ``PATH_RE`` to find,
  so it needs its own rule.
* **Presigned URLs.** Only the *query string* is dropped, and only when it carries a
  signature, an expiry or a token. The URL itself is kept.

Plus one runtime rule: any **non-ASCII component of this repo's own path** is
redacted wherever it appears, including in prose ("the non-ASCII characters (…)
in the directory path"), which is not a path and which no path pattern can catch.
Those names are read from ``__file__`` at import time and never written down here —
this file is published, so hardcoding them would leak exactly what it removes.

What this must NOT touch: URL path segments such as
``agc.org/sites/default/files/users/user50797/...`` or ``ijasit.org/index.php/home/article/...``,
nor a number that merely contains the username (``"estimated_tokens":13504``, the
ScienceDirect id ``S1350449524001993``). Those are fetched evidence and run
telemetry — the whole point of the records — and look personal only by accident.

    python -m bench.lib.scrub bench/results            # rewrite in place
    python -m bench.lib.scrub bench/results --check    # exit 1 if anything would change
"""
from __future__ import annotations

import argparse
import functools
import re
import sys
from pathlib import Path

# <drive>:\Users\<name>[\...] — the trailing run stops at whitespace, quote or pipe.
# `[\\/]+` covers both `C:\Users\x` and the JSON-escaped `C:\\Users\\x`.
PATH_RE = re.compile(r"[A-Za-z]:[\\/]+Users[\\/]+[^\\/\s\"'`]+(?:[\\/]+[^\s\"'`|)\]]*)?")

# `C--Users-alice-Desktop------github-proj`: a drive letter, the literal `Users`
# segment, then the flattened remainder. Requiring `--Users-` is what keeps this
# off ordinary dashed prose.
SLUG_RE = re.compile(r"[A-Za-z]--Users-[^\s\"'`\\/]+")

# Take the whole URL first, then decide. A single character class cannot do this:
# real presigned links carry percent-encoded quotes in the query
# (`filename*%3DUTF-8''report.pdf`), so excluding `'` truncates the match before the
# signature is ever seen. Backslash ends the run, which is what closes a JSON-escaped `\"`.
URL_RE = re.compile(r"https?://[^\s\"`)\]\\]+")
SIG_RE = re.compile(r"X-Amz-|OSSAccessKeyId|[?&](?:Signature|token|AWSAccessKeyId)=|Expires=", re.I)


@functools.lru_cache(maxsize=1)
def local_terms() -> tuple[str, ...]:
    """Non-ASCII directory names on this repo's own absolute path.

    Derived from ``__file__`` so the names never appear in this file. ASCII
    components are excluded on purpose: they are things like ``github`` and the
    repo's own name, which are public and carry no personal information.
    """
    return tuple(dict.fromkeys(
        part for part in Path(__file__).resolve().parts
        if len(part) >= 2 and not part.isascii()
    ))


def _drop_query(m: re.Match[str]) -> str:
    url = m.group(0)
    if not SIG_RE.search(url):
        return url
    return url.partition("?")[0] + "?<presigned-query-removed>"
TEXT_SUFFIXES = {".json", ".jsonl", ".md", ".txt", ".log", ".bak", ".csv", ".yaml", ".yml"}


def scrub(text: str, extra_terms: tuple[str, ...] = ()) -> str:
    text = URL_RE.sub(_drop_query, text)
    text = PATH_RE.sub("<workdir>", text)
    text = SLUG_RE.sub("<workdir>", text)
    for term in (*local_terms(), *extra_terms):
        text = text.replace(term, "<dir>")
    return text


def walk(root: Path, check: bool = False) -> tuple[int, int, list[str]]:
    """Returns (files scanned, files changed, sample of changed paths)."""
    scanned = changed = 0
    sample: list[str] = []
    for p in sorted(root.rglob("*")):
        if not p.is_file() or p.suffix.lower() not in TEXT_SUFFIXES:
            continue
        try:
            t = p.read_text(encoding="utf-8")
        except (UnicodeDecodeError, OSError):
            continue
        scanned += 1
        s = scrub(t)
        if s != t:
            changed += 1
            if len(sample) < 8:
                sample.append(str(p.relative_to(root)))
            if not check:
                p.write_text(s, encoding="utf-8", newline="\n")
    return scanned, changed, sample


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("root", type=Path)
    ap.add_argument("--check", action="store_true", help="report only; exit 1 if unclean")
    a = ap.parse_args()
    scanned, changed, sample = walk(a.root, a.check)
    verb = "would change" if a.check else "scrubbed"
    print(f"{scanned} text files scanned, {changed} {verb}")
    for s in sample:
        print(f"  {s}")
    if changed > 8:
        print(f"  ... and {changed - 8} more")
    if a.check and changed:
        sys.exit(1)


if __name__ == "__main__":
    main()
