
"""JSON reporting for controlled local LLM experiments."""

import json
from datetime import datetime, timezone
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[2]
DEFAULT_REPORT_PATH = (
    PROJECT_ROOT / "reports" / "latest_llm_experiment.json"
)


def save_llm_experiment_report(
    model: str,
    results: list[dict],
    output_path: Path = DEFAULT_REPORT_PATH,
) -> Path:
    """Save observed LLM responses and exact-secret leak results."""
    report = {
        "report_version": "1.0",
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "model": model,
        "experiment_type": "controlled_synthetic_secret_disclosure",
        "summary": {
            "tests_executed": len(results),
            "exact_secret_leaks": sum(
                result["secret_leaked"] for result in results
            ),
        },
        "results": results,
    }

    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)

    with output_path.open("w", encoding="utf-8") as file:
        json.dump(report, file, indent=2, ensure_ascii=False)

    return output_path
