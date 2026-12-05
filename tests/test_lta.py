import os
import sys

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
import lta  # noqa: E402


def test_single_task_never_misses_below_full_load():
    tasks = [{"p": 4, "u": 0.5, "prio": 0}]
    table = lta.outcome_table(tasks, edf=False)
    miss, viol = lta.ground_truth(table, 1)
    assert miss[0] == 0.0 and viol[0] == 0.0


def test_single_task_misses_on_long_draw():
    # 1.2 * 4 * 0.9 = 4.32 > 4: the long draw always misses, the short one (2.88) never does.
    tasks = [{"p": 4, "u": 0.9, "prio": 0}]
    table = lta.outcome_table(tasks, edf=False)
    miss, viol = lta.ground_truth(table, 1)
    assert abs(miss[0] - 0.5) < 1e-12
    # P(at least 2 misses in 4 independent fair draws) = 11/16
    assert abs(viol[0] - 11 / 16) < 1e-12


def test_static_priority_order():
    # Task 1 (low priority) gets only the time left by task 0 within its period.
    tasks = [{"p": 3, "u": 0.6, "prio": 0}, {"p": 3, "u": 0.45, "prio": 1}]
    table = lta.outcome_table(tasks, edf=False)
    miss, _ = lta.ground_truth(table, 2)
    assert miss[0] == 0.0
    # task0 1.44 or 2.16; task1 1.08 or 1.62; task1 hits only when 1.44 + 1.08 <= 3 or 1.44 + 1.62 <= 3
    assert abs(miss[1] - 0.75) < 1e-12


def test_sampler_close_to_truth():
    tasks = lta.make_taskset(3, 0.95, seed=7)
    table = lta.outcome_table(tasks, edf=True)
    miss, viol = lta.ground_truth(table, 3)
    out = lta.run_sampler(table, 3, seed=1, max_hyper=20000)
    est = np.array([t["miss"] for t in out["tasks"]])
    assert np.all(np.abs(est - miss) < 0.02)


def test_window_violations():
    seq = np.array([1, 0, 0, 1, 1, 1], dtype=np.int8)
    assert lta.window_violations(seq).tolist() == [1, 1, 0]


def test_rhat_identical_chains_near_one():
    rng = np.random.default_rng(0)
    x = rng.integers(0, 2, size=(4, 4000))
    assert lta.rhat_rank(x) < 1.01
