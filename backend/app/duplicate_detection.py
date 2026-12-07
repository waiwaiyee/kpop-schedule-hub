"""Duplicate schedule detection interface.

The implementation is intentionally absent during the RED phase.
"""


def is_duplicate(schedule: dict, existing_schedules: list[dict]) -> bool:
    """Return whether schedule already exists in existing_schedules."""
    raise NotImplementedError("duplicate schedule detection is not implemented yet")
