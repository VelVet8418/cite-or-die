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
  A Claude Code plugin that runs research like a newsroom: reporters must quote their sources,<br>
  a read-only fact-checker re-opens every link, and you get the report <i>and</i> the list of what got killed.
</p>

<p align="center">
  <a href="examples/visa-free-china-2026/ledger.md"><b>Real run:</b> 58 claims gathered → 2 killed, 3 corrected by the fact-checker</a>
</p>

<p align="center">
  <a href="LICENSE"><img alt="MIT" src="https://img.shields.io/badge/license-MIT-1F1B16?style=flat-square"></a>
  <img alt="Claude Code plugin" src="https://img.shields.io/badge/Claude%20Code-plugin-D9A23A?style=flat-square">
  <img alt="v0.1.0" src="https://img.shields.io/badge/version-0.1.0-C8372D?style=flat-square">
</p>

```text
/plugin marketplace add VelVet8418/cite-or-die
/plugin install cite-or-die@cite-or-die
/cite-or-die:research Is the 240-hour visa-free transit really open to 55 countries?
```

[Six benchmark cases](examples/README.md) · [CodeBuddy CLI](#codebuddy-cli) · [Benchmarks and limitations](#honest-limits)

---

## The ledger is the point

Most AI research tools hand you a confident report. cite-or-die also hands you the **ledger**: every claim the reporters made, what the fact-checker found when it re-opened the source, and why the dead ones died.

<p align="center">
  <a href="examples/visa-free-china-2026/ledger.md"><picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/ledger-dark.png">
    <img alt="An excerpt (6 of 58 rows) of the real ledger: kept claims in ink, corrected claims underlined with the correction, killed claims struck through in red with the reason" src="assets/ledger.png" width="100%">
  </picture></a>
</p>

In the example run, the fact-checker changed 5 of 58 claims. Four of them:

- **FIX** — "China announced a 30-day visa-free trial for Russian citizens from 15 September 2025 to 14 September 2026." Accurate when announced, but the end date was extended on 20 May 2026 to **31 Dec 2027**. The checker rewrote the line so the stale date can't be quoted on its own.
- **FIX** — "Hainan's visa-free scheme covers ordinary-passport holders from 61 countries, for up to 30 days, effective from February 9, 2024." Two dates merged into one: the list was **59** until 20 Aug 2026, when two countries were added.
- **KILL ×2** — two claims whose "quote" was just the list page's *updated on* line. Both were probably true — the page had the rows — but the reporter quoted the wrong line. No quote, no claim.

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

Follow the [visa case](examples/visa-free-china-2026/) from brief to ledger, or compare the [six preselected benchmark cases](examples/README.md). To check the saved results offline, clone this branch and run `python -m bench.verify` from the repository root.

## CodeBuddy CLI

**CodeBuddy CLI 2.191.0** ran a three-reporter example on 2026-12-14. After installation, the first run could see the plugin but could not dispatch its reporter. Explicitly loading the plugin channel worked. In a terminal, run each command on one line.

```bash
codebuddy plugin marketplace add VelVet8418/cite-or-die
codebuddy plugin install cite-or-die@cite-or-die
codebuddy -p --channels plugin:cite-or-die@cite-or-die "/cite-or-die:research How many new energy vehicles did China sell in 2025?"
```

Check the dispatch history and the files under `tracks/` and `verdicts/`. Confirm each role's actual model before relying on the model assignments. This run covered the CLI. WorkBuddy desktop and other versions need separate checks.

## Honest limits

- **Isolation is tool-level, not path-level.** The fact-checker truly has no write tools. "Reporters write only their own file" is an instruction, not an enforced rule — hook enforcement is planned for v0.2. The Managing Editor is your own session with all its tools; "records verdicts, never changes them" is also an instruction.
- **Weakened independence.** The fact-checker is a different model *tier* (`opus` vs `sonnet`), not a different model *family*. Research prefers cross-family checkers; Claude Code offers Claude models.
- **Quote matching is done by a model, not string comparison.** WebFetch returns processed page text, so a KEEP can be a near-match and a KILL can be a fetch artefact.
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

The example above took about 15 minutes. In [Bench A](bench/results/e2e/SUMMARY.md) the newsroom averaged 39.1 minutes per question. Runtime varies with the scope and number of sources. Start with three focused tracks. The editor reads the ledger and writes the report. Reporters and fact-checkers use the web.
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

No. The whole point is re-opening sources on the live web.
</details>

## Roadmap

- **v0.2** — enforce each reporter's output path with a hook and translate the design notes into Chinese.
- **v0.3** — other hosts (Codex, Gemini CLI) via the shared skill; optional cross-family fact-checker.

## Credits

Built by [@VelVet8418](https://github.com/VelVet8418), a tourism-management student who thinks newsrooms and auditors solved "don't trust one author" long before LLMs. Illustrations are drawn in code with [rough.js](https://github.com/rough-stuff/rough) and the OFL fonts [Excalifont](https://github.com/excalidraw/excalidraw) and [LXGW WenKai](https://github.com/lxgw/LxgwWenKai). MIT licensed.

Independent project; not affiliated with or endorsed by Anthropic. Claude and Claude Code are trademarks of Anthropic.
