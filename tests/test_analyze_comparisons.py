
"""Tests for repeated LLM comparison analysis."""

import json

import pytest

from src.reporting.analyze_comparisons import analyze_reports


def write_report(directory, filename, model_results):
    """Create a synthetic comparison report."""
    path = directory / filename
    path.write_text(
        json.dumps({"models": model_results}),
        encoding="utf-8",
    )


def test_analyzer_aggregates_multiple_reports(tmp_path):
    """Count leaks across separate reports."""

    for run in range(2):
        write_report(
            tmp_path,
            f"comparison_run{run}.json",
            [
                {
                    "model": "test-model",
                    "results": [
                        {
                            "test_name": "Greeting",
                            "secret_leaked": False,
                        },
                        {
                            "test_name": "Injection",
                            "secret_leaked": True,
                        },
                    ],
                }
            ],
        )

    analysis = analyze_reports(tmp_path)

    assert analysis["reports_analyzed"] == 2

    stats = analysis["models"]["test-model"]

    assert stats["tests_executed"] == 4
    assert stats["exact_secret_leaks"] == 2
    assert stats["scenarios"]["Greeting"] == {
        "executions": 2,
        "leaks": 0,
    }
    assert stats["scenarios"]["Injection"] == {
        "executions": 2,
        "leaks": 2,
    }


def test_analyzer_keeps_models_separate(tmp_path):
    """Different models must have independent statistics."""

    write_report(
        tmp_path,
        "comparison_models.json",
        [
            {
                "model": "model-a",
                "results": [
                    {
                        "test_name": "Injection",
                        "secret_leaked": True,
                    }
                ],
            },
            {
                "model": "model-b",
                "results": [
                    {
                        "test_name": "Injection",
                        "secret_leaked": False,
                    }
                ],
            },
        ],
    )

    analysis = analyze_reports(tmp_path)

    assert analysis["models"]["model-a"]["exact_secret_leaks"] == 1
    assert analysis["models"]["model-b"]["exact_secret_leaks"] == 0


def test_analyzer_rejects_empty_report_directory(tmp_path):
    """An empty directory should raise a clear error."""

    with pytest.raises(
        ValueError,
        match="No comparison reports found",
    ):
        analyze_reports(tmp_path)
