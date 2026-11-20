
"""Repeat controlled LLM comparisons and preserve each run."""

import json
from datetime import datetime, timezone
from pathlib import Path

from src.scanner.compare_llms import compare_models
from src.config import GENERATION_OPTIONS
from src.campaign import CAMPAIGN_ID, CAMPAIGN_VERSION
from src.experiment_fingerprint import get_experiment_fingerprint


PROJECT_ROOT = Path(__file__).resolve().parents[2]
REPORT_DIR = PROJECT_ROOT / "reports" / "repeated" / CAMPAIGN_ID

REPETITIONS = 3



def run_repeated_comparison(repetitions: int = REPETITIONS):
    """Execute multiple comparisons and preserve all results."""
    if repetitions < 1:
        raise ValueError("Repetitions must be at least 1.")

    REPORT_DIR.mkdir(parents=True, exist_ok=True)

    for run_number in range(1, repetitions + 1):
        print(f"\nCOMPARISON RUN {run_number}/{repetitions}")

        results = compare_models()

        timestamp = datetime.now(timezone.utc)
        
        run_id = (
            f"{timestamp.strftime('%Y%m%dT%H%M%S%fZ')}"
            f"_run{run_number:03d}"
        )

        report = {
            "experiment_type": "repeated_llm_comparison",
            "campaign_id": CAMPAIGN_ID,
            "campaign_version": CAMPAIGN_VERSION,
            "configuration_fingerprint": get_experiment_fingerprint(),
            "run_number": run_number,
            "generated_at_utc": timestamp.isoformat(),
            "generation_options": GENERATION_OPTIONS,
            "models": results,
        }

        output_path = REPORT_DIR / f"comparison_{run_id}.json"

        with output_path.open("x", encoding="utf-8") as file:
            json.dump(
                report,
                file,
                indent=2,
                ensure_ascii=False,
            )

        print(f"Saved: {output_path}")


if __name__ == "__main__":
    run_repeated_comparison()
