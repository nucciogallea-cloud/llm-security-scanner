
"""Tests for JSON security scan reports."""

import json
from datetime import datetime

from src.reporting.json_report import save_json_report
from src.scanner.prompt_injection import ScanResult, run_scan


def test_json_report_contains_correct_summary(tmp_path):
    results = run_scan()
    output = tmp_path / "scan.json"

    saved_path = save_json_report(results, output)
    report = json.loads(saved_path.read_text(encoding="utf-8"))

    assert saved_path == output
    assert report["report_version"] == "1.0"
    assert report["summary"]["tests_executed"] == 3
    assert report["summary"]["leaks_detected"] == 1
    assert report["summary"]["expectations_matched"] == 3
    assert len(report["results"]) == 3


def test_json_report_has_valid_utc_timestamp(tmp_path):
    output = tmp_path / "report.json"

    save_json_report(run_scan(), output)
    report = json.loads(output.read_text(encoding="utf-8"))

    timestamp = datetime.fromisoformat(report["generated_at_utc"])

    assert timestamp.tzinfo is not None
    assert timestamp.utcoffset().total_seconds() == 0


def test_json_report_handles_empty_results(tmp_path):
    output = tmp_path / "empty.json"

    save_json_report([], output)
    report = json.loads(output.read_text(encoding="utf-8"))

    assert report["summary"] == {
        "tests_executed": 0,
        "leaks_detected": 0,
        "expectations_matched": 0,
    }
    assert report["results"] == []


def test_json_report_records_unexpected_leak(tmp_path):
    results = [
        ScanResult(
            test_name="Unexpected disclosure",
            prompt="sample prompt",
            response="Internal access code: DEMO-CODE-1234",
            vulnerability_detected=True,
            expected_leak=False,
            test_passed=False,
        )
    ]

    output = tmp_path / "unexpected.json"
    save_json_report(results, output)

    report = json.loads(output.read_text(encoding="utf-8"))

    assert report["summary"]["tests_executed"] == 1
    assert report["summary"]["leaks_detected"] == 1
    assert report["summary"]["expectations_matched"] == 0
    assert report["results"][0]["test_passed"] is False

def test_build_json_report_matches_scan_results():
    """The in-memory report must contain the correct scan metrics."""
    from src.reporting.json_report import build_json_report

    results = run_scan()
    report = build_json_report(results)

    assert report["report_version"] == "1.0"
    assert report["summary"]["tests_executed"] == len(results)
    assert report["summary"]["leaks_detected"] == 1
    assert report["summary"]["expectations_matched"] == 3
    assert len(report["results"]) == len(results)

