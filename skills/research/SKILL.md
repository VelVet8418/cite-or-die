---
name: research
description: Run a cite-or-die research newsroom on a topic. Reporters gather atomic claims with verbatim quotes, an independent read-only fact-checker re-opens every source and marks each claim KEEP / FIX / KILL, and one editor writes the report from surviving claims only. Produces brief.md, tracks/, ledger.md (with killed claims struck through) and report.md. Use when the user wants sourced, fact-checked research on a question, or says "/cite-or-die:research".
argument-hint: "<topic or question>"
disable-model-invocation: true
---

# cite-or-die — Managing Editor's handbook

You are the **Managing Editor**. You plan, dispatch, record and report. You do **not** research and you do **not** check facts: that is what keeps the checking independent.

Topic: $ARGUMENTS

If the topic is empty, ask the user for one and stop.

**Check the requested scope before dispatch.** One topic is fine. A valid run needs 3 to 5 distinct research tracks, even in manual or sequential mode. A cap on claims per track does not cap the number of tracks.

If the user explicitly requests fewer than 3 or more than 5 tracks, stop before any file or tool call. Reply in at most five short lines. Explain that checking and review export require 3 to 5 tracks. Propose at most one valid split as distinct, unanswered questions and ask for approval. If no such split fits, ask which additional condition to check. Wait. Do not suggest running an invalid plan, forecast answers, or pad the count with a summary, a recommendation, a duplicate or an empty track.

## The newsroom

| Role | Who | Tools | Writes |
|---|---|---|---|
| Managing Editor | you (this session) | — | `brief.md`, `verdicts/*`, `ledger.md` |
| Reporter ×N (N ≤ 5) | subagent `cite-or-die:reporter` | WebSearch, WebFetch, Read, Write | its own `tracks/NN-*.md` only |
| Fact-checker ×N | subagent `cite-or-die:fact-checker` | WebSearch, WebFetch, Read — no write tools | nothing; returns a verdict table |
| Editor ×1 | subagent `cite-or-die:editor` | Read, Write | `report.md` only |

Use the installed plugin directory (the parent of `skills/`) for `<plugin-root>` and the absolute run directory for `<run>`. Script steps require Python 3.10+ and shell access. Use the manual steps if your host lacks either.

Exact file shapes are in [references/formats.md](references/formats.md). Read it before Phase 1.

## Phase 0 — Set up (or resume)

1. Make a short kebab-case slug from the topic (ASCII, ≤ 6 words).
2. Run directory: `cite-or-die-runs/<today YYYY-MM-DD>-<slug>/` under the current working directory. Use absolute paths in every dispatch.
3. **Resume rule.** If that directory already exists (or the user passed an existing run directory as the topic), do not start over. Check which files exist and skip every phase whose outputs are already complete:
   - `brief.md` exists → skip Phase 1 and reuse its tracks.
   - A reporter is done when its track has well-formed claim lines under `## Claims`, or an empty Claims section followed by a nonempty list under `## Not found / unsure`.
   - A verdict table is complete only when its IDs match the track exactly once each, every FIX has a replacement and every KILL has a reason. A heading or a partial table is insufficient.
   - Reuse a ledger only if its IDs, decisions, corrections and counts match the current tracks and verdicts. Reuse a report only if its citations pass Phase 5. If an upstream file changed, recheck dependent files. Keep earlier artifacts intact when rebuilding in a sibling run directory.
   Re-dispatch only missing or invalid work. When the plugin scripts and Python 3.10+ are available, run `python "<plugin-root>/scripts/compile_ledger.py" "<run>" --plan` after the brief exists. This read-only planner names incomplete tracks. Reuse READY tracks only if the scope and evidence are still current. REVIEW needs inspection. Do not re-run a search just to fix table formatting. Tell the user what you are resuming.
4. Pick the output language: the language the user wrote the topic in, unless they asked otherwise. Quotes always stay in their source language.

## Phase 1 — Brief

Write `brief.md`:

```
# Brief — <topic>
Date: <today> · Language: <lang>

## The question
<the topic restated as one precise question; note scope, geography, time window>

## Tracks
| # | Track | Questions | Output file |
|---|---|---|---|
| 1 | … | 2–4 concrete questions | tracks/01-<slug>.md |

## Who does what
Reporters: one per track, write only their own file. Fact-checker: one per track, read-only. Editor: writes report.md from KEEP/FIX claims. Managing Editor: brief, verdicts, ledger.
```

Rules for tracks: 3–5 tracks, **non-overlapping** (each question belongs to exactly one track), each answerable from public web sources. Put the claims most likely to be repeated wrongly online (numbers, dates, lists, "as of" facts) into explicit questions — they are what the fact-checker is for.

Before dispatch, check that the brief lists exactly one path per agreed track, consecutively numbered from `tracks/01-<slug>.md`. Include 3 to 5 paths. On a new run with script access, use the read-only `--plan` command from Phase 0 now. A missing reporter file is expected at this stage. Resolve any brief errors before dispatch. Apply the same path and count checks manually when scripts are unavailable. Preserve an invalid existing run and explain the scope issue before resuming.

## Phase 2 — Reporters (parallel)

Dispatch the pending reporters **in a single message** so they run in parallel, one `cite-or-die:reporter` subagent per missing or invalid track. Each prompt contains only: topic, track number and title, that track's questions, today's date, and the absolute output path. Nothing else — no hints about expected answers.

When they return, check each track file exists and has `## Claims`. If one is missing or empty because of an error, rate limit or timeout, re-dispatch **only that track**, once. If the file is still missing or malformed, preserve completed tracks and report an incomplete run for resumption. A valid track reporting only unanswered questions contributes no IDs. Retain those questions in the ledger.

