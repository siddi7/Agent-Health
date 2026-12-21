"""Generate two fictional workbooks; no client or employer data is included."""
from pathlib import Path

import pandas as pd


def generate(directory="data"):
    root = Path(directory)
    root.mkdir(parents=True, exist_ok=True)
    healthy = pd.DataFrame([
        {"Task Name": "Design", "Start": "2026-07-01", "Finish": "2026-07-05", "% Complete": "100%", "Status": "Done", "RAG": "Green", "Comments": "Reviewed", "Critical": "Yes", "Float": 2},
        {"Task Name": "Build", "Start": "2026-07-05", "Finish": "2026-07-20", "% Complete": "60%", "Status": "In progress", "RAG": "Green", "Comments": "On track", "Critical": "Yes", "Float": 3},
    ])
    risk = pd.DataFrame([
        {"Activity": "Data mapping", "Start Date": "2026-07-01", "Due Date": "2026-07-05", "Progress": "25%", "State": "Blocked", "Notes": "Unresolved dependency", "Critical Path": "True", "Total Slack": 0},
        {"Activity": "Validation", "Start Date": "2026-07-05", "Due Date": "2026-07-20", "Progress": "20%", "State": "In progress", "Notes": "Waiting", "Critical Path": "False", "Total Slack": 2},
    ])
    healthy.to_excel(root / "Demo_Healthy.xlsx", index=False)
    risk.to_excel(root / "Demo_At_Risk.xlsx", index=False)


if __name__ == "__main__":
    generate()
