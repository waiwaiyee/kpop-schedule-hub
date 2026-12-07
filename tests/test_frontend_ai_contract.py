from pathlib import Path


PROJECT_ROOT = Path(__file__).parents[1]
INDEX_HTML = (PROJECT_ROOT / "index.html").read_text(encoding="utf-8")
APP_JS = (PROJECT_ROOT / "app.js").read_text(encoding="utf-8")
STYLES_CSS = (PROJECT_ROOT / "styles.css").read_text(encoding="utf-8")


def test_ai_announcement_review_controls_exist_without_removing_existing_hub_ui():
    for element_id in (
        "aiAnnouncement",
        "aiExtractBtn",
        "aiPreview",
        "aiConfirmBtn",
        "aiError",
        "aiMetrics",
    ):
        assert f'id="{element_id}"' in INDEX_HTML

    for existing_id in ("dashboard", "calendar", "events", "artists", "modalForm"):
        assert f'id="{existing_id}"' in INDEX_HTML


def test_frontend_calls_all_required_backend_endpoints_through_configurable_base_url():
    assert "KPOP_API_BASE_URL" in APP_JS
    for endpoint in (
        "/api/schedules/extract",
        "/api/schedules",
        "/api/metrics",
    ):
        assert endpoint in APP_JS
    assert "fetch(" in APP_JS


def test_extracted_schedules_are_reviewed_before_confirmation_and_save():
    assert "requires_confirmation" in APP_JS
    assert "aiConfirmBtn" in APP_JS
    assert "saved" in APP_JS
    assert "confirm" in APP_JS


def test_frontend_handles_loading_errors_duplicates_and_backend_unavailability():
    for marker in (
        "loading",
        "409",
        "catch",
        "backend",
        "error",
    ):
        assert marker in APP_JS.lower()


def test_github_pages_mode_has_no_chatkhu_secret_or_authorization_header():
    assert "FACTCHAT_API_KEY" not in INDEX_HTML
    assert "FACTCHAT_API_KEY" not in APP_JS
    assert "Authorization" not in INDEX_HTML
    assert "Authorization" not in APP_JS


def test_existing_visual_system_remains_available_for_new_ui():
    assert ".modal" in STYLES_CSS
    assert ".primary-button" in STYLES_CSS
    assert ".event-card" in STYLES_CSS
