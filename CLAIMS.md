# Claims

Every sentence and number that may appear on the site or in the email. Machine-readable copy with evidence pointers: claims.json.

## C1 (actual local execution)

Batch-means 95% intervals covered the exact (3,4) weakly-hard violation rate for 215 of 237 eligible tasks (0.907; cluster-bootstrap 95% interval 0.865 to 0.945), below the registered target of 0.92 to 0.98.

Evidence: `results/extension-summary.json#/viol_coverage_bm`, `results/extension-summary.json#/viol_cluster_bootstrap/bm_ci`, `results/extension-run.json#/primary_result`, `results/extension-validation.json`

## C2 (actual local execution)

The binomial interval, which treats window indicators as independent, covered 172 of 237 tasks (0.726; 0.663 to 0.782).

Evidence: `results/extension-summary.json#/viol_coverage_binom`, `results/extension-summary.json#/viol_cluster_bootstrap/binom_ci`

## C3 (actual local execution)

Batch means minus binomial coverage: 0.132 to 0.232; all 43 discordant tasks were covered by batch means only and 0 by the binomial interval only.

Evidence: `results/extension-summary.json#/viol_cluster_bootstrap/diff_ci`, `results/extension-summary.json#/viol_cluster_bootstrap/discordant_bm_only`

## C4 (separately implemented local validation)

The bootstrap half-width is 0.040, exactly at the protocol's limit of above 0.04, with 237 eligible tasks (floor 150) and 43 discordant pairs (floor 10), so the result is not inconclusive, by the narrowest margin.

Evidence: `results/extension-validation.json`, `PROTOCOL.md`

## C5 (actual local execution)

Median ratio of batch-means to binomial standard error was 1.634 for the violation rate and 0.876 for the deadline miss ratio; median lag-1 autocorrelation of violation indicators was 0.555.

Evidence: `results/extension-summary.json#/viol_se_ratio_bm_over_binom_median`, `results/extension-summary.json#/miss_se_ratio_bm_over_binom_median`, `results/extension-summary.json#/viol_lag1_median`

## C6 (actual local execution)

For the deadline miss ratio, the binomial interval covered 280 of 285 tasks (0.982) and batch means 269 of 285 (0.944).

Evidence: `results/extension-summary.json#/miss_coverage_binom`, `results/extension-summary.json#/miss_coverage_bm`

## C7 (actual local execution)

Absolute error over 750 task rows: miss ratio mean 0.0344 pp, 99th percentile 0.336 pp, max 0.53 pp; violation mean 0.0497 pp, 99th percentile 0.629 pp, max 1.124 pp. Table 2 of the paper reports means of 0.026 to 0.039 pp and 99th percentiles of 0.351 to 0.518 pp.

Evidence: `results/extension-summary.json#/miss_abs_pp`, `results/extension-summary.json#/viol_abs_pp`, `BASELINE_FIDELITY.md`

## C8 (actual local execution)

160 set and policy runs (seeds 2000 to 2079): 10 skipped by the 16-job cap, 150 ran, all 150 met the R-hat rule, 0 hit the 400000-hyperperiod cap.

Evidence: `results/extension-summary.json#/n_sets_policies`, `results/extension-summary.json#/all_converged`, `results/extension/done.json`

## C9 (clean rerun)

A clean rerun in the same locked environment gave byte-identical task rows (750 of 750) and an identical summary.

Evidence: `results/rerun.json`

## C10 (actual local execution)

On the development slice (38 runs, 190 tasks) the mean absolute error was 0.0214 pp for the miss ratio and 0.0346 pp for the violation rate, median 0, within the pre-stated tolerance of 0.12 pp.

Evidence: `results/baseline-dev-summary.json`, `BASELINE_FIDELITY.md`

## C11 (actual local execution)

Scope: a fresh implementation, not the authors' code; 5-task sets, periods from {3, 4, 6, 12}, the uniform distribution, sampling at hyperperiod granularity (Delta = 12), 30 batches per chain, 4 chains.

Evidence: `PROTOCOL.md`, `src/lta.py`
