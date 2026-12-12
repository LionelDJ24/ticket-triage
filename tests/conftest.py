import json

import pytest


class FakeLLM:
    """Returns a prepared answer: no model, no network."""

    def __init__(self, answer: str) -> None:
        self.answer = answer
        self.calls = 0

    def chat(self, system: str, user: str) -> str:
        self.calls += 1
        return self.answer


def make_answer(category="network", priority="high", summary="Wi-Fi is down.") -> str:
    return json.dumps({"category": category, "priority": priority, "summary": summary})


@pytest.fixture
def fake_llm():
    return FakeLLM(make_answer())