<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/hero-dark.png">
    <source media="(prefers-color-scheme: light)" srcset="assets/hero-light.png">
    <img alt="cite-or-die — a reporter hands note slips to a fact-checker with a red pen; one claim is struck through: KILL, quote not found" src="assets/hero-light.png" width="100%">
  </picture>
</p>

<p align="center"><b>English</b> · <a href="README.zh-CN.md">简体中文</a></p>

<p align="center">
  <b>Research agents that cite — or die.</b><br>
  Reporters collect quotes. A read-only fact-checker reopens the sources.<br>
  This Claude Code plugin gives you a report and a ledger of what changed and why.
</p>

<p align="center">
  <a href="#try-it-in-claude-code"><b>Install</b></a> ·
  <a href="examples/visa-free-china-2026/report.md"><b>Read the report</b></a> ·
  <a href="examples/visa-free-china-2026/ledger.md"><b>Inspect the ledger</b></a> ·
  <a href="examples/README.md">Six more cases</a>
</p>

<p align="center">
  <a href="LICENSE"><img alt="MIT" src="https://img.shields.io/badge/license-MIT-1F1B16?style=flat-square"></a>
  <img alt="Claude Code plugin" src="https://img.shields.io/badge/Claude%20Code-plugin-D9A23A?style=flat-square">
  <img alt="v0.6.2" src="https://img.shields.io/badge/version-0.6.2-C8372D?style=flat-square">
</p>

