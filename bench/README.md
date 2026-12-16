# cite-or-die benchmarks

Two tests answer different questions. [Bench A](#bench-a--end-to-end-reports) measures citation support in a finished report. [Bench B](#bench-b--individual-claims) tests the checker on individual claims. The [protocol](PROTOCOL.md) records the original rules and dated amendments.

From the repository root, run `python -m bench.verify` to check the saved results offline. [Reproduction instructions](#reproducing-the-results) explain what the command checks.

## Bench A — end-to-end reports

A single agent with a self-check had the highest observed support rate. All three arms answered the [same 12 questions](e2e/questions.yaml), six in Chinese and six in English, using the same producer model. A separate model from the same family graded sentence–citation pairs without arm labels. A sentence counts as supported when at least one of its citations supports it.

| Arm | Workflow | Supported / graded | Support rate | 95% CI | Mean time per answer |
|---|---|---:|---:|---:|---:|
| A1 | Single agent | 114/227 | 50.2% | 38.3–60.8% | 9.0 min |
| A2 | Single agent + self-check | 145/236 | **61.4%** | 50.6–72.4% | 13.6 min |
| A3 | cite-or-die newsroom | 247/478 | 51.7% | 41.6–62.4% | 39.1 min |

**A3 averaged 25.5 minutes longer per answer than A2, about 2.9× the elapsed time.** A3 produced more supported sentences overall and more sentences to grade. The primary rate pools sentences across questions. The intervals use a cluster bootstrap over questions. With only 12 questions, these differences may vary on other tasks.

A cross-family audit of 154 cited pairs agreed with the grader on supported vs. other in 92.2% of cases. See the [per-question scores and timings](results/e2e/SUMMARY.md), [machine-readable summary](results/e2e/SUMMARY.json) and [six cases selected before scoring](../examples/README.md).

### Why the denominator matters

The grader marked 73 A3 sentences as uncited. In [Z6](results/e2e/A3/Z6/report.md), the normalizer missed the Chinese source heading `信源`. It counted 40 bibliography entries as **41 graded fragments** because a question mark split one URL in two. The [uncited list](results/e2e/_a3_uncited_all.md) shows the fragments as Z6 s061 through s101. The earlier [automatic grouping](results/e2e/_a3_uncited_buckets.md) also grouped four lines about rejected claims with the references.

The [post-hoc diagnostic](results/e2e/_fair_diagnostic.json) removes those 41 bibliography fragments and sentences whose citations **all** received a dead-link grade. It does not remove all statements of uncertainty. The numerator stays the same in each arm.

| Arm | Bibliography fragments removed | All citations dead | Supported / remaining | Diagnostic rate |
|---|---:|---:|---:|---:|
| A1 | 0 | 16 | 114/211 | 54.0% |
| A2 | 0 | 8 | 145/228 | 63.6% |
| A3 | 41 | 48 | 247/389 | 63.5% |

This explains part of the observed gap. **The pre-registered rates remain 61.4% for A2 and 51.7% for A3.** The 12 newsroom ledgers separately counted 541 claims, with 511 kept, 14 corrected and 16 rejected. A rejected claim can be true but poorly sourced. These counts describe editing decisions, distinct from the graded sentences in the report.

## Bench B — individual claims

[DeepFact-Bench v1.0.0](https://huggingface.co/datasets/kkkevinkkk/DeepFactBench) contains 621 human-labelled claims from 15 reports. The primary metric groups contradictory and inconclusive claims together and contrasts them with supported claims. Missing, failed, timed-out and contaminated items count as errors.

### Stage 1 — screening subset, n=150

| Config | Setup | Binary accuracy | Timeouts | Notes |
|---|---|---:|---:|---|
| B3 | GLM-5.3-Flash · web | **84.0%** | 1 | Selected for Stage 2 |
| B2 | GLM-5.3 · web | 80.7% | 1 | |
| B4 | Overseas flagship · web | 71.3% | 0 | 8 model fallbacks retained, 70.4% excluding them |
| B1 | GLM-5.4 · web | 68.7% | 26 | The time cap affected 26 of 150 claims |
| B5 | GLM-5.4 · closed book | 64.7% | 0 | No web tools |

The majority-class baseline was 60.7%. On the same 150 items, B3 alone was correct on 27 and B4 alone on 8 (exact McNemar *p* ≈ 0.0019). The setups differ in web tooling, model behaviour and failures. Comparisons apply to these runs.

### Stage 2 — all 621 claims

Under the [selection rule](PROTOCOL.md), only B1–B3 were eligible. The highest screening accuracy wins. If the top two are within 1.0 percentage point, lower mean input tokens per claim breaks the tie. [B3 was selected](results/deepfact/stage2_selection.json), reusing its 150 screening records.

[B3 scored **514/621 = 82.8%**](results/deepfact/B3/score_all.json) (95% bootstrap CI 79.7–85.7%). It completed 620 items with one timeout, zero contaminated records and zero fallbacks. Adversarial accuracy was 88.3% (n=120) and supported-class F1 was 0.863. The [paper](https://arxiv.org/abs/2603.05912) reports 83.4% on the same set under a different setup. The 0.6-point gap alone cannot establish equivalence.

The [three-way analysis](results/deepfact/ANALYSIS.md) shows what the binary score misses. B3 recognised only **13/83** inconclusive claims. It called 32 supported and 38 contradictory. The latter 38 still earned binary credit. On the full set, B3 called 59 contradictory or inconclusive items supported. We call these dangerous errors below.

## B6 — testing a stricter evidence rule

[Amendment 4](PROTOCOL.md) specified four predictions and the adoption criteria before B6 ran. The new prompt required quoted evidence for each material part of a claim. B6 ran all 621 claims from scratch under the B3 setup.

| Prediction | Threshold | B3 | B6 | Met? |
|---|---|---:|---:|---|
| H1 · Inconclusive recall | ≥ 30% | 15.7% | **20.5%** | No |
| H2 · Binary accuracy | 76–82% | 82.8% | 81.8% | Yes |
| H3 · Dangerous-error rate | < 9.5% | 59/621 | 48/621 | Yes |
| H4 · Three-way macro-F1 | > 0.600 | 0.600 | 0.601 | Yes |

**The rule was not adopted.** Adoption required H1 and H3 plus a binary accuracy drop of at most 6.0 points. Inconclusive predictions rose from 34 to 60, yet correct identifications rose only from 13 to 17. Dangerous errors fell by 11 and binary accuracy fell by 1.0 point. The exploratory paired test found 34 items correct only for B3 and 28 only for B6 (exact McNemar *p* ≈ 0.53). See the [verdict](results/deepfact/B6/VERDICT.md) and [decision code](deepfact/verdict.py).

## Reproducing the results

From the repository root with Python 3.10 or later, the default verification uses only the standard library and the committed files. It does not call a model or rewrite scores.

```bash
python -m bench.verify
```

This recomputes Bench A from the saved grades and timing records, reconstructs the diagnostic, checks the seven Bench B binary accuracies against the saved confusion matrices and re-applies the B6 adoption rule. It cannot confirm that the original web sources are still available or that the grader judged them correctly.

To rescore Bench B from individual records, cache the public dataset once. **The first command below uses the network** to fetch missing files and checks [their hashes](deepfact/DATA_SHA256.txt). The second command works offline with that cache.

```bash
python -c "from bench.deepfact.data import fetch; fetch()"
python -m bench.verify --with-data
```

The test suite also needs pytest and PyYAML. The data tests use the same dataset cache. The second command below checks the results for local paths and signed URLs without editing files.

```bash
python -m pytest bench/tests -q
python -m bench.lib.scrub bench/results --check
```

### Running a new experiment

A fresh run uses Claude Code, live web tools and model access, which can incur charges. The GLM configurations require the provider's API key in the environment. Use a separate output directory to keep the published records intact. Repeating the same command resumes that directory.

```bash
python -m bench.deepfact.run B2 --ids stage1 --conc 3 --out bench/.data/runs/B2
```

[Score files and per-claim records](results/) live in this repository. The [bench-logs-2026-12-16 release](https://github.com/VelVet8418/cite-or-die/releases/tag/bench-logs-2026-12-16) holds the 1,958 session transcripts in seven archives (about 249 MiB compressed). Neither verification mode needs the transcripts.
