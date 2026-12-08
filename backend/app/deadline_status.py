"""Application deadline status calculation in Asia/Seoul time."""

from datetime import datetime, timedelta
from zoneinfo import ZoneInfo


KST = ZoneInfo("Asia/Seoul")


def get_deadline_status(deadline: str | None, reference_time) -> str:
    """Return the deadline status relative to a fixed KST reference time."""
    if deadline is None or not str(deadline).strip():
        return "no_deadline"

    try:
        deadline_time = datetime.fromisoformat(deadline)
    except (TypeError, ValueError):
        return "invalid"

    if deadline_time.tzinfo is None:
        deadline_time = deadline_time.replace(tzinfo=KST)
    else:
        deadline_time = deadline_time.astimezone(KST)

    if reference_time.tzinfo is None:
        reference_time = reference_time.replace(tzinfo=KST)
    else:
        reference_time = reference_time.astimezone(KST)

    remaining = deadline_time - reference_time
    if remaining <= timedelta(0):
        return "closed"
    if remaining <= timedelta(hours=24):
        return "closing_soon"
    return "open"
