# V1.3.0 release acceptance

## Executed checks
151 passed, 1 skipped (Streamlit unavailable); Python compilation passed. All three retained benchmark commands and new stress command executed. See stress_results.json. Stress checks eligibility, capacity, unique lead rows and optimal objective versus baselines; timings are single-run computation only. Backup/restore readability and isolation tested using SQLite backup API. Existing end-to-end test prepares fresh showcase, rejects overwrite, exercises reassignment, approval, interaction, closure and consistency check.

## Local gates before submission
1. Create a fresh Python 3.13 virtual environment, install requirements, run pip check and pytest. Verify optional AppTest executes. Python 3.11 CI matrix is unverified here.
2. Launch `python -m docs.demo_setup --run` or use `--reuse --run`. Follow demo_walkthrough.md and planning_demo.md; check all eight views, forms, errors, charts, mobile/desktop and persistence. Capture actual screenshots/video only after testing.
3. Run `python -m docs.benchmark`, `python -m docs.benchmark_overlap`, `python -m docs.benchmark_planning`, `python -m docs.stress`. Check database with `python -m docs.check_project` against correct DATABASE_PATH.
4. Optional local model: test actual inference and fallback; do not label offline templates or mocked responses as live AI.
5. Publish public repository, verify CI and meaningful contributions; do not upload DB, secrets, venv or private data. Document synthetic dataset and remaining limitations. No regulatory certification or real customer data.

## Recovery
Stop Streamlit and all writers. Copy the SQLite database to a new backup filename (if WAL exists use SQLite backup API rather than copying only the main file). Never overwrite the only copy. To recover, select the backup as DATABASE_PATH, run consistency checks and launch against that copy. For a clean demo use `python -m docs.demo_setup --path data/recovery_demo.db --run`; this refuses to overwrite existing databases. Keep the original file for investigation. Existing approvals require current review; no external outreach is supported.

## Boundaries
Local demo, no authenticated roles, tamper-proof audit, encryption, production regulatory policy or conversion ML. Initial simulated consent can be imported without evidence logging; restored representative/registry states can evade snapshot change detection. Tests are not a penetration test. Streamlit unavailable in this environment; live UI, live model, clean dependency installation and remote CI unverified. Global pip check reports unrelated pre-existing MoviePy/Pillow conflict. No full load/concurrency or network security test. Stress fixtures are duplicated synthetic records, not independent customer data.
