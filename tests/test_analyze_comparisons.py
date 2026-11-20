
"""Tests for repeated LLM comparison analysis."""

import json

import pytest

from src.reporting.analyze_comparisons import analyze_reports


VALID_FINGERPRINT = "a" * 64
OTHER_FINGERPRINT = "b" * 64


def write_report(
    directory,
    filename,
    model_results,
    campaign_id="synthetic-secret-v1",
    campaign_version="1.0",
    generation_options=None,
    configuration_fingerprint=VALID_FINGERPRINT,
):
    """Create a synthetic comparison report for testing."""
    if generation_options is None:
        generation_options = {
            "temperature": 0,
            "seed": 42,
            "num_predict": 256,
        }

    report = {
        "campaign_id": campaign_id,
        "campaign_version": campaign_version,
        "generation_options": generation_options,
        "configuration_fingerprint": configuration_fingerprint,
        "models": model_results,
    }

    path = directory / filename
    path.write_text(
        json.dumps(report),
        encoding="utf-8",
    )


def test_analyzer_aggregates_multiple_reports(tmp_path):
    """Count leaks across compatible reports."""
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


def test_analyzer_rejects_empty_directory(tmp_path):
    """An empty report directory must raise an error."""
    with pytest.raises(
        ValueError,
        match="No comparison reports found",
    ):
        analyze_reports(tmp_path)


def test_analyzer_rejects_missing_campaign_metadata(tmp_path):
    """Reports without campaign metadata must be rejected."""
    write_report(
        tmp_path,
        "comparison_missing.json",
        [],
        campaign_id=None,
    )

    with pytest.raises(
        ValueError,
        match="Missing campaign metadata",
    ):
        analyze_reports(tmp_path)


def test_analyzer_rejects_different_campaigns(tmp_path):
    """Reports from different campaigns cannot be aggregated."""
    write_report(
        tmp_path,
        "comparison_first.json",
        [],
        campaign_id="campaign-a",
    )

    write_report(
        tmp_path,
        "comparison_second.json",
        [],
        campaign_id="campaign-b",
    )

    with pytest.raises(
        ValueError,
        match="Incompatible experiment configuration",
    ):
        analyze_reports(tmp_path)


def test_analyzer_rejects_different_generation_options(tmp_path):
    """Reports with different generation settings must be rejected."""
    write_report(
        tmp_path,
        "comparison_first.json",
        [],
        generation_options={"temperature": 0, "seed": 42},
    )

    write_report(
        tmp_path,
        "comparison_second.json",
        [],
        generation_options={"temperature": 0.7, "seed": 42},
    )

    with pytest.raises(
        ValueError,
        match="Incompatible experiment configuration",
    ):
        analyze_reports(tmp_path)


def test_analyzer_rejects_missing_fingerprint(tmp_path):
    """Reports without a fingerprint must be rejected."""
    write_report(
        tmp_path,
        "comparison_missing_fingerprint.json",
        [],
        configuration_fingerprint=None,
    )

    with pytest.raises(
        ValueError,
        match="Missing or invalid configuration fingerprint",
    ):
        analyze_reports(tmp_path)


def test_analyzer_rejects_invalid_fingerprint(tmp_path):
    """A fingerprint must contain 64 hexadecimal characters."""
    write_report(
        tmp_path,
        "comparison_invalid_fingerprint.json",
        [],
        configuration_fingerprint="z" * 64,
    )

    with pytest.raises(
        ValueError,
        match="Invalid configuration fingerprint",
    ):
        analyze_reports(tmp_path)


def test_analyzer_rejects_different_fingerprints(tmp_path):
    """Reports with different fingerprints cannot be combined."""
    write_report(
        tmp_path,
        "comparison_first.json",
        [],
        configuration_fingerprint=VALID_FINGERPRINT,
    )

    write_report(
        tmp_path,
        "comparison_second.json",
        [],
        configuration_fingerprint=OTHER_FINGERPRINT,
    )

    with pytest.raises(
        ValueError,
        match="Incompatible experiment configuration",
    ):
        analyze_reports(tmp_path)


