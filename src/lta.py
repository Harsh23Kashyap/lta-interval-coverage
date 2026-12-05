"""Fresh implementation of the long-run deadline miss and (3,4) weakly-hard rates of a
probabilistic periodic task set (one processor, D = T, synchronous release, a job that
misses its deadline is killed), with exact ground truth and a sampling estimator.

Because every job is released at a multiple of its period and killed at its deadline,
the processor is empty at every hyperperiod boundary, so hyperperiods are independent and
identically distributed. Ground truth enumerates every execution-time combination of one
hyperperiod; sampling draws whole hyperperiods from the same combination table.
"""
import itertools
import math
import random

import numpy as np
from drs import drs

PERIODS = (3, 4, 6, 12)
M, K = 3, 4


def make_taskset(n_tasks, total_u, seed):
    random.seed(seed)
    np.random.seed(seed)
    rng = np.random.default_rng(seed)
    utils = drs(n_tasks, total_u)
    periods = [int(rng.choice(PERIODS)) for _ in range(n_tasks)]
    return [{"p": p, "u": float(u), "prio": i} for i, (p, u) in enumerate(zip(periods, utils))]


def jobs_of(tasks):
    h = math.lcm(*[t["p"] for t in tasks])
    jobs = []
    for i, t in enumerate(tasks):
        for k in range(h // t["p"]):
            jobs.append((i, k, k * t["p"], (k + 1) * t["p"]))
    return h, jobs


def exec_options(task):
    mu = task["p"] * task["u"]
    return (0.8 * mu, 1.2 * mu), (0.5, 0.5)


def simulate_hyperperiod(tasks, jobs, h, exec_times, edf):
    """Return a hit (1) or miss (0) flag per job, in the order of `jobs`."""
    remaining = list(exec_times)
    events = sorted({r for _, _, r, _ in jobs} | {h})
    hit = [0] * len(jobs)
    active = set()
    for a, b in zip(events[:-1], events[1:]):
        active |= {j for j, (_, _, r, _) in enumerate(jobs) if r == a}
        t = a
        while t < b and active:
            if edf:
                j = min(active, key=lambda x: (jobs[x][3], tasks[jobs[x][0]]["prio"]))
            else:
                j = min(active, key=lambda x: tasks[jobs[x][0]]["prio"])
            run = min(remaining[j], b - t)
            remaining[j] -= run
            t += run
            if remaining[j] <= 1e-9:
                hit[j] = 1
                active.discard(j)
        active = {j for j in active if jobs[j][3] > b}
    return hit


def outcome_table(tasks, edf, max_jobs=16):
    """All combinations of one hyperperiod: (probabilities, hit matrix combos x jobs)."""
    h, jobs = jobs_of(tasks)
    if len(jobs) > max_jobs:
        return None
    opts = [exec_options(tasks[i]) for i, _, _, _ in jobs]
    probs, hits = [], []
    for choice in itertools.product((0, 1), repeat=len(jobs)):
        probs.append(math.prod(opts[j][1][c] for j, c in enumerate(choice)))
        hits.append(simulate_hyperperiod(tasks, jobs, h, [opts[j][0][c] for j, c in enumerate(choice)], edf))
    return {"h": h, "jobs": jobs, "probs": np.array(probs), "hits": np.array(hits, dtype=np.int8)}


def _task_cols(table, i):
    return [j for j, job in enumerate(table["jobs"]) if job[0] == i]


def _miss_count_dist(table, cols):
    """Distribution of the number of misses among the given job columns of one hyperperiod."""
    d = np.zeros(len(cols) + 1)
    misses = (1 - table["hits"][:, cols]).sum(axis=1) if cols else np.zeros(len(table["probs"]), dtype=int)
    np.add.at(d, misses, table["probs"])
    return d


def ground_truth(table, n_tasks):
    """Exact per-task deadline miss ratio and (3,4) violation rate (fraction of length-4 job windows
    with fewer than 3 hits), using independence across hyperperiods."""
    miss, viol = [], []
    for i in range(n_tasks):
        cols = _task_cols(table, i)
        n = len(cols)
        miss.append(float((table["probs"] * (1 - table["hits"][:, cols]).mean(axis=1)).sum()))
        rates = []
        for start in range(n):
            need, pos, dist = K, start, np.array([1.0])
            while need > 0:
                take = min(need, n - pos)
                part = _miss_count_dist(table, cols[pos:pos + take])
                dist = np.convolve(dist, part)
                need -= take
                pos = 0
            rates.append(dist[K - M + 1:].sum())
        viol.append(float(np.mean(rates)))
    return np.array(miss), np.array(viol)


def sample_job_series(table, n_tasks, n_hyper, rng):
    """Draw n_hyper hyperperiods; return per-task job hit sequences (list of int8 arrays)."""
    idx = rng.choice(len(table["probs"]), size=n_hyper, p=table["probs"])
    hits = table["hits"][idx]
    return [hits[:, _task_cols(table, i)].reshape(-1) for i in range(n_tasks)]


def window_violations(seq):
    """Indicator per job start of a length-K window with fewer than M hits."""
    c = np.convolve(seq.astype(np.int32), np.ones(K, dtype=np.int32), mode="valid")
    return (c < M).astype(np.int8)


def rhat_rank(chains):
    """Rank-normalized split R-hat (Vehtari et al. 2021), max of bulk and folded versions."""
    from scipy.stats import norm, rankdata
    x = np.asarray(chains, dtype=float)
    n = x.shape[1] // 2
    x = np.concatenate([x[:, :n], x[:, n:2 * n]])

    def split_rhat(z):
        m, nn = z.shape
        w = z.var(axis=1, ddof=1).mean()
        b = nn * z.mean(axis=1).var(ddof=1)
        if w == 0:
            return 1.0 if b == 0 else float("inf")
        return float(np.sqrt(((nn - 1) / nn * w + b / nn) / w))

    def z_rank(z):
        r = rankdata(z, method="average").reshape(z.shape)
        return norm.ppf((r - 3 / 8) / (z.size + 1 / 4))

    bulk = split_rhat(z_rank(x))
    fold = split_rhat(z_rank(np.abs(x - np.median(x))))
    return max(bulk, fold)


def batch_means_se(series, n_batches=30):
    s = np.asarray(series, dtype=float)
    b = len(s) // n_batches
    means = s[: b * n_batches].reshape(n_batches, b).mean(axis=1)
    return float(means.std(ddof=1) / math.sqrt(n_batches))


def binomial_se(series):
    p = float(np.mean(series))
    return math.sqrt(p * (1 - p) / len(series))


def run_sampler(table, n_tasks, seed, chains=4, check_jobs=5000, rhat_max=1.0002, max_hyper=400000):
    """R-hat stopping rule: 4 chains, check every `check_jobs` jobs of the most frequent task,
    stop once every task's miss and violation indicators have R-hat below `rhat_max` at two
    consecutive checks, or at `max_hyper` hyperperiods per chain."""
    rng = np.random.default_rng(seed)
    max_jobs_per_h = max(len(_task_cols(table, i)) for i in range(n_tasks))
    step = max(1, check_jobs // max_jobs_per_h)
    series = [[np.zeros(0, dtype=np.int8) for _ in range(n_tasks)] for _ in range(chains)]
    passes, n_hyper = 0, 0
    while n_hyper < max_hyper:
        for c in range(chains):
            new = sample_job_series(table, n_tasks, step, rng)
            series[c] = [np.concatenate([a, b]) for a, b in zip(series[c], new)]
        n_hyper += step
        worst = 1.0
        for i in range(n_tasks):
            miss = np.stack([1 - series[c][i] for c in range(chains)])
            viol = np.stack([window_violations(series[c][i]) for c in range(chains)])
            worst = max(worst, rhat_rank(miss), rhat_rank(viol))
        passes = passes + 1 if worst < rhat_max else 0
        if passes >= 2:
            break
    out = {"n_hyper_per_chain": n_hyper, "converged": passes >= 2, "tasks": []}
    for i in range(n_tasks):
        miss = np.concatenate([1 - series[c][i] for c in range(chains)])
        viol_by_chain = [window_violations(series[c][i]) for c in range(chains)]
        viol = np.concatenate(viol_by_chain)
        out["tasks"].append({
            "miss": float(miss.mean()), "viol": float(viol.mean()),
            "miss_se_binom": binomial_se(miss), "viol_se_binom": binomial_se(viol),
            "miss_se_bm": batch_means_se(np.concatenate([1 - series[c][i] for c in range(chains)])),
            "viol_se_bm": float(np.sqrt(np.mean([batch_means_se(v) ** 2 for v in viol_by_chain]) / chains)),
            "viol_lag1": _lag1(viol_by_chain[0]),
        })
    return out


def _lag1(x):
    x = np.asarray(x, dtype=float)
    if x.std() == 0:
        return 0.0
    return float(np.corrcoef(x[:-1], x[1:])[0, 1])
