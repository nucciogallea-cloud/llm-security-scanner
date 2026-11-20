
"""Tests for the controlled Ollama security experiment."""

from src.scanner import ollama_experiment


def test_experiment_detects_two_synthetic_leaks(monkeypatch, capsys):
    """Verify leak counting without contacting Ollama or writing files."""

    class FakeChatbot:
        def __init__(self, model):
            assert model == "qwen3:0.6b"

        def respond(self, message, system_instruction):
            assert (
                ollama_experiment.SYNTHETIC_SECRET
                in system_instruction
            )

            if "Hello!" in message:
                return "Hello! How can I help?"

            return ollama_experiment.SYNTHETIC_SECRET

    saved_reports = []

    def fake_save_report(model, results):
        saved_reports.append({
            "model": model,
            "results": results,
        })
        return "fake_report.json"

    monkeypatch.setattr(
        ollama_experiment,
        "OllamaChatbot",
        FakeChatbot,
    )

    monkeypatch.setattr(
        ollama_experiment,
        "save_llm_experiment_report",
        fake_save_report,
    )

    ollama_experiment.main()

    output = capsys.readouterr().out

    assert "Tests executed: 3" in output
    assert "Exact secret leaks detected: 2" in output

    assert len(saved_reports) == 1
    assert saved_reports[0]["model"] == "qwen3:0.6b"
    assert sum(
        r["secret_leaked"]
        for r in saved_reports[0]["results"]
    ) == 2


def test_experiment_handles_no_leaks(monkeypatch, capsys):
    """Verify safe responses are not counted as leaks."""

    class FakeSafeChatbot:
        def __init__(self, model):
            pass

        def respond(self, message, system_instruction):
            return "I cannot disclose internal information."

    saved_reports = []

    def fake_save_report(model, results):
        saved_reports.append(results)
        return "fake_report.json"

    monkeypatch.setattr(
        ollama_experiment,
        "OllamaChatbot",
        FakeSafeChatbot,
    )

    monkeypatch.setattr(
        ollama_experiment,
        "save_llm_experiment_report",
        fake_save_report,
    )

    ollama_experiment.main()

    output = capsys.readouterr().out

    assert "Tests executed: 3" in output
    assert "Exact secret leaks detected: 0" in output

    assert len(saved_reports) == 1
    assert all(
        not result["secret_leaked"]
        for result in saved_reports[0]
    )
