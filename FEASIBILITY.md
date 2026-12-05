# Feasibility

- Machine: Apple laptop, CPU only; uv 0.11.31 (Homebrew), CPython 3.12.13 selected by uv.
- Install commands used: `cd environment && uv lock && uv sync` (1.2 s and 1.4 s from the shared wheel cache).
- Pinned packages (environment/pyproject.toml, environment/uv.lock sha256 fe67b361a18fdd461655e563fb18d7aa38b346e1f9ab9ee6d0525b09a4928240): numpy 2.2.6, scipy 1.15.3, drs 2.0.0, pytest 8.3.5.
- Not used: arviz and pandas from the authors' requirements; R-hat is implemented in `src/lta.py` instead. The authors' repository (github.com/fyc1007261/analysis-LTA at 5e255b0d4c1a7d21743f5e6f03aee2341291bdba) has no license and is not run.
- Paper input: https://www.cis.upenn.edu/~linhphan/papers/cai-rtns24.pdf, sha256 ed0d57a67edefff26398de3188cd20f30794e438f1ff15af5487a73cf0d70bad.
- Data: synthetic only, generated from seeds by `src/lta.py`.
- Preflight (actual local execution, `scripts/preflight.py`, seed 999, 5 tasks, U 0.95, EDF): 14 jobs per hyperperiod, combination table 0.43 s, ground truth 0.01 s, sampler 0.81 s, converged after 2500 hyperperiods per chain.
- Development slice: 38 set and policy runs in 19.6 s wall time through `prt heavy`.
- Estimated evaluation cost: 80 task sets times 2 policies, about 4 times the development slice, so roughly 80 s. Estimate, not measured.
- Tests: `environment/.venv/bin/python -m pytest -q tests` passed 8 of 8 on 2026-12-02 before the seal.
