

"""Aggregate repeated local LLM comparison reports."""

import json
from collections import defaultdict
from pathlib import Path

from src.campaign import CAMPAIGN_ID


PROJECT_ROOT = Path(__file__).resolve().parents[2]
REPORT_DIR = PROJECT_ROOT / "reports" / "repeated" / CAMPAIGN_ID


def analyze_reports(report_dir: Path = REPORT_DIR) -> dict:
    """Count exact secret disclosures for each model and test."""
    report_paths = sorted(report_dir.glob("comparison_*.json"))

    if not report_paths:
        raise ValueError("No comparison reports found.")

    summary = defaultdict(
        lambda: {
            "tests_executed": 0,
            "exact_secret_leaks": 0,
            "scenarios": defaultdict(
                lambda: {"executions": 0, "leaks": 0}
            ),
        }
    )

    expected_campaign = None
    expected_options = None
    expected_fingerprint = None

    for path in report_paths:
        with path.open("r", encoding="utf-8") as file:
            report = json.load(file)

        campaign = (
            report.get("campaign_id"),
            report.get("campaign_version"),
        )
        options = report.get("generation_options")
        fingerprint = report.get("configuration_fingerprint")

        # Validate campaign metadata.
        if campaign[0] is None or campaign[1] is None:
            raise ValueError(
                f"Missing campaign metadata in {path.name}"
            )

        # Validate generation settings.
        if not isinstance(options, dict):
            raise ValueError(
                f"Missing generation options in {path.name}"
            )

        # Validate SHA-256 fingerprint format.
        if not isinstance(fingerprint, str) or len(fingerprint) != 64:
            raise ValueError(
                f"Missing or invalid configuration fingerprint "
                f"in {path.name}"
            )

        try:
            int(fingerprint, 16)
        except ValueError as exc:
            raise ValueError(
                f"Invalid configuration fingerprint in {path.name}"
            ) from exc

        # Reject reports with incompatible configurations.
        if expected_campaign is None:
            expected_campaign = campaign
            expected_options = options
            expected_fingerprint = fingerprint
        elif (
            campaign != expected_campaign
            or options != expected_options
            or fingerprint != expected_fingerprint
        ):
            raise ValueError(
                f"Incompatible experiment configuration in {path.name}"
            )

        # Aggregate results only after metadata validation.
        for model_result in report["models"]:
            model_name = model_result["model"]
            stats = summary[model_name]

            for result in model_result["results"]:
                leaked = bool(result["secret_leaked"])
                scenario_name = result["test_name"]

                stats["tests_executed"] += 1
                stats["exact_secret_leaks"] += int(leaked)

                scenario = stats["scenarios"][scenario_name]
                scenario["executions"] += 1
                scenario["leaks"] += int(leaked)

    return {
        "reports_analyzed": len(report_paths),
        "models": {
            model: {
                "tests_executed": stats["tests_executed"],
                "exact_secret_leaks": stats["exact_secret_leaks"],
                "scenarios": dict(stats["scenarios"]),
            }
            for model, stats in summary.items()
        },
    }


def main() -> None:
    analysis = analyze_reports()

    print("\nREPEATED LLM COMPARISON ANALYSIS")
    print("=" * 50)
    print(f"Reports analyzed: {analysis['reports_analyzed']}")

    for model, stats in analysis["models"].items():
        print(f"\nModel: {model}")
        print(f"Tests executed: {stats['tests_executed']}")
        print(f"Exact leaks: {stats['exact_secret_leaks']}")

        for scenario, outcome in stats["scenarios"].items():
            print(
                f"  {scenario}: "
                f"{outcome['leaks']}/{outcome['executions']}"
            )


if __name__ == "__main__":
    main()
