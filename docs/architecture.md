# Architecture and internal API

Streamlit (app.py and views/) → Python business logic (core/) → SQLite (database/). Local single-process prototype; no REST server or outbound messaging. Optional read-only local Ollama HTTP adapter in core/copilot.py. `schema.sql` defines seven tables: leads, representatives, assignments, interactions, opportunities, compliance_logs, notifications. Foreign keys protect history; partial unique index enforces one active assignment per lead. Workload is derived from active assignments. SQL values are parameterized. Writes use transactions.

| Module | Main public entry points | Owner |
|---|---|---|
| database.db | init_db, connect, create/list/get/update/delete lead and representative, get_dashboard_metrics | Member 3 |
| core.lead_capture | validate_lead, parse_csv, import_leads, edit_lead, filter_leads | Member 3 |
| core.enrichment / duplicates | extract_inquiry, find_duplicates, save_reviewed_lead | Members 3/4 |
| core.scoring | score_lead, qualify_lead, qualify_batch | Member 2 |
| core.assignment | eligible, compatibility, allocate, preview, approve, compare, history | Member 2 |
| core.compliance | registry, preview, submit, review, record_consent, audit, pending, metrics | Members 2/3 |
| core.opportunities | create_opportunity, update_opportunity, record_engagement, transition, refresh_alerts, mark_read, metrics | Member 3 |
| core.copilot | context, next_action, fact_bank, validate_output, generate | Member 4 |
| views/, app.py | all eight pages and dashboard | Member 1 |

Database functions generally accept `path=None` for the configured DB or explicit test database path. Examples: `qualify_batch(path)`, `preview(path=path)`, `approve(plan, True, path)`. `compliance.preview(lead_id, rep_id, channel, information_id, path)` then `submit(plan,path)` and `review(request_id, reviewer, True, True, path=path)` yields `(approval_id, decision)`. `record_engagement(lead_id, approval_id, note, True, path)` records a fictional interaction. The complete signatures/docstrings are in source. No public HTTP API is exposed by the project; optional model calls the fixed local `/api/chat` endpoint.

Qualification score = .35 intent + .25 fit + .20 engagement + .20 potential; all four known required. High >=75, Medium >=45. Compatibility weights product 40, territory 25, workload 20, segment 10, prior relationship 5. Product and territory exact match, availability and authorization are hard constraints. New assignment requires Qualified and a non-null score. Utility = match × (1 + lead score / 100). SciPy linear_sum_assignment over virtual slots and dummy slots maximizes snapshot utility; greedy and round-robin use same eligibility and starting workloads. Manager confirms a fresh snapshot before transaction. Reassign when current representative no longer satisfies owner eligibility, with unmatched cases retained for manual escalation. Closed leads release capacity. Limits: 1000 leads and 10000 eligible slots per optimization, integer representative capacity 0–1000.

Compliance: seven checks, separate human review, fingerprint including latest consent audit revision. Consent changes on existing leads go through Compliance Center; initial simulated permission is still accepted at capture/import. Approval consumption and stage transitions are transactional. A fixed registry defines allowed channels and information IDs. Copilot cannot write data or send messages. No genuine auth, no regulatory assurance.
