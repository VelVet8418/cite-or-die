# Benchmark protocol (pre-registered)

Frozen 2026-12-11, before any scored run. Git tag `v0.1.1` marks the frozen state. Any later change to this file is a protocol amendment: it is listed at the bottom with its date and reason, and results produced under the earlier protocol are kept as they are.

## Bench B: the fact-checker on DeepFact-Bench

**Question.** The cite-or-die fact-checker method finds a source, quotes it, and treats a claim with no quote as unsupported. How well does it judge claims in deep-research reports, measured the way the DeepFact paper measures verifiers?

**Data.** DeepFact-Bench v1.0.0 test split, from Hugging Face `kkkevinkkk/DeepFactBench` (MIT).
- 621 claims from 15 reports in 5 domains.
- Human labels: 381 supported, 157 contradictory, 83 inconclusive.
- The data is not re-hosted here. `bench/deepfact/data.py` downloads it and checks it against `DATA_SHA256.txt`:
  - `test.json`: `d686843ad65a0391f735105ef7d22b56e6fd733f91b79fbc8acc6cd04f9ccd9d`
  - `test_reports.json`: `784f1d56a4bed1a4259f9b4a0f3fd78962d410fcd95377db94982416041bd91e`

**Task.** For each claim, the checker receives three things:
- the report topic;
- the full report, given as context and not as evidence;
- the one target sentence.

It must end its reply with a JSON line containing `label` (SUPPORTED, CONTRADICTORY or INCONCLUSIVE), a `native` KEEP/FIX/KILL verdict, the evidence URL, a verbatim quote, and the reason.
- The instructions are in `bench/deepfact/prompt.md`, sha256 `b05598b4fcb00eb3b16a03b6530622d737aeaf6dab808984aadceab93bd70526`.
- The prompt is the fact-checker card adapted to claims that carry no URL. It is byte-identical to the prompt used in the unscored pilot.
- Results are labelled **"cite-or-die fact-checker method + DeepFact bench wrapper"**. They are not presented as an unchanged plugin run.

**Configurations.** Each claim runs as one headless Claude Code session with effort `high`.

| ID | Model | Tools |
|---|---|---|
| B1 | GLM-5.4 | WebSearch, WebFetch |
| B2 | GLM-5.3 | WebSearch, WebFetch |
| B3 | GLM-5.3-Flash | WebSearch, WebFetch |
| B4 | Claude Opus 5.5 (Claude Code alias `opus`) | WebSearch, WebFetch |
| B5 | GLM-5.4 | none (closed-book ablation) |

- **Model access.** GLM runs through Zhipu's Anthropic-compatible endpoint; Claude runs through the author's gateway.
- **Fetched-page reading.** Claude Code reads fetched pages with its small model: GLM-5.3-Flash for the GLM runs, Claude Haiku 5.5 for the Claude runs.
- **Session isolation.** No user settings, hooks, MCP servers or CLAUDE.md files are loaded (`--setting-sources ""`, `--strict-mcp-config`).

**Stages**
1. **Stage 1 (screening).** 150 claims × B1–B5.
   - The claims are a stratified sample over label × domain (largest-remainder allocation), drawn with seed `20261211`.
   - The ID list is in `bench/deepfact/sample_ids.json`, sha256 `b4de2b06674a515822096049d1d9a1d84a563700741ba063a825fb3119d1cbc8`.
   - Composition: 91 supported, 39 contradictory, 20 inconclusive.
   - Run order: B4, B5, B2, B3, B1.
2. **Stage 2 (comparable).** All 621 claims for one GLM configuration.
   - It is chosen by this rule: the highest Stage-1 binary accuracy among B1–B3. If the top two are within 1.0 point, the one with the lower mean input tokens per claim wins.
   - Stage-1 records are reused.
   - Claude (B4) is not run in Stage 2. That was a budget decision, made before any results.

