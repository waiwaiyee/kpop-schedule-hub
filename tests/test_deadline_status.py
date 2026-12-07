from datetime import datetime, timedelta
from zoneinfo import ZoneInfo

from backend.app.deadline_status import get_deadline_status


KST = ZoneInfo("Asia/Seoul")
REFERENCE_TIME = datetime(2026, 12, 7, 12, 0, tzinfo=KST)


def deadline_at(**delta):
    return (REFERENCE_TIME + timedelta(**delta)).isoformat()


def test_missing_application_deadline_returns_no_deadline():
    assert get_deadline_status(None, REFERENCE_TIME) == "no_deadline"


def test_past_deadline_returns_closed():
    assert get_deadline_status(deadline_at(hours=-1), REFERENCE_TIME) == "closed"


def test_deadline_equal_to_reference_time_returns_closed():
    assert get_deadline_status(REFERENCE_TIME.isoformat(), REFERENCE_TIME) == "closed"


def test_deadline_within_next_24_hours_returns_closing_soon():
    assert get_deadline_status(deadline_at(hours=23), REFERENCE_TIME) == "closing_soon"


def test_deadline_exactly_24_hours_away_returns_closing_soon():
    assert get_deadline_status(deadline_at(hours=24), REFERENCE_TIME) == "closing_soon"


def test_deadline_more_than_24_hours_away_returns_open():
    assert get_deadline_status(deadline_at(hours=24, minutes=1), REFERENCE_TIME) == "open"


def test_invalid_deadline_format_returns_invalid():
    assert get_deadline_status("not-a-valid-deadline", REFERENCE_TIME) == "invalid"
