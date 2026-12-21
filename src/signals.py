"""Extract evidence and coverage from normalized project task rows."""
import pandas as pd

from .models import Snapshot


def build_snapshot(df, project_name, project_manager, report_date):
    n = len(df)
    if not n:
        raise ValueError("Cannot score an empty task list")
    asof = pd.Timestamp(report_date)
    status = df["status"].fillna("").astype(str).str.strip().str.lower()
    risk = df["risk"].fillna("").astype(str).str.strip().str.lower()
    comments = df["comment"].fillna("").astype(str)
    completed = (df["progress"] >= 1) | status.isin(["complete", "completed", "done", "closed"])
    progress = df["progress"].where(~completed, 1.0)
    open_mask = ~completed
    overdue = open_mask & (df["finish"] < asof)
    dates = df["start"].notna() & df["finish"].notna() & (df["finish"] >= df["start"])
    schedule = dates & progress.notna()
    duration = (df["finish"] - df["start"]).dt.days.clip(lower=1)
    expected = ((asof - df["start"]).dt.days / duration).clip(0, 1)
    expected = expected.where(df["finish"] != df["start"], (asof >= df["finish"]).astype(float))
    gap = float((progress[schedule] - expected[schedule]).mean()) if schedule.any() else None
    critical = df["critical"].fillna("").astype(str).str.strip().str.lower().isin(
        ["yes", "true", "1", "1.0", "critical"]
    )
    zero_float = critical & open_mask & df["float"].notna() & (df["float"] <= 0)
    risky = open_mask & (status.isin(["on hold", "blocked", "at risk", "stalled"])
                         | risk.isin(["red", "amber", "at risk", "blocked", "high"]))
    negative = comments.str.contains(
        r"\b(?:blocked|escalat\w*|stalled|delay\w*|unresolved|overdue|at risk)\b",
        case=False, regex=True, na=False
    )
    cost = (df["planned_cost"] >= 0) & (df["actual_cost"] > 0) & progress.notna()
    actual = df.loc[cost, "actual_cost"].sum()
    cpi = float((df.loc[cost, "planned_cost"] * progress[cost]).sum() / actual) if actual > 0 else None
    return Snapshot(
        project_name=str(project_name), report_date=report_date,
        project_manager=str(project_manager) if project_manager is not None else None,
        tasks=n, open_tasks=int(open_mask.sum()), overdue_tasks=int(overdue.sum()),
        schedule_gap=gap, critical_zero_float=int(zero_float.sum()),
        risk_tasks=int(risky.sum()), negative_comments=int(negative.sum()), budget_cpi=cpi,
        confidence={
            "schedule": float(schedule.mean()),
            "milestone": float(df["finish"].notna().mean()),
            "blocker": float((status.ne("") | risk.ne("")).mean()),
            "sentiment": float(comments.str.strip().ne("").mean()),
            "budget": float(cost.mean()),
        }
    )
