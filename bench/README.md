# bench/

Benchmarks for cite-or-die. Read [PROTOCOL.md](PROTOCOL.md) first: it was fixed before any scored run.

```bash
# from the repo root; needs Claude Code; GLM configs also need ZHIPU_API_KEY in the environment
python -m pytest bench -q                                  # unit tests
python -m bench.deepfact.run B2 --ids stage1 --conc 3      # resumable: re-run to continue
python -m bench.deepfact.score B2 --ids stage1             # writes results/deepfact/B2/score_stage1.json
```

`data.py` downloads DeepFact-Bench v1.0.0 into `bench/.data/` and checks its hashes. Results, stream logs and scores live in `results/`.
