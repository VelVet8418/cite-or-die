# File formats

Every role reads and writes these exact shapes. If a file does not match, the next role must not "fix it up" silently: it reports the mismatch.

## Run directory

```
cite-or-die-runs/<YYYY-MM-DD>-<slug>/
  brief.md          Managing Editor
  tracks/01-<track-slug>.md … tracks/05-<track-slug>.md   one Reporter each
  verdicts/01-<track-slug>.md …   Managing Editor (verbatim copy of each Fact-checker reply)
  ledger.md         Managing Editor
  report.md         Editor
```

## Claim line (Reporter → Fact-checker)

One claim per line, one fact per claim. IDs are `T<track>-<two-digit n>`.

```
[T1-03] Claim text in one sentence. — Source: Organisation or outlet | https://exact.url/page | accessed 2026-12-10 | quote: "verbatim sentence copied from the page"
```

Rules:

- **Atomic.** "X and Y" is two claims.
- **Verbatim quote.** Copied from the page, in the page's own language. No paraphrase, no ellipsis inside the part that carries the fact.
- **The URL is the page the quote is on**, not a homepage or a search result.
- **No reasoning.** A track file contains claims and the two sections below, nothing else.

## Track file (Reporter writes)

```markdown
# Track 1 — <track title>

Questions: <copied from the brief>

## Claims

[T1-01] … — Source: … | … | accessed … | quote: "…"
[T1-02] …

## Not found / unsure

- <question or sub-question> — what was searched, why nothing usable came back
```

"Not found / unsure" is a normal outcome. An empty Claims section with an honest Not-found section is a valid track.

## Verdict table (Fact-checker returns; Managing Editor saves verbatim)

```markdown
| ID | Verdict | Reason | Evidence | Correction |
|---|---|---|---|---|
| T1-01 | KEEP | — | quote found at URL | — |
| T1-02 | FIX | — | quote found; page says 57, not 55 | Corrected sentence. |
| T1-03 | KILL | quote-not-found | page loads; no such sentence; closest: "…" | — |
```

- `Verdict` ∈ `KEEP`, `FIX`, `KILL`.
- `Reason` (KILL only) ∈ `dead-link`, `quote-not-found`, `not-supported`, `outdated`, `no-source`.
- `Evidence` must say whether the quote was found at the URL. "Looks right" is not evidence.
- `Correction` (FIX only): the full replacement sentence, supported by the same or a cited replacement source.

## Ledger (Managing Editor writes)

```markdown
# Ledger — <topic>

Run: <YYYY-MM-DD> · Tracks: N · Claims: T · KEEP: k · FIX: f · KILL: x

| ID | Claim | Verdict | Why | Source |
|---|---|---|---|---|
| T1-01 | Claim text. | KEEP | quote found | [Org](url) |
| T1-02 | ~~Old sentence.~~ → Corrected sentence. | FIX | page says 57, not 55 | [Org](url) |
| T1-03 | ~~Claim text.~~ | KILL | quote-not-found | [Org](url) |

## Killed, by reason
- quote-not-found: n · not-supported: n · outdated: n · dead-link: n · no-source: n

## Not found / unsure (from reporters)
- …
```

Counts in the header must equal the rows. Every claim from every track appears exactly once.

## Report (Editor writes)

```markdown
# <topic>

<2–4 sentence answer up front>

## <section>
Sentence built only from surviving claims [T1-01][T2-04].

## What we killed
<count> claims did not survive fact-checking. The ones a reader is most likely to have seen elsewhere:
- "<killed claim>" — <reason> [T1-03]

## Still unknown
- …

## Sources
- [T1-01] Org — Title or URL (accessed YYYY-MM-DD)
```
