"""Run the sampler against exact ground truth on a range of task-set seeds.

usage: run_slice.py <out_dir> <first_seed> <sets_per_level> [--sealed]

With --sealed the run refuses to start unless the protocol seal is intact.
Results are written once; an existing output directory is never reused.
"""
import json
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
PKG = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(PKG, "src"))
sys.path.insert(0, os.path.join(PKG, "..", "..", "toolkit"))
import lta  # noqa: E402
from prt import integrity  # noqa: E402

LEVELS = (0.85, 0.90, 0.95, 1.00, 1.05)
N_TASKS = 5


def main():
    out_dir, first_seed, per_level = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
    if "--sealed" in sys.argv:
        problems = integrity.check_seal(PKG)
        if problems:
            sys.exit(f"seal check failed: {problems}")
    os.makedirs(out_dir, exist_ok=False)
    rows = integrity.open_new(os.path.join(out_dir, "tasks.jsonl"))
    progress = os.path.join(out_dir, "progress.jsonl")
    skipped = 0
    seed = first_seed
    for u in LEVELS:
        for _ in range(per_level):
            tasks = lta.make_taskset(N_TASKS, u, seed)
            for edf in (True, False):
                t0 = time.time()
                table = lta.outcome_table(tasks, edf)
                if table is None:
                    skipped += 1
                    integrity.append_progress(progress, {"seed": seed, "edf": edf, "skipped": "over 16 jobs"})
                    continue
                miss, viol = lta.ground_truth(table, N_TASKS)
                out = lta.run_sampler(table, N_TASKS, seed=seed * 2 + int(edf))
                for i, est in enumerate(out["tasks"]):
                    rows.write(json.dumps({"seed": seed, "u": u, "edf": edf, "task": i, "period": tasks[i]["p"],
                                           "gt_miss": miss[i], "gt_viol": viol[i], **est,
                                           "n_hyper": out["n_hyper_per_chain"], "converged": out["converged"]}) + "\n")
                integrity.append_progress(progress, {"seed": seed, "edf": edf, "seconds": round(time.time() - t0, 2),
                                                     "n_hyper": out["n_hyper_per_chain"]})
            seed += 1
    rows.close()
    with integrity.open_new(os.path.join(out_dir, "done.json")) as f:
        json.dump({"first_seed": first_seed, "last_seed": seed - 1, "per_level": per_level,
                   "skipped_policy_runs": skipped}, f)
        f.write("\n")


if __name__ == "__main__":
    main()
