# scripts

- `run_slice.py <out_dir> <first_seed> <sets_per_level> [--sealed]`: runs one cohort, refuses to overwrite `out_dir`, and with `--sealed` checks the seal first. Needs the toolkit at `../../toolkit`.
- `analyze.py <tasks.jsonl>`: coverage, cluster bootstrap (numpy seed 0), standard-error ratios and error summaries.
- `preflight.py`: the timed single-set preflight run before the cohort.
