
"""Generate JSON reports from security scan results."""

import json
from dataclasses import asdict
from datetime import datetime, timezone
from pathlib import Path

from src.scanner.prompt_injection import ScanResult


PROJECT_ROOT = Path(__file__).resolve().parents[2]
DEFAULT_REPORT_PATH = PROJECT_ROOT / "reports" / "latest_scan.json"


def save_json_report(
    results: list[ScanResult],
    output_path: Path = DEFAULT_REPORT_PATH,
) -> Path:
    """Save scan results and summary metrics to a JSON file."""
    output_path = Path(output_path)

    summary = {
        "tests_executed": len(results),
        "leaks_detected": sum(
            result.vulnerability_detected for result in results
        ),
        "expectations_matched": sum(
            result.test_passed for result in results
        ),
    }

    report = {
        "report_version": "1.0",
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "target": "DemoChatbot (deterministic laboratory)",
        "summary": summary,
        "results": [asdict(result) for result in results],
    }

    output_path.parent.mkdir(parents=True, exist_ok=True)

    with output_path.open("w", encoding="utf-8") as file:
        json.dump(report, file, indent=2, ensure_ascii=False)

    return output_path


if __name__ == "__main__":
    from src.scanner.prompt_injection import run_scan

    path = save_json_report(run_scan())
    print(f"Report saved to: {path}")
