"""SQLite schedule repository interface.

Persistence implementation is intentionally absent during the RED phase.
"""


class DuplicateScheduleError(ValueError):
    """Raised when a schedule identity already exists."""


class SQLiteScheduleRepository:
    def __init__(self, database_path):
        self.database_path = database_path

    def initialize(self):
        raise NotImplementedError("SQLite repository is not implemented yet")

    def save_confirmed(self, schedule, *, confirmed=False):
        raise NotImplementedError("SQLite repository is not implemented yet")

    def list_schedules(self):
        raise NotImplementedError("SQLite repository is not implemented yet")

    def close(self):
        raise NotImplementedError("SQLite repository is not implemented yet")
