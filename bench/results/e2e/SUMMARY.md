# Bench A — end-to-end citation support (producer glm-5.3, grader glm-5.4)

Small-n (≤ 12 questions). Primary metric: supported sentences ÷ graded sentences, pooled; 95% CI = cluster bootstrap over questions.

| Arm | Answers ok | Sentences | Support rate | 95% CI | Per-question mean (empty = 0) | Partial | Unsupported | Dead-link pairs | Uncited |
|---|---|---|---|---|---|---|---|---|---|
| A1 single agent | 12/12 | 227 | 50.2% | 38.3%–60.8% | 48.1% | 83 | 10 | 53 | 10 |
| A2 single + self-check | 12/12 | 236 | 61.4% | 50.6%–72.4% | 60.8% | 66 | 7 | 40 | 14 |
| A3 cite-or-die newsroom | 12/12 | 478 | 51.7% | 41.6%–62.4% | 53.6% | 103 | 8 | 118 | 73 |

## Per question (support rate, sentences)

| Q | A1 | A2 | A3 |
|---|---|---|---|
| E1 | 60.9% (n=23) | 83.3% (n=24) | 50.0% (n=22) |
| E2 | 79.2% (n=24) | 53.8% (n=26) | 51.3% (n=39) |
| E3 | 62.1% (n=29) | 48.1% (n=27) | 55.9% (n=59) |
| E4 | 55.0% (n=20) | 61.9% (n=21) | 77.5% (n=40) |
| E5 | 35.3% (n=17) | 28.6% (n=14) | 64.1% (n=39) |
| E6 | 80.0% (n=10) | 88.9% (n=18) | 71.0% (n=31) |
| Z1 | 27.3% (n=22) | 41.7% (n=24) | 29.6% (n=27) |
| Z2 | 14.3% (n=14) | 90.5% (n=21) | 65.6% (n=32) |
| Z3 | 58.3% (n=12) | 71.4% (n=21) | 64.1% (n=39) |
| Z4 | 0.0% (n=12) | 33.3% (n=15) | 42.3% (n=26) |
| Z5 | 52.4% (n=21) | 66.7% (n=12) | 42.9% (n=28) |
| Z6 | 52.2% (n=23) | 61.5% (n=13) | 29.2% (n=96) |

## Cost per answer

| Arm | Mean wall (min) | Mean tokens in | Mean tokens out |
|---|---|---|---|
| A1 | 9.0 | 344,935 | 15,754 |
| A2 | 13.6 | 543,750 | 22,018 |
| A3 | 39.1 | 199,944 | 12,599 |

## A3 newsroom ledgers (not graded)

| Q | Claims | KEEP | FIX | KILL |
|---|---|---|---|---|
| E1 | 44 | 39 | 0 | 5 |
| E2 | 40 | 40 | 0 | 0 |
| E3 | 62 | 59 | 3 | 0 |
| E4 | 52 | 51 | 1 | 0 |
| E5 | 45 | 43 | 2 | 0 |
| E6 | 42 | 42 | 0 | 0 |
| Z1 | 38 | 38 | 0 | 0 |
| Z2 | 50 | 50 | 0 | 0 |
| Z3 | 49 | 47 | 2 | 0 |
| Z4 | 32 | 26 | 1 | 5 |
| Z5 | 41 | 37 | 4 | 0 |
| Z6 | 46 | 39 | 1 | 6 |

## Second-model audit (sonnet, seeded 10%)

n = 154 pairs · label agreement 86.4% · supported-vs-not agreement 92.2%. The grader is same-family as the producer (GLM); the audit is cross-family.
