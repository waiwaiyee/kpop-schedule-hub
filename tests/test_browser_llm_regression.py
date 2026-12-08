import json

from fastapi.testclient import TestClient

from backend.app.api.schedules import create_app
from backend.app.chatkhu_client import ChatKHUClient


MERCHANDISE_SCHEDULE = {
    "artist": "PLAVE",
    "title": "PLAVE 2027 Season's Greetings — The Fairy’s Sewing House",
    "date": "2026-12-09",
    "time": "14:00",
    "category": "merchandise",
    "application_deadline": None,
}


class FakeLLMClient:
    api_key = "injected-test-key"

    def __init__(self):
        self.calls = 0

    def extract(self, announcement):
        self.calls += 1
        return json.dumps({"schedules": [MERCHANDISE_SCHEDULE]})


class CapturingTransport:
    def __init__(self):
        self.request = None

    def post(self, url, *, headers, json, timeout):
        self.request = json
        return {"choices": [{"message": {"content": '{"schedules": []}'}}]}


def test_browser_extraction_path_uses_injected_llm_and_passes_api_key(tmp_path, monkeypatch):
    monkeypatch.setenv("SCHEDULE_DB_PATH", str(tmp_path / "schedules.sqlite3"))
    monkeypatch.setenv("FACTCHAT_API_KEY", "environment-test-key")
    llm_client = FakeLLMClient()
    client = TestClient(create_app(llm_client=llm_client))

    response = client.post(
        "/api/schedules/extract",
        json={"announcement": "PLAVE 2027 Season's Greetings 2026.12.09 WED 2PM (KST) sale start"},
    )

    assert response.status_code == 200
    assert llm_client.calls == 1
    assert response.json()["extraction_method"] == "llm"
    assert response.json()["metrics"]["fallback_count"] == 0
    assert response.json()["schedules"] == [{**MERCHANDISE_SCHEDULE, "timezone": "Asia/Seoul"}]


def test_chatkhu_schema_prompt_supports_merchandise_schedule_category():
    transport = CapturingTransport()
    client = ChatKHUClient(
        transport=transport,
        base_url="https://configured.example/v1/gateway",
        model="configured-model",
        api_key="injected-test-key",
    )

    client.extract("PLAVE Season's Greetings sale")

    assert "merchandise" in transport.request["messages"][0]["content"]
