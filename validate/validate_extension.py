"""Independent check of the sealed extension run.

usage: validate_extension.py <run_dir> <summary.json> <out.json>

Reads only raw outputs (tasks.jsonl, progress.jsonl, done.json), the reported
summary and the sealed file hashes. Definitions come from PROTOCOL.md: a task
is eligible when its exact rate is strictly between 0 and 1, and covered when
|estimate - truth| <= 1.96 x standard error. Absolute error is in percentage
points, as in Table 2 of the paper. Imports no producer module.
"""
import copy
import hashlib
import json
import math
import os
import sys

import numpy as np

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LEVELS = (0.85, 0.90, 0.95, 1.00, 1.05)
PERIODS = {3, 4, 6, 12}
N_TASKS = 5
CI_TOL = 0.01  # own bootstrap draws differ from the producer's, so intervals get a tolerance
FIELDS = ("seed", "u", "edf", "task", "period", "gt_miss", "gt_viol", "miss", "viol", "miss_se_binom",
          "viol_se_binom", "miss_se_bm", "viol_se_bm", "viol_lag1", "n_hyper", "converged")


def sha(path):
    with open(path, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()


def load_jsonl(path):
    with open(path) as f:
        return [json.loads(line) for line in f if line.strip()]


def pct(v, q):
    """Linear-interpolation percentile, written out so no library default is assumed."""
    s = sorted(v)
    pos = (len(s) - 1) * q / 100
    lo, hi = math.floor(pos), math.ceil(pos)
    return s[lo] + (s[hi] - s[lo]) * (pos - lo)


def median(v):
    return pct(v, 50)


def recompute(rows):
    out = {"n_rows": len(rows), "n_sets_policies": len({(r["seed"], r["edf"]) for r in rows}),
           "all_converged": all(r["converged"] for r in rows),
           "n_hyper_median": float(median([r["n_hyper"] for r in rows]))}
    for m in ("miss", "viol"):
        err = [abs(r[m] - r["gt_" + m]) * 100 for r in rows]
        out[m + "_abs_pp"] = {"mean": round(sum(err) / len(err), 4), "median": round(median(err), 4),
                              "p99": round(pct(err, 99), 4), "max": round(max(err), 4)}
        elig = [r for r in rows if 0 < r["gt_" + m] < 1]
        out[m + "_nonzero_tasks"] = len(elig)
        for se in ("binom", "bm"):
            k = sum(1 for r in elig if abs(r[m] - r["gt_" + m]) <= 1.96 * r[f"{m}_se_{se}"])
            out[f"{m}_coverage_{se}"] = {"covered": k, "of": len(elig), "rate": round(k / len(elig), 4)}
        ratios = [r[m + "_se_bm"] / r[m + "_se_binom"] for r in elig if r[m + "_se_binom"] > 0]
        out[m + "_se_ratio_bm_over_binom_median"] = round(median(ratios), 3)
    elig = [r for r in rows if 0 < r["gt_viol"] < 1]
    out["viol_lag1_median"] = round(median([r["viol_lag1"] for r in elig]), 3)
    clusters = {}
    for r in elig:
        e = abs(r["viol"] - r["gt_viol"])
        clusters.setdefault((r["seed"], r["edf"]), []).append(
            (e <= 1.96 * r["viol_se_bm"], e <= 1.96 * r["viol_se_binom"]))
    keys = sorted(clusters)
    rng = np.random.default_rng(0)  # PROTOCOL.md: 2000 resamples, numpy seed 0
    bm, bi, df = [], [], []
    for _ in range(2000):
        flat = [x for j in rng.integers(0, len(keys), len(keys)) for x in clusters[keys[j]]]
        a = sum(x[0] for x in flat) / len(flat)
        b = sum(x[1] for x in flat) / len(flat)
        bm.append(a); bi.append(b); df.append(a - b)
    ci = lambda v: [round(pct(v, 2.5), 4), round(pct(v, 97.5), 4)]
    out["viol_cluster_bootstrap"] = {
        "clusters": len(keys), "bm_ci": ci(bm), "binom_ci": ci(bi), "diff_ci": ci(df),
        "discordant_bm_only": sum(1 for c in clusters.values() for x in c if x[0] and not x[1]),
        "discordant_binom_only": sum(1 for c in clusters.values() for x in c if x[1] and not x[0])}
    return out


def structural_checks(rows, progress, done):
    checks = []
    add = lambda n, ok, d="": checks.append({"name": n, "ok": bool(ok), "detail": d})
    add("every row has exactly the expected fields", all(set(r) == set(FIELDS) for r in rows))
    # seed and level order: 16 sets per level, seeds 2000..2079, level fixed by seed
    exp_level = {done["first_seed"] + i: LEVELS[i // done["per_level"]] for i in range(5 * done["per_level"])}
    add("done.json seed range is 2000 to 2079 with 16 per level",
        done["first_seed"] == 2000 and done["last_seed"] == 2079 and done["per_level"] == 16)
    add("load level matches seed position", all(exp_level.get(r["seed"]) == r["u"] for r in rows))
    # order of runs in tasks.jsonl must follow progress.jsonl; each run has tasks 0..4 in order
    ran = [(p["seed"], p["edf"]) for p in progress if "skipped" not in p]
    skipped = [(p["seed"], p["edf"]) for p in progress if "skipped" in p]
    blocks = [(rows[i]["seed"], rows[i]["edf"]) for i in range(0, len(rows), N_TASKS)]
    add("run order in tasks.jsonl equals progress.jsonl order", blocks == ran,
        f"{len(blocks)} row blocks, {len(ran)} runs in progress")
    add("each run has tasks 0 to 4 in order, one shared run key",
        all([r["task"] for r in rows[i:i + N_TASKS]] == list(range(N_TASKS))
            and len({(r["seed"], r["edf"], r["u"]) for r in rows[i:i + N_TASKS]}) == 1
            for i in range(0, len(rows), N_TASKS)) and len(rows) % N_TASKS == 0)
    add("progress covers 80 seeds x 2 policies, each once",
        sorted(ran + skipped) == sorted((s, e) for s in range(2000, 2080) for e in (True, False)))
    add("skipped count equals done.json", len(skipped) == done["skipped_policy_runs"], f"{len(skipped)} skipped")
    add("policy order inside a seed is EDF then static priority",
        all(not (a[0] == b[0] and a[1] is False and b[1] is True) for a, b in zip(ran, ran[1:])))
    add("n_hyper per run equals progress.jsonl",
        all(rows[i]["n_hyper"] == p["n_hyper"] for i, p in zip(range(0, len(rows), N_TASKS),
                                                               [p for p in progress if "skipped" not in p])))
    by_seed = {}
    for r in rows:
        by_seed.setdefault((r["seed"], r["task"]), set()).add(r["period"])
    add("periods in {3,4,6,12} and identical across both policies of a seed",
        all(r["period"] in PERIODS for r in rows) and all(len(v) == 1 for v in by_seed.values()))
    add("rates and standard errors in range",
        all(0 <= r[k] <= 1 for r in rows for k in ("gt_miss", "gt_viol", "miss", "viol"))
        and all(r[k] >= 0 for r in rows for k in ("miss_se_binom", "viol_se_binom", "miss_se_bm", "viol_se_bm")))
    add("violation truth is zero whenever miss truth is zero (a (3,4) violation needs a miss)",
        all(r["gt_viol"] == 0 for r in rows if r["gt_miss"] == 0))
    add("binomial SE identity: n = 4 chains x n_hyper x H/period jobs, n - 12 windows for violation",
        binom_identity(rows))
    return checks


def binom_identity(rows):
    """Back out n = p(1-p)/se^2 and compare with the job and window counts implied by the schedule."""
    for i in range(0, len(rows), N_TASKS):
        run = rows[i:i + N_TASKS]
        hyper = math.lcm(*[r["period"] for r in run])
        for r in run:
            jobs = 4 * r["n_hyper"] * hyper // r["period"]
            for m, n in (("miss", jobs), ("viol", jobs - 4 * 3)):
                p, se = r[m], r[m + "_se_binom"]
                if 0 < p < 1:
                    if se <= 0 or abs(p * (1 - p) / se ** 2 - n) > 1e-6 * n:
                        return False
                elif se != 0:
                    return False
    return True


def compare(rec, rep):
    checks = []
    for k, v in rec.items():
        if k == "viol_cluster_bootstrap":
            for kk, vv in v.items():
                rv = rep[k][kk]
                ok = (all(abs(a - b) <= CI_TOL for a, b in zip(vv, rv)) if isinstance(vv, list) else vv == rv)
                checks.append({"name": f"{k}.{kk} matches report", "ok": ok, "detail": f"recomputed {vv}, reported {rv}"})
        else:
            checks.append({"name": f"{k} matches report", "ok": v == rep.get(k), "detail": f"recomputed {v}, reported {rep.get(k)}"})
    return checks


def validate(rows, progress, done, rep):
    checks = structural_checks(rows, progress, done)
    try:
        rec = recompute(rows)
        checks += compare(rec, rep)
    except (KeyError, ZeroDivisionError, TypeError, ValueError) as e:
        rec = {}
        checks.append({"name": "recompute ran", "ok": False, "detail": repr(e)})
    return checks, rec


def corruptions(rows):
    out = []
    r = copy.deepcopy(rows); r[4], r[9] = r[9], r[4]
    out.append(("reorder: swap two task rows from different runs", r))
    r = copy.deepcopy(rows)
    i = next(i for i, x in enumerate(r) if 0 < x["gt_viol"] < 1
             and abs(x["viol"] - x["gt_viol"]) <= 1.96 * x["viol_se_bm"])
    r[i]["viol"] = r[i]["gt_viol"] + 3 * r[i]["viol_se_bm"]
    out.append(("score change: move one covered violation estimate outside its interval", r))
    r = copy.deepcopy(rows); del r[0:N_TASKS]
    out.append(("membership change: drop one set and policy run", r))
    r = copy.deepcopy(rows)
    for x in r[0:N_TASKS]:
        x["edf"] = not x["edf"]
    out.append(("label flip: flip the policy label of one run", r))
    r = copy.deepcopy(rows)
    i = next(i for i, x in enumerate(r) if 0 < x["gt_viol"] < 1)
    r[i]["gt_viol"] = 0.0
    out.append(("membership change: make one eligible task ineligible", r))
    return out


def main():
    run_dir, summary, out_path = sys.argv[1], sys.argv[2], sys.argv[3]
    if os.path.exists(out_path):
        sys.exit(f"refusing to overwrite {out_path}")
    files = {os.path.join(run_dir, f): None for f in ("tasks.jsonl", "progress.jsonl", "done.json")}
    files[summary] = None
    inputs = {os.path.relpath(p, PKG): sha(p) for p in files}
    rows = load_jsonl(os.path.join(run_dir, "tasks.jsonl"))
    progress = load_jsonl(os.path.join(run_dir, "progress.jsonl"))
    done = json.load(open(os.path.join(run_dir, "done.json")))
    rep = json.load(open(summary))
    checks, rec = validate(rows, progress, done, rep)
    freeze = json.load(open(os.path.join(PKG, "results", "freeze.json")))
    for rel, h in freeze["files"].items():
        checks.append({"name": f"sealed hash {rel}", "ok": sha(os.path.join(PKG, rel)) == h, "detail": h[:12]})
    elig, k = rec["viol_nonzero_tasks"], rec["viol_coverage_bm"]["covered"]
    half = round((rec["viol_cluster_bootstrap"]["bm_ci"][1] - rec["viol_cluster_bootstrap"]["bm_ci"][0]) / 2, 4)
    disc = rec["viol_cluster_bootstrap"]["discordant_bm_only"] + rec["viol_cluster_bootstrap"]["discordant_binom_only"]
    outcome = ("inconclusive" if elig < 150 or half > 0.04 or disc < 10 else
               "refuted" if k / elig < 0.92 else "conservative" if k / elig > 0.98 else "in target")
    checks.append({"name": "protocol outcome recomputed is refuted", "ok": outcome == "refuted",
                   "detail": f"{k} of {elig}, half-width {half:.4f}, {disc} discordant"})
    tests = []
    for name, bad in corruptions(rows):
        c, _ = validate(bad, progress, done, rep)
        failed = [x["name"] for x in c if not x["ok"]]
        tests.append({"name": name, "rejected": bool(failed), "failed_checks": failed[:4]})
    passed = all(c["ok"] for c in checks)
    record = {"validator": "validate/validate_extension.py", "inputs": inputs, "passed": passed,
              "checks": checks, "corruption_tests": tests,
              "recomputed": {"primary_endpoint": rec["viol_coverage_bm"]["rate"],
                             "primary_covered": k, "primary_of": elig,
                             "control_binomial": rec["viol_coverage_binom"], "outcome": outcome,
                             "bootstrap_note": "numpy default_rng(0), sorted run keys, 2000 resamples as PROTOCOL.md states; intervals compared at tolerance 0.01; half-width (upper - lower)/2 compared with the 0.04 floor using values rounded to 4 places",
                             "all": rec}}
    with open(out_path, "x") as f:
        json.dump(record, f, indent=1)
        f.write("\n")
    print(f"passed={passed} checks={sum(c['ok'] for c in checks)}/{len(checks)} "
          f"corruptions rejected={sum(t['rejected'] for t in tests)}/{len(tests)} primary={k}/{elig}")


if __name__ == "__main__":
    main()