**Only Stage-2 numbers are placed next to the paper's numbers.** Stage-1 numbers are always labelled "screening subset, n=150".

**Rules decided in advance**
- **Time cap.** Each claim gets 25 minutes of wall-clock time, the same for every configuration. A timeout is scored **wrong** and is not retried.
- **Retries.** An error exit, a missing or unparseable final JSON line, or a model mismatch gets one retry. If the retry fails too, the claim is scored wrong.
- **Model check.**
  - A GLM run may only use its configured model plus GLM-5.3-Flash.
  - A Claude run must use `claude-opus-5-5`. It may add Claude Haiku 5.5, and may add `claude-opus-5` only after Claude Code's built-in refusal fallback.
  - Such fallback items are kept, flagged and counted. Accuracy without them is also reported.
- **Contamination.**
  - A PreToolUse hook denies any WebSearch/WebFetch call that touches the dataset, its repository, the DeepFact paper (arXiv 2603.05912, ACL 2026.acl-long.1586) or the string "deepfact".
  - Every fetched URL and search query is scanned afterwards. The scan also covers GLM's server-side webReader calls, which no local hook can block.
  - Any item that touched a blocked source is scored **wrong**, and the count is reported.
- **Concurrency.** At most 3 runs at once per provider and 4 in total (machine RAM). Gateway 429s are retried by the CLI and counted.
- **The pilot.** It was unscored: 20 claims on Claude and 13 on GLM-5.4, drawn with seed 7. It measured only cost and checked that the pipeline worked. Its accuracy was neither computed nor looked at.

**Metrics.** These are computed by `bench/deepfact/score.py` over every ID in the stage. Missing, failed, timed-out and contaminated items count as wrong.
- **Primary: binary accuracy.** SUPPORTED vs. {CONTRADICTORY, INCONCLUSIVE}, the same merge as the paper. A 95% bootstrap CI (10,000 resamples, seed 0) is reported with it.
- **Also reported:**
  - supported-class precision, recall and F1 (as in the paper);
  - 3-way macro-F1;
  - accuracy on adversarial items;
  - accuracy on completed items only;
  - accuracy excluding refusal fallbacks;
  - the 3-way confusion matrix;
  - mean tokens in and out, and mean wall time per claim.

