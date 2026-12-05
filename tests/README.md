# tests

Run from the package folder: `environment/.venv/bin/python -m pytest -q tests`. 8 tests. `test_lta.py` covers single-task miss behavior, static priority order, window violations, R-hat on identical chains and sampler agreement with the exact ground truth. `test_runner.py` checks that the runner refuses an existing output folder and checks the seal in sealed mode.
