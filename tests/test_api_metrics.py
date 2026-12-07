from fastapi.testclient import TestClient

from backend.app.api.schedules import create_app


METRICS_PER_EXTRACTION = {
    "llm_calls": 1,
    "llm_failures": 0,
    "discarded_items": 2,
    "fallback_count": 1,
}


class FakeExtractionService:
    def extract(self, announcement, *, api_key=None, existing_schedules=None):
        return {
            "schedules": [],
            "requires_confirmation": False,
            "manual_entry_required": True,
            "warnings": ["manual entry required"],
            "extraction_method": "fallback",
            "discarded_items": METRICS_PER_EXTRACTION["discarded_items"],
            "metrics": dict(METRICS_PER_EXTRACTION),
        }


def make_client(tmp_path, monkeypatch):
    monkeypatch.setenv("SCHEDULE_DB_PATH", str(tmp_path / "schedules.sqlite3"))
    return TestClient(create_app(extraction_service=FakeExtractionService()))


def test_metrics_are_zero_when_application_starts(tmp_path, monkeypatch):
    client = make_client(tmp_path, monkeypatch)

    response = client.get("/api/metrics")

    assert response.status_code == 200
    assert response.json() == {
        "llm_calls": 0,
        "llm_failures": 0,
        "discarded_items": 0,
        "fallback_count": 0,
    }


def test_metrics_update_after_extraction_without_exposing_request_data(tmp_path, monkeypatch):
    client = make_client(tmp_path, monkeypatch)
    announcement = "synthetic announcement that must not appear in metrics"

    extraction = client.post("/api/schedules/extract", json={"announcement": announcement})
    metrics = client.get("/api/metrics")

    assert extraction.status_code == 200
    assert metrics.json() == METRICS_PER_EXTRACTION
    assert announcement not in metrics.text
    assert "Authorization" not in metrics.text
    assert "FACTCHAT_API_KEY" not in metrics.text


def test_metrics_accumulate_across_repeated_extraction_requests(tmp_path, monkeypatch):
    client = make_client(tmp_path, monkeypatch)

    client.post("/api/schedules/extract", json={"announcement": "first"})
    client.post("/api/schedules/extract", json={"announcement": "second"})

    assert client.get("/api/metrics").json() == {
        "llm_calls": 2,
        "llm_failures": 0,
        "discarded_items": 4,
        "fallback_count": 2,
    }


def test_metrics_reset_when_application_is_recreated(tmp_path, monkeypatch):
    first_client = make_client(tmp_path, monkeypatch)
    first_client.post("/api/schedules/extract", json={"announcement": "one"})
    assert first_client.get("/api/metrics").json() == METRICS_PER_EXTRACTION

    second_client = make_client(tmp_path, monkeypatch)

    assert second_client.get("/api/metrics").json() == {
        "llm_calls": 0,
        "llm_failures": 0,
        "discarded_items": 0,
        "fallback_count": 0,
    }
