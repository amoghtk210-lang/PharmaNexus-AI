
# PharmaNexus AI

### Smarter leads. Stronger connections.

An intelligent pharmaceutical sales operations platform
combining explainable lead qualification, mathematical
optimization, compliance-aware workflows and executive
decision support.

![Python](https://img.shields.io/badge/Python-3.13-blue)
![Streamlit](https://img.shields.io/badge/Streamlit-Frontend-red)
![Database](https://img.shields.io/badge/Database-SQLite-green)
![Tests](https://img.shields.io/badge/Local%20Tests-152%20Passed-brightgreen)
![Status](https://img.shields.io/badge/Status-Live-purple)

## Live Demonstration

**Website:** https://pharmanexus-ai.streamlit.app

**Repository:** https://github.com/amoghtk210-lang/PharmaNexus-AI

> Hackathon prototype. All demonstration records are fictional.
> Not intended for production healthcare operations.

## Problem Statement

Pharmaceutical sales teams face challenges in managing
large volumes of leads, identifying business opportunities,
allocating suitable representatives and ensuring
compliance-aware customer engagement.

PharmaNexus AI addresses these challenges through a
unified, explainable sales intelligence platform.

## Key Features

| Feature | Description |
|---|---|
| Lead Capture | Manual entry and CSV-based ingestion |
| Lead Enrichment | Structured extraction and duplicate detection |
| Lead Qualification | Explainable weighted scoring |
| Smart Assignment | Global representative allocation optimization |
| Adaptive Reassignment | Reallocate leads when representatives become ineligible |
| Compliance Firewall | Policy checks and simulated human approval |
| Executive Planning | Specialist coverage analysis and what-if simulations |
| Opportunity Management | Complete customer opportunity lifecycle |
| AI Copilot | Grounded offline summaries and recommended actions |
| Analytics | Interactive dashboards and operational metrics |
| Notifications | Persistent operational alerts |
| Premium UI | Animated cards, counters and responsive design |

## Core Innovations

### 1. Explainable Lead Intelligence

Every lead receives a transparent priority score based
on four business factors.

| Factor | Weight |
|---|---:|
| Purchase intent | 35% |
| Product compatibility | 25% |
| Engagement | 20% |
| Business potential | 20% |

    Score = 0.35 * Intent
          + 0.25 * Product Compatibility
          + 0.20 * Engagement
          + 0.20 * Business Potential

Priority classification:

- High: 75 and above
- Medium: 45 to below 75
- Low: Below 45

### 2. Global Assignment Optimization

The platform uses SciPy's linear sum assignment algorithm
to optimize priority-weighted representative compatibility.

Compatibility factors:

| Factor | Maximum points |
|---|---:|
| Product specialization | 40 |
| Territory compatibility | 25 |
| Remaining workload capacity | 20 |
| Customer segment | 10 |
| Existing relationship | 5 |

Hard eligibility constraints are checked before matching.

Assignments require simulated manager confirmation.

### 3. Adaptive Reassignment

When a representative becomes unavailable or ineligible,
the system identifies affected leads and recommends
eligible alternatives while preserving assignment history.

### 4. Compliance Firewall

The platform evaluates seven policy checks before
allowing a simulated outreach approval:

- Verified contact permission
- Active lead
- Current representative assignment
- Representative eligibility
- Approved demonstration product information
- Permitted communication channel
- Available contact information

Successful checks require an additional human review.

Approvals and decisions are recorded in the audit history.

No external customer messages are sent.

### 5. Executive Workforce Planning

Management can identify specialist shortages across
territories and product categories.

What-if simulations estimate the effect of additional
specialists and changes in available capacity without
modifying operational assignments.

### 6. Opportunity Lifecycle

    New
      |
    Qualified
      |
    Assigned
      |
    Engaged
      |
    Proposal
      |
    Converted / Closed Lost

Completed opportunities automatically release
representative capacity.

### 7. Grounded AI Copilot

The Copilot provides:

- Lead summaries
- Internal meeting preparation
- Compliance-gated fictional email drafts
- Deterministic next-best-action recommendations

The current deployment uses a deterministic offline
template. Optional local LLM composition is supported
by the architecture but live LLM inference has not
been demonstrated.

## System Architecture

```mermaid
flowchart TD
    A[Lead Capture] --> B[Enrichment and Duplicate Detection]
    B --> C[Explainable Qualification]
    C --> D[Assignment Optimizer]
    E[Representative Directory] --> D
    D --> F[Manager Confirmation]
    F --> G[Compliance Firewall]
    G --> H[Human Review]
    H --> I[Simulated Interaction]
    I --> J[Opportunity Management]
    I --> C
    J --> K[Dashboard and Analytics]
    D --> L[Executive Workforce Planning]
    C --> M[Offline Copilot]
    G --> M
    J --> M
```

## Technology Stack

| Layer | Technology |
|---|---|
| Frontend | Streamlit, HTML, CSS, JavaScript |
| Backend | Python |
| Database | SQLite |
| Optimization | SciPy |
| Data processing | Pandas, NumPy |
| Duplicate detection | RapidFuzz |
| Visualization | Plotly |
| Testing | Pytest |
| CI/CD | GitHub Actions |
| Hosting | Streamlit Community Cloud |

## Benchmark Results

### Standard Synthetic Dataset

- 100 fictional leads
- 10 fictional representatives
- 43 optimized matches
- 57 unmatched leads due to eligibility and coverage limits

### Overlapping Coverage Benchmark

A separate synthetic benchmark containing 100 leads
and 40 representatives compared three assignment methods.

| Algorithm | Weighted objective |
|---|---:|
| Round Robin | 14775.60 |
| Greedy | 15172.70 |
| Global Optimization | 15278.55 |

Global optimization achieved approximately:

- 3.4% improvement over Round Robin
- 0.7% improvement over Greedy

All three methods assigned 100 leads in this benchmark.

These are synthetic optimization results, not measured
real-world revenue or conversion improvements.

## User Interface

The premium interface features:

- Immersive forest-green background
- Sand-beige typography and cards
- Electric-purple atmospheric effects
- Animated floating 3D metric cards
- Synchronized number counters
- Dynamic assignment gauge
- Animated decorative particles
- Interactive charts and navigation

## Application Pages

1. Overview
2. Lead Inbox
3. Lead Intelligence
4. Smart Assignment
5. Opportunities
6. AI Copilot
7. Compliance Center
8. Settings

## Local Installation

Requires Python 3.13.

Clone the repository:

```bash
git clone https://github.com/amoghtk210-lang/PharmaNexus-AI.git
cd PharmaNexus-AI
```

Create a virtual environment:

```bash
python -m venv .venv
```

Activate on Windows:

```cmd
.venv\Scripts\activate.bat
```

Activate on Linux or macOS:

```bash
source .venv/bin/activate
```

Install dependencies:

```bash
pip install -r requirements.txt
```

Initialize and launch a fresh demonstration:

```bash
python -m docs.demo_setup --run
```

Reuse an existing showcase database:

```bash
python -m docs.demo_setup --reuse --run
```

Open:

http://localhost:8501

## Testing and Reliability

Run the automated test suite:

```bash
python -m pytest -q
```

Verified milestones:

- 152 automated tests passed locally
- Successful GitHub Actions workflow
- Manual customer lifecycle verification
- Compliance approval and rejection testing
- Adaptive reassignment verification
- Executive planning simulation verification
- Successful cloud deployment
- Cloud qualification and assignment preview verification

## Privacy and Safety

- Fictional demonstration records only
- Local database files excluded from Git
- API credentials excluded from Git
- Explainable qualification and assignment decisions
- Human review before simulated outreach
- Recorded compliance audit history
- No external customer communication

## Known Limitations

- No production authentication or role-based access control.
- Hosted SQLite data is shared and may reset after restarts.
- Live generative AI inference is not enabled.
- Qualification uses deterministic weighted scoring,
  not a trained conversion prediction model.
- Compliance checks are prototype policies, not legal
  or regulatory certification.
- Benchmark results use synthetic data only.

## Future Scope

- Secure authentication and role-based access
- Persistent production database
- Validated generative AI integration
- Trained conversion prediction models
- CRM and enterprise system integrations
- Production compliance and security validation

---

**PharmaNexus AI**

Explainable decisions. Intelligent allocation.
Compliance-aware engagement.

Built as a pharmaceutical sales intelligence
hackathon prototype.
