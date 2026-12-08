import json
from datetime import datetime
from zoneinfo import ZoneInfo

import pytest

from backend.app.extraction import ExtractionService


KST = ZoneInfo("Asia/Seoul")
REFERENCE_TIME = datetime(2026, 12, 7, 12, 0, tzinfo=KST)


VALID_SCHEDULE = {
    "artist": "PLAVE",
    "title": "Winter Comeback",
    "date": "2026-12-24",
    "time": "20:00",
    "category": "comeback",
    "application_deadline": "2026-12-23T20:00:00+09:00",
}


class FakeLLMClient:
    def __init__(self, responses):
        self.responses = list(responses)
        self.calls = 0

    def extract(self, announcement):
        self.calls += 1
        response = self.responses.pop(0)
        if isinstance(response, Exception):
            raise response
        return response


class FakeFallbackParser:
    def __init__(self, result):
        self.result = result
        self.calls = 0

    def parse(self, announcement):
        self.calls += 1
        return self.result


def llm_json(*schedules):
    return json.dumps({"schedules": list(schedules)})


def extract(service, announcement="announcement"):
    return service.extract(
        announcement,
        api_key="provided-test-key",
        reference_time=REFERENCE_TIME,
        existing_schedules=[],
    )


def test_valid_json_with_valid_schedule_is_returned_for_confirmation():
    client = FakeLLMClient([llm_json(VALID_SCHEDULE)])
    service = ExtractionService(client)

    result = extract(service)

    assert result["schedules"] == [VALID_SCHEDULE]
    assert result["requires_confirmation"] is True


def test_invalid_json_triggers_exactly_one_retry():
    client = FakeLLMClient(["not json", llm_json(VALID_SCHEDULE)])
    service = ExtractionService(client)

    result = extract(service)

    assert result["schedules"] == [VALID_SCHEDULE]
    assert client.calls == 2


def test_two_invalid_json_responses_trigger_rule_based_fallback():
    client = FakeLLMClient(["not json", "still not json"])
    fallback = FakeFallbackParser([VALID_SCHEDULE])
    service = ExtractionService(client, fallback)

    result = extract(service)

    assert result["schedules"] == [VALID_SCHEDULE]
    assert result["extraction_method"] == "fallback"
    assert fallback.calls == 1


def test_invalid_schedule_items_are_discarded_and_counted():
    invalid_schedule = {"artist": "PLAVE", "title": "Missing date"}
    client = FakeLLMClient([llm_json(VALID_SCHEDULE, invalid_schedule)])
    service = ExtractionService(client)

    result = extract(service)

    assert result["schedules"] == [VALID_SCHEDULE]
    assert result["discarded_items"] == 1


def test_missing_api_key_uses_fallback_without_calling_network():
    client = FakeLLMClient([llm_json(VALID_SCHEDULE)])
    fallback = FakeFallbackParser([VALID_SCHEDULE])
    service = ExtractionService(client, fallback)

    result = service.extract(
        "announcement",
        api_key=None,
        reference_time=REFERENCE_TIME,
        existing_schedules=[],
    )

    assert result["extraction_method"] == "fallback"
    assert client.calls == 0
    assert fallback.calls == 1


@pytest.mark.parametrize("failure", [TimeoutError("timeout"), RuntimeError("API failure")])
def test_api_failure_uses_fallback(failure):
    client = FakeLLMClient([failure])
    fallback = FakeFallbackParser([VALID_SCHEDULE])
    service = ExtractionService(client, fallback)

    result = extract(service)

    assert result["extraction_method"] == "fallback"
    assert result["schedules"] == [VALID_SCHEDULE]


def test_korean_announcement_with_explicit_date_and_time_uses_deterministic_fallback():
    announcement = "PLAVE 컴백은 2026년 12월 24일 오후 8시에 공개됩니다."
    parsed_schedule = {
        **VALID_SCHEDULE,
        "application_deadline": None,
    }
    client = FakeLLMClient([TimeoutError("API unavailable")])
    fallback = FakeFallbackParser([parsed_schedule])
    service = ExtractionService(client, fallback)

    result = extract(service, announcement)

    assert result["schedules"] == [parsed_schedule]
    assert result["extraction_method"] == "fallback"


def test_incomplete_announcement_returns_manual_entry_warning():
    client = FakeLLMClient(["not json", "still not json"])
    fallback = FakeFallbackParser([])
    service = ExtractionService(client, fallback)

    result = extract(service, "컴백 예정")

    assert result["schedules"] == []
    assert result["manual_entry_required"] is True
    assert result["warnings"]


def test_deadline_after_event_start_is_rejected():
    invalid_schedule = {
        **VALID_SCHEDULE,
        "application_deadline": "2026-12-24T21:00:00+09:00",
    }
    client = FakeLLMClient([llm_json(invalid_schedule)])
    service = ExtractionService(client)

    result = extract(service)

    assert result["schedules"] == []
    assert result["discarded_items"] == 1


def test_llm_failures_discarded_items_and_fallback_counts_are_recorded():
    invalid_schedule = {"artist": "PLAVE"}
    client = FakeLLMClient([llm_json(VALID_SCHEDULE, invalid_schedule)])
    service = ExtractionService(client)

    result = extract(service)

    assert result["metrics"] == {
        "llm_calls": 1,
        "llm_failures": 0,
        "discarded_items": 1,
        "fallback_count": 0,
    }
