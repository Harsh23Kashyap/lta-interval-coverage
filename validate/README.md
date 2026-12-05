# validate

`validate_extension.py <run_dir> <summary.json> <out.json>`: an independent check of the extension from the raw rows and PROTOCOL.md definitions. It imports no module from `src/` or `scripts/`. It recomputes the endpoints and bootstrap intervals, checks the binomial standard error identity on every row, and rejects 5 planted corruptions. The saved record is `results/extension-validation.json` (43 of 43 checks).
