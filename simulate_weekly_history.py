#!/usr/bin/env python3
"""
Backfills a few prior "as-of" report dates so the Phase 3 executive deck has
real week-over-week trend data to show, rather than a single point.

IMPORTANT — what this does and does not simulate:
This does NOT fabricate task data. It re-runs the exact same rule-based
classifier from src/classifier.py against the exact same source workbook,
just changing `report_date`. Because the schedule-performance and
overdue-milestone signals are both functions of "today vs. baseline dates",
moving the as-of date backward genuinely changes the computed expected-%-
complete and overdue counts -- so the resulting trend is a real read of how
this snapshot's schedule position would have looked on earlier dates, not
random noise.

What it can't do: reconstruct actual historical % Complete, blocker counts,
or comments as they stood on those earlier dates, because only one export
per project was provided for this assignment. In production this script is
replaced entirely by simply running run_batch.py once a week and letting
outputs/trend_log.csv accumulate real history -- see README.md.
"""
from __future__ import annotations

import sys
from datetime import date, timedelta
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from run_agent import run_single
from run_batch import append_trend_log

DATA_DIR = Path("data")
TREND_LOG = Path("outputs/simulated_trend_log.csv")
LATEST_REPORT_DATE = date(2026, 7, 10)
BACKFILL_WEEKS = 6  # generates points at -6w, -4w, -2w, 0 (biweekly cadence)


def main():
    if TREND_LOG.exists():
        TREND_LOG.unlink()

    files = sorted(DATA_DIR.glob("*.xlsx"))
    offsets = list(range(BACKFILL_WEEKS, -1, -2))  # e.g. [6, 4, 2, 0] weeks ago
    for weeks_ago in offsets:
        as_of = LATEST_REPORT_DATE - timedelta(weeks=weeks_ago)
        for f in files:
            result, snapshot, _, _ = run_single(str(f), as_of, "outputs/_backfill_scratch", use_llm=False, quiet=True)
            append_trend_log(TREND_LOG, result, f.name)
            print(f"  {as_of.isoformat()}  {result.project_name:20s} {result.status.value:6s} "
                  f"{result.composite_score:5.1f}/100")

    print(f"\nBackfilled trend history written to {TREND_LOG}")


if __name__ == "__main__":
    main()
