# Substance

## What an expert learns

On 237 tasks from 5-task sets, a binomial 95% interval around the sampler's (3,4) weakly-hard violation estimate covered the exact rate only 172 times (0.726) because overlapping windows correlate the indicators (median lag-1 autocorrelation 0.555), and a batch-means interval narrows the gap to 215 of 237 (0.907) but still sits below nominal.

## Strongest objection

The shortfall of batch means may come from this setup rather than the method: 30 batches per chain over a median of 6250 hyperperiods, 5-task sets only, one distribution, and a fresh implementation instead of the authors' code. A spectral-variance estimator or more batches might reach 0.95, and that was not tried. The bootstrap half-width of 0.040 also sits exactly at the protocol's precision limit, so the refuted call is decided by the narrowest margin the rules allow.

## Auditor verdict

Accept. All 11 claims in claims.json trace to fields in results/ that hold the stated values (215 of 237, 172 of 237, 280 and 269 of 285, bootstrap intervals, SE ratios, error percentiles), the clean rerun matched byte for byte, and the validator rejected 5 of 5 planted corruptions. The objection above is stated on the site and in FINDINGS: the refuted call rests on a half-width of exactly 0.040, and the setup is narrow (5-task sets, one distribution, 30 batches per chain). That limits how far the result generalises; it does not make the package thin.
