# PharmaNexus AI — Phase 5.2
Local fictional-data prototype. No authentication or assignment engine yet.

From project root, activate your existing virtual environment and run:

    python -m pip install -r requirements.txt
    python -m database.seed
    python -m pytest tests/test_database.py -q
    python -m streamlit run app.py

Open http://127.0.0.1:8501. Seed is explicit and skips nonempty databases. CSV files are synthetic, generated with random seed 42. No patient or actual customer records. Scores use provisional Phase 3 weights and are not predictions. CRUD functions cover leads and representatives; other tables are reserved for later phases. Never publish actual databases or secrets. The database schema does not itself enforce all assignment eligibility constraints; those will be implemented transactionally in Phase 5.6.

## Phase 5.3 — Lead capture (v0.3.0)
Run `python -m database.seed` only for a fresh demo database, then
`python -m streamlit run app.py`. Existing databases are preserved.
Open Lead Inbox: Browse, Register lead, Import CSV, Edit / delete.
Required CSV headers: organization,city,product_interest. Optional fields:
organization_type,contact_name,email,territory,source,inquiry_text,consent_status.
Optional seed factor columns are validated; imported score and priority are ignored.
UTF-8 CSV only; 2 MiB and 1000 records maximum. Invalid rows block the entire batch.
Exact identity matches (organization, city, product, email, contact name, normalized)
are skipped, not merged. Fuzzy duplicate detection is planned for 5.4.
New leads are unscored. Edits to qualification inputs invalidate existing scores.
Records with linked business history cannot be edited or deleted in this view.
Run `python -m pytest -q` for the 30 backend tests. Browser testing is still required.
No real contacts or customer data; no authentication or actual outreach.

## Phase 5.4 — Offline enrichment (v0.4.0)
Open Lead Intelligence → Extract and review inquiry. Try:

    ABC Hospital in Bangalore requests an oncology diagnostics demo. Email demo@example.invalid

Click Extract fields, correct or complete the editable fields, review candidate duplicates, and confirm verification before saving. Consent remains unknown; intent mentions are not a numeric score. Review existing leads using the second tab and adjust the name similarity threshold (default 85). No automatic merge occurs. Exact normalized identity duplicates cannot be saved through this workflow. Manual registration and CSV import retain Phase 5.3 exact duplicate checks only.

Run `python -m pytest -q` from the project root. Existing database schema and seed CSV files are unchanged. Do not overwrite your local database or .env. This is English keyword/regex extraction, not a trained model; negations, aliases beyond supported cities, complex names and multiple entities require human review. RapidFuzz scores are similarities, not identity probabilities. UI requires local Streamlit verification; backend suite passed 40 tests in the development environment.

## Phase 5.5 — Explainable qualification (v0.6.0)
Open Lead Intelligence → Qualification. Select a New or Qualified lead. Set four verified integer factors (0–100), or select Unknown. Save qualification to persist factors, score, priority and stage. All four factors are required for a final score. The possible range assumes unknown factors could be anywhere from 0 to 100; it is not a statistical confidence interval. Factor completeness counts known fields, weighted coverage sums their weights. Contributions are calculated on demand, not separately stored. Batch qualification recomputes all New and Qualified leads in one transaction; later stages are skipped. No outreach authorization is inferred.

Weights: intent 35%, product fit 25%, engagement 20%, business potential 20%. High >=75, Medium >=45 and <75, Low <45. Incomplete leads are New with NULL score and priority. Existing synthetic seed scores are retained until recalculation. A fresh database has 100 New leads with illustrative scores; batch qualification changes these to Qualified. No schema migration. Keep existing .db and .env files.

Run `python -m pytest -q` for 56 backend tests. Streamlit UI requires local verification. Factor ratings are manual/imported, not learned predictions; event-driven updates and assignment are later phases. No score history table, production authentication, or actual outreach.

## Phase 5.6 — Adaptive assignment (v0.6.0)

Stop the old server, copy the updated files into the project (keep `.git`, `.venv`, `.env` and your local database), then run `python -m pytest -q` and `python -m streamlit run app.py`. Seed only a fresh demo database with `python -m database.seed`. In Lead Intelligence → Qualification, qualify the existing records before opening Smart Assignment.

