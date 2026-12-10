# Example run: China's visa-free entry in 2026

This folder is one complete cite-or-die run, committed **unedited**. It is the only run we did on this topic; nothing was re-run or cherry-picked.

| | |
|---|---|
| Command | `/cite-or-die:research China's visa-free entry for foreign visitors in 2026: which commonly repeated claims are actually true?` |
| Date | 2026-12-10 · about 15 minutes wall-clock |
| How | Claude Code, headless (`claude -p … --plugin-dir`), plugin v0.1.0 (pre-release build), default agent models (reporters `sonnet`, fact-checkers `opus`, editor `sonnet`) |
| Result | **58 claims · 53 kept · 3 fixed · 2 killed** (both `not-supported`) |

## Read it in this order

1. [`brief.md`](brief.md) — the question split into 5 non-overlapping tracks.
2. [`ledger.md`](ledger.md) — every claim and its verdict. Killed and fixed rows are struck through.
3. [`report.md`](report.md) — written only from the 56 surviving claims.
4. [`tracks/`](tracks/) and [`verdicts/`](verdicts/) — the raw reporter files and the fact-checker tables.

## What the fact-checker caught

- **Hainan:** "61 countries since 9 Feb 2024" mixed up two dates. The list was 59 until 20 Aug 2026, when two countries were added. → FIX
- **Russia trial:** the claim gave the announced end date (14 Sep 2026) without the 20 May 2026 extension to 31 Dec 2027. → FIX
- **Two mutual-exemption claims** cited a quote that was only the list page's "updated on" line, which supports nothing. The rows were on the page — the claims were probably true — but without the right quote they cannot be kept. → KILL

## Honest notes about this run

- On the author's machine a local, user-level hook (not part of this plugin) blocked the editor subagent's Write call. The editor returned the report as text and the Managing Editor saved it verbatim. The released v0.1.0 skill now handles this case explicitly.
- The ledger in this run has no access-date column, so the report's Sources list omits dates. The released skill passes the track files to the editor so it can include them.
- Most sources are Chinese government pages, so quotes stay in Chinese while claims are in English. That is by design.
- Facts are as of 2026-12-10. Policies change; re-run before relying on them.
