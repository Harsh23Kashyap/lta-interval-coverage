# Gap

## Demonstrated

Cai, Phan and Thiagarajan (RTNS 2024) model a periodic task set on one processor with D = T, independent discrete execution-time distributions, and jobs killed at their deadline. They build a finite Markov chain over a chosen unit interval Delta, prove it irreducible, and estimate each task's long-run deadline miss ratio and (m,k) weakly-hard violation rate from sampled paths, stopping when rank-normalized R-hat across 4 chains stays below 1.0002 for T_stab = 5000 jobs. On synthetic 5 to 10 task sets (Dirichlet-Rescale loads (C/T), U 0.85 to 1.05, periods from {3, 4, 6, 12}) the mean absolute difference from exact ground truth is 0.023% to 0.044% and 99% of tasks are within 0.518% (Table 2). A 45-task rover case study matches observed rates within 0.003%.

## Reproducible here

The accuracy result at 5 tasks under the uniform distribution, with a fresh implementation (the authors' code has no license). On a development slice of 190 tasks the mean absolute difference was 0.0214 pp (miss) and 0.0346 pp (violation), within the stated tolerance (BASELINE_FIDELITY.md). Not reproduced: the likely-unlikely distribution, 6 to 10 task sets, Delta smaller than the hyperperiod, wall-clock scalability (Section 5.4) and the rover case study.

## Weakness

The paper reports only how far the point estimate fell from ground truth after the fact. It gives no per-task uncertainty, and R-hat measures agreement between chains, not the precision of the mean. A user without ground truth (the case the method exists for) cannot tell whether a task's estimate is within 0.05% or 0.5%. For the weakly-hard rate the indicator for each window of k jobs overlaps the next k-1 windows, so a standard error that treats indicators as independent will be too small.

## Prior work

Not searched (quick depth). Within the paper, Section 5.3 reports error against ground truth and Section 5.2 shows R-hat traces, but no interval or coverage figure. Batch-means standard errors are a common way to give an interval for a Markov chain Monte Carlo mean; whether anyone has applied them to weakly-hard rates of task systems was not checked.

## Outcomes

- Useful: a batch-means 95% interval covers the exact weakly-hard rate at close to the nominal rate while the independent-indicator interval does not, so the sampler can report a usable error bar.
- Tie: both intervals cover at close to the nominal rate (overlap correlation too weak to matter at these sizes).
- Failure: the batch-means interval also undercovers, which would mean the R-hat-stopped runs are too short for 30 batches to estimate the variance.
