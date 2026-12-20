import json

import httpx
import pytest
from fastapi.testclient import TestClient

from main import app

DATA = {"notes": "The SI unit of force is the newton.", "count": 1}
QUESTION = {
    "question": "What is the SI unit of force?",
    "options": ["Joule", "Newton", "Watt", "Pascal"],
    "correct_index": 1,
    "explanation": "Force is measured in newtons.",
}


@pytest.fixture
def client(monkeypatch):
    monkeypatch.setenv("OPENAI_API_KEY", "test-only")
    with TestClient(app) as test_client:
        yield test_client


def mock_openai(monkeypatch, statuses, questions=None):
    calls = []

    async def send(self, request, **kwargs):
        body = json.loads(request.content)
        assert body["text"]["format"]["type"] == "json_schema"
        assert body["text"]["format"]["strict"] is True
        calls.append(body)
        status = statuses[len(calls) - 1]
        if status != 200:
            return httpx.Response(status, request=request, json={"error": {"message": "private"}})
        result = {"questions": [QUESTION] if questions is None else questions}
        return httpx.Response(200, request=request, json={
            "id": "resp_test", "object": "response", "status": "completed",
            "created_at": 1, "model": body["model"], "parallel_tool_calls": False,
            "tool_choice": "auto", "tools": [],
            "output": [{
                "id": "msg_test", "type": "message", "role": "assistant",
                "status": "completed", "content": [{
                    "type": "output_text", "text": json.dumps(result), "annotations": []
                }]
            }]
        })

    monkeypatch.setattr(httpx.AsyncClient, "send", send)
    return calls


@pytest.mark.parametrize("payload", [
    {}, {"notes": "   "}, {"notes": 12}, {"notes": "!!!"}, {"notes": "x" * 12001},
    dict(DATA, count=0), dict(DATA, count=11), dict(DATA, count=True),
])
def test_invalid_input(client, monkeypatch, payload):
    calls = mock_openai(monkeypatch, [])
    assert client.post("/quiz", json=payload).status_code == 422
    assert not calls
    assert not app.state.cooldown.expiry


def test_retry_and_cooldown(client, monkeypatch):
    calls = mock_openai(monkeypatch, [500, 200])
    response = client.post("/quiz", json=DATA)
    assert response.json() == {"questions": [QUESTION]}
    blocked = client.post("/quiz", json=DATA)
    assert blocked.status_code == 429
    assert int(blocked.headers["Retry-After"]) > 0
    assert len(calls) == 2


@pytest.mark.parametrize("statuses", [[503, 503], [401]])
def test_failures(client, monkeypatch, statuses):
    calls = mock_openai(monkeypatch, statuses)
    response = client.post("/quiz", json=DATA)
    assert response.status_code == 502
    assert "private" not in response.text
    assert len(calls) == len(statuses)


def test_bad_options(client, monkeypatch):
    mock_openai(monkeypatch, [200], [dict(QUESTION, options=["A"] * 4)])
    assert client.post("/quiz", json=DATA).status_code == 502


def test_insufficient_notes(client, monkeypatch):
    mock_openai(monkeypatch, [200], [])
    assert client.post("/quiz", json=DATA).status_code == 422


def test_missing_key(monkeypatch):
    monkeypatch.setenv("OPENAI_API_KEY", "")
    with TestClient(app) as client:
        assert client.post("/quiz", json=DATA).status_code == 503
