# Release verification

Executed on Python 3.13.5: 127 passed, 1 skipped (Streamlit absent). 118 prior tests retained; nine new backend integration/edge-case tests passed. Python compileall passed. Original benchmark and 100-lead overlap benchmark executed. The installed versions of backend dependencies are pinned in requirements.txt, with NumPy declared explicitly. Streamlit installation failed because the environment's package index offered no distribution; the compatible version range and AppTest remain unverified. Global pip check found an unrelated pre-existing MoviePy/Pillow conflict; clean project environment dependency resolution is not verified. No actual local LLM inference executed; model responses are mocked in tests. No live browser tests or GitHub CI runs performed. No production security audit.

## Release changes

- Reassignment now includes product/territory mismatches, not only unavailable/unauthorized reps; dashboard exposes affected scored active leads. Available/authorized flags editable in demo UI.
- Consent changes on existing leads must use Compliance Center through generic edit APIs/UI; fingerprint includes latest consent audit ID, so withdraw-and-restore does not revive old approvals. Pre-V1 approvals must be re-reviewed. New capture/import and seed still accept fictional permission values without dedicated evidence audit. Direct SQLite access can bypass policy. Reverted representative changes or registry changes may not be detected by fingerprints; historical approvals not reusable permissions.
- Registry rejects ambiguous normalized category names; email basic format checked; blank territory/product cannot pass representative authorization. No legal validation.
- CLI and app honor database path configuration consistently; capacity is integer and bounded in public rep CRUD; optimizer limits batch/slot size to control memory use. Raw DB writes are not fully constrained by all business rules.
- Generic lead qualification-input updates invalidate old scores; no automatic inference of new verified factors. Existing capture/edit paths retain conservative history protection. No exhaustive concurrency or adversarial testing.
- Separate demo setup refuses overwrite; benchmark uses separate synthetic overlapping representative pool. No claimed conversion/revenue improvement.

## Local acceptance checklist (not yet executed)

1. Install in fresh .venv; pip check; pytest including optional AppTest. Confirm all eight pages render in actual browser.
2. Register valid and invalid leads, upload valid/invalid/repeated CSV, search, edit/delete unreferenced records. Try extraction and duplicate review, missing-factor scoring.
3. Run showcase walkthrough, inspect approvals, notifications and history, restart and verify persistence. Try revoked then restored consent against old approval.
4. If hardware allows, run live local model, verify source label and fallback by stopping service. Otherwise report optional model as unverified.
5. Capture actual UI screenshots/recording; push code to public GitHub after team review, no secrets/DBs; verify CI. Check `docs.check_project` against local demo DB.

## Remaining limitations

Local fictional-data prototype only; no authentication, encryption, tamper-proof audit, continuous scheduler, actual outreach, verified consent or product approvals, validated conversion prediction, cloud LLM adapter, automatic score decay, or real-world benchmark. Fixed workload snapshot and soft priority weighting, strict one-specialty/territory rules. Unmatched active assignments retain ownership until manual resolution; dashboard labels separately. Reassignment skips active leads with missing score. Overdue uses server date and page refresh. Initial consent capture bypasses evidence log. No live LLM or browser verification. Model only orders allowed facts; templates are not generative AI. Browser AppTest is a smoke test only. Project dependencies pinned as observed for backend; transitive dependencies and Streamlit not locked or verified in a clean environment.
