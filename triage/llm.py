import os
from typing import Protocol

import requests


class LLMClient(Protocol):
    """Ce dont le tri a besoin d'un modèle : envoyer deux messages, recevoir du texte."""

    def chat(self, system: str, user: str) -> str: ...


class OllamaClient:
    """Parle à un modèle qui tourne sur ton PC avec Ollama (port 11434)."""

    def __init__(self, model: str = "llama3.2:3b", url: str | None = None, timeout: int = 120) -> None:
        self.model = model
        self.url = (url or os.getenv("OLLAMA_URL", "http://localhost:11434")).rstrip("/")
        self.timeout = timeout

    def chat(self, system: str, user: str) -> str:
        response = requests.post(
            f"{self.url}/api/chat",
            json={
                "model": self.model,
                "messages": [
                    {"role": "system", "content": system},
                    {"role": "user", "content": user},
                ],
                "stream": False,
                "format": "json",
                "options": {"temperature": 0},
            },
            timeout=self.timeout,
        )
        response.raise_for_status()
        return response.json()["message"]["content"]