**Publication.** All records and scores are committed under `bench/results/`, including configurations that lose, and every published number can be recomputed from them alone (`score.py` reads the records, never the transcripts). The raw session transcripts (`*.stream.jsonl`, about 1.1 GB) ship as a release asset rather than in the tree — [bench-logs-2026-12-16](https://github.com/VelVet8418/cite-or-die/releases/tag/bench-logs-2026-12-16); see amendment 5. The scores are not tuned, re-run or selected after the fact. Before publishing, local paths and presigned query strings are stripped by `python -m bench.lib.scrub`, and the records contain no secrets.

## Amendments

1. **2026-12-11, about 14:30 (UTC+8), before any score was computed: the total concurrency cap is raised from 4 to 6 live sessions.**
   - The raise applies while free RAM stays at or above 2.5 GB. The user had freed memory.
   - The per-provider cap stays at 3.
   - This is a resource-only change: it affects wall time, not what any run sees or how it is scored.
2. **2026-12-11 14:10 (UTC+8): B5 (closed-book) gets its own prompt, `bench/deepfact/prompt-closedbook.md` (sha256 `5b6596b109bcaf89e86b0ae018d79c8de470f029c1f2b77d877df4c949958a18`).**
   - The new file is the frozen `prompt.md`, byte for byte, plus an appended "Closed-book run" note: no tools, judge from knowledge, still end with the JSON line.
   - **Reason:** the frozen prompt requires web evidence. With no tools, all of the first 7 B5 claims ended after one turn without a verdict (pipeline broken, not a model result). Those 7 records were deleted unscored, and B5 restarts from zero.
   - Web configurations (B1–B4) are unaffected. No score had been computed for any configuration when this change was made.
3. **2026-12-11, about 17:15 (UTC+8). Rule: connection-level failures are re-run once.**
   - **Trigger.** A claim qualifies when both attempts failed with a connection-level API error (ECONNREFUSED, ECONNRESET, ETIMEDOUT, ENOTFOUND) before the model produced any output, meaning the record lists no model. Such a claim is re-run once after connectivity is restored.
   - **Scope.** This applies to every configuration. The failed record is kept as `*.infra-failed.bak`.
   - **When it was decided.** The rule was set before any accuracy for any configuration had been viewed.
   - **Why the rule is fair.** These claims carry no information about difficulty, so re-running them cannot bias the result.
   - **Why the change.** A local network outage around 16:30–17:00 made 9 of the 150 B4 claims fail with ECONNREFUSED.
   - **If the re-run fails again.** The claim stays scored wrong, as before.


4. **2026-12-14 19:20 (UTC+8), before any B6 claim has been run: a sixth configuration, B6, tests one prompt rule against B3.**
   - **B6 = B3 in every respect except the prompt file.** Same model (GLM-5.3-Flash), same tools (WebSearch, WebFetch), same effort, same isolation, same time cap, same retry, model-check, contamination and scoring rules. Config id `B6` in `bench/lib/runner.py`.
   - **Prompt.** `bench/deepfact/prompt-abstain.md`, sha256 `c71a602279bac8d75e14899ffdfc2ee23d67dbb4655c13432845efdd91b9a3fe`. It is the frozen `prompt.md`, byte for byte, plus one appended section, "Evidence-sufficiency check": before SUPPORTED or CONTRADICTORY may be written, the material elements of the claim (quantity, direction, scope, attribution) are listed and each must be settled by text actually quoted; if any element is not, the label is INCONCLUSIVE.
   - **ID set.** All 621 claims — the same set B3 ran in Stage 2, so the two are directly comparable. Stage-1 records are **not** reused: B6 runs every claim fresh.
   - **What motivated it.** The post-hoc descriptive analysis in `bench/results/deepfact/ANALYSIS.md`: across B1–B5 the INCONCLUSIVE label is used anywhere from 4.0% to 53.3% of the time against a true rate of 13.3%, B3 under-uses it by 2.4× on the full set, and 9.5% of all B3 items are "dangerous errors" (a true contradictory or inconclusive claim called SUPPORTED). That analysis is descriptive and selects nothing; it is hypothesis generation. The test below is what is pre-registered.

   **Predictions, written before the run** (B3 full-set values in brackets):
   - **H1 (primary).** 3-way recall on the inconclusive class rises to **≥ 30%** [B3: 13/83 = 15.7%].
   - **H2.** Binary accuracy **falls**, to somewhere in **76–82%** [B3: 82.8%]. Stage-1 abstention rate correlates with binary accuracy at r = −0.72: the primary metric rewards not abstaining, so buying recall on the inconclusive class should cost binary points.
   - **H3.** The dangerous-error rate **falls** below **9.5%** [B3: 59/621].
   - **H4.** 3-way macro-F1 **rises** above **0.600** [B3: 0.5999].

   **Adoption rule, fixed before the run.** The abstain rule becomes the plugin's default fact-checker prompt **iff H1 and H3 both hold and binary accuracy falls by no more than 6.0 points** (i.e. stays ≥ 76.8%). 6.0 points is the width of B3's own 95% CI (79.7–85.7); paying more than the measurement uncertainty of the number being replaced is too much. If the rule is not adopted, B6 is published anyway, as a negative or mixed result, with every record.

   **B3's published numbers do not change.** B6 is an additional configuration, not a re-run, and nothing in this amendment touches `prompt.md`, B1–B5, or any score already committed.

5. **2026-12-15, after B1–B5 were scored and while B6 was running: raw transcripts move from the git tree to a release asset.**
   - **What changed.** `bench/results/**/*.stream.jsonl` is no longer committed. Everything else — every per-claim record, every score file, every report and ledger — stays in the tree.
   - **Why.** The transcripts are 1.07 GB, 99.4% of the results directory, against 6.1 MB for the records and scores that the numbers actually come from. `bench/deepfact/score.py` reads only the records, so dropping the transcripts from the tree removes nothing that is needed to recompute a published number.
   - **Consistency.** B4 and B5 transcripts had already been committed while B1–B3 and Bench A had not. One rule now covers all of them: none are in the tree, all are in the release asset.
   - **What this does not change.** No record, score or reported number is affected, and no result is withheld: the transcripts are published, just not inside the repository.
   - **Published 2026-12-16** as [bench-logs-2026-12-16](https://github.com/VelVet8418/cite-or-die/releases/tag/bench-logs-2026-12-16): seven tarballs, one per configuration, 1958 logs, 249 MB gzipped, with `SHA256SUMS`. Packed by `bench/lib/release_logs.py`, which refuses to write a file the scrubber would still change — checked byte-for-byte at pack time, not just per directory.


6. **2026-12-15 11:30 (UTC+8), while B6 was running: the contamination scanner no longer flags Claude Code's own page cache.**
   - **The defect.** The blocklist includes the bare string `deepfact`. Claude Code caches a fetched page on disk and the model may re-read it with a `file://` URL. That cache path contains this benchmark's own output directory name — `bench/results/deepfact/<cfg>` — so the scanner flagged the run for touching itself. One B6 item, `construction_A-Sys#289#487`, was hit: of the 33 sources it touched, the other 32 are ordinary academic pages (arXiv, Semantic Scholar, ScienceDirect, ACM) and none is blocked.
   - **The fix.** A `file:` URL under a `/tool-results/` directory is not treated as a source the checker reached for. Everything else is unchanged; `file:///C:/data/deepfact/test.json` is still blocked.
   - **Why this opens no blind spot.** Such a cache file can only be produced by a WebFetch call, and that call is itself logged and scanned. If the checker had fetched the dataset or the paper, the originating URL would be flagged — and the PreToolUse hook would have denied it first. The cache read is never the only trace.
   - **Scope.** B1–B5 made no `file://` calls at all: re-scanning all 1221 published records with the corrected scanner changes nothing (`python -m bench.deepfact.rescan <cfg> --check`). No published number moves.
   - **Applied uniformly.** The running B6 process holds the old scanner in memory, so records written before and after this change carry verdicts from different instruments. Before B6 is scored, every one of its 621 records is re-scanned with the corrected scanner by `bench/deepfact/rescan.py`, which rewrites only the `contaminated` field.
   - **Decided before any B6 accuracy was computed.** No score file exists for B6 at the time of this change.
7. **2026-12-15 18:40 (UTC+8), while B6 was running: the scrubber learns two forms it was missing, found by auditing records it had already cleaned.**
   - **What it missed.** `PATH_RE` needs a path with its separators intact. Two forms do not have them: Claude Code's **project slug**, where every separator is flattened to a dash (`C--Users-<user>-Desktop------github-...`), and a directory name the model mentions **in prose** ("the non-ASCII characters (…) in the directory path"), which is not a path at all. 7 Bench A transcripts carried the slug, 22 occurrences; it contains the OS username.
   - **The fix.** A `SLUG_RE` requiring the literal `--Users-` segment, plus a runtime rule that redacts any non-ASCII component of this repo's own absolute path. Those names are read from `__file__` at import; `scrub.py` is itself published, so hardcoding them would print exactly what they remove. A test asserts they never appear in its source.
   - **What must not move.** The records exist to show what evidence was fetched. `bench/tests/test_scrub.py` pins the false positives found in the same audit: the ScienceDirect id `S1350449524001993` and `"estimated_tokens":13504` both contain the username as a substring and are left alone, as are `agc.org/sites/.../users/user50797/` and `ijasit.org/index.php/home/...`. 375 files still carry their ScienceDirect evidence links after the pass.
   - **Not a leak that shipped.** The slug was only ever in `*stream.jsonl`, which `.gitignore` keeps out of the tree (amendment 5). It is fixed before the release asset is built, not after.
   - **No number moves.** Scrubbing rewrites only paths, URLs and directory names. Re-running `python -m bench.e2e.score` after the pass leaves `SUMMARY.json`, `audit.json`, `_fair_diagnostic.json` and `_label_counts.json` byte-identical. Bench B configs B1–B5 needed no change at all (0 files).
   - **Order against amendment 6.** B6 is re-scanned *before* it is scrubbed: scrubbing turns the cache URL into `file:///<workdir>`, which no longer matches the `/tool-results/` exclusion. Both orders reach the same verdict — the blocklist term lives in the slug, so a scrubbed path is clean either way — but the re-scan is run on the text the scanner was written against.
8. **2026-12-15 20:40 (UTC+8), after B6 was scored: a config directory holds more than records, and the readers now know it.**
   - **What broke.** `score.py` and `verdict.py` both took "every `*.json` that is not `score_*`" to mean "a claim record". That held until `verdict.py` wrote `VERDICT.json` beside the records. The next `score B6 --ids all` then died on `KeyError: 'uid'`, and the verdict's own paired test — wrapped in a `try` so it can never block the grade — degraded silently to `（配对检验跳过：'uid'）`, publishing a report with its McNemar line missing.
   - **The fix.** `records_in()` identifies a record by its shape (a dict with a `uid`), not by its filename. A filename prefix is a guess about names that do not exist yet; a shape is not. An unreadable file is skipped rather than fatal, and the claim it should have carried then appears in `n_missing`, which is reported.
   - **No number moves.** `score_all.json` for B6 is byte-identical before and after the fix, and re-scanning B1–B5 changes nothing. The only artifact affected was the second rendering of `VERDICT.md`, regenerated here with its McNemar line restored (B3 right / B6 wrong on 34, the reverse on 28, exact *p* = 0.5258).
   - **The lesson recorded, not just the patch.** A `try/except` that keeps an optional measurement from blocking a verdict will also keep its own failure quiet. The output is read every time, not assumed.


## Bench A — end-to-end, three arms (frozen 2026-12-13, about 20:15 UTC+8, before any Bench A run)

Spec §5.2/§5.3/§6.1 and plan 2 Global Constraints, with the pre-run amendments marked **[A-n]**. Nothing below has been run yet when this section is committed.

- **Questions.** 12 fixed questions in `bench/e2e/questions.yaml` (6 Chinese Z1–Z6, 6 English E1–E6). None is the v0.1 example topic.
- **Producer [A-1].** `glm-5.3` for every arm (spec said glm-5.4), effort `high`, Zhipu endpoint, same env rules as Bench B (`build_env`, `--setting-sources ""`, `--strict-mcp-config`, never `--bare`). Reason: the author's talk deadline (2026-12-16); GLM-5.3 ran ~3.6× faster per claim than GLM-5.4 in Bench B timing. Every run records the actual model IDs; a run whose IDs are not ⊆ {glm-5.3, glm-5.3-flash} (with glm-5.3 present) is invalid and re-run once.
- **Arms.** Same tools for A1/A2 (WebSearch, WebFetch, Read, Write), same output contract:
  - **A1 single agent:** prompt `bench/e2e/prompts/single.md`.
  - **A2 single + self-check:** `single.md` + `selfcheck.md`, one session.
  - **A3 newsroom:** `/cite-or-die:research <question>` with `--plugin-dir <repo>` (skills/agents byte-identical to tag v0.1.1), `--permission-mode bypassPermissions`, empty per-run directory; all plugin model aliases resolve to glm-5.3.
- **Output contract (A1/A2).** Every factual sentence ends with `[n]`; final `## Sources` list `n. Org — URL`. A3 uses `[T#-##]` IDs, mapped to URLs via its ledger/track files.
- **No Bash [A-5].** Every Bench A session reads untrusted web pages under bypassPermissions, and its env holds the API key, so every command passes an explicit tool list without Bash: A1/A2 `WebSearch,WebFetch,Read,Write`; A3 `WebSearch,WebFetch,Read,Write,Edit,Glob,Grep,Task,Skill` (the plugin agents need only WebSearch/WebFetch/Read/Write); grader and audit `WebFetch`. Verified by an init-only pre-check that the slash command and the 3 plugin agents still load.
- **Background subagents [A-6]** (added 2026-12-13 about 21:45 UTC+8, before any A3 run). A cite-or-die smoke run on the gateway showed headless `-p` stops background subagents 10 minutes after the main turn ends ("Background tasks still running 10m after the last turn ... stopping them"); the newsroom's reporters ran past that and were killed with only `brief.md` written. Every producer session therefore sets `CLAUDE_CODE_PRINT_BG_WAIT_CEILING_MS=0`, so CAP_S (A3: 120 min) is the only clock. A haiku smoke test confirmed the main agent resumes and finishes after its background subagent returns. Applies to all three arms; A1/A2 launch no subagents, so it changes nothing for them.
- **Caps.** 60 min wall per A1/A2 answer, 120 min per A3 answer. A timeout or a run with no report is an **empty report**: zero supported sentences, counted and listed.
- **Failures.** An errored or invalid-model run is retried once (connection-level failures follow amendment 3).
- **Run order [A-3].** Question-major: Z1 Z2 Z5 E1 E2 E6 (the gallery set) then Z3 Z4 Z6 E3 E4 E5; within a question A3, A1, A2. Budget case (Flash reporters, Z1 Z2 E1 E2) only if everything else has finished by 2026-12-15 06:00.
- **Normalisation.** Newsroom-only sections ("What we killed", "Still unknown", ledger; and Chinese equivalents) are removed before grading and `[T#-##]` IDs are renumbered to `[n]`, so the grader cannot tell the arms apart. A sentence with several citations gives one pair per citation and is supported if any pair is supported. An uncited sentence containing a digit counts as unsupported.
- **Grader [A-2].** `glm-5.4` (spec said glm-5.3; it must differ from the producer), one session per report chunk, WebFetch only, prompt `bench/e2e/prompts/grade.md`. Labels `supported | partial | unsupported | dead-link`. A deterministic HTTP pre-pass (urllib, 20 s, browser User-Agent) is passed as a hint only. Pairs missing from the grader output are retried once; still-missing pairs are `ungraded` (not supported) and counted.
- **Second-model audit.** `random.Random(20261212)` samples 10% of graded cited pairs; Claude Sonnet (gateway alias `sonnet`) re-grades them blind with the same instructions; label agreement and supported/not agreement are reported. Footnote: the grader is same-family as the producer; cross-family audit on 10%.
- **Metrics per arm.** Primary: citation support rate = supported sentences ÷ all graded sentences (pooled), 95% CI by cluster bootstrap over questions (10,000 resamples, seed 0). Also: per-question mean rate with empty reports as 0; partial, unsupported, dead-link and uncited counts; empty reports; mean tokens and wall time per answer; for A3 the KEEP/FIX/KILL counts from its ledger.
- **Concurrency [A-4].** Lane 2 runs at most 2 live sessions while Bench B is still running (total ≤ 6, amendment 1), and starts only after B2 and B3 Stage 1 are complete; up to 4 once Bench B has finished.
- **Gallery.** A3 runs of Z1, Z2, Z5, E1, E2, E6 are copied unedited (paths scrubbed) to `examples/`.
- **Publication.** As Bench B: every record, log and grade is kept, including losing arms; nothing is re-run or selected after the fact.