**58 claims → 53 kept, 3 corrected, 2 cut.** A reporter used “updated on 29 May 2026” to support an exemption’s start date. The link worked, but the quote only dated the list. Follow `T3-11` from the [reporter’s notes](examples/visa-free-china-2026/tracks/03-mutual-exemption.md#claims) to the [checker’s verdict](examples/visa-free-china-2026/verdicts/03-mutual-exemption.md) and [the report’s rejected claims](examples/visa-free-china-2026/report.md#what-we-killed).

[**Compare two excerpts**](https://velvet8418.github.io/cite-or-die/community/) · [Local review desk](https://velvet8418.github.io/cite-or-die/community/#desk) · [Contribute a case](CONTRIBUTING.md) · Interface in Chinese

**[v0.6.2](https://github.com/VelVet8418/cite-or-die/releases/tag/v0.6.2)** · [Set a claim limit before dispatch](#try-it-in-claude-code) · [Download the offline exercise](https://velvet8418.github.io/cite-or-die/#offline) · [Edit two lines after an outage](https://velvet8418.github.io/cite-or-die/community/switchboard.html) · [Map a saved report](docs/source-map.md) · [Sign two proofs in the browser](https://velvet8418.github.io/cite-or-die/community/proof.html) · [Review a sample offline](docs/proof-room.md) · [Pick two stories for review](https://velvet8418.github.io/cite-or-die/community/#shift) · [Rewrite a headline](https://github.com/VelVet8418/cite-or-die/discussions/2) · [Discussions](https://github.com/VelVet8418/cite-or-die/discussions) · [Release notes](CHANGELOG.md)

From a source checkout, run `python scripts/replay_examples.py` with Python 3.10+. The six fictional exercises show how the two passes can disagree, or agree on the same mistake. This replays fixed answers offline. No account or model is needed.

## Try it in Claude Code

[Preview offline](#check-a-saved-run) · [CodeBuddy CLI](#codebuddy-cli) · [Benchmarks and limits](#honest-limits)

**1. Install.** Enter each line separately inside Claude Code. After installation, open a new session in a writable folder.

```text
/plugin marketplace add VelVet8418/cite-or-die
/plugin install cite-or-die@cite-or-die
```

**2. Ask one public question.** One question is enough. The plugin splits it into **3 to 5 distinct research tracks**. For a smaller run, ask for “three tracks, at most one claim per track.” A run limited to one or two tracks cannot pass the checker or export to the review desk.

For a one-claim limit, look for `Max claims per track: 1` in `brief.md`. From the repository root, replace `RUN` with the actual directory and run `python scripts/compile_ledger.py RUN --plan --expect-claim-limit 1`. Run it again after the reporters return. If a track exceeds the limit, keep the files and confirm the scope before checking. The limit counts claim IDs. It cannot cap model usage or cost.

This uses your model quota, subagents, web search and web fetch. The [12-question benchmark](bench/README.md) averaged 39.1 minutes per newsroom run. Choose a topic you can share with search providers.

```text
/cite-or-die:research Check China's 240-hour visa-free transit rules. Use three tracks covering passports, ports and onward travel. Date the official sources.
```

**3. Inspect the result.** Open `report.md` and `ledger.md` under the same `cite-or-die-runs/<date>-<topic>/` folder. Pick a citation in the report, find its ID in the ledger, then compare its quote in `tracks/` with the verdict in `verdicts/`. Read the replacement sentence for a **FIX**. A **KILL** should appear only under “What we killed”.

[Missing command or incomplete run?](#first-run-help) · [Share first-run feedback](https://github.com/VelVet8418/cite-or-die/issues/new?template=first-run.yml)

---

## What the ledger caught

The ledger preserves the reporter’s original wording alongside each correction and rejection. Follow a claim ID to see what changed before publication.

<p align="center">
  <a href="examples/visa-free-china-2026/ledger.md"><picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/ledger-dark.png">
    <img alt="An excerpt (6 of 58 rows) of the real ledger: kept claims in ink, corrected claims underlined with the correction, killed claims struck through in red with the reason" src="assets/ledger.png" width="100%">
  </picture></a>
</p>

Four of the five edits in the visa run illustrate how the ledger works.

- **FIX** [T4-14](examples/visa-free-china-2026/verdicts/04-regional-special.md) — "China announced a 30-day visa-free trial for Russian citizens from 15 September 2025 to 14 September 2026." Accurate when announced, but the end date was extended on 20 May 2026 to **31 Dec 2027**. The checker rewrote the line so the stale date can't be quoted on its own.
- **FIX** [T4-01](examples/visa-free-china-2026/report.md#regional-and-special-schemes) — "Hainan's visa-free scheme covers ordinary-passport holders from 61 countries, for up to 30 days, effective from February 9, 2024." Two dates merged into one: the list was **59** until 20 Aug 2026, when two countries were added.
- **KILL ×2** — `T3-11` and `T3-12` both cited the same update notice. The checker found relevant rows elsewhere on the page and recorded why the submitted quotes failed.

Why bother? Because citations are where AI research breaks. In a benchmark of 14 models, even the strongest kept link validity above 94% yet reached only **39–77%** factual accuracy on what they cited ([arXiv 2605.06635](https://arxiv.org/abs/2605.06635)), and in another study **3–13%** of cited URLs have no archive record and likely never existed ([arXiv 2604.03173](https://arxiv.org/abs/2604.03173)). A link that resolves is not a source that agrees.

## How it works

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/flow-dark.png">
    <img alt="Four steps: the Managing Editor writes a brief; up to five reporters gather claims with verbatim quotes in parallel; a read-only fact-checker marks each claim KEEP, FIX or KILL; one editor writes the report from survivors, next to the ledger" src="assets/flow.png" width="100%">
  </picture>
</p>

| Role | Runs as | Tools | Writes |
|---|---|---|---|
| **Managing Editor** | your session (the skill) | — | `brief.md`, `verdicts/`, `ledger.md` |
| **Reporter** ×≤5 | subagent · `sonnet` | WebSearch, WebFetch, Read, Write | only its own `tracks/NN-*.md` |
| **Fact-checker** ×≤5 | subagent · `opus` | WebSearch, WebFetch, Read — **no write tools** | nothing; returns verdicts |
| **Editor** ×1 | subagent · `sonnet` | Read, Write | `report.md` |

Every claim is one line, and it must carry its own evidence:

```text
[T2-03] The number of eligible ports at that time rose from 39 to 60. — Source: National Immigration Administration (nia.gov.cn) | https://www.nia.gov.cn/n897453/c1688948/content.html | accessed 2026-12-10 | quote: "适用对外开放口岸由原有的39个增加至60个"
```

The fact-checker opens the URL itself, looks for the quote, and returns one verdict per line:

- **KEEP** — the quote is on the page and supports the claim.
- **FIX** — real source, wrong detail; here is the corrected sentence.
- **KILL** — `dead-link` · `quote-not-found` · `not-supported` · `outdated` · `no-source`.

The editor may only build sentences from KEEP and FIX claims. In the report, killed claims appear in exactly one place: the "What we killed" section.

## Why it's built this way

The design borrows controls that human institutions use when they can't trust a single author. Full reasoning and references: [**docs/why-it-works.md**](docs/why-it-works.md).

- **Segregation of duties.** Gathering, checking and writing are separate roles with separate tools. The fact-checker *cannot* edit what it judges — it has no write tool at all.
- **Maker–checker.** The checker is handed only the finished track file, never the reporter's reasoning, and must go back to the source instead of "thinking again".
- **Evidence, not agreement.** Every verdict says whether the quote was found at the URL. Unanimous reviewers can still be wrong; a quote at a URL is something you can check yourself.
- **One pass, no loops.** One fact-check, one edit. The only repeats are single retries for a crashed agent, missed claim IDs, or a report that used a killed claim — never a reporter–checker revision loop, which tends to make reports worse.
- **Parallel readers, single writer.** Multi-agent helps with parallel, read-only search; synthesis stays with one writer.
- **"Not found" is a respected answer.** Every reporter file has a "Not found / unsure" section, so a gap is reported instead of filled.

## What you get

```text
cite-or-die-runs/2026-12-10-<topic>/
├── brief.md        the question, 3–5 non-overlapping tracks, who does what
├── tracks/         one file per reporter: atomic claims + "Not found / unsure"
├── verdicts/       the fact-checker's tables, saved verbatim
├── ledger.md       every claim, its verdict and why — killed rows struck through
└── report.md       written only from survivors, closes with "What we killed", "Still unknown" and Sources
```

## Check a saved run

With a repository checkout and Python 3.10+, run this from the repository root. It uses the saved visa case and the Python standard library. No account, plugin or model calls are needed.

```bash
python scripts/check_run.py --demo
```

Expect **58 claims** and **T3-11 KILL**. The [checker](scripts/check_run.py) shows the quote, decision and line numbers. The [original run](examples/visa-free-china-2026/README.md) is a dated example. Check current rules before travelling.

To inspect your own run, replace `--demo` with its **folder path** in quotes. Add `--claim T1-01` to trace a specific ID. The check compares the brief, tracks, verdicts and ledger, then flags unknown or rejected IDs in the report body. A result of **REVIEW** points to rejected IDs mentioned under “Still unknown”. Check whether the report treats them as open questions. **OK** covers these structural checks only. You still need to assess the source and the final wording.

To reproduce the [published benchmark summaries](bench/README.md#reproducing-the-results), run `python -m bench.verify`.

### Which citations disappear together?

```bash
python scripts/source_map.py --demo --unit host --remove 1 2
python scripts/source_map.py --demo --line 18 --remove 3 --excerpts
```

[Open the complete invented report](examples/harbor-night/README.md#english) to see why losing one source can change two sentences differently. Use `--excerpts` only in a private terminal. Try the [fictional bulletin](https://velvet8418.github.io/cite-or-die/community/switchboard.html). On your own saved run, use `python scripts/source_map.py "RUN" --out sources.json` and open the file in [the offline switchboard](community/switchboard.html). The map contains line numbers, citation IDs and local page and host groups. Keep it private. A remaining reference can cover only part of a sentence. [Read the grouping and recovery rules](docs/source-map.md).

### Review the evidence before seeing the recorded decision

Run this from a checkout. Open [community/index.html](community/index.html) locally in a browser, select the middle tab (本地复核), then import the JSON. Mark missing details, record your decision and download your notes to resume later. The report and ledger stay untouched.

```bash
python scripts/check_run.py --demo --claim T4-01 --review-out my-review.json
```

Omit `--claim T4-01` for all claims. Replace `--demo` with a quoted run directory for your own report. The checker validates the run and writes only IDs, original claims and quotes to a **new** file. Keep review files private. The page holds them in memory until you download or leave. Limit of 500 entries and 4 MiB per file.

Compare the downloaded desk file with the same run. The queue lists challenged KEEP rows first, followed by FIX or KILL rows whose **original** wording the reviewer found supported. Check the cited file lines and zero-based, half-open character positions in the original claim. IDs, claims and excerpts must still match. Keep manually added items in a separate file. This command leaves every verdict unchanged.

```bash
python scripts/check_run.py --demo --reconcile cite-or-die-review.json
```

### Locate quotes in saved page text

```bash
python scripts/verify_sources.py --demo
python scripts/verify_sources.py "cite-or-die-runs/<run>" --pages snapshots.json --json
```

Try the offline demo. In T1-02 the quote is present but the claim changes $20 to $30. The result is `exact` **and** `deep`. For a real run, use a trusted export of the extracted page text, keyed by the exact track URL. Example `snapshots.json` with fictional data

```json
{"format":"cite-or-die/pages-v1","pages":[{"url":"https://example.org/desk","captured":"2026-12-20","text":"Visitor guide\nEntry is free.\nTours cost $20."}]}
```

The script reads local files only. It never opens URLs or approves claims. A unique match gives a half-open span in the original text, counting Unicode code points from zero. `normalized` allows whitespace, curly quotes and canonical character decomposition. Multiple hits, missing text and invalid quotes require manual review. Check the [snapshot format and review queues](skills/research/references/formats.md#page-snapshots).

`--pages` is for inspection only. To require a match for every KEEP and FIX, supply a complete snapshot file as `pages.json` in the run folder **before compiling**. A conflicting `quote-not-found` also blocks compilation. The ledger records a fingerprint of that file. Keep page text private.

### Check the evidence for each part of a claim

```bash
python scripts/check_coverage.py --demo
python scripts/check_coverage.py "cite-or-die-runs/<run>" --prompt
python scripts/check_coverage.py "cite-or-die-runs/<run>" --answers review.txt --json
```

The demo includes a missing list member, a causal leap and a price absent from the excerpt. Use this optional check **after verdicts and before compilation**. The prompt prints local claims and excerpts for a reviewer. Keep them private. The command does not contact a model. Check KEEP wording and FIX replacements in full context. KILL rows stay in the ledger and need no coverage response.

A reviewer returns one line per part. Supported or contradicted parts need a passage that occurs once in the supplied excerpt. `covered` means those mappings are complete and all labels are S. You must still judge their meaning. Use `--answers` to inspect a separate file. To block compilation on gaps or invalid responses, supply the responses as `coverage.txt` in the run folder. See [response format and limits](skills/research/references/formats.md#itemized-coverage).

### Review disagreements between two independent passes

Start with the offline demo. For a saved run, use the optional workflow after the regular verdicts are available. Prompts print local claims and excerpts. Only share them with authorized reviewers.

```bash
python scripts/triage_claims.py --demo
python scripts/triage_claims.py "cite-or-die-runs/<run>" --prompt whole
python scripts/triage_claims.py "cite-or-die-runs/<run>" --prompt parts
python scripts/triage_claims.py "cite-or-die-runs/<run>" --whole whole.txt --parts parts.txt --prompt review
python scripts/triage_claims.py "cite-or-die-runs/<run>" --whole whole.txt --parts parts.txt --review review.txt --json
```

1. Give the first two prompts to separate people or fresh sessions. One judges whole claims, the other checks each part. Save their unedited replies as `whole.txt` and `parts.txt`.
2. Give the review prompt to a fresh reviewer. It contains only disputed items and hides previous answers. Save that reply as `review.txt`. If there are no disagreements, skip this review and omit `--review review.txt` from the final command.
3. Inspect the recommendations and text offsets. Repair missing or stale answers and invalid references. Both paths can agree on a mistake. `complete` only describes response integrity. The script never edits the ledger or a verdict. See the [response formats](skills/research/references/formats.md#disagreement-review).

### Choose what to review on a fixed budget

```bash
python scripts/plan_review.py --demo --budget 2 --policy mixed --reserve 1 --seed 7
python scripts/plan_review.py "cite-or-die-runs/<run>" --whole whole.txt --parts parts.txt --budget 6 --policy mixed --reserve 2 --seed 7 --json
```

The first command draws two of six fictional stories offline. For a saved run, reuse the two initial answer files above. Choose the cap and seed before reading outcomes. `splits` draws only disagreements and can leave seats unused. `random` samples all complete items. `mixed` sets aside seats for agreements, including both approvals and rejections. The cap counts claims, not minutes. See [how selection works](skills/research/references/formats.md#budgeted-review).

Replace `--json` with `--prompt` for a blind reading by an authorized reviewer. Keep the same input files and options, then replace `--prompt` with `--answers audit.txt --json` to validate their reply. Only the selected keys are accepted. Keep local material private. The list never changes verdicts.

### Compile a ledger offline

Run these after checking the sources and before drafting the report. The plan identifies missing or malformed tracks. The build checks every ID and decision, then creates a new ledger without overwriting existing files. After editing, use `check_run.py` to detect changed inputs and invalid citations. This does not establish semantic support. Use the existing checker for historical reports.

```bash
python scripts/compile_ledger.py "cite-or-die-runs/<run>" --plan
python scripts/compile_ledger.py "cite-or-die-runs/<run>" --build
```

## CodeBuddy CLI

**CodeBuddy CLI 2.191.0** ran a three-reporter example on 2026-12-14. After installation, the first run could see the plugin but could not dispatch its reporter. Explicitly loading the plugin channel worked. Run the setup commands in a terminal. Check that the plugin is enabled before starting research.

```bash
codebuddy plugin marketplace add VelVet8418/cite-or-die
codebuddy plugin install cite-or-die@cite-or-die
codebuddy plugin list
```

The next command starts a live run and uses your model quota.

```bash
codebuddy -p --channels plugin:cite-or-die@cite-or-die "/cite-or-die:research How many new energy vehicles did China sell in 2025?"
```

Check the dispatch history and the files under `tracks/` and `verdicts/`. Confirm each role's actual model before relying on the model assignments. This run covered the CLI. WorkBuddy desktop and other versions need separate checks.

## First-run help

- **One track returned too many claims.** Check the limit in the brief. `python scripts/check_run.py RUN --expect-claim-limit 1` also detects a missing or different limit. A filtered export still checks all tracks. Preserve the original. Use a new directory to repeat the run with a different scope.
- **Track count error.** Check `brief.md` for one `tracks/NN-name.md` path per track, numbered consecutively from 01. Preserve existing files. If the scope changes, use a new folder and investigate distinct questions. Never add filler tracks or edit the old ledger to meet a count.
- **Unreadable text in a PowerShell pipeline.** If the shell decodes UTF-8, try `python -X utf8 scripts/check_run.py --demo | Select-String "Quote:"`. This affects only that command.
- **No `/cite-or-die:research` command.** In a terminal, run `claude plugin list` and look for `cite-or-die@cite-or-die` with status `enabled`. In Claude Code 2.1.329, `claude plugin details cite-or-die@cite-or-die` lists the `research` skill and three agents. Open a fresh session in the same project after enabling it.
- **No reporter or no sources.** Check subagent availability and permission to use WebSearch and WebFetch. Sequential mode means one session performed every role, with weaker independence. On CodeBuddy, use the [explicit plugin channel](#codebuddy-cli).
- **Only some files appeared.** Check `brief.md` for the planned tracks. After resolving a timeout or quota limit, pass the actual existing run folder to `/cite-or-die:research` to resume. Keep the original files.

[Tell us where you stopped or which claim changed your mind](https://github.com/VelVet8418/cite-or-die/issues/new?template=first-run.yml). Issues are public. Share a short, redacted description. Keep private prompts, run files, logs and credentials out of the issue.

## Honest limits

- **Isolation is tool-level, not path-level.** The fact-checker truly has no write tools. "Reporters write only their own file" is an instruction, not an enforced rule — path enforcement is still planned. The Managing Editor is your own session with all its tools; "records verdicts, never changes them" is also an instruction.
- **Weakened independence.** The fact-checker is a different model *tier* (`opus` vs `sonnet`), not a different model *family*. Research prefers cross-family checkers; Claude Code offers Claude models.
- **Without saved page text, matching relies on the model.** WebFetch may transform a page. Even with a snapshot, finding the words establishes neither support for the claim nor source freshness.
- **A single agent with a self-check scored highest.** Across 12 questions, citations supported **61.4%** of its graded sentences (145/236), compared with **51.7%** for the newsroom (247/478). The newsroom averaged **39.1 minutes** per answer versus **13.6 minutes** for self-check, about **2.9×** as long. The [full results](bench/README.md) show how bibliography entries affected the score and what the ledger recorded.
- **A separate test measured the fact-checker.** It scored **82.8%** binary accuracy on 621 labelled claims. It correctly identified only 13 of 83 claims with insufficient evidence. A [pre-registered prompt change](bench/results/deepfact/B6/VERDICT.md) raised that to 17, short of the 30% target. We kept the original prompt.
- **Budget for the extra work.** A run can dispatch up to 11 subagents (5 reporters, 5 fact-checkers, 1 editor), plus one retry per failed role. The ledger is most useful when you need to explain why a claim was changed or dropped.
- **Web-only.** It checks what public pages say, not whether the pages are right. Paywalled and login-only sources usually end up as `dead-link`.

## Related projects

This idea is in the air, and others got here first. Worth a look:

- [jordan-gibbs/hyperresearch](https://github.com/jordan-gibbs/hyperresearch) — a long multi-step research pipeline with several critics and resume support.
- [Socialpranker/deepdive](https://github.com/Socialpranker/deepdive) — a `claims.csv` ledger, layered citation checks and a red team.
- [karnamsuchit/research-team](https://github.com/karnamsuchit/research-team) — a research team plugin where every claim carries a source, date and trust label.

cite-or-die's bet is narrower: the **killed-claims ledger as a first-class deliverable**, a fact-checker that is read-only by tool allowlist, a verbatim quote and access date on every reporter claim line, and sources in any language (the example checks Chinese government pages). We have read these projects' READMEs, not audited their code.

## FAQ

<details><summary><b>How much does a run cost?</b></summary>

Cost depends on your provider and the number of calls. The [visa example](examples/visa-free-china-2026/README.md) took about 15 minutes. In [Bench A](bench/results/e2e/SUMMARY.md) the newsroom averaged 39.1 minutes per question. Runtime varies with the scope and number of sources. Start with three focused tracks. The editor reads the ledger and writes the report. Reporters and fact-checkers use the web.
</details>

<details><summary><b>Can I change the models?</b></summary>

Yes. Edit `model:` in `agents/*.md` (an alias such as `sonnet`, `opus`, `haiku`, or `inherit`). Edits to an installed copy are overwritten on update, so fork the repo if you want to keep them. Keeping the fact-checker on a different tier from the reporters is deliberate.
</details>

<details><summary><b>A subagent died halfway (rate limit, timeout). Do I start over?</b></summary>

No. Pass the existing run directory as the topic, e.g. `/cite-or-die:research cite-or-die-runs/2026-12-10-my-topic`. The Managing Editor checks which files already exist and re-dispatches only what is missing. Re-running the same question also resumes, but only on the same day and if the generated folder name matches.
</details>

<details><summary><b>Does it work outside Claude Code?</b></summary>

For other hosts, `npx skills add VelVet8418/cite-or-die` installs the standalone skill. Without plugin subagents, one session performs all roles **sequentially** and reports the loss of independent checking.
</details>

<details><summary><b>Does it work offline?</b></summary>

New research needs live web access. You can [inspect a saved run](#check-a-saved-run) and verify the benchmark summaries offline.
</details>

## Roadmap

- **Planned** — enforce each reporter's output path with a hook and translate the design notes into Chinese.
- **v0.3** — other hosts (Codex, Gemini CLI) via the shared skill; optional cross-family fact-checker.

## Credits

Built by [@VelVet8418](https://github.com/VelVet8418), a tourism-management student who thinks newsrooms and auditors solved "don't trust one author" long before LLMs. Illustrations are drawn in code with [rough.js](https://github.com/rough-stuff/rough) and the OFL fonts [Excalifont](https://github.com/excalidraw/excalidraw) and [LXGW WenKai](https://github.com/lxgw/LxgwWenKai). MIT licensed.

Independent project; not affiliated with or endorsed by Anthropic. Claude and Claude Code are trademarks of Anthropic.
