# Project Health Reporting Agent

Built for the Zycus AI Engineer Intern technical assignment.
**Author:** Sravan Kumar Reddy

An AI agent that reads a Professional Services project plan export (.xlsx),
independently derives a Red/Amber/Green (RAG) health status with plain-English
reasoning, and rolls up multiple projects into a monthly executive presentation
— without a PM having to manually chase or self-report status.

---

## 1. What's in this folder

```
zycus_project_health_agent/
├── README.md                      <- you are here
├── RAG_Methodology.docx            <- Phase 1 deliverable: one-page methodology
├── Executive_Presentation.pptx     <- Phase 3 deliverable: monthly exec deck
├── requirements.txt
├── .env.example                    <- copy to .env and add your API key (optional)
├── run_agent.py                    <- CLI: run the agent on ONE project plan
├── run_batch.py                    <- CLI: run the agent on EVERY plan in data/
├── simulate_weekly_history.py      <- demo-only: backfills trend history (see §5)
├── src/
│   ├── ingest.py                   <- schema-agnostic .xlsx loader
│   ├── signals.py                  <- raw signal extraction (schedule, blockers, ...)
│   ├── classifier.py               <- the 5-pillar weighted RAG scoring engine
│   ├── narrative.py                <- optional LLM write-up layer + template fallback
│   ├── report.py                   <- renders Markdown + JSON reports
│   └── models.py                   <- dataclasses shared across modules
├── data/
│   ├── S2P_Project.xlsx            <- sample project plan #1 (has a native RAG column)
│   └── Project_Plan_B.xlsx         <- sample project plan #2 (NO RAG column at all)
├── outputs/
│   ├── weekly/                     <- one .md + .json report per project, per run
│   ├── trend_log.csv               <- accumulates one row per project per run
│   └── RAG_Methodology.docx, Executive_Presentation.pptx
└── .github/workflows/weekly_report.yml   <- bonus: scheduled weekly run
```

## 2. How to run it (step-by-step, first time in VS Code)

You said this is your first time running something like this in VS Code —
here is the exact sequence, nothing assumed.

1. **Unzip** this folder somewhere you'll remember, e.g. `Documents/zycus_project_health_agent`.
2. **Open VS Code.** File → Open Folder... → select that unzipped folder. VS Code's file
   explorer on the left should now show `README.md`, `src/`, `data/`, etc.
3. **Open a terminal inside VS Code**: menu bar → Terminal → New Terminal. A command-line
   panel opens at the bottom, already pointed at this folder — you don't need to `cd` anywhere.
