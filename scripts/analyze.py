"""Summarize a run directory: absolute error against ground truth and CI coverage."""
import json
import math
import sys

import numpy as np


def summarize(path):
    rows = [json.loads(line) for line in open(path)]
    out = {"n_rows": len(rows), "n_sets_policies": len({(r["seed"], r["edf"]) for r in rows}),
           "all_converged": all(r["converged"] for r in rows),
           "n_hyper_median": float(np.median([r["n_hyper"] for r in rows]))}
    for m in ("miss", "viol"):
        err = np.array([abs(r[m] - r[f"gt_{m}"]) * 100 for r in rows])
        out[f"{m}_abs_pp"] = {"mean": round(float(err.mean()), 4), "median": round(float(np.median(err)), 4),
                              "p99": round(float(np.percentile(err, 99)), 4), "max": round(float(err.max()), 4)}
        nz = [r for r in rows if 0 < r[f"gt_{m}"] < 1]
        out[f"{m}_nonzero_tasks"] = len(nz)
        for se in ("binom", "bm"):
            cov = [abs(r[m] - r[f"gt_{m}"]) <= 1.96 * r[f"{m}_se_{se}"] for r in nz]
            k = int(sum(cov))
            out[f"{m}_coverage_{se}"] = {"covered": k, "of": len(nz), "rate": round(k / len(nz), 4) if nz else None}
        if nz:
            ratio = [r[f"{m}_se_bm"] / r[f"{m}_se_binom"] for r in nz if r[f"{m}_se_binom"] > 0]
            out[f"{m}_se_ratio_bm_over_binom_median"] = round(float(np.median(ratio)), 3)
    out["viol_cluster_bootstrap"] = cluster_bootstrap(rows)
    lag = [r["viol_lag1"] for r in rows if 0 < r["gt_viol"] < 1]
    out["viol_lag1_median"] = round(float(np.median(lag)), 3) if lag else None
    return out


def cluster_bootstrap(rows, n_boot=2000, seed=0):
    """95% interval for both coverage rates and their difference, resampling task-set and policy clusters."""
    nz = [r for r in rows if 0 < r["gt_viol"] < 1]
    clusters = {}
    for r in nz:
        e = abs(r["viol"] - r["gt_viol"])
        clusters.setdefault((r["seed"], r["edf"]), []).append(
            (e <= 1.96 * r["viol_se_bm"], e <= 1.96 * r["viol_se_binom"]))
    keys = sorted(clusters)
    if not keys:
        return None
    rng = np.random.default_rng(seed)
    bm, bi, diff = [], [], []
    for _ in range(n_boot):
        pick = [clusters[keys[i]] for i in rng.integers(0, len(keys), len(keys))]
        flat = [x for c in pick for x in c]
        a = np.mean([x[0] for x in flat])
        b = np.mean([x[1] for x in flat])
        bm.append(a); bi.append(b); diff.append(a - b)
    q = lambda v: [round(float(np.percentile(v, 2.5)), 4), round(float(np.percentile(v, 97.5)), 4)]
    disc_bm_only = sum(1 for c in clusters.values() for x in c if x[0] and not x[1])
    disc_binom_only = sum(1 for c in clusters.values() for x in c if x[1] and not x[0])
    return {"clusters": len(keys), "bm_ci": q(bm), "binom_ci": q(bi), "diff_ci": q(diff),
            "discordant_bm_only": disc_bm_only, "discordant_binom_only": disc_binom_only}


if __name__ == "__main__":
    print(json.dumps(summarize(sys.argv[1]), indent=1))
