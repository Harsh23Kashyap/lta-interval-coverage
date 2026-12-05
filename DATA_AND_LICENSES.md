# Data and licenses

## Data

- All task sets are synthetic. `src/lta.py` draws them from fixed integer seeds (development slice 1000 to 1019, cohort 2000 to 2079) with per-task load shares from the drs package (Dirichlet-Rescale) and periods from {3, 4, 6, 12}. No external dataset is downloaded or redistributed.
- Outputs in `results/` are produced by this package's code and are released under the MIT license with it.
- The paper (Cai, Phan and Thiagarajan, RTNS 2024) is cited, not redistributed. The PDF stays out of the public files.

## Code

- Our code (`src/`, `scripts/`, `tests/`, `validate/`, `website/`): MIT, see LICENSE.
- Python dependencies, pinned in `environment/uv.lock`: numpy 2.2.6 and scipy 1.15.3 (BSD-style licenses, text in each wheel's dist-info), drs 2.0.0 (MIT), pytest 8.3.5 (MIT). None are copied into the package.
- Website build tools: Vite and TypeScript (MIT), development dependencies only.
- The authors' repository (github.com/fyc1007261/analysis-LTA at 5e255b0) has no license. It was not run, copied or redistributed; the method was reimplemented from the paper.
