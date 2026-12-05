import json
import os
import sys
import time

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
import lta  # noqa: E402

tasks = lta.make_taskset(5, 0.95, seed=999)
t0 = time.time()
table = lta.outcome_table(tasks, edf=True)
t1 = time.time()
if table is None:
    print(json.dumps({"skipped": "over 16 jobs"}))
    sys.exit(0)
gt = lta.ground_truth(table, 5)
t2 = time.time()
out = lta.run_sampler(table, 5, seed=1)
t3 = time.time()
print(json.dumps({"jobs": len(table["jobs"]), "table_s": round(t1 - t0, 2), "gt_s": round(t2 - t1, 2),
                  "sample_s": round(t3 - t2, 2), "n_hyper": out["n_hyper_per_chain"], "converged": out["converged"]}))
