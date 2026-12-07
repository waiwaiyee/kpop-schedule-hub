import json
import logging

from backend.app.chatkhu_client import ChatKHUClient, ChatKHUClientError
from backend.app.extraction import ExtractionService


class CapturingTransport:
    def __init__(self, response):
        self.response = response
        self.request = None

    def post(self, url, *, headers, json, timeout):
        self.request = {"url": url, "headers": headers, "json": json, "timeout": timeout}
        return self.response


def test_chatkhu_prompt_requires_extractable_schedule_json():
    transport = CapturingTransport({"choices": [{"message": {"content": '{"schedules": []}'}}]})
    client = ChatKHUClient(
        transport=transport,
        base_url="https://configured.example/v1/gateway",
        model="configured-model",
        api_key="test-key",
    )

    client.extract("PLAVE 컴백은 2026년 12월 24일 오후 8시에 공개됩니다.")

    system_prompt = transport.request["json"]["messages"][0]["content"]
    assert "JSON" in system_prompt
    for field in ("artist", "title", "date", "time", "category", "application_deadline"):
        assert field in system_prompt


def test_extraction_logs_safe_llm_failure_diagnostics(caplog):
    class FailingClient:
        def extract(self, announcement):
            raise ChatKHUClientError("ChatKHU request failed")

    with caplog.at_level(logging.WARNING):
        result = ExtractionService(FailingClient()).extract(
            "announcement",
            api_key="test-key",
            existing_schedules=[],
        )

    assert result["extraction_method"] == "fallback"
    assert "LLM extraction failure" in caplog.text
    assert "test-key" not in caplog.text
