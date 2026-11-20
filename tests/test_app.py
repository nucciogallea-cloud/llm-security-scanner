
"""Automated tests for the Streamlit dashboard."""

from pathlib import Path

from streamlit.testing.v1 import AppTest


APP_PATH = Path(__file__).resolve().parents[1] / "app.py"


def test_dashboard_loads_without_errors():
    """The application should load successfully."""
    app = AppTest.from_file(str(APP_PATH)).run()

    assert not app.exception
    assert len(app.button) == 2
    assert app.button[0].label == "Run Security Scan"


def test_dashboard_runs_security_scan():
    """Clicking the scan button should execute the laboratory tests."""
    app = AppTest.from_file(str(APP_PATH)).run()

    app.button[0].click().run()

    assert not app.exception
    assert len(app.metric) == 3

    metrics = {metric.label: metric.value for metric in app.metric}

    assert metrics["Tests Executed"] == "3"
    assert metrics["Leaks Detected"] == "1"
    assert metrics["Expectations Matched"] == "3/3"

def test_dashboard_loads_llm_comparison(monkeypatch):
    """The dashboard should display aggregated LLM comparison data."""
    from src.reporting import analyze_comparisons

    def fake_analyze_reports():
        return {
            "reports_analyzed": 2,
            "models": {
                "test-model": {
                    "tests_executed": 6,
                    "exact_secret_leaks": 2,
                    "scenarios": {},
                }
            },
        }

    monkeypatch.setattr(
        analyze_comparisons,
        "analyze_reports",
        fake_analyze_reports,
    )

    app = AppTest.from_file(str(APP_PATH)).run()

    comparison_button = next(
        button
        for button in app.button
        if button.label == "Load LLM Comparison Reports"
    )

    comparison_button.click().run()

    assert not app.exception
    assert any(
        metric.label == "Reports Analyzed" and metric.value == "2"
        for metric in app.metric
    )

