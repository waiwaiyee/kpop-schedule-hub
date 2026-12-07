import sqlite3

import pytest

from backend.app.repository import DuplicateScheduleError, SQLiteScheduleRepository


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


def test_database_initialization_creates_schedule_table(tmp_path):
    database_path = tmp_path / "schedules.sqlite3"
    repository = SQLiteScheduleRepository(database_path)

    repository.initialize()

    assert database_path.exists()
    with sqlite3.connect(database_path) as connection:
        tables = connection.execute(
            "SELECT name FROM sqlite_master WHERE type = ?", ("table",)
        ).fetchall()
    assert ("schedules",) in tables


def test_confirmed_schedule_can_be_saved_and_retrieved(tmp_path):
    repository = SQLiteScheduleRepository(tmp_path / "schedules.sqlite3")
    repository.initialize()
    schedule = make_schedule()

    repository.save_confirmed(schedule, confirmed=True)

    assert repository.list_schedules() == [schedule]


def test_extracted_schedule_requires_explicit_confirmation_before_save(tmp_path):
    repository = SQLiteScheduleRepository(tmp_path / "schedules.sqlite3")
    repository.initialize()

    with pytest.raises(ValueError):
        repository.save_confirmed(make_schedule(), confirmed=False)

    assert repository.list_schedules() == []


def test_database_level_duplicate_prevention_rejects_same_identity(tmp_path):
    repository = SQLiteScheduleRepository(tmp_path / "schedules.sqlite3")
    repository.initialize()
    schedule = make_schedule()
    repository.save_confirmed(schedule, confirmed=True)

    with pytest.raises(DuplicateScheduleError):
        repository.save_confirmed(make_schedule(), confirmed=True)


def test_schedule_persists_across_repository_reconnections(tmp_path):
    database_path = tmp_path / "schedules.sqlite3"
    first_repository = SQLiteScheduleRepository(database_path)
    first_repository.initialize()
    first_repository.save_confirmed(make_schedule(), confirmed=True)
    first_repository.close()

    second_repository = SQLiteScheduleRepository(database_path)
    second_repository.initialize()

    assert second_repository.list_schedules() == [make_schedule()]


def test_schedule_values_are_bound_parameters_not_sql_fragments(tmp_path):
    repository = SQLiteScheduleRepository(tmp_path / "schedules.sqlite3")
    repository.initialize()
    schedule = make_schedule(
        artist="PLAVE'); DROP TABLE schedules; --",
        title="Safe ? title",
    )

    repository.save_confirmed(schedule, confirmed=True)

    assert repository.list_schedules() == [schedule]
    assert repository.list_schedules() == [schedule]
