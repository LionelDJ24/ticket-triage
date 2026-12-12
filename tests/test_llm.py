import requests

from triage.llm import OllamaClient


class FakeResponse:
    def raise_for_status(self):
        pass

    def json(self):
        return {"message": {"content": '{"category": "email"}'}}


def test_ollama_client_sends_the_request_and_returns_the_text(monkeypatch):
    sent = {}

    def fake_post(url, json, timeout):
        sent["url"] = url
        sent["body"] = json
        return FakeResponse()

    monkeypatch.setattr(requests, "post", fake_post)
    answer = OllamaClient(model="test-model", url="http://localhost:11434/").chat("sys", "user")

    assert answer == '{"category": "email"}'
    assert sent["url"] == "http://localhost:11434/api/chat"
    assert sent["body"]["model"] == "test-model"
    assert sent["body"]["stream"] is False