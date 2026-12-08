# Atlas Recheck

An independent maintenance inspector motivated by *Data Agents Need a Map: Evolving, Demand-Driven Knowledge of Large Collections*, Christos Koutras, Yurong Liu, Laura Haas and Juliana Freire, arXiv2611.33763v1. The application replays cumulative revisions, distinguishes direct data inputs from construction-guidance dependencies, and compares cached relational answers with a fresh reference.

The data and workflow are independently authored. Six invented collections and twelve revisions each give 72 saved cases, 288 maintenance receipts and 864 answer comparisons. No DAB code/data, language model or source prototype was run. Evaluation counts are deterministic work units, not agent tokens or latency. No author endorsement is implied.

## Reproduce and inspect

Python 3.12 or later with the standard library is sufficient; SQLite is built in. No API key, external service, model, database server or paid solver is required.

1. `python3 code/check_study.py` independently reconstructs the SQLite outputs, policy decisions, provenance and summary counters from the sealed inputs.
2. `python3 code/check_controls.py` runs eight known-answer controls, 78 row-reorder invariances and six planted corruptions, then performs a complete byte-identical replay. It rewrites only current run metadata and the same deterministic raw output.
3. `python3 code/run_study.py` reruns the primary authored workflow directly, verifying sealed files first.
4. `python3 build.py` builds the website with SHA-256-bound saved data and an integrity-bound, content-hashed script.
5. `python3 -m http.server 8000 --directory website` serves the app at http://127.0.0.1:8000/ . Browser use is saved replay and comparison of saved values, not live agent inference.

The preparation script is retained as evidence of prospective input generation; it refuses to replace existing inputs/seal. Do not rerun it to alter evaluation cases. Any future protocol change requires a new explicitly dated study version.

## Evidence

- `study/PROTOCOL.md`, `study/inputs.json`, `study/seal.json`: prospective decisions, complete snapshots and hashes fixed before scoring.
- `code/run_study.py`: Python relational transformations and four maintenance policies.
- `code/check_study.py`: independently written SQLite reconstruction and Boolean closure/cache/provenance checks.
- `results/study.json`: all corrected receipts and outputs, including before/after values, actual view-join counts, source versions and dependency fingerprints.
- `results/validation.json`, `results/controls-validation.json`: independent verification and controls.
- `results/first-primary-study.json`, `analysis/first-check-failure.json`, `analysis/verification-failures.json`, `analysis/counter-correction-audit.json`: retained first failure, correction and proof that only the join counter changed.
- `FINDINGS.md`: full denominators, initial-build costs, scope and limitations.
- `QUALITY.md`: observed browser checks and manual gaps.
- `SOURCES.md`, `NOTICE.md`: reading/version/license boundaries and attribution.

The source paper motivates the maintenance problem but does not provide the exact algorithm implemented here. The intentionally incomplete data-only control must not be attributed to the paper's system. The original paper, figures, acquired upstream code/data and private outreach are excluded from the release.