Smart Assignment offers preview and explicit approval, representative availability/capacity, history, and read-only algorithm comparisons. Approval rechecks the database under a write transaction and rejects stale or changed plans. New assignments require Qualified status and a score; unavailable/unauthorized representatives, full capacity, wrong territory or wrong specialty are excluded. All matching is exact after case/whitespace normalization. Consent is separate from internal assignment: no outreach is sent or authorized. The authorization flag is a simplified demo proxy, not a product-specific authorization registry.

Compatibility points: product 40, territory 25, remaining capacity 20, segment 10, previous organization/city relationship 5. Optimize the sum of match scores times (1 + lead score/100). Priority is a soft weight, not an absolute ordering constraint. Workload is frozen at preview time. Virtual slots cap each rep's allocations; dummy slots leave leads unmatched. Greedy and round-robin share eligibility and starting capacity. The original dataset ties across all three algorithms; a separate controlled overlap scenario demonstrates an improvement. Run `python -m docs.benchmark` for both, using temporary data only.

To demonstrate reassignment with the original dataset, first approve the initial batch. In Representatives, make a representative unavailable. Generate a reassignment preview; most original leads have no alternate exact specialist. To demonstrate a successful transfer, add a second eligible representative using the existing database CRUD API (or use the example in the guide). Approve only after review; old assignment is ended, new assignment recorded, later stage preserved. If no replacement exists, old assignment remains for manual escalation. Dashboard's assigned count includes these unresolved active assignments; it is not a count of currently serviceable leads. Notifications are stored but the notification UI is planned for phase 5.8.

Limitations: local demo confirmation is not authentication; no real contact data, live outreach or validated regulatory compliance. Relationship is inferred from historical assignments, not verified engagement. No automatic reassignment scheduler, no dynamic within-batch workload penalty, no cross-territory fallback. No schema migration. Backend tests run here; Streamlit browser testing is required locally.

## Phase 5.7 — Compliance Firewall (v0.7.0)

This supersedes the previous version status above. No schema migration or new dependencies. Stop Streamlit, back up your project and database, copy the release files into the project root, preserve `.git`, `.venv`, `.env` and your existing database. Run `python -m pip install -r requirements.txt`, `python -m pytest -q`, then `python -m streamlit run app.py`. Seed only a fresh database with `python -m database.seed`.

Compliance Center has five tabs: Check outreach, Human review, Consent records, Audit history, Product registry. Qualify and assign a lead first. Select an active assigned representative, a lead with simulated verified consent, and the corresponding fictional information ID and allowed channel. Record the check; passing checks become pending review, not approval. Review with a fictional reviewer name and explicit confirmation. Change consent or availability before approval to demonstrate stale review blocking. No email, SMS, phone or meeting booking is performed.

`core/compliance.py` evaluates seven checks, records immutable-by-workflow audit entries, verifies the snapshot at submission and review, and provides dashboard counts. `data/approved_products.json` is a manually maintained fictional registry, not a regulatory approval source. Historical approvals do not authorize future outreach. Consent verification is simulated human attestation, not actual consent evidence validation. Existing import and lead CRUD paths still accept simulated consent values and can bypass this audit workflow; use the Compliance Center for changes during the demo. Reviewers are not authenticated. The audit table is not tamper-proof. No external sending capability exists. Channel and product policies are demo assumptions, not legal rules. Registry changes invalidate pending approvals. Browser tests must be performed locally; Streamlit is not installed in the build environment.

Backend verification: 88 pytest cases (71 previous + 17 compliance cases). The original datasets, schema, assignment engine and database module are unchanged.

## Phase 5.8 — Opportunity management (v0.8.0)

This release adds `core/opportunities.py`, `views/opportunities.py`, and `tests/test_opportunities.py`. The existing schema and synthetic CSVs are unchanged. Back up your local database and preserve `.git`, `.venv`, `.env`, and `data/pharmanexus.db` when copying the release into your project.

