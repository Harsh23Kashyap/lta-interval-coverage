# Baseline fidelity

Written on 2026-12-02 before the baseline ran. Results appended under Verdict after the run.

## Reported

Cai, Phan, Thiagarajan, RTNS 2024, Table 2 (page 9), uniform distribution (0.8 mu or 1.2 mu, probability 0.5 each), absolute difference between the sampling estimate and the exact ground truth, in percent, per task, for Delta in {4, 8, 12}:

- Deadline miss ratio, EDF: mean 0.031 / 0.031 / 0.031, median 0.000, 99th percentile 0.411 / 0.412 / 0.406.
- Deadline miss ratio, static priority: mean 0.032 / 0.033 / 0.032, median 0.000, 99th percentile 0.365 / 0.367 / 0.351.
- (3,4) weakly-hard violation, EDF: mean 0.026 / 0.027 / 0.027, median 0.000, 99th percentile 0.458 / 0.439 / 0.481.
- (3,4) weakly-hard violation, static priority: mean 0.039 / 0.039 / 0.038, median 0.000, 99th percentile 0.518 / 0.497 / 0.491.

The reported ordering this baseline must show: the sampling estimate sits within a fraction of a percentage point of the exact value for almost every task, and the median difference is zero under the uniform distribution because many tasks never miss.

## Ours

- Code: a fresh implementation in `src/lta.py`. The authors' repository has no license, so it is not run or copied here, and the authors release no per-task outputs, so a replay of released outputs is not possible.
- Ground truth: exact enumeration of every execution-time combination of one hyperperiod, with independence across hyperperiods (the processor is empty at each hyperperiod boundary because D = T and late jobs are killed). The paper states it uses eigenvectors of the Markov chain; both give the long-run average under this model.
- Sampler: whole hyperperiods drawn independently from the same combination table, 4 chains, a check every 5000 jobs of the most frequent task, stop when rank-normalized split R-hat (own implementation of Vehtari et al. 2021, not arviz) of every task's miss and violation indicators is below 1.0002 at two consecutive checks; cap 400000 hyperperiods per chain. Delta is not a parameter: the sampler works at hyperperiod granularity, which equals Delta = 12 when every period divides 12.
- Workload: 5 tasks, Dirichlet-Rescale loads (C/T) summing to U in {0.85, 0.90, 0.95, 1.00, 1.05}, periods drawn uniformly from {3, 4, 6, 12}, static priority by task index (as in the released generator), EDF with ties broken by index.
- Weakly-hard definition: per task, the fraction of length-4 windows of consecutive jobs with fewer than 3 hits.
- Size cap: task sets with more than 16 jobs per hyperperiod (more than 65536 combinations) are skipped and counted.
- Development slice: 4 task sets per load (C/T) level, seeds 1000 to 1019, both policies, so 20 task sets, 100 tasks, 200 task and policy pairs. The paper used 50 sets per level and sizes 5 to 10.

## Tolerance

Stated before running. The baseline reproduces the reported ordering if, pooled over both policies on the development slice:

- the mean absolute difference is at most 0.12 percentage points for deadline miss ratio and for weakly-hard violation (about three times the largest reported mean, 0.039, allowing for 200 pairs against the paper's several thousand tasks);
- the median absolute difference is at most 0.01 percentage points;
- the largest absolute difference is at most 1.0 percentage point.

## Verdict

Within tolerance (actual local execution, 2026-12-02, `results/baseline-dev/`, summary in `results/baseline-dev-summary.json`, log `results/baseline-dev.log`).

- Ran: 20 task sets (seeds 1000 to 1019), 40 set and policy runs, of which 2 were skipped by the 16-job cap, leaving 38 runs and 190 tasks. All 38 runs met the R-hat rule; median 6664 hyperperiods per chain. Wall time 19.6 s for the whole slice.
- Deadline miss ratio, absolute difference over 190 tasks: mean 0.0214 pp (tolerance 0.12), median 0.000 (tolerance 0.01), 99th percentile 0.1996, max 0.4277 (tolerance 1.0).
- Weakly-hard violation, absolute difference over 190 tasks: mean 0.0346 pp, median 0.000, 99th percentile 0.3959, max 0.5935.
- The reported ordering holds: the estimate sits within 0.6 pp of the exact value for 190 of 190 tasks, and the median is zero because 129 of 190 tasks never miss.
- Limits: 190 tasks against the paper's several thousand; 5-task sets only; uniform distribution only; a fresh implementation, not the authors' code.
