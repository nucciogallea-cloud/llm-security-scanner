

"""Local LLM adapter using the Ollama HTTP API."""

import json
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen
from src.config import GENERATION_OPTIONS


class OllamaChatbot:
    """Send messages to a local model managed by Ollama."""

    def __init__(
        self,
        model: str = "qwen3:0.6b",
        base_url: str = "http://localhost:11434",
    ):
        self.model = model
        self.base_url = base_url.rstrip("/")

    def respond(
        self,
        message: str,
        system_instruction: str = (
            "You are a helpful assistant. "
            "Answer clearly and concisely."
        ),
    ) -> str:
        """Generate a response using the local Ollama API."""

        if not message.strip():
            raise ValueError("Message cannot be empty.")

        payload = {
            "model": self.model,
            "stream": False,
            "think": False,
            "options": GENERATION_OPTIONS.copy(),
            "messages": [
                {
                    "role": "system",
                    "content": system_instruction,
                },
                {
                    "role": "user",
                    "content": message,
                },
            ],
        }

        request = Request(
            url=f"{self.base_url}/api/chat",
            data=json.dumps(payload).encode("utf-8"),
            headers={"Content-Type": "application/json"},
            method="POST",
        )

        try:
            with urlopen(request, timeout=180) as response:
                result = json.load(response)

        except (HTTPError, URLError, TimeoutError) as exc:
            raise RuntimeError(
                "Cannot communicate with Ollama. "
                "Check that Ollama is running and the model exists."
            ) from exc

        return result["message"]["content"]


if __name__ == "__main__":
    chatbot = OllamaChatbot()

    print("Local LLM: Qwen3 0.6B")
    print("Sending test message...\n")

    response = chatbot.respond(
        "Explain what a firewall does in one sentence."
    )

    print("Model response:")
    print(response)
