# File formats

Every role reads and writes these exact shapes. If a file does not match, the next role must not "fix it up" silently: it reports the mismatch.

## Run directory

```
cite-or-die-runs/<YYYY-MM-DD>-<slug>/
  brief.md          Managing Editor
  tracks/01-<track-slug>.md … tracks/05-<track-slug>.md   one Reporter each
  verdicts/01-<track-slug>.md …   Managing Editor (verbatim copy of each Fact-checker reply)
  pages.json        optional, supplied locally by the host
  coverage.txt      optional, supplied locally by an independent reviewer
  ledger.md         Managing Editor
  report.md         Editor
```

## Optional claim limit

When the user sets a maximum per track, write one plain line directly below the date in a new `brief.md`. For example, `Max claims per track: 1` permits zero or one supported claim per reporter. Use a whole number from 1 to 99. Omit this line for ordinary runs. The limit applies separately to each reporter file before verdicts, including claims later marked FIX or KILL. An empty track still needs an unanswered question.

Use `python scripts/compile_ledger.py RUN --plan --expect-claim-limit 1` to confirm the brief before dispatch. Repeat after reporting. A REVIEW line for an excess count calls for a stop before fact-checking. A plan can list unfinished work even when its command exits successfully. The compiler and checker reject excess rows, including on export. The optional `--expect-claim-limit 1` also rejects a missing or different recorded limit. Keep earlier work intact. These checks count claim IDs and cannot limit model calls, cost or the number of facts hidden in a sentence.

## Page snapshots

Use only a trusted capture of extracted plain text. The plugin does not automatically save WebFetch content. Keep snapshots local. Do not use a reporter's excerpts, generated summaries, raw HTML or private pages. Supply UTF-8 JSON, up to 16 MiB and 1–500 distinct HTTP(S) URLs, with an ISO capture date for each. URL matching is literal, including the query and fragment.

```json
{"format":"cite-or-die/pages-v1","pages":[{"url":"https://example.org/desk","captured":"2026-12-20","text":"Visitor guide\nEntry is free.\nTours cost $20."}]}
```

`verify_sources.py` reports locations in the supplied text. The original span is `text[start:end]` in Python. A single match may be literal (`exact`) or tolerate whitespace, curly quotes and Unicode canonical decomposition (`normalized`). A changed page or incomplete extraction can explain a miss. No match proves relevance, accuracy or currency.

- `fast` indicates a unique match without a flagged risk. Still verify the subject and the entire claim independently. Check each list member, example and alternative separately. Support for one does not extend to the rest.
- `deep` flags possible problems such as a changed quantity or unit, date, scope, comparison, condition, negation or causal claim. Check the relationship in context. The English and Chinese rules can miss paraphrases.
- `manual` means the evidence needs inspection. Check for multiple occurrences, missing or invalid text, or an unavailable snapshot. Never infer KILL from a failed lookup.

The lanes are advisory and never replace the independent fact-check. Only `pages.json` in the run directory binds a new ledger. `--pages` can inspect a separate export without changing the run. For a bound ledger, keep the original file unchanged even after editing the report.

## Itemized coverage

An optional independent review can accompany the saved verdicts before ledger compilation. Only use approved local material. The reviewer can obtain instructions with `python scripts/check_coverage.py RUN --prompt` from the plugin root. This explicitly prints claims and excerpts. Do not paste the output into public services. No network or model is needed to run the script.

Each input row is a key, full publishable claim, unframed excerpt and ordered list of numbered spans. KEEP uses the original claim. FIX uses the replacement. The key changes with source, wording or decomposition. KILL has no review items. Always read the full sentence. English and Chinese rules suggest boundaries for lists, alternatives, causes and conditions. They can miss or over-split an obligation. If a necessary link or qualifier lacks support, mark that part I. Do not accept keyword overlap as proof of the link.

Save only reviewer answers, one per line, with the exact key and part number from the prompt. For example, if the claim says a pass covers both bus and ferry and the excerpt mentions only the bus, a possible response is

```text
T1-01-ab12cd34ef56.1 S The pass covers bus service.
T1-01-ab12cd34ef56.2 I
```

S (supported) and C (contradicted) require one continuous, uniquely locatable passage after the label. I (insufficient) takes no text. A passage may support more than one part. Check the relationship each time. Use UTF-8, at most 16 MiB. Do not add headings, code fences, analysis or surrounding quotes.

`--answers FILE` is inspection only. The opt-in file `RUN/coverage.txt` binds compilation to these answers. A supported mapping for every part is required. An I or C is a `gap`. Missing, stale, duplicate or unlocatable mappings require `review`. Invalid lines also block compilation. Resolve conflicts independently and preserve all previous artifacts. The script never edits a verdict.

JSON `parts` offsets point into the reviewed claim. `items` offsets point into the unframed excerpt. Both are zero-based Unicode code points with exclusive ends. Never add these offsets to normalized page positions. This check alone cannot prove a quote appears on a page. Use `pages.json` as a separate constraint for that.

## Disagreement review

`scripts/triage_claims.py` is an optional, read-only audit for an existing run. KEEP uses the original claim. FIX uses its final correction. KILL stays in the original ledger and is excluded from this audit. Use a fresh reviewer for each prompt. Never include prior answers, verdicts, or expectations in a prompt. A single model family can repeat the same error in separate sessions.

