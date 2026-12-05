# Findings

Paper: Cai, Phan and Thiagarajan, "Analysis of Long-term Average Behaviors of Probabilistic Task Systems", RTNS 2024. Question: when the sampler stops by its R-hat rule, how often does a 95% interval around each task's (3,4) weakly-hard violation estimate contain the exact rate? All numbers below come from a fresh implementation (`src/lta.py`), not the authors' code, on 5-task sets under the uniform execution-time distribution.

## Primary result

Batch-means 95% intervals covered the exact (3,4) violation rate for 215 of 237 eligible tasks (0.907; cluster-bootstrap 95% interval 0.865 to 0.945, 140 runs as clusters). The protocol target was 0.92 to 0.98, so the registered outcome is refuted: the batch-means interval also falls short of nominal. Evidence label: actual local execution, confirmed by a separately implemented local validation and a clean rerun.

The result is not inconclusive under the protocol rules: 237 eligible tasks (floor 150), 43 discordant pairs (floor 10), and a bootstrap half-width of (0.9452 minus 0.8652) / 2 = 0.040. The limit is "above 0.04", so the half-width sits exactly at the precision floor and passes by the narrowest margin.

## Control

The binomial interval, which treats window indicators as independent, covered 172 of 237 tasks (0.726; 0.663 to 0.782). Batch means minus binomial: 0.132 to 0.232. All 43 discordant tasks were covered by batch means only; 0 were covered by the binomial interval only. The binomial interval undercovers as predicted.

## Mechanism and secondary measures

- Median ratio of batch-means to binomial standard error: 1.634 for the violation rate (prediction: above 1.2) and 0.876 for the deadline miss ratio (prediction: 0.8 to 1.2). Median lag-1 autocorrelation of violation indicators: 0.555. Overlapping length-4 windows share jobs, so the indicators are correlated; that is consistent with the binomial interval being too narrow.
- Deadline miss ratio coverage over 285 tasks with a nonzero rate: binomial 280 of 285 (0.982), batch means 269 of 285 (0.944).
- Absolute error of the estimates over 750 task rows: miss ratio mean 0.0344 pp, median 0, 99th percentile 0.336 pp, max 0.53 pp; violation mean 0.0497 pp, median 0, 99th percentile 0.629 pp, max 1.124 pp. Table 2 of the paper reports means of 0.026 to 0.039 pp and 99th percentiles of 0.351 to 0.518 pp, so the estimates themselves stay close to the paper's accuracy; the point here is the interval around them.
- Runs: 160 set and policy runs (seeds 2000 to 2079), 10 skipped by the 16-job cap, 150 ran, all 150 met the R-hat rule, 0 hit the 400000-hyperperiod cap.

## Baseline

On the development slice (seeds 1000 to 1019, 38 runs, 190 tasks) the sampler matched the paper's ordering: mean absolute error 0.0214 pp for the miss ratio and 0.0346 pp for the violation rate, median 0, against a pre-stated tolerance of 0.12 pp mean.

## What failed

- The hypothesis that batch means would cover at close to 95% failed: 0.907 with an upper bound of 0.945.
- The largest violation error in the cohort, 1.124 pp, is above the 1.0 pp maximum used as the baseline tolerance on the development slice. That tolerance applied to the development slice only, but it shows the tail is wider at 237 eligible tasks than at 190 tasks.

## Limits

- Fresh implementation; the authors' repository has no license and was not run or copied.
- 5-task sets, periods from {3, 4, 6, 12}, uniform distribution, sampling at hyperperiod granularity (equal to Delta = 12). The paper covers 5 to 10 tasks, Delta of 4, 8 and 12, and a second distribution.
- Ground truth by hyperperiod enumeration rather than the paper's Markov chain eigenvectors; both give the long-run average under this model.
- The paper does not report interval coverage, so this is a question the paper's setup leaves open, not a disagreement with its accuracy results.
- Batch means used 30 batches per chain; other batch counts were not tried.

## Unrun

- Likely-unlikely distribution, 6 to 10 task sets, Delta below the hyperperiod, and the authors' code: not planned at quick depth.
- Other batch counts or a spectral-variance estimator to test whether the 0.907 shortfall comes from too few batches: not run.
