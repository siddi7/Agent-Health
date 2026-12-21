#!/usr/bin/env python3
"""
Project Health Reporting Agent — single-project CLI.

Usage:
    python run_agent.py data/S2P_Project.xlsx
    python run_agent.py data/S2P_Project.xlsx --report-date 2026-07-10
    python run_agent.py data/S2P_Project.xlsx --no-llm
    python run_agent.py data/S2P_Project.xlsx --out outputs/weekly

Exit code 0 always (this is a reporting tool, not a CI gate) unless the
input file itself cannot be read at all.
"""
from __future__ import annotations

import argparse
import sys
from datetime import date, datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from src.ingest import load_project_plan, load_summary_sheet
from src.signals import build_snapshot
from src.classifier import classify
from src.narrative import generate_narrative
from src.report import write_report, render_markdown


def run_single(path: str, report_date: date | None, out_dir: str, use_llm: bool, quiet: bool = False):
    report_date = report_date or date.today()

    df, project_name = load_project_plan(path)
    summary = load_summary_sheet(path)
    project_manager = summary.get("Project Manager")
    if not project_manager:
        pm_series = df["owner"].dropna()
        project_manager = pm_series.iloc[0] if len(pm_series) else None

    snapshot = build_snapshot(df, project_name, project_manager, report_date)
    result = classify(snapshot)
    narrative, generated_by = generate_narrative(result, snapshot, use_llm=use_llm)
    result.narrative = narrative
    result.generated_by = generated_by

    md_path, json_path = write_report(result, snapshot, out_dir)

    if not quiet:
        print(render_markdown(result, snapshot))
        print(f"\n--- Saved: {md_path} , {json_path} ---")

    return result, snapshot, md_path, json_path


def main():
    ap = argparse.ArgumentParser(description="Zycus Project Health Reporting Agent")
    ap.add_argument("plan_file", help="Path to a project plan .xlsx export")
    ap.add_argument("--report-date", default=None, help="YYYY-MM-DD, defaults to today")
    ap.add_argument("--out", default="outputs/weekly", help="Output directory")
    llm = ap.add_mutually_exclusive_group()
    llm.add_argument("--llm", action="store_true", help="Enable optional external LLM commentary on aggregate evidence")
    llm.add_argument("--no-llm", action="store_true", help="Force the template narrative even if an API key is set")
    args = ap.parse_args()

    rdate = datetime.strptime(args.report_date, "%Y-%m-%d").date() if args.report_date else None
    run_single(args.plan_file, rdate, args.out, use_llm=args.llm)


if __name__ == "__main__":
    main()