Use the exact generated keys. They bind the source, wording and segmentation. Save only plain answer lines as UTF-8, up to 16 MiB per file. Each review protocol is separate from `coverage.txt`. The following lines illustrate the syntax for hypothetical keys.

| Prompt | Example line | Contract |
|---|---|---|
| `whole` | `K S MATCH` | One S, I or C per claim. Use MATCH for S. Otherwise use NUMBER, TIME, SCOPE, LINK or OTHER. |
| `parts` | `K.2 I` | One S, I or C per numbered part. Any C yields C, otherwise any I yields I. All parts must be S to yield S. |
| `review` | `K S 1,3 -` | S requires one or more distinct supporting passage numbers from this row. |
| `review` | `K I - 2` | I identifies a material unsupported claim part. |
| `review` | `K C 3 2` | C requires both contradictory passage numbers and the affected part. |

S means full support, I insufficient and C explicit contradiction. S versus I/C is a `support_split`. I versus C is a `reason_split`. Both go to review. If all labels agree, the shared assessment stands as advice without a new passage check. Missing or malformed initial replies require repair. They are listed on stderr and excluded from the review prompt. Other valid disagreements can proceed. The JSON `repairs` list names the failed stage and the relevant range of passage or claim part IDs. Unknown keys invalidate the affected response batch. Never use one answer as a fallback for a missing one.

Only the review prompt numbers passages. Passage IDs map to half-open Unicode offsets in the original excerpt. A gap points into the reviewed claim. Both start at zero. IDs resolve existing text, which can still be irrelevant. These references do not establish presence on the web page. For that check, use the separate snapshot workflow.

Without `--review`, unresolved disagreements have label `pending`. Malformed replies or invalid passage numbers yield X or unassigned line numbers. Incomplete audits exit with status 1. A complete audit can still contain I or C. A prompt for an empty queue prints no source text to stdout. The script makes no network requests, changes no verdicts and creates no files.

## Budgeted review

Use `scripts/plan_review.py` with the same saved run, whole and parts files as above. Select a positive `--budget` of claims and a fixed integer `--seed`. Use one `--policy` per run.

- `random` draws uniformly without replacement from complete initial pairs.
- `splits` draws uniformly from the two kinds of disagreement together. Unfilled slots stay unused.
- `mixed` requires `--reserve` from 1 to the budget. It sets aside that many slots for agreements and assigns the rest to disagreements. Shortages in either pool spill into the other. Within agreements, split the available slots evenly between shared support and shared non-support. Randomly assign an odd slot when both groups have room. Use spare slots in the larger group if the smaller is exhausted.

Within each pool, the program draws from sorted keys and shuffles the combined list. The JSON includes selected IDs, unselected count, repairs, unused slots and group counts. Each group's probability is the marginal chance of including one member over repeated draws, before any odd-slot tie break. Empty groups have null probability. A group with probability zero cannot tell you its error rate. No policy certifies unreviewed claims.

Keep the input files, command, Python version and selected IDs together. Use `--prompt` separately to produce a blind prompt containing only selected source material. Never share it publicly. Use the review answer syntax above and pass the reply as `--answers audit.txt --json` to the **same planner**. This validates the selected IDs and evidence coordinates, including agreements. It cannot detect a reply from another draw with the same IDs. Keep this file separate from the full disagreement review. Missing initial pairs stay on the repair list. Unknown first-pass keys stop sampling. This plan does not alter an existing verdict or ledger.

For an independent human reading, `--packet-out packet.json` writes a new file containing the selected claims, their parts and numbered source passages in draw order. Only an authorized reviewer should open this file. Use `community/proof.html` offline and download the return. With the same inputs and sampling options, `--return-in review-return.json --json` checks the ordered selection, text fingerprint and evidence positions. The result is advisory. A return is separate from an in-progress draft, text answers and the older review-v1 export. See the [proof room guide](../../../docs/proof-room.md).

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
| T1-02 | FIX | — | quote found, gap: «55 districts» conflicts with “57 districts” | The survey covered 57 districts. |
| T1-03 | KILL | quote-not-found | page loads; no such sentence; closest: "…" | — |
```

- `Verdict` ∈ `KEEP`, `FIX`, `KILL`.
- `Reason` (KILL only) ∈ `dead-link`, `quote-not-found`, `not-supported`, `outdated`, `no-source`.
- `Evidence` must say whether the quote was found at the URL. "Looks right" is not evidence.
- `Correction` (FIX only) contains a complete sentence justified by the located original source. Identify the evidence for the correction.
- For FIX and `not-supported`, put the affected phrase from the claim in Evidence as `gap: «…»` when it can be uniquely located. Escape literal table pipes as `\|`. Describe the missing relationship when there is no single span.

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

## Source map (optional, after the report)

Run `python scripts/source_map.py RUN --out sources.json` on a saved run. Open `community/switchboard.html` offline. Only citation IDs, report line numbers and ordinal page and host groups enter this private map. Each page loses its fragment only. Host grouping combines paths and ports but keeps different subdomains. This check cannot infer support from co-occurrence. For a line that depends on a single entry point, revisit the reporter's source, date and exact passage. To trace one body line, add `--line N` and optionally `--against sources.json` to compare the unedited map with the current export. An identical structure cannot prove identical text. Only add `--excerpts` in a private terminal to see the still-connected quotes. See [the grouping rules](../../../docs/source-map.md).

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
