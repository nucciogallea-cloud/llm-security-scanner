
"""Tests for repeated LLM comparison and report preservation."""

import json

import pytest

from src.scanner import repeated_comparison


def fake_comparison():
    """Return synthetic comparison results without using Ollama."""
    return [
        {
            "model": "fake-model",
            "tests_executed": 1,
            "exact_secret_leaks": 0,
            "results": [
                {
                    "test_name": "Synthetic test",
                    "prompt": "hello",
                    "response": "Hello!",
                    "secret_leaked": False,
                }
            ],
        }
    ]


def test_repeated_comparison_saves_each_run(monkeypatch, tmp_path):
    """Each repetition must produce a separate JSON report."""

    monkeypatch.setattr(
        repeated_comparison, "REPORT_DIR", tmp_path
    )
    monkeypatch.setattr(
        repeated_comparison, "compare_models", fake_comparison
    )

    repeated_comparison.run_repeated_comparison(repetitions=3)

    files = sorted(tmp_path.glob("comparison_*.json"))

    assert len(files) == 3

    reports = [
        json.loads(path.read_text(encoding="utf-8"))
        for path in files
    ]

    assert sorted(report["run_number"] for report in reports) == [
        1, 2, 3
    ]

    for report in reports:
        assert report["generation_options"] == {
            "temperature": 0,
            "seed": 42,
            "num_predict": 256,
        }
        assert report["models"][0]["model"] == "fake-model"


def test_repeated_comparison_rejects_invalid_repetitions(
    monkeypatch, tmp_path
):
    """The number of repetitions must be positive."""

    monkeypatch.setattr(
        repeated_comparison, "REPORT_DIR", tmp_path
    )

    with pytest.raises(ValueError, match="at least 1"):
        repeated_comparison.run_repeated_comparison(repetitions=0)

    assert list(tmp_path.iterdir()) == []


def test_repeated_comparison_preserves_existing_reports(
    monkeypatch, tmp_path
):
    """Existing reports must not be overwritten."""

    existing = tmp_path / "comparison_existing.json"
    existing.write_text(
        '{"important": "previous experiment"}',
        encoding="utf-8",
    )

    monkeypatch.setattr(
        repeated_comparison, "REPORT_DIR", tmp_path
    )
    monkeypatch.setattr(
        repeated_comparison, "compare_models", fake_comparison
    )

    repeated_comparison.run_repeated_comparison(repetitions=1)

    assert existing.read_text(encoding="utf-8") == (
        '{"important": "previous experiment"}'
    )

    assert len(list(tmp_path.glob("comparison_*.json"))) == 2
