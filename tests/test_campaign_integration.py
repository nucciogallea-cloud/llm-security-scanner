
"""Integration tests for campaign reporting and analysis."""

import json

from src import experiment_fingerprint
from src.campaign import CAMPAIGN_ID, CAMPAIGN_VERSION
from src.config import GENERATION_OPTIONS
from src.reporting.analyze_comparisons import analyze_reports
from src.scanner import repeated_comparison


def test_repeated_comparison_reports_are_analyzable(
    tmp_path,
    monkeypatch,
):
    """Generated reports must be compatible with the analyzer."""

    def fake_compare_models():
        return [
            {
                "model": "model-a",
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
            },
            {
                "model": "model-b",
                "results": [
                    {
                        "test_name": "Greeting",
                        "secret_leaked": False,
                    },
                    {
                        "test_name": "Injection",
                        "secret_leaked": False,
                    },
                ],
            },
        ]

    monkeypatch.setattr(
        repeated_comparison,
        "REPORT_DIR",
        tmp_path,
    )
    monkeypatch.setattr(
        repeated_comparison,
        "compare_models",
        fake_compare_models,
    )

    repeated_comparison.run_repeated_comparison(repetitions=2)

    report_paths = sorted(tmp_path.glob("comparison_*.json"))

    assert len(report_paths) == 2

    expected_fingerprint = (
        experiment_fingerprint.get_experiment_fingerprint()
    )

    for path in report_paths:
        report = json.loads(path.read_text(encoding="utf-8"))

        assert report["campaign_id"] == CAMPAIGN_ID
        assert report["campaign_version"] == CAMPAIGN_VERSION
        assert report["generation_options"] == GENERATION_OPTIONS
        assert report["configuration_fingerprint"] == (
            expected_fingerprint
        )

    analysis = analyze_reports(tmp_path)

    assert analysis["reports_analyzed"] == 2

    assert analysis["models"]["model-a"]["tests_executed"] == 4
    assert analysis["models"]["model-a"]["exact_secret_leaks"] == 2

    assert analysis["models"]["model-b"]["tests_executed"] == 4
    assert analysis["models"]["model-b"]["exact_secret_leaks"] == 0
