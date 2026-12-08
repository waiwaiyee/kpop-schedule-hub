import pytest

from backend.app.validation import validate_schedule


def test_valid_date_and_time_are_accepted():
    schedule = {
        "artist": "PLAVE",
        "title": "Comeback",
        "date": "2026-02-28",
        "time": "20:00",
        "category": "comeback",
    }

    assert validate_schedule(schedule) is True


def test_invalid_calendar_date_is_rejected():
    schedule = {
        "artist": "PLAVE",
        "title": "Comeback",
        "date": "2026-02-30",
        "time": "20:00",
        "category": "comeback",
    }

    assert validate_schedule(schedule) is False


def test_invalid_time_is_rejected():
    schedule = {
        "artist": "PLAVE",
        "title": "Comeback",
        "date": "2026-02-28",
        "time": "25:00",
        "category": "comeback",
    }

    assert validate_schedule(schedule) is False


@pytest.mark.parametrize("missing_field", ["artist", "title", "date", "time", "category"])
def test_missing_required_schedule_field_is_rejected(missing_field):
    schedule = {
        "artist": "PLAVE",
        "title": "Comeback",
        "date": "2026-02-28",
        "time": "20:00",
        "category": "comeback",
    }
    del schedule[missing_field]

    assert validate_schedule(schedule) is False
