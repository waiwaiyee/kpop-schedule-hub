from fastapi.testclient import TestClient

from backend.app.api.schedules import create_app


def make_schedule(**overrides):
    schedule = {
        "artist": "PLAVE",
        "title": "Winter Comeback",
        "date": "2026-12-24",
        "time": "20:00",
        "category": "comeback",
        "application_deadline": None,
    }
    schedule.update(overrides)
    return schedule


def make_client(tmp_path, monkeypatch):
    monkeypatch.setenv("SCHEDULE_DB_PATH", str(tmp_path / "schedules.sqlite3"))
    return TestClient(create_app())


def test_confirmed_schedule_is_saved_and_retrievable(tmp_path, monkeypatch):
    client = make_client(tmp_path, monkeypatch)

    save_response = client.post(
        "/api/schedules",
        json={**make_schedule(), "confirmed": True},
    )

    assert save_response.status_code == 201
    assert save_response.json()["saved"] is True
    assert client.get("/api/schedules").json() == [make_schedule()]


def test_schedule_save_requires_explicit_confirmation(tmp_path, monkeypatch):
    client = make_client(tmp_path, monkeypatch)

    response = client.post(
        "/api/schedules",
        json={**make_schedule(), "confirmed": False},
    )

    assert response.status_code == 400
    assert client.get("/api/schedules").json() == []


def test_extraction_never_automatically_saves_schedule(tmp_path, monkeypatch):
    client = make_client(tmp_path, monkeypatch)

    extraction = client.post(
        "/api/schedules/extract",
        json={"announcement": "PLAVE 컴백은 2026년 12월 24일 오후 8시에 공개됩니다."},
    )

    assert extraction.status_code == 200
    assert extraction.json()["saved"] is False
    assert client.get("/api/schedules").json() == []


def test_invalid_schedule_is_rejected_before_persistence(tmp_path, monkeypatch):
    client = make_client(tmp_path, monkeypatch)
    invalid_schedule = make_schedule()
    del invalid_schedule["title"]

    response = client.post(
        "/api/schedules",
        json={**invalid_schedule, "confirmed": True},
    )

    assert response.status_code == 422
    assert client.get("/api/schedules").json() == []


def test_duplicate_schedule_returns_conflict(tmp_path, monkeypatch):
    client = make_client(tmp_path, monkeypatch)
    payload = {**make_schedule(), "confirmed": True}
    client.post("/api/schedules", json=payload)

    duplicate = client.post("/api/schedules", json=payload)

    assert duplicate.status_code == 409
    assert client.get("/api/schedules").json() == [make_schedule()]


def test_saved_schedule_survives_application_restart(tmp_path, monkeypatch):
    database_path = tmp_path / "schedules.sqlite3"
    monkeypatch.setenv("SCHEDULE_DB_PATH", str(database_path))

    first_client = TestClient(create_app())
    first_client.post("/api/schedules", json={**make_schedule(), "confirmed": True})
    first_client.close()

    second_client = TestClient(create_app())

    assert second_client.get("/api/schedules").json() == [make_schedule()]
