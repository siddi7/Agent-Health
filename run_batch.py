#!/usr/bin/env python3
"""
Batch runner — runs the health agent across every .xlsx project plan in a
folder and writes one weekly report per project. This is the entry point
the GitHub Actions schedule (.github/workflows/weekly_report.yml) calls, and
also what you'd wire to a cron job or Windows Task Scheduler.

Usage:
    python run_batch.py                          # data/ -> outputs/weekly/
    python run_batch.py --data-dir data --out outputs/weekly --no-llm
"""
from __future__ import annotations

import argparse
import csv
import sys
from datetime import date, datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from run_agent import run_single

TREND_LOG_HEADER = ["report_date", "project_name", "status", "composite_score",
                    "schedule_score", "milestone_score", "blocker_score",
                    "sentiment_score", "budget_score", "source_file"]


def append_trend_log(log_path: Path, result, source_file: str):
    """Appends one row per run to a running CSV so composite scores accumulate
    into real week-over-week history the longer this is scheduled to run.
    This is what generate_presentation.py reads for the cross-project trend
    chart in the Phase 3 executive deck."""
    log_path.parent.mkdir(parents=True, exist_ok=True)
    is_new = not log_path.exists()
    pillar_scores = {p.name: p.score for p in result.pillars}
    row = [
        result.report_date.isoformat(), result.project_name, result.status.value,
        round(result.composite_score, 1),
        round(pillar_scores.get("Schedule Performance", 0), 1),
        round(pillar_scores.get("Milestone Health", 0), 1),
        round(pillar_scores.get("Blocker / Risk Density", 0), 1),
        round(pillar_scores.get("Stakeholder Sentiment", 0), 1),
        round(pillar_scores.get("Budget Burn", 0), 1),
        source_file,
    ]
    with open(log_path, "a", newline="") as fh:
        writer = csv.writer(fh)
        if is_new:
            writer.writerow(TREND_LOG_HEADER)
        writer.writerow(row)


def main():
    ap = argparse.ArgumentParser(description="Batch-run the Project Health Agent over a folder of plans")
    ap.add_argument("--data-dir", default="data")
    ap.add_argument("--out", default="outputs/weekly")
    ap.add_argument("--report-date", default=None)
    llm = ap.add_mutually_exclusive_group()
    llm.add_argument("--llm", action="store_true", help="Enable optional external LLM commentary on aggregate evidence")
    llm.add_argument("--no-llm", action="store_true")
    ap.add_argument("--trend-log", default="outputs/trend_log.csv")
    args = ap.parse_args()

    rdate = datetime.strptime(args.report_date, "%Y-%m-%d").date() if args.report_date else date.today()
    data_dir = Path(args.data_dir)
    files = sorted(data_dir.glob("*.xlsx"))
    if not files:
        print(f"No .xlsx files found in {data_dir}")
        return

    print(f"Found {len(files)} project plan(s). Running weekly health check for {rdate.isoformat()}...\n")
    summary_rows = []
    for f in files:
        print(f"=== {f.name} ===")
        result, _snapshot, md_path, _json_path = run_single(
            str(f), rdate, args.out, use_llm=args.llm, quiet=True
        )
        print(f"  -> {result.status.value} (score {result.composite_score:.0f}/100)  "
              f"saved to {md_path.name}")
        summary_rows.append((f.name, result.project_name, result.status.value, result.composite_score))
        append_trend_log(Path(args.trend_log), result, f.name)

    print("\n--- Batch summary ---")
    for fname, pname, status, score in summary_rows:
        print(f"  {pname:35s} {status:6s} {score:5.1f}/100   ({fname})")
    print(f"\nTrend log updated at {args.trend_log}")


if __name__ == "__main__":
    main()
