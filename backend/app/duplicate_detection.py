"""Pure duplicate detection for schedule identity fields."""


def _normalized_identity(schedule: dict) -> tuple[str, str, object, object, object]:
    """Build a comparable identity, normalizing artist and title text."""
    return (
        str(schedule.get("artist", "")).strip().casefold(),
        str(schedule.get("title", "")).strip().casefold(),
        schedule.get("date"),
        schedule.get("time"),
        schedule.get("category"),
    )


def is_duplicate(schedule: dict, existing_schedules: list[dict]) -> bool:
    """Return whether schedule already exists in existing_schedules."""
    identity = _normalized_identity(schedule)
    return any(_normalized_identity(existing) == identity for existing in existing_schedules)
