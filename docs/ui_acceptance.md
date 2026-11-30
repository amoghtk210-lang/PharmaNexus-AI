# Phase 6 local UI acceptance

Run `python -m pytest -q`, then `python -m docs.demo_setup --run` (or `--reuse --run` for an existing demo). Open http://127.0.0.1:8501.

- Overview: verify metrics against database; hover over Plotly charts; confirm stage counts are not cumulative conversion rates. Workload chart shows unused capacity, not necessarily eligible capacity.
- Lead Inbox: register, import, filter, edit and delete an unreferenced fictional record.
- Lead Intelligence: extract inquiry, inspect evidence, review duplicates, qualify with unknown and known factors. Verify contribution chart and completeness.
- Smart Assignment: generate preview, inspect an individual match contribution chart, approve, change representative availability, reassign, inspect history and compare algorithms.
- Opportunities: create opportunity, obtain current review, record simulated engagement, close opportunity, inspect notification and mark read.
- Compliance Center: confirm blocked vs pending states, inspect registry, record consent, review and audit. Never use actual customer data.
- AI Copilot: check offline source label, blocked and permitted draft behavior, next action. Optional live local model remains a separate test.
- Settings: representative directory and startup instructions.
- Test at desktop and narrow window widths; inspect horizontal overflow, form controls, contrast, keyboard navigation and chart readability. Native Streamlit tables can scroll horizontally.
- Capture real screenshots only after verification. Do not label conceptual mockups as screenshots.

No backend/schema changes. No authentication, regulatory certification or real outreach. CSS uses Streamlit internal test IDs, which may change with releases.
