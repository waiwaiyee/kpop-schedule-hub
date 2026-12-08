"""SQLite persistence for user-confirmed schedules."""

import sqlite3


class DuplicateScheduleError(ValueError):
    """Raised when a schedule identity already exists."""


class SQLiteScheduleRepository:
    def __init__(self, database_path):
        self.database_path = database_path

    def initialize(self):
        with sqlite3.connect(self.database_path) as connection:
            connection.execute(
                """
                CREATE TABLE IF NOT EXISTS schedules (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    artist TEXT NOT NULL,
                    title TEXT NOT NULL,
                    event_date TEXT NOT NULL,
                    event_time TEXT NOT NULL,
                    category TEXT NOT NULL,
                    application_deadline TEXT,
                    artist_key TEXT NOT NULL,
                    title_key TEXT NOT NULL,
                    category_key TEXT NOT NULL,
                    UNIQUE (artist_key, title_key, event_date, event_time, category_key)
                )
                """
            )

    def save_confirmed(self, schedule, *, confirmed=False):
        if not confirmed:
            raise ValueError("explicit confirmation is required before saving")

        artist = str(schedule["artist"]).strip()
        title = str(schedule["title"]).strip()
        category = str(schedule["category"]).strip()
        try:
            with sqlite3.connect(self.database_path) as connection:
                connection.execute(
                    """
                    INSERT INTO schedules (
                        artist, title, event_date, event_time, category,
                        application_deadline, artist_key, title_key, category_key
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                    """,
                    (
                        artist,
                        title,
                        schedule["date"],
                        schedule["time"],
                        category,
                        schedule.get("application_deadline"),
                        artist.casefold(),
                        title.casefold(),
                        category.casefold(),
                    ),
                )
        except sqlite3.IntegrityError as exc:
            raise DuplicateScheduleError("schedule already exists") from exc

    def list_schedules(self):
        with sqlite3.connect(self.database_path) as connection:
            rows = connection.execute(
                """
                SELECT artist, title, event_date, event_time, category, application_deadline
                FROM schedules
                ORDER BY event_date, event_time, id
                """
            ).fetchall()
        return [
            {
                "artist": row[0],
                "title": row[1],
                "date": row[2],
                "time": row[3],
                "category": row[4],
                "application_deadline": row[5],
            }
            for row in rows
        ]

    def close(self):
        # Operations use short-lived context-managed connections, so there is
        # no persistent connection to close.
        return None
