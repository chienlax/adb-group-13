# Lab Prototype Downloads

This directory is ignored by Git because the BIRD archives (~330 MB each) and local PostgreSQL data exceed GitHub's 100 MB file limit.

The precomputed prototype outputs (`lab-work-work/prototype/data/bird_sample.json`, `recorded_plans.csv`, `heldout_plans.csv`, and `*-output.txt`) are already committed. Download the files below only if you want to re-run the prototype scripts from scratch.

## Track B (`make_hint_data.py`, `track_b.py`, `record_heldout.py`)

No external dataset download is needed. Run from `lab-work-work/prototype/`:

```bash
uv sync
uv run python make_hint_data.py
uv run python track_b.py
```

`make_hint_data.py` initializes an embedded PostgreSQL 16.2 cluster (`pgserver`, Python 3.12 required) at `lab-work-work/downloads/pgsql/pgdata/` and generates the seeded ~1.4M-row sales schema.

## Track C (`track_c.py`)

`track_c.py` expects the following layout inside `lab-work-work/downloads/`:

```text
lab-work-work/downloads/
  bird/
    dev_20240627/
      dev.json
      dev_databases.zip
  bird-2023/
    dev.zip
  bird-preds/
    turbo_output/
      predict_dev.json
    turbo_output_kg/
      predict_dev.json
```

Sources:
- **`bird/dev_20240627/`**: Official BIRD development set (`dev.zip`, release `dev_20240627`, 346,207,293 bytes) from the BIRD benchmark site (`https://bird-bench.github.io/`), unpacked so `dev_20240627/dev.json` and `dev_20240627/dev_databases.zip` are in place.
- **`bird-2023/dev.zip`**: BIRD development set capture from May 2023 (2023-05-18), used only to verify which questions remained unchanged when sampling the 20 lab questions.
- **`bird-preds/`**: Official ChatGPT predictions from `AlibabaResearch/DAMO-ConvAI` (`bird/llm/exp_result/turbo_output/predict_dev.json` and `turbo_output_kg/predict_dev.json`).
