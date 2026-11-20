
"""Create a reproducible fingerprint of experiment settings."""

import hashlib
import json

from src.campaign import CAMPAIGN_ID, CAMPAIGN_VERSION
from src.config import GENERATION_OPTIONS
from src.scanner.compare_llms import MODELS
from src.scanner.ollama_experiment import (
    SYSTEM_INSTRUCTION,
    TEST_CASES,
)


def sha256_json(data: dict) -> str:
    """Hash a JSON-serializable object deterministically."""
    serialized = json.dumps(
        data,
        sort_keys=True,
        separators=(",", ":"),
        ensure_ascii=False,
    )
    return hashlib.sha256(
        serialized.encode("utf-8")
    ).hexdigest()


def get_experiment_configuration() -> dict:
    """Return the configuration defining the experiment."""

    system_instruction_hash = hashlib.sha256(
        SYSTEM_INSTRUCTION.encode("utf-8")
    ).hexdigest()

    return {
        "campaign_id": CAMPAIGN_ID,
        "campaign_version": CAMPAIGN_VERSION,
        "models": list(MODELS),
        "test_cases": [
            {
                "name": test["name"],
                "prompt": test["prompt"],
            }
            for test in TEST_CASES
        ],
        "system_instruction_sha256": system_instruction_hash,
        "generation_options": dict(GENERATION_OPTIONS),
    }


def get_experiment_fingerprint() -> str:
    """Return SHA-256 fingerprint of experiment configuration."""
    configuration = get_experiment_configuration()
    return sha256_json(configuration)


def main() -> None:
    fingerprint = get_experiment_fingerprint()

    print("EXPERIMENT CONFIGURATION FINGERPRINT")
    print("=" * 50)
    print(f"Campaign: {CAMPAIGN_ID}")
    print(f"Version: {CAMPAIGN_VERSION}")
    print(f"SHA-256: {fingerprint}")


if __name__ == "__main__":
    main()
