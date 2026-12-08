from pathlib import Path
import re


APP_JS = (Path(__file__).parents[1] / "app.js").read_text(encoding="utf-8")


def test_successful_ai_save_clears_announcement_and_preview_state():
    assert re.search(
        r"(?:\$\('#aiAnnouncement'\)|document\.getElementById\('aiAnnouncement'\))\.value\s*=\s*''",
        APP_JS,
    )
    assert "aiDrafts=[]" in APP_JS
    assert "aiRequiresConfirmation=false" in APP_JS
    assert "renderAiPreview()" in APP_JS


def test_successful_ai_save_disables_confirmation_and_shows_success():
    assert "$('#aiConfirmBtn').disabled=true" in APP_JS
    assert "Schedules confirmed and saved." in APP_JS


def test_save_failure_does_not_clear_announcement_or_unsaved_drafts():
    confirmation_start = APP_JS.index("async function confirmAiSchedulesGreen")
    confirmation_flow = APP_JS[confirmation_start:]
    success_clear_position = confirmation_flow.index("aiDrafts=[]")
    failure_position = confirmation_flow.index("catch(error)")

    assert success_clear_position < failure_position
    assert re.search(
        r"(?:\$\('#aiAnnouncement'\)|document\.getElementById\('aiAnnouncement'\))\.value\s*=\s*''",
        confirmation_flow,
    )
