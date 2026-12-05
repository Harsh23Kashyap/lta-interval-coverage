# Environment

Fresh machine setup (macOS or Linux, no GPU):

1. Install uv (https://docs.astral.sh/uv/).
2. `cd environment && uv sync --frozen` creates `environment/.venv` from `uv.lock` (Python 3.12, numpy 2.2.6, scipy 1.15.3, drs 2.0.0, pytest 8.3.5).
3. From the package root: `environment/.venv/bin/python -m pytest -q tests`.
4. Baseline slice: `environment/.venv/bin/python scripts/run_slice.py results/<new-dir> 1000 4`, then `environment/.venv/bin/python scripts/analyze.py results/<new-dir>/tasks.jsonl`.

The runner needs the toolkit's `prt` package at `../../toolkit` relative to the package root for write-once outputs and the seal check.
