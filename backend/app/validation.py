"""Pure validation for the required schedule fields."""

from datetime import datetime


REQUIRED_FIELDS = ("artist", "title", "date", "time", "category")


def validate_schedule(schedule: dict) -> bool:
    """Return whether a schedule has valid required fields and date/time values."""
    if any(not isinstance(schedule.get(field), str) or not schedule[field].strip() for field in REQUIRED_FIELDS):
        return False

    try:
        datetime.strptime(schedule["date"], "%Y-%m-%d")
        datetime.strptime(schedule["time"], "%H:%M")
    except ValueError:
        return False

    return True
