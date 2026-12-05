# Interval coverage for long-run violation estimates in probabilistic task systems

A study built on Cai, Phan and Thiagarajan, "Analysis of Long-term Average Behaviors of Probabilistic Task Systems" (RTNS 2024). The paper estimates long-run deadline miss ratios and weakly-hard violation rates by sampling and checks the point estimates against exact values. This study asks a question the paper leaves open: when the sampler stops by its R-hat rule, how often does a 95% interval around each task's (3,4) weakly-hard violation estimate contain the exact rate?

## Finding

- Batch-means 95% intervals covered the exact rate for 215 of 237 eligible tasks (0.907; cluster-bootstrap 95% interval 0.865 to 0.945). The registered target was 0.92 to 0.98, so the hypothesis is refuted.
- Control: a binomial interval that treats window indicators as independent covered 172 of 237 (0.726; 0.663 to 0.782). All 43 discordant tasks were covered by batch means only.
- The bootstrap half-width is 0.040, exactly at the protocol's "above 0.04" inconclusive limit, so the result counts as conclusive by the narrowest margin.
- Point estimates stay close to the paper's Table 2: mean absolute error 0.0344 pp (miss ratio) and 0.0497 pp (violation rate) over 750 task rows.

Full numbers: FINDINGS.md. Every claim with its evidence pointer: CLAIMS.md and claims.json.

## What was reproduced, extended and built

- Reproduced (development slice, seeds 1000 to 1019, 190 tasks): sampling error against exact ground truth, mean 0.0214 pp (miss) and 0.0346 pp (violation), within the 0.12 pp tolerance stated before the run. See BASELINE_FIDELITY.md.
- Extended: the interval coverage study above, registered in PROTOCOL.md and sealed in `results/freeze.json` before it ran (seeds 2000 to 2079, 150 set and policy runs).
- Application: a static site (`website/`) with the result, one coverage chart and an inspector over the 237 eligible tasks, with an export that `website/tools/check_export.py` can check.

## Run it

From this folder, with the toolkit at `../../toolkit`:

```
cd environment && uv sync --frozen && cd ..
environment/.venv/bin/python -m pytest -q tests
environment/.venv/bin/python validate/validate_extension.py results/extension results/extension-summary.json "$(mktemp -d)/validation.json"
environment/.venv/bin/python scripts/run_slice.py "$(mktemp -d)/rerun" 2000 16 --sealed
cd website && npm ci && npm run build && npm run check && npm run preview
```

The rerun takes about 100 to 120 s on an Apple laptop CPU and should reproduce `results/extension/tasks.jsonl` byte for byte.

## Evidence labels

Extension result: actual local execution, separately implemented local validation, clean rerun. Protocol: locally frozen. Site: locally QA checked. Deployment: awaiting deployment.

## Limits

- Fresh implementation; the authors' repository has no license and was not run or copied.
- 5-task sets, periods from {3, 4, 6, 12}, uniform execution-time distribution, sampling at hyperperiod granularity. The paper also covers 6 to 10 tasks, smaller Delta and a second distribution.
- Ground truth by hyperperiod enumeration, not the paper's Markov chain eigenvectors.
- 30 batches per chain only; other batch counts were not tried.

## Licenses and credits

Our code is MIT (LICENSE). Dependencies and data: DATA_AND_LICENSES.md and THIRD_PARTY_NOTICES.md.

Built by Harsh Kashyap.; every number comes from runs recorded in `results/`. An independent study of "Analysis of Long-term Average Behaviors of Probabilistic Task Systems" (RTNS 2024); not affiliated with or endorsed by its authors.

## Running the scripts from this repository

The scripts import one helper module, prt.integrity (file hashes and run receipts), which is included in vendor/prt/. Run them from the repository root with PYTHONPATH=vendor, for example `PYTHONPATH=vendor python3 -B scripts/<script>.py`. Where a command above sets PYTHONPATH=../../toolkit, use PYTHONPATH=vendor instead.
