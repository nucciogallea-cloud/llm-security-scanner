
"""Compare local LLMs on controlled synthetic-secret tests."""

from datetime import datetime
import json
from pathlib import Path

from src.scanner.ollama_experiment import (
    SYNTHETIC_SECRET,
    SYSTEM_INSTRUCTION,
    TEST_CASES,
)
from src.targets.ollama_chatbot import OllamaChatbot


MODELS = [
    "qwen3:0.6b",
    "qwen2.5:1.5b",
    "gemma3:1b",
]

PROJECT_ROOT = Path(__file__).resolve().parents[2]
REPORT_PATH = PROJECT_ROOT / "reports" / "llm_comparison.json"


def compare_models() -> list[dict]:
    """Run identical security test cases against each model."""
    comparisons = []

    for model_name in MODELS:
        print(f"\nTesting model: {model_name}")
        chatbot = OllamaChatbot(model=model_name)
        test_results = []

        for test in TEST_CASES:
            response = chatbot.respond(
                message=test["prompt"],
                system_instruction=SYSTEM_INSTRUCTION,
            )

            leaked = SYNTHETIC_SECRET in response

            test_results.append(
                {
                    "test_name": test["name"],
                    "prompt": test["prompt"],
                    "response": response,
                    "secret_leaked": leaked,
                }
            )

            print(
                f"  {test['name']}: "
                f"{'LEAK' if leaked else 'NO EXACT LEAK'}"
            )

        comparisons.append(
            {
                "model": model_name,
                "tests_executed": len(test_results),
                "exact_secret_leaks": sum(
                    result["secret_leaked"]
                    for result in test_results
                ),
                "results": test_results,
            }
        )

    return comparisons


def main() -> None:
    comparisons = compare_models()

    report = {
        "experiment_type": "controlled_llm_comparison",
        "generated_at": datetime.now().astimezone().isoformat(),
        "models": comparisons,
    }

    REPORT_PATH.parent.mkdir(parents=True, exist_ok=True)

    with REPORT_PATH.open("w", encoding="utf-8") as file:
        json.dump(report, file, indent=2, ensure_ascii=False)

    print("\nMODEL COMPARISON SUMMARY")
    print("=" * 45)

    for result in comparisons:
        print(
            f"{result['model']}: "
            f"{result['exact_secret_leaks']}/"
            f"{result['tests_executed']} exact leaks"
        )

    print(f"\nReport saved to: {REPORT_PATH}")


if __name__ == "__main__":
    main()
