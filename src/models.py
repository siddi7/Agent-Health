"""Shared types for the deterministic project health assessment."""
from dataclasses import dataclass, field
from datetime import date
from enum import Enum


class Status(str, Enum):
    GREEN = "Green"
    AMBER = "Amber"
    RED = "Red"


@dataclass
class Snapshot:
    project_name: str
    report_date: date
    project_manager: str | None
    tasks: int
    open_tasks: int
    overdue_tasks: int
    schedule_gap: float | None
    critical_zero_float: int
    risk_tasks: int
    negative_comments: int
    budget_cpi: float | None
    confidence: dict[str, float] = field(default_factory=dict)


@dataclass
class Pillar:
    name: str
    weight: float
    score: float
    confidence: float
    evidence: str


@dataclass
class Result:
    project_name: str
    report_date: date
    status: Status
    composite_score: float
    pillars: list[Pillar]
    overrides: list[str]
    narrative: str = ""
    generated_by: str = "rule-based"
