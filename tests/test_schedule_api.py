from datetime import datetime
from zoneinfo import ZoneInfo

from fastapi.testclient import TestClient

from backend.app.api.schedules import create_app


KST = ZoneInfo("Asia/Seoul")


def test_extract_endpoint_returns_confirmation_ready_schedules_without_saving():
    client = TestClient(create_app())

    response = client.post(
        "/api/schedules/extract",
        json={
            "announcement": "PLAVE 컴백은 2026년 12월 24일 오후 8시에 공개됩니다.",
            "source_url": "https://example.test/announcement",
        },
    )

    assert response.status_code == 200
    body = response.json()
    assert body["requires_confirmation"] is True
    assert body["saved"] is False
    assert body["schedules"][0]["artist"] == "PLAVE"
    assert body["schedules"][0]["date"] == "2026-12-24"
    assert body["schedules"][0]["time"] == "20:00"
    assert body["schedules"][0]["timezone"] == "Asia/Seoul"


def test_extract_endpoint_rejects_missing_announcement():
    client = TestClient(create_app())

    response = client.post("/api/schedules/extract", json={})

    assert response.status_code == 422


def test_health_endpoint_reports_service_status_and_version():
    client = TestClient(create_app())

    response = client.get("/health")

    assert response.status_code == 200
    assert response.json()["status"] == "ok"
    assert response.json()["version"]
