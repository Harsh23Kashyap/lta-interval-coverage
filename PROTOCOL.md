# Protocol

## Status at registration

UNRUN; locally frozen on 2026-12-02 by `prt seal`. The baseline and development slice ran before the seal (BASELINE_FIDELITY.md, results/exposure-ledger.md). The evaluation cohort has not been generated.

## Question

When the sampler of Cai, Phan and Thiagarajan (RTNS 2024) stops by its R-hat rule, does a batch-means 95% interval around each task's (3,4) weakly-hard violation estimate cover the exact rate at close to 95%, and does the independent-indicator (binomial) interval fall short?

## Hypothesis

Overlapping window indicators are positively autocorrelated, so the binomial interval undercovers and the batch-means interval covers at close to nominal. Supported, tie and refuted outcomes are defined under Primary endpoint.

## Data

Synthetic 5-task sets from `src/lta.py` `make_taskset`: Dirichlet-Rescale loads (C/T) (drs 2.0.0) summing to U, periods uniform on {3, 4, 6, 12}, execution time 0.8 mu or 1.2 mu with probability 0.5 each, static priority by task index, EDF ties by index. Sets with more than 16 jobs per hyperperiod are skipped and counted.

## Evaluation cohort

Seeds 2000 to 2079: 16 task sets per load (C/T) level for U in {0.85, 0.90, 0.95, 1.00, 1.05}, both policies, 160 set and policy runs before the cap. Unit of analysis: a task in one run whose exact violation rate is strictly between 0 and 1. The development slice (seeds 1000 to 1019) and preflight (seed 999) are excluded and were the only data seen before the seal.

Discriminating-power check (development slice, one calculation): 52 eligible tasks came from 38 runs, 1.37 per run. 160 runs less about 5% capped gives about 152 runs and about 208 eligible tasks. At a true coverage of 0.95 the binomial standard error of a coverage rate over 208 tasks is sqrt(0.95 x 0.05 / 208) = 0.015, so a 95% half-width of about 0.03; the precision floor is a cluster-bootstrap half-width of at most 0.04. The development gap between the two methods (0.94 against 0.77, 9 discordant pairs of 52, all one way) is more than 5 times that half-width, so the design can resolve it. The baseline ordering (mean error under 0.12 pp) was shown on the development slice. No design change was needed.

## Methods

For each run: exact ground truth by enumeration (`lta.ground_truth`); sampler with 4 chains, a check every 5000 jobs of the most frequent task, stop when every task's miss and violation indicators have rank-normalized split R-hat below 1.0002 at two consecutive checks, cap 400000 hyperperiods per chain (`lta.run_sampler`, chain seed 2 x set seed + EDF flag). For each task the runner stores the estimate, the binomial standard error sqrt(p(1-p)/n) over all windows, and the batch-means standard error (30 batches per chain, combined over 4 chains). A task is covered when |estimate minus truth| <= 1.96 x standard error.

## Control

The binomial interval on the same runs and the same estimates: the interval a user gets by treating window indicators as independent, using exactly the same information.

## Primary endpoint

Batch-means coverage rate of the weakly-hard violation rate over eligible tasks. Target: between 0.92 and 0.98.

- Supported: batch-means coverage in [0.92, 0.98], binomial cluster-bootstrap upper bound below 0.92, and the paired difference interval (batch means minus binomial) above 0.
- Tie: both coverages in [0.92, 0.98], or the difference interval includes 0.
- Refuted: batch-means coverage below 0.92.
- Conservative: batch-means coverage above 0.98 is reported as such, not as support.

## Analysis plan

- Independent unit: the set and policy run (tasks in one run share a schedule); intervals by cluster bootstrap over runs, 2000 resamples, numpy seed 0 (`scripts/analyze.py`).
- Minimum detectable effect and sample size: from the discriminating-power check above, about 208 tasks give a half-width near 0.03; a coverage gap of 0.08 or more is detectable.
- Discordant-pair floor: at least 10 tasks covered by one method and not the other; with fewer, the difference is inconclusive.
- Equivalence margin for a tie: both coverages within [0.92, 0.98].
- Inconclusive: fewer than 150 eligible tasks, cluster-bootstrap half-width for batch-means coverage above 0.04, or under 10 discordant pairs.
- Seeds: task sets 2000 to 2079; chain seed 2 x set seed + EDF flag; bootstrap seed 0.

## Secondary measures

- Mechanism check: median ratio of batch-means to binomial standard error, above 1.2 for the violation rate and between 0.8 and 1.2 for the deadline miss ratio. Median lag-1 autocorrelation of violation indicators.
- Coverage of both intervals for the deadline miss ratio.
- Absolute error of both rates (mean, median, 99th percentile, max), compared with Table 2 of the paper.
- Count of capped runs and runs that hit the 400000-hyperperiod limit.

## Costs

About 80 s CPU estimated from the development slice (19.6 s for 38 runs), through `prt heavy`. No network, no GPU.

## Rerun tolerance

The run is deterministic given seeds. A clean rerun must give identical tasks.jsonl rows; any difference in coverage counts is a failure of determinism, not noise.

## Failure handling

A crash or a non-converged run is kept with its log; fixes go in AMENDMENT-1.md and a new run directory. The runner refuses to write into an existing directory and refuses to start in sealed mode if any sealed file changed.

## Validation scope

Only the uniform distribution, 5-task sets, periods from {3, 4, 6, 12}, sampling at hyperperiod granularity and this fresh implementation. Not the authors' code, not Delta below the hyperperiod, not the likely-unlikely distribution, not larger task sets.

## Unrun

- Extension: `cd <workspace>/toolkit && python3 -m prt heavy -- ./environment/.venv/bin/python ./scripts/run_slice.py ./results/extension 2000 16 --sealed`
- Analysis: `./environment/.venv/bin/python ./scripts/analyze.py ./results/extension/tasks.jsonl`
- Likely-unlikely distribution, 6 to 10 task sets, Delta below the hyperperiod, the authors' code: not planned at quick depth.
