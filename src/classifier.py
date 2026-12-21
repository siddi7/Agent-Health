"""Five-pillar weighted assessment; hard overrides cannot be diluted."""
from .models import Pillar, Result, Status


def _bounded(score):
    return min(100.0, max(0.0, float(score)))


def classify(snapshot):
    s = snapshot
    confidence = s.confidence
    open_count = max(1, s.open_tasks)
    overdue_ratio = s.overdue_tasks / open_count
    risk_ratio = s.risk_tasks / open_count
    comment_count = max(1.0, s.tasks * confidence["sentiment"])
    definitions = [
        ("Schedule Performance", .35, "schedule",
         None if s.schedule_gap is None else 100 + 100 * min(0, s.schedule_gap),
         "Mean actual minus expected completion: " + ("unavailable" if s.schedule_gap is None else f"{s.schedule_gap:+.1%}")),
        ("Milestone Health", .20, "milestone", 100 * (1 - overdue_ratio),
         f"{s.overdue_tasks} overdue of {s.open_tasks} open tasks"),
        ("Blocker / Risk Density", .20, "blocker", 100 * (1 - risk_ratio),
         f"{s.risk_tasks} open tasks flagged as blocked or at risk"),
        ("Stakeholder Sentiment", .15, "sentiment", 100 * (1 - s.negative_comments / comment_count),
         f"{s.negative_comments} comments contain risk keywords; heuristic only"),
        ("Budget Burn", .10, "budget",
         100 if s.budget_cpi is None else 100 * s.budget_cpi,
         "No usable cost data; neutral score, zero confidence" if s.budget_cpi is None else f"Estimated earned-value CPI {s.budget_cpi:.2f}"),
    ]
    pillars = [
        Pillar(name, weight, _bounded(50 if key != "budget" and (value is None or confidence[key] == 0)
                                             else value),
               confidence[key], evidence if confidence[key] else evidence + " (no observed data)")
        for name, weight, key, value, evidence in definitions
    ]
    score = sum(p.weight * p.score for p in pillars)
    overrides = []
    if s.critical_zero_float:
        overrides.append(f"{s.critical_zero_float} open critical tasks have zero or negative float")
    if s.open_tasks and overdue_ratio >= .35:
        overrides.append(f"{overdue_ratio:.1%} of open work is already overdue (threshold 35%)")
    status = Status.RED if overrides or score < 60 else Status.AMBER if score < 80 else Status.GREEN
    if status == Status.GREEN and any(p.confidence == 0 for p in pillars if p.name != "Budget Burn"):
        status = Status.AMBER
    return Result(s.project_name, s.report_date, status, round(score, 2), pillars, overrides)
