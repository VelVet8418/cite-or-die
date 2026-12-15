"""Strip the author's local paths and presigned query strings from published records.

Two rules, deliberately narrow:

* **Local paths.** Only absolute Windows paths under ``<drive>:\\Users\\<name>``, in
  both raw and JSON-escaped (``\\\\``) form, become ``<workdir>``. Nothing else.
* **Presigned URLs.** Only the *query string* is dropped, and only when it carries a
  signature, an expiry or a token. The URL itself is kept.

What this must NOT touch: URL path segments such as
``agc.org/sites/default/files/users/user50797/...`` or ``ijasit.org/index.php/home/article/...``.
Those are fetched evidence — the whole point of the records — and look like
Unix home directories only by accident.

    python -m bench.lib.scrub bench/results            # rewrite in place
    python -m bench.lib.scrub bench/results --check    # exit 1 if anything would change
"""
from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

# <drive>:\Users\<name>[\...] — the trailing run stops at whitespace, quote or pipe.
# `[\\/]+` covers both `C:\Users\x` and the JSON-escaped `C:\\Users\\x`.
PATH_RE = re.compile(r"[A-Za-z]:[\\/]+Users[\\/]+[^\\/\s\"'`]+(?:[\\/]+[^\s\"'`|)\]]*)?")

# Take the whole URL first, then decide. A single character class cannot do this:
# real presigned links carry percent-encoded quotes in the query
# (`filename*%3DUTF-8''report.pdf`), so excluding `'` truncates the match before the
# signature is ever seen. Backslash ends the run, which is what closes a JSON-escaped `\"`.
URL_RE = re.compile(r"https?://[^\s\"`)\]\\]+")
SIG_RE = re.compile(r"X-Amz-|OSSAccessKeyId|[?&](?:Signature|token|AWSAccessKeyId)=|Expires=", re.I)


def _drop_query(m: re.Match[str]) -> str:
    url = m.group(0)
    if not SIG_RE.search(url):
        return url
    return url.partition("?")[0] + "?<presigned-query-removed>"
TEXT_SUFFIXES = {".json", ".jsonl", ".md", ".txt", ".log", ".bak", ".csv", ".yaml", ".yml"}


def scrub(text: str) -> str:
    text = URL_RE.sub(_drop_query, text)
    return PATH_RE.sub("<workdir>", text)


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
