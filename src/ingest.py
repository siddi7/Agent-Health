"""Map supported Excel column names to a canonical task schema."""
from pathlib import Path
import re

import pandas as pd


ALIASES = {
    "task": ("task", "task name", "name", "activity", "activity name", "title"),
    "owner": ("owner", "assigned to", "assignee", "resource", "resource names", "project manager"),
    "start": ("start", "start date", "baseline start", "planned start"),
    "finish": ("finish", "finish date", "baseline finish", "planned finish", "due date", "end date"),
    "progress": ("% complete", "percent complete", "progress", "completion", "completion percentage"),
    "status": ("status", "task status", "state"),
    "risk": ("rag", "rag status", "risk", "risk status", "health"),
    "comment": ("comment", "comments", "status comments", "notes", "remarks", "status update"),
    "critical": ("critical", "critical path", "is critical", "critical task"),
    "float": ("float", "total float", "slack", "total slack"),
    "planned_cost": ("planned cost", "budget", "baseline cost"),
    "actual_cost": ("actual cost", "cost spent", "actual spend"),
}


def _normal(value):
    return re.sub(r"[^a-z0-9]+", " ", str(value).lower()).strip()


def _progress(value):
    if pd.isna(value):
        return float("nan")
    try:
        raw = str(value).strip()
        number = float(raw.rstrip("%"))
        if raw.endswith("%"):
            number /= 100
        elif number > 1:
            number /= 100
        return number if 0 <= number <= 1 else float("nan")
    except (TypeError, ValueError):
        return float("nan")


def load_project_plan(path):
    """Read the first worksheet with a task and at least one schedule/status field."""
    workbook = pd.ExcelFile(path)
    for sheet in workbook.sheet_names:
        frame = pd.read_excel(workbook, sheet_name=sheet)
        lookup = {_normal(column): column for column in frame.columns}
        mapped = {}
        for field, names in ALIASES.items():
            for name in names:
                if _normal(name) in lookup:
                    mapped[field] = lookup[_normal(name)]
                    break
        if "task" not in mapped or not {"progress", "start", "finish", "status"} & mapped.keys():
            continue
        result = pd.DataFrame(index=frame.index)
        for field in ALIASES:
            result[field] = frame[mapped[field]] if field in mapped else pd.NA
        result = result[result["task"].notna() & result["task"].astype(str).str.strip().ne("")].copy()
        if result.empty:
            continue
        for field in ("start", "finish"):
            result[field] = pd.to_datetime(result[field], errors="coerce").dt.normalize()
        result["progress"] = result["progress"].map(_progress)
        for field in ("float", "planned_cost", "actual_cost"):
            result[field] = pd.to_numeric(result[field], errors="coerce")
        return result.reset_index(drop=True), Path(path).stem
    raise ValueError("No task worksheet found. Include Task Name and at least one schedule/status column.")


def load_summary_sheet(path):
    """Read optional key/value project summary without assuming it exists."""
    workbook = pd.ExcelFile(path)
    for sheet in workbook.sheet_names:
        if _normal(sheet) in {"summary", "project summary", "overview"}:
            frame = pd.read_excel(workbook, sheet_name=sheet, header=None)
            if frame.shape[1] >= 2:
                return {str(row[0]).strip(): row[1] for row in frame.itertuples(index=False, name=None)
                        if pd.notna(row[0]) and pd.notna(row[1])}
    return {}