Run `python -m pytest -q` (103 tests passed in the development environment), then `python -m streamlit run app.py`. Seed only a fresh database with `python -m database.seed`. Streamlit was not available in the test environment; browser verification is still required.

### Walkthrough

1. Qualify and assign a fictional lead with known scoring factors.
2. Open Opportunities > Manage opportunity and create an opportunity. Enter an optional estimated value in INR and follow-up date (YYYY-MM-DD). Blank means unknown/no deadline.
3. In Compliance Center, select the active representative, permitted channel and correct information ID. Record a request and approve it with a fictional reviewer after all checks pass. If needed, use Consent records to record fictional evidence first.
4. Return to the opportunity and record a simulated interaction using the **approval audit ID** (not the pending request ID). The engine rechecks the current policy and exact snapshot and rejects stale or already-used approval IDs. A meeting increases a known engagement factor by 10; email by 5, capped at 100. Unknown stays unknown. The existing scoring weights apply; Assigned becomes Engaged.
5. Update Engaged to Proposal, then Converted or Closed lost. Closing ends the active assignment, clears the deadline, and retains history; Closed lost is also available directly from Assigned or Engaged. Internal stage changes do not send messages.
6. Set a past deadline to see overdue alerts. Overview and Opportunities refresh alerts when rendered. Notifications can be marked read. Alerts are historical; changing a deadline or closing does not erase old alerts.

### Limitations

Fictional local demo only; no external messages, authentication, verified regulatory policy, real sales predictions, or background scheduler. Opportunity creation requires an active assignment and is manual. Lead stage is authoritative. No automatic reopening or score decay; only recorded email/meeting engagement updates known factors. Approval snapshots are conservative and may require fresh review after unrelated lead changes; fingerprints detect current differences, not every intervening change reverted to the original state. Approvals are for simulated interactions only, not reusable permission. Historical alerts deduplicate by lead and deadline, even if the same deadline is later reused. Deadline comparisons use the server's local date; due today is not overdue. Estimated amounts are entered by users; converted estimate is not realized revenue. The earlier consent CRUD bypass remains. No migration or new dependencies.

## Phase 5.9 — v0.9.0: Sales copilot

Open **AI Copilot** in the sidebar. Choose a fictional lead and a task:
- Lead summary: current score, stage, consent, product category, assignment and interaction count.
- Internal meeting brief: verified facts and a fixed preparation checklist; not outreach permission.
- Reviewed email draft: requires an active opportunity and a current unused email approval. Draft is a fixed template, never sent.

Next-best-action is deterministic and independent of the model. No database writes occur. The summary is a snapshot, not live permission. Recheck through Compliance Center and the engagement workflow before recording any simulated interaction.

### Optional local LLM (no cloud account or API key)
The default offline template is sufficient for the demonstration. If the team has a compatible local Ollama installation and a locally available instruction model, copy `.env.example` to `.env` (do not overwrite existing settings), set `COPILOT_LOCAL_LLM=true` and `LLM_MODEL` to the installed model tag, and start the local server on its default loopback port 11434. Restart Streamlit, select a summary or meeting brief, check the model option and click Generate. Keep the service bound to loopback. `LLM_API_KEY` is retained for historical configuration compatibility but unused. Local models can require substantial RAM, storage and download time. No cloud/free-tier account is required or integrated; cloud pricing and eligibility are not guaranteed.

The adapter calls the local `/api/chat` endpoint with JSON mode. It sends only controlled sentences (no names, contact details, raw inquiries or notes). The model arranges the complete set of approved sentence IDs. The validator rejects unknown, missing or duplicate IDs and extra keys. Python renders the approved sentences. This is constrained LLM-assisted composition, not unrestricted generative writing. Email drafts and next actions are always deterministic. Timeout, HTTP errors and invalid output fall back to the offline template. No actual model invocation was verified in the build environment; model success and failure paths were tested with mocks. Browser testing is still needed. No real customer data or actual pharmaceutical promotion is supported.

Run `python -m pytest -q` (118 tests at release). No new dependencies or schema migration. Preserve your existing database. The local model is optional and not needed to pass the tests.
