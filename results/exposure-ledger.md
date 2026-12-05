# Exposure ledger

What was seen before the protocol seal, so the evaluation cohort stays unseen.

- 2026-12-02, preflight: one 5-task set, seed 999, U 0.95, EDF. Timing and a truth versus estimate comparison seen.
- 2026-12-02, development slice: seeds 1000 to 1019 (20 task sets, both policies, 190 tasks). Seen: absolute errors, and the coverage of both standard-error methods on the weakly-hard violation rate (batch means 49 of 52 tasks, binomial 40 of 52) and on the deadline miss ratio (61 of 61 for both).
- Consequence: the hypothesis direction was chosen after seeing the development slice. The evaluation cohort (seeds 2000 to 2079) has not been generated or run.
- Unit tests use seeds 7 and 0 on 3-task and synthetic inputs only.
