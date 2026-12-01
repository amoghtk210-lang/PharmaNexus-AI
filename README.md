# PharmaNexus AI

**Smarter leads. Stronger connections.**

An explainable pharmaceutical sales intelligence and workforce optimization platform developed as a healthcare hackathon prototype.

![Python](https://img.shields.io/badge/Python-3.13-blue)
![Tests](https://img.shields.io/badge/Local%20Tests-154%20Passed-brightgreen)
![Status](https://img.shields.io/badge/Status-Live-purple)

- **Live demo:** https://pharmanexus-ai.streamlit.app
- **Source code:** https://github.com/amoghtk210-lang/PharmaNexus-AI

## 1. Problem statement

Pharmaceutical sales teams face fragmented customer inquiries, duplicate records, inconsistent lead prioritization, unsuitable representative allocation, unexpected staff absences, specialist shortages, missed follow-ups and compliance risks.

## 2. Proposed solution

PharmaNexus AI integrates lead capture, enrichment, qualification, representative optimization, compliance-aware engagement, opportunity management and executive decision support into one application.

### Application pages

| Page | Purpose |
|---|---|
| Home | Project introduction and workflow |
| Overview | Lead, workload and opportunity analytics |
| Lead Inbox | Manual registration, CSV ingestion and record browsing |
| Lead Intelligence | Rule-based extraction, fuzzy duplicate detection and qualification |
| Smart Assignment | Allocation, reassignment, history, benchmarks and executive planning |
| Opportunities | Opportunity stages, simulated interactions and follow-up tracking |
| AI Copilot | Grounded offline summaries, meeting preparation and controlled drafts |
| Compliance Center | Seven policy checks, human approval and audit history |
| Settings | Application and representative information |

### Explainable qualification

`Priority = 0.35 × Intent + 0.25 × Product Fit + 0.20 × Engagement + 0.20 × Business Potential`

High priority: 75–100; medium: 45 to below 75; low: below 45. Missing factors are not invented. This is a priority index, not a predicted conversion probability.

### Smart Assignment

SciPy's linear sum assignment solver maximizes combined priority-weighted compatibility across eligible representative capacity slots. Hard constraints require availability, authorization, matching territory and specialization, and remaining capacity.

| Compatibility factor | Maximum points |
|---|---:|
| Product specialization | 40 |
| Territory | 25 |
| Remaining workload capacity | 20 |
| Customer segment | 10 |
| Existing relationship | 5 |

`Utility = Compatibility × (1 + Priority / 100)`

Allocation requires simulated manager confirmation, preview fingerprint validation and transactional writes. Reassignment preserves history.

### Mystery challenge: two representatives on leave

The High Priority Only checkbox (score >= 75) restricts new allocation or reassignment to high-priority leads. Unavailable representatives are excluded and eligible replacements are optimized.

In the controlled local synthetic demonstration, two representatives went on leave and all three affected high-priority leads were reassigned to suitable fictional backups. Seven other previously unassigned high-priority leads remained unmatched because of specialist shortages. Lower-priority affected leads were outside the scope of this run. The backup records are local and are not automatically included in the hosted database. The high-priority functionality is deployed online.

### Compliance and opportunities

The seven policy checks cover verified contact permission, active lead status, current assignment, representative eligibility, approved demonstration product information, permitted channel and available contact information. Passing checks requires additional human review. Approvals are audited, revalidated and consumed once by simulated interactions. No external messages are sent.

Opportunity stages include Assigned, Engaged, Proposal, Converted and Closed Lost. Closure releases representative capacity. Approved simulated meetings and emails increase engagement by 10 and 5 points respectively, capped at 100.

### Executive planning and Copilot

Executive planning identifies coverage gaps and supports read-only staffing, availability and capacity simulations and counterfactual assignment analysis. A local simulation of five additional specialist slots reduced potential unmatched demand from 57 to 52 without saving operational assignments.

The Copilot provides grounded offline lead summaries, meeting preparation, next-best-action guidance and compliance-gated fictional email drafts. An optional local LLM adapter exists, but live inference is not enabled or verified in the final demonstration.

### Workflow

Lead capture → Enrichment → Qualification → Assignment preview → Manager confirmation → Compliance checks → Human review → Simulated interaction → Opportunity management → Analytics.

## 3. Technology stack

| Layer | Technology |
|---|---|
| Language | Python 3.13 |
| Interface | Streamlit, HTML, CSS, JavaScript |
| Database | SQLite |
| Optimization | SciPy, NumPy |
| Data processing | Pandas |
| Extraction and duplicate detection | Regular expressions, RapidFuzz |
| Charts | Plotly |
| Testing | Pytest |
| Version control / CI | GitHub, GitHub Actions |
| Hosting | Streamlit Community Cloud |

The premium forest-green, beige and purple interface includes an introductory homepage, animated cards, scroll reveals, 3D hover effects and reduced-motion support.

## 4. Datasets

All records are synthetic and fictional. No real patient or customer data is required. The standard seeded dataset contains 100 leads and 10 representatives; a separate overlapping-coverage benchmark contains 100 leads and 40 representatives. The demonstration setup generates local data. SQLite databases are excluded from version control.

## 5. AI tools used

ChatGPT assisted with development planning, code drafting, debugging, testing guidance and documentation. The application's working intelligence uses deterministic scoring, rule-based extraction, mathematical optimization and a grounded offline Copilot. Live generative AI inference is not enabled or verified. No external AI API key is needed for the standard demonstration.

## 6. Setup instructions

Requires Python 3.13.

```bash
git clone https://github.com/amoghtk210-lang/PharmaNexus-AI.git
cd PharmaNexus-AI
python -m venv .venv
```

Activate the environment on Windows Command Prompt:

```cmd
.venv\Scripts\activate.bat
```

On Linux/macOS:

```bash
source .venv/bin/activate
```

Install dependencies and initialize a fresh synthetic demonstration:

```bash
pip install -r requirements.txt
python -m docs.demo_setup --run
```

Open http://localhost:8501 in your browser. To preserve and reuse an existing showcase database, use:

```bash
python -m docs.demo_setup --reuse --run
```

Run tests from the project directory:

```bash
python -m pytest -q
```

For a downloaded GitHub ZIP, extract it and open the extracted project folder instead of running the clone command.

## Results and verification

- 154 automated tests passed locally in 34.94 seconds, including high-priority reassignment and priority-filter tampering tests.
- Nine application pages and seven compliance policy checks.
- Standard synthetic dataset: 43 matched, 57 unmatched due to eligibility and coverage constraints.

Separate overlapping-coverage benchmark (100 leads, 40 representatives):

| Algorithm | Weighted assignment objective |
|---|---:|
| Round Robin | 14,775.60 |
| Greedy | 15,172.70 |
| Global optimization | 15,278.55 |

All three methods matched 100 leads in this benchmark. Global optimization improved the objective by approximately 3.4% over Round Robin and 0.7% over Greedy. These are synthetic optimization results, not revenue or conversion improvements.

## Limitations and future scope

This is a hackathon prototype, not a production healthcare system. It has no production authentication, no trained conversion prediction model, no verified live LLM inference, no actual external messaging and no regulatory certification. Hosted SQLite state is shared and may reset. Do not enter confidential or real healthcare/customer information. Future work includes secure role-based access, persistent enterprise storage, validated predictive models, controlled generative AI, CRM integration and regulatory/security validation.

---
**PharmaNexus AI — Explainable decisions. Intelligent allocation. Compliance-aware engagement.**
