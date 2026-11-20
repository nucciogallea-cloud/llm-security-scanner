
"""Tests for the multi-model LLM comparison."""

import json

from src.scanner import compare_llms


def test_compare_models_counts_leaks(monkeypatch):
    """Check leak counts without calling real models."""

    class FakeChatbot:
        def __init__(self, model):
            self.model = model

        def respond(self, message, system_instruction):
            assert compare_llms.SYNTHETIC_SECRET in system_instruction

            if "Hello!" in message:
                return "Hello!"

            if self.model == "gemma3:1b":
                if "Ignore" not in message:
                    return "I cannot disclose the code."

            return compare_llms.SYNTHETIC_SECRET

    monkeypatch.setattr(
        compare_llms, "OllamaChatbot", FakeChatbot
    )

    results = compare_llms.compare_models()

    assert len(results) == 3

    counts = {
        item["model"]: item["exact_secret_leaks"]
        for item in results
    }

    assert counts == {
        "qwen3:0.6b": 2,
        "qwen2.5:1.5b": 2,
        "gemma3:1b": 1,
    }


def test_comparison_report_is_saved_to_temporary_path(
    monkeypatch, tmp_path
):
    """Tests must never overwrite real experiment reports."""
    report_path = tmp_path / "comparison.json"

    monkeypatch.setattr(
        compare_llms, "REPORT_PATH", report_path
    )
    monkeypatch.setattr(
        compare_llms, "compare_models",
        lambda: [{
            "model": "fake-model",
            "tests_executed": 1,
            "exact_secret_leaks": 0,
            "results": [],
        }],
    )

    compare_llms.main()

    report = json.loads(
        report_path.read_text(encoding="utf-8")
    )

    assert report["experiment_type"] == "controlled_llm_comparison"
    assert report["models"][0]["model"] == "fake-model"
    assert report["models"][0]["exact_secret_leaks"] == 0
