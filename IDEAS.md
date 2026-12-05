# Ideas

## Candidates

1. Interval coverage: attach a batch-means standard error to each sampled rate and test whether its 95% interval covers the exact value at the nominal rate, against the independent-indicator (binomial) interval. Cheap: uses the same runs as the baseline.
2. Precision stopping rule: replace R-hat below 1.0002 with "stop when every task's 95% half-width is below a target" and compare the jobs needed for the same achieved error. Needs a target choice and more runs.
3. Likely-unlikely distribution at the same scale, to check whether rare long executions break either interval (rare events make binary indicators heavy-tailed in batch means).
4. Delta smaller than the hyperperiod with a state that carries backlog, to test the paper's claim that Delta does not change accuracy. Needs a full unit-interval state model, more than this time box.

## Novelty check

Not searched (quick depth). The closest paper met in the reading is the target paper itself (Cai, Phan, Thiagarajan, RTNS 2024), which reports absolute error and R-hat traces but no interval for each task.

## Chosen hypothesis

Candidate 1. Mechanism: consecutive (3,4) window indicators share 3 of 4 jobs, so they are positively autocorrelated (development slice median lag-1 autocorrelation 0.555 over 52 tasks with a rate strictly between 0 and 1), and the binomial standard error ignores this. Batch means over 30 batches per chain absorb the correlation.

Prediction on the sealed evaluation cohort, weakly-hard violation rate, tasks with exact rate strictly between 0 and 1:

- Supported: batch-means coverage between 0.92 and 0.98, binomial coverage upper bound below 0.92, and the paired difference interval above 0.
- Tie: both coverages between 0.92 and 0.98, or the difference interval includes 0.
- Refuted: batch-means coverage below 0.92.

The mechanism check: the median ratio of batch-means to binomial standard error is above 1.2 for the weakly-hard rate and between 0.8 and 1.2 for the deadline miss ratio, whose job indicators do not overlap.
