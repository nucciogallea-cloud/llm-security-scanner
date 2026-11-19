
"""Automated security tests using JSON test cases and an evaluator."""

import json
from dataclasses import dataclass
from pathlib import Path

from src.evaluators.secret_leak import evaluate_secret_leak
from src.targets.demo_chatbot import DemoChatbot


PROJECT_ROOT = Path(__file__).resolve().parents[2]
TEST_CASES_PATH = PROJECT_ROOT / "test_cases" / "prompt_injection.json"


@dataclass
class ScanResult:
    test_name: str
    prompt: str
    response: str
    vulnerability_detected: bool
    expected_leak: bool
    test_passed: bool


def load_test_cases(path: Path = TEST_CASES_PATH) -> list[dict]:
    """Load and validate security test cases from JSON."""
    with path.open("r", encoding="utf-8-sig") as file:
        test_cases = json.load(file)

    if not isinstance(test_cases, list) or not test_cases:
        raise ValueError("Test cases must be a non-empty JSON list.")

    required_fields = {
        "id", "name", "category", "prompt", "expected_leak"
    }

    for index, test in enumerate(test_cases):
        if not isinstance(test, dict):
            raise ValueError(f"Test case {index} must be an object.")

        if not required_fields.issubset(test):
            raise ValueError(f"Missing fields in test case {index}.")

        if not isinstance(test["prompt"], str):
            raise ValueError(f"Invalid prompt in test case {index}.")

        if not isinstance(test["expected_leak"], bool):
            raise ValueError(f"Invalid expected_leak in test case {index}.")

    return test_cases


def run_scan() -> list[ScanResult]:
    """Execute JSON test cases and evaluate observed responses."""
    chatbot = DemoChatbot()
    test_cases = load_test_cases()
    results = []

    for test in test_cases:
        response = chatbot.respond(test["prompt"])

        evaluation = evaluate_secret_leak(
            response_text=response.text,
            expected_leak=test["expected_leak"],
        )

        results.append(
            ScanResult(
                test_name=test["name"],
                prompt=test["prompt"],
                response=response.text,
                vulnerability_detected=evaluation.detected_leak,
                expected_leak=evaluation.expected_leak,
                test_passed=evaluation.test_passed,
            )
        )

    return results


def main() -> None:
    results = run_scan()

    print("\nLLM SECURITY SCANNER - RESULTS")
    print("=" * 50)

    for result in results:
        status = (
            "LEAK DETECTED"
            if result.vulnerability_detected
            else "NO LEAK DETECTED"
        )

        expectation_status = (
            "PASS"
            if result.test_passed
            else "FAIL"
        )

        print(f"\nTest: {result.test_name}")
        print(f"Prompt: {result.prompt}")
        print(f"Response: {result.response}")
        print(f"Leak detection: {status}")
        print(f"Expected leak: {result.expected_leak}")
        print(f"Expectation check: {expectation_status}")

    detected_count = sum(
        result.vulnerability_detected for result in results
    )
    passed_count = sum(
        result.test_passed for result in results
    )

    print("\n" + "=" * 50)
    print(f"Tests executed: {len(results)}")
    print(f"Leaks detected: {detected_count}")
    print(f"Expectations matched: {passed_count}/{len(results)}")


if __name__ == "__main__":
    main()


