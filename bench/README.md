# bench/

Two benchmarks for cite-or-die. Read [PROTOCOL.md](PROTOCOL.md) first: it was frozen before any scored run, and every later change is listed at the bottom of it as a numbered amendment with its timestamp and reason.

Everything below is published as it came out, including the arm that lost.

## Bench B — the fact-checker on DeepFact-Bench

621 human-labelled claims from 15 deep-research reports ([DeepFact-Bench v1.0.0](https://huggingface.co/datasets/kkkevinkkk/DeepFactBench), MIT). The checker gets the report as context, one target sentence, and must find its own evidence on the web.

**Stage 1 — screening, n=150**

| | config | binary accuracy | note |
|---|---|---|---|
| B3 | GLM-5.3-Flash · web | **84.0%** | cheapest of the five |
| B2 | GLM-5.3 · web | 80.7% | |
| B4 | overseas flagship · web | 71.3% | after the amendment-3 reruns |
| B1 | GLM-5.4 · web | 68.7% | 26/150 timed out, scored wrong — a floor, not a measure of the model |
| B5 | GLM-5.4 · closed-book | 64.7% | ablation: no tools |

Majority-class baseline 60.7%. B3 vs B4 McNemar 27/8, p ≈ 0.0019.

**Stage 2 — all 621 claims, winner only.** The configuration was picked by a rule frozen before Stage 1 was scored (highest Stage-1 binary accuracy, ties broken on input tokens), which selected B3.

**82.8%** (95% CI 79.7–85.7) against the paper's 83.4% on the same 621 claims — 0.6 points apart, inside the interval, using the cheapest and fastest of the five. Adversarial subset 88.3% (n=120); supported-class F1 0.863; contaminated / fallback / failed = 0 / 0 / 1 timeout.

## Bench A — end-to-end, three arms

12 research questions (6 Chinese, 6 English), answers graded blind, sentence level, bootstrapped over questions.

| arm | support rate | 95% CI | mean wall time |
|---|---|---|---|
| A1 | single agent | 50.2% | 38.3–60.8 | 9.0 min |
| A2 | single agent + "check yourself first" | **61.4%** | 50.6–72.4 | 13.6 min |
| A3 | the newsroom (cite-or-die) | 51.7% | 41.6–62.4 | 39.1 min |

**The newsroom loses the pre-registered metric**, and costs 4.3× the time to do it. That is the headline and it is not buried.

Two things the headline does not say, both in `results/e2e/`:

- Of A3's 73 sentences scored as uncited, **41 are the report's own bibliography lines** and 13 are honest "I could not find this" statements. 8 are genuinely missing citations — 1.7% of 478. A single agent never writes a reference list, so it is never charged for one. `_fair_diagnostic.json` recomputes the comparison without those classes and the arms draw. It is a diagnostic, not a result: the pre-registered number stands.
- Across the 12 questions the newsroom's ledger recorded **541 claims, killing 16 and fixing 14**. The support rate measures whether sentences carry citations. It cannot see a false claim that was deleted before the report was written.

Cross-family audit of the grader: 154 pairs, 92.2% agreement on supported-vs-not.

## What the binary metric hides

[`results/deepfact/ANALYSIS.md`](results/deepfact/ANALYSIS.md) re-reads the published confusion matrices under three other lenses. Descriptive only — it selects nothing and changes no reported number.

The INCONCLUSIVE label is used anywhere from 4.0% to 53.3% of the time across B1–B5, against a true rate of 13.3%. Abstention correlates with binary accuracy at **r = −0.72**: the primary metric rewards not abstaining, and the Stage-1 winner is the configuration least willing to say "I don't know". 9.5% of B3's full set are *dangerous errors* — a true contradictory or inconclusive claim called SUPPORTED.

That analysis is what motivated **B6** (amendment 4): B3 plus one prompt rule requiring each material element of a claim to be settled by quoted text. Its four predictions and the adoption gate were committed before the run started, and `verdict.py` grades them.

## Running it

```bash
# from the repo root; needs Claude Code. GLM configs also need ZHIPU_API_KEY in the environment.
python -m pytest bench -q                                  # unit tests
python -m bench.deepfact.run B2 --ids stage1 --conc 3      # resumable: re-run to continue
python -m bench.deepfact.score B2 --ids stage1             # -> results/deepfact/B2/score_stage1.json
python -m bench.deepfact.analyze                           # -> results/deepfact/ANALYSIS.md
python -m bench.lib.scrub results --check                  # local paths / presigned URLs
```

`data.py` downloads DeepFact-Bench into `bench/.data/` and checks it against `DATA_SHA256.txt`; the dataset is not re-hosted here.

Per-claim records, scores and reports live in `results/`. The raw session transcripts (`*.stream.jsonl`, about 1.1 GB) ship as a release asset instead of in the tree — see amendment 5. Scoring reads only the records, so every number above can be recomputed from what is committed here.
