# Project Health Reporting Agent

An explainable project-health assessment prototype developed around an AI engineering technical assignment. It converts Excel project plans into Red/Amber/Green health reports, with a reproducible score, evidence coverage, and optional LLM commentary.

## Quick start

Python 3.10+; no API key or employer data required.

```bash
git clone https://github.com/siddi7/Agent-Health.git
cd Agent-Health
python -m venv .venv
# Activate: source .venv/bin/activate (Windows: .venv\Scripts\activate)
python -m pip install -r requirements.txt pytest
python generate_demo_data.py
python run_batch.py --report-date 2026-07-10 --no-llm
python -m pytest -q
```

The generator creates two **fictional** Excel files with different column schemas; one is healthy and one has overdue, blocked critical work. Reports are saved under `outputs/weekly/` as Markdown and JSON, with a CSV trend log. To assess a single workbook, run `python run_agent.py data/Demo_Healthy.xlsx --report-date 2026-07-10 --no-llm`.

## Architecture

```mermaid
flowchart LR
    A[Excel workbook] --> B[Normalize task schema]
    B --> C[Extract evidence and coverage]
    C --> D[Weighted score and overrides]
    D --> E[Deterministic narrative]
    E --> F[Markdown and JSON]
    D --> G[Optional LLM commentary]
    G --> F
    F --> H[Batch trend log]
```

| Pillar | Weight | Evidence |
|---|---:|---|
| Schedule performance | 35% | Actual completion vs time-elapsed expected completion |
| Milestone health | 20% | Ratio of open tasks past their finish date |
| Blocker / risk density | 20% | Open tasks explicitly marked blocked or at risk |
| Stakeholder sentiment | 15% | Conservative risk-keyword heuristic in comments |
| Budget burn | 10% | Estimated earned-value / actual-cost ratio where available |

Green: score ≥80; Amber: 60–79.99; Red: below 60. An open critical task with zero/negative float, or at least 35% of open work overdue, forces Red. Completely absent non-budget evidence prevents a Green classification. Missing budget data is neutral (100 with zero coverage). Coverage reflects observed inputs, not a calibrated confidence probability.

## Implementation and limitations

- This public implementation reconstructs previously missing modules from the documented methodology and surviving CLI interfaces. It is not the original private source; the included assignment deck and methodology document are historical artifacts, not proof of reproduced results.
- Supported column aliases are in `src/ingest.py`. Ambiguous completion values of 1 are interpreted as 100%; use explicit percentages when possible. Task rows should contain actionable work, not duplicated parent/child rollups.
- The rule-based score is always authoritative. Optional LLM commentary uses aggregate evidence only; configure your own ANTHROPIC_API_KEY and PROJECT_HEALTH_AGENT_MODEL environment variables and explicitly opt in with `--llm`. Never send confidential workbooks to external services.
- Retrospective dates against a single snapshot are simulations, not historical progress measurements.
- The automated demo workflow verifies the synthetic examples and override behavior. This project is a prototype, not a validated production risk-management system.

## Stack

Python, pandas, openpyxl, explainable scoring, structured JSON reporting, optional Anthropic SDK, pytest, GitHub Actions.
