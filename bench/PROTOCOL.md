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

**Publication.** All records, stream logs and scores are committed under `bench/results/`, including configurations that lose. The scores are not tuned, re-run or selected after the fact. Before publishing, personal paths are stripped from the logs, and the logs contain no secrets.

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

