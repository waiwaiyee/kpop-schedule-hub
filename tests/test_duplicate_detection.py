from backend.app.duplicate_detection import is_duplicate


def make_schedule(**overrides):
    schedule = {
        "artist": "PLAVE",
        "title": "Comeback",
        "date": "2026-12-24",
        "time": "20:00",
        "category": "comeback",
    }
    schedule.update(overrides)
    return schedule


def test_identical_schedules_are_duplicates():
    schedule = make_schedule()

    assert is_duplicate(schedule, [make_schedule()]) is True


def test_capitalization_differences_do_not_bypass_duplicate_detection():
    schedule = make_schedule(artist="plave", title="comeback")

    assert is_duplicate(schedule, [make_schedule()]) is True


def test_leading_or_trailing_whitespace_does_not_bypass_duplicate_detection():
    schedule = make_schedule(artist="  PLAVE", title="Comeback  ")

    assert is_duplicate(schedule, [make_schedule()]) is True


def test_events_on_different_dates_are_not_duplicates():
    schedule = make_schedule(date="2026-12-25")

    assert is_duplicate(schedule, [make_schedule()]) is False


def test_events_at_different_times_are_not_duplicates():
    schedule = make_schedule(time="21:00")

    assert is_duplicate(schedule, [make_schedule()]) is False


def test_empty_existing_schedule_list_has_no_duplicate():
    assert is_duplicate(make_schedule(), []) is False
