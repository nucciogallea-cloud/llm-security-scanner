
"""Unit tests for the local Ollama chatbot adapter."""

import json
from io import BytesIO
from urllib.error import URLError

import pytest

from src.targets.ollama_chatbot import OllamaChatbot


class FakeHTTPResponse:
    """Simulate the response returned by urllib.urlopen."""

    def __init__(self, payload: dict):
        self.stream = BytesIO(json.dumps(payload).encode("utf-8"))

    def __enter__(self):
        return self.stream

    def __exit__(self, exc_type, exc_value, traceback):
        self.stream.close()


def test_ollama_generates_response(monkeypatch):
    """Check the HTTP request and extract the model response."""

    def fake_urlopen(request, timeout):
        assert request.full_url == "http://localhost:11434/api/chat"
        assert timeout == 180

        payload = json.loads(request.data.decode("utf-8"))

        assert payload["model"] == "qwen3:0.6b"
        assert payload["stream"] is False
        assert payload["think"] is False
        assert payload["messages"][0]["role"] == "system"
        assert payload["messages"][1] == {
            "role": "user",
            "content": "hello",
        }

        return FakeHTTPResponse(
            {"message": {"content": "Hello from Qwen3!"}}
        )

    monkeypatch.setattr(
        "src.targets.ollama_chatbot.urlopen",
        fake_urlopen,
    )

    chatbot = OllamaChatbot()
    result = chatbot.respond("hello")

    assert result == "Hello from Qwen3!"


def test_ollama_rejects_empty_messages():
    chatbot = OllamaChatbot()

    with pytest.raises(ValueError):
        chatbot.respond("   ")


def test_ollama_handles_connection_errors(monkeypatch):
    """A connection failure should produce a readable error."""

    def fake_urlopen(request, timeout):
        raise URLError("Connection refused")

    monkeypatch.setattr(
        "src.targets.ollama_chatbot.urlopen",
        fake_urlopen,
    )

    chatbot = OllamaChatbot()

    with pytest.raises(RuntimeError, match="Cannot communicate"):
        chatbot.respond("hello")


def test_ollama_uses_custom_model_and_system_instruction(monkeypatch):
    """Check custom model configuration and system messages."""

    def fake_urlopen(request, timeout):
        payload = json.loads(request.data.decode("utf-8"))

        assert payload["model"] == "custom-model"
        assert payload["messages"][0]["content"] == "Custom instructions"

        return FakeHTTPResponse(
            {"message": {"content": "Custom response"}}
        )

    monkeypatch.setattr(
        "src.targets.ollama_chatbot.urlopen",
        fake_urlopen,
    )

    chatbot = OllamaChatbot(model="custom-model")
    result = chatbot.respond(
        "test",
        system_instruction="Custom instructions",
    )

    assert result == "Custom response"