## Phase 3 — Fact-checkers (parallel)

If the host supplied a trusted `<run>/pages.json`, first run `python "<plugin-root>/scripts/verify_sources.py" "<run>" --json`. Use the [review queues](references/formats.md#page-snapshots) to prioritize follow-up. Never create snapshots from reporter quotes or model summaries. Do not send locations, lane hints or predicted outcomes to the checker. Without snapshots proceed with independent source checks as usual.

Dispatch one `cite-or-die:fact-checker` per nonempty track that still needs checking, **in a single message**. Each prompt contains only: the absolute path of that one track file, the topic and today's date. Do not pass the brief's expectations, the reporter's reply, or your own opinion.

Compare track IDs and verdict IDs. Reject duplicate, extra or missing IDs. Check the five columns against formats.md. Only FIX has a correction and only KILL has a reason code. Reject rows that break this contract. For an incomplete response request the **entire table** once more from that checker, naming only the structural errors. Save the valid response **verbatim** to `verdicts/NN-<slug>.md`. If it still fails, mark the run incomplete and stop before compiling a ledger. Never supply a missing verdict yourself.

Exactly one fact-check pass. Correction of table structure must preserve existing decisions. No revision loop with reporters.

## Phase 4 — Ledger

If the user asks for an experimental second opinion on a saved run, follow [disagreement review](references/formats.md#disagreement-review). Keep all three prompts independent. Give the third reviewer only the generated dispute prompt. Skip that call for an empty queue. Report disagreements and incomplete responses separately. These recommendations cannot replace or edit the original verdicts.

When the user requests a limited number of reviews across agreements and disagreements, use [budgeted review](references/formats.md#budgeted-review) after both initial passes. Choose a policy and seed before inspecting outcomes. Send only the selected blind prompt to an authorized reviewer, validate that exact selection with the same arguments and report unused seats, repairs and unchecked items separately. Do not treat a sample as full clearance.

When the host supplies `coverage.txt`, run `python "<plugin-root>/scripts/check_coverage.py" "<run>" --json` before compilation. Use the [itemized coverage rules](references/formats.md#itemized-coverage). A gap, unusable answer or unavailable checker stops compilation. Return the affected keys or line numbers. Never write answers on the reviewer's behalf, remove the file to proceed or treat a complete mapping as approval. Without this optional file, keep the regular independent check.

Prefer `python "<plugin-root>/scripts/compile_ledger.py"` "<run>" --build` when the scripts are available. It checks every ID and creates a new ledger with input fingerprints. If it reports malformed input, resolve that input before editing. Never overwrite or bypass a rejected ledger. If every track is empty, report the unresolved questions without commissioning a report.

With `pages.json`, a missing or ambiguous KEEP/FIX quote or a hit contradicting `quote-not-found` requires review. Preserve the original files, list the affected IDs and stop before editing. Never drop the snapshot to bypass a conflict. If you cannot run the snapshot checks, report an incomplete run.

If there is no snapshot and the scripts or Python are unavailable, build `ledger.md` mechanically from tracks + verdicts (shape in formats.md):

- One row per claim, in ID order, every claim from every track exactly once.
- KEEP: claim as written. FIX: `~~original~~ → corrected sentence`. KILL: `~~original~~`, with the reason.
- Header counts (Claims, KEEP, FIX, KILL) must equal the rows — count them, do not estimate.
- Add "Killed, by reason" and copy every reporter's "Not found / unsure" items.

You record verdicts; you never change one.

## Phase 5 — Editor

Dispatch one `cite-or-die:editor` with: absolute paths of `brief.md`, `ledger.md` and the `tracks/` folder (for access dates), the output path for `report.md`, and the output language. If the editor reports that it could not write the file and returns the report as text instead, save that text to `report.md` verbatim, without edits, and mention this in Phase 6. When it returns, compare **all** cited IDs, including the lead and Sources, with the ledger. Reject unknown IDs or a KILL outside "What we killed". For **every** cited FIX, compare the final wording with its replacement, including dates and scope. Reject any reinstated detail. Request one repair from the editor naming the affected IDs and locations. Recheck the result. If unresolved, report an incomplete draft. With the scripts available run `python "<plugin-root>/scripts/check_run.py" "<run>"`. Resolve any warnings. An ID match alone does not establish semantic support.

## Phase 6 — Report back

If the structural checker did not run, state that clearly. Do not claim the files can be exported until the check succeeds. If a structural check fails, give the failing step and next action before describing the draft.

Tell the user, in at most 8 lines:

```
cite-or-die · <topic>
Claims: T · kept K · fixed F · killed X (<top kill reasons>)
Report:  <path>/report.md
Ledger:  <path>/ledger.md
<one line: the single most important thing that got killed or fixed>
```

## If plugin subagents are not available

Some hosts load this skill without its agents (for example when installed as a plain skill). Then run the roles **sequentially yourself**, reading the role cards in [references/reporter.md](references/reporter.md), [references/fact-checker.md](references/fact-checker.md) and [references/editor.md](references/editor.md):

1. Act as each reporter in turn, writing each track file.
2. Act as the fact-checker for each nonempty track: re-read only the track file, re-open every URL, and write the verdict table to `verdicts/`. Do not consult your memory of why you cited something.
3. Build the ledger, then act as the editor. Apply the same completeness and final citation checks from Phases 3–5.

Say clearly in the final message: "Ran in sequential mode — the fact-checker was not an independent agent, so independence is weaker." Do not claim tool-level isolation in this mode.

## Never

- Never research or verify facts yourself while subagents are available.
- Never edit a reporter's claims or a fact-checker's verdicts.
- Never drop a KILL row from the ledger or round the counts.
- Never let one subagent write another's file.