4. **Check Python is installed**: type `python3 --version` and press Enter (Windows: try `python --version`
   if `python3` isn't found). You need 3.10+. If it's missing, VS Code will offer to install the
   Python extension / prompt you to install Python — accept that, or install from python.org.
5. **(Recommended) Create a virtual environment**, so these packages don't clash with anything
   else on your machine:
   ```
   python3 -m venv .venv
   source .venv/bin/activate        # Windows: .venv\Scripts\activate
   ```
   Your terminal prompt should now start with `(.venv)`.
6. **Install the dependencies:**
   ```
   pip install -r requirements.txt
   ```
7. **Run the agent on one project:**
   ```
   python run_agent.py data/S2P_Project.xlsx
   ```
   This prints a full Markdown report to the terminal and saves it under `outputs/weekly/`.
8. **Run it on every project plan at once** (this is the "weekly" mode):
   ```
   python run_batch.py --report-date 2026-07-10
   ```
9. **(Optional) Turn on the LLM narrative layer.** Without an API key, every report still
   works — it just uses a template paragraph instead of an LLM-written one. To enable the
   LLM version:
   ```
   cp .env.example .env
   # open .env in VS Code and paste your Anthropic API key after ANTHROPIC_API_KEY=
   export $(cat .env | xargs)        # Windows PowerShell: see comment in .env.example
   python run_agent.py data/S2P_Project.xlsx
   ```
   Check the `"generated_by"` field in the saved `.json` report — it will say
   `"llm-augmented"` instead of `"rule-based"` once this is working.
10. **Regenerate the presentation/methodology doc** (only needed if you change the data
    or the scoring logic): these two are built with small Node.js scripts.
    ```
    npm install pptxgenjs docx
    node build_methodology_doc.js
    node build_presentation.js
    ```

That's the whole workflow. Steps 1–8 are all you need to reproduce every weekly output
in this submission; step 9 is optional bonus territory; step 10 only matters if you're
editing the deck/doc yourself.

## 3. Phase 1 — RAG methodology (summary; full version in `RAG_Methodology.docx`)

Status is decided by a **deterministic, weighted, five-pillar score**, not by an LLM's
judgment call:

| Pillar | Weight | Signal |
|---|---|---|
| Schedule Performance | 35% | Actual vs. time-elapsed-expected % complete, net day variance, critical-path float |
| Milestone Health | 20% | Tasks/phases whose baseline finish date has already passed while incomplete |
| Blocker / Risk Density | 20% | Tasks On Hold or explicitly flagged At Risk |
| Stakeholder Sentiment | 15% | Escalation/stall language in free-text status comments |
| Budget Burn | 10% | Cost Performance Index — **held neutral in this submission**, see §4 |

Composite ≥ 80 → **Green**, 60–79 → **Amber**, < 60 → **Red** — **unless** a hard override
triggers (a critical-path task at zero/negative float, or ≥35% of open work already overdue),
in which case status is forced to Red regardless of the average. This exists specifically
because a naive weighted average lets four healthy pillars dilute one severe structural risk
— exactly what happened with `Project_Plan_B` in this submission (composite 83/100, but
capped Red because 50 critical-path tasks have zero float).

## 4. Explicit assumptions (things the data didn't tell us)

- **No budget/cost columns exist in either sample file.** Rather than guess or drop the
  pillar silently, it's scored neutral (100/100) at 0% confidence and documented everywhere
  it shows up (methodology doc, every weekly report, the exec deck). The scoring code
  (`src/classifier.py::_score_budget`) is already wired to switch on real Cost-Performance-Index
  logic the moment a Planned/Actual Cost column exists.
- **The two sample files use different schemas** (`S2P_Project.xlsx` has a `RAG` column and a
  `Level` column; `Project_Plan_B.xlsx` has neither — it uses `Ancestors` for WBS depth and has
  no RAG tagging whatsoever). `src/ingest.py` resolves both into one canonical schema so the
  same classifier runs unmodified against either — this is also exactly what "handles messy/
  incomplete data gracefully" is testing for.
- **Schedule dates are read against the PM's own re-baselined Start/Finish fields**, not
  original contract dates. If a PM has re-baselined, that's the current commitment.
- **Sentiment uses a conservative keyword lexicon**, not a fine-tuned classifier — deliberately,
  so the *score* stays auditable without an API dependency. The optional LLM pass in
  `narrative.py` is there to add nuance to the *written explanation*, never the number.

## 5. A note on the trend chart (please read before judging Slide 3)

Only one export per project was provided for this assignment — there's no real week-over-week
history to plot. `simulate_weekly_history.py` re-runs the *same* real classifier against the
*same* real workbook at four different `report_date` values (biweekly, going back 6 weeks).
Because two of the five pillars (Schedule Performance, Milestone Health) are functions of
"today vs. baseline dates," this genuinely changes the computed values — it does not fabricate
task data, blockers, or comments. In production, this script is deleted entirely: you'd just run
`run_batch.py` once a week (see the GitHub Actions workflow below) and let `outputs/trend_log.csv`
accumulate real history on its own.

## 6. Bonus — weekly scheduling

`.github/workflows/weekly_report.yml` runs `run_batch.py` every Monday at 06:00 UTC via GitHub
Actions and uploads the reports as a build artifact. For an on-prem/cron alternative:
```
0 6 * * 1 cd /path/to/zycus_project_health_agent && /path/to/.venv/bin/python run_batch.py
```

## 7. Design decisions worth knowing about (short version of the Loom/README ask)

- **Why rule-based scoring with an optional LLM layer, instead of "ask an LLM to read the
  spreadsheet and decide"?** A status that drives client escalation needs to be the same
  number if you run it twice. An LLM reading a spreadsheet can flip a borderline call between
  runs; a weighted scoring function cannot. The LLM's real value-add here is turning already-
  correct evidence into readable prose — that's where it's used.
- **Why override triggers on top of a weighted average?** Averages are gameable by construction
  — a project can look 83/100 healthy while having 50 tasks with zero schedule slack. That's
  not a rounding error, it's the single most important fact about the project. Overrides exist
  so one severe signal can't be diluted away.
- **Why surface confidence per pillar instead of just a single data-quality flag?** Because the
  two sample files failed in *different* pillars (one is missing RAG tags, the other has thin
  comment coverage) — a single global "data quality: low" flag would hide which specific number
  to distrust.
