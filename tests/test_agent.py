import json
from datetime import date

import pytest

from generate_demo_data import generate
from run_agent import run_single
from src.classifier import classify
from src.ingest import load_project_plan
from src.models import Snapshot, Status


def test_two_workbook_schemas_and_report(tmp_path):
    data = tmp_path / "data"
    generate(data)
    for name, expected in [("Demo_Healthy", Status.GREEN), ("Demo_At_Risk", Status.RED)]:
        path = data / f"{name}.xlsx"
        df, _ = load_project_plan(path)
        assert len(df) == 2
        result, snapshot, md, js = run_single(str(path), date(2026, 7, 10), str(tmp_path / "reports"), False, True)
        assert result.status == expected
        assert result.generated_by == "rule-based"
        assert md.exists()
        payload = json.loads(js.read_text())
        assert payload["status"] == expected.value
        assert payload["snapshot"]["tasks"] == 2
        assert len(result.pillars) == 5
        assert result.pillars[-1].confidence == 0
        if expected == Status.RED:
            assert result.overrides


def test_critical_override_even_if_other_pillars_healthy():
    snapshot = Snapshot("fictional", date(2026, 7, 10), None, 10, 4, 0, 0.0, 1, 0, 0, None,
                        {"schedule": 1, "milestone": 1, "blocker": 1, "sentiment": 1, "budget": 0})
    result = classify(snapshot)
    assert result.composite_score == pytest.approx(100)
    assert result.status == Status.RED
