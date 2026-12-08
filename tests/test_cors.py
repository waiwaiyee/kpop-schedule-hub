from pathlib import Path

from fastapi.testclient import TestClient

from backend.app.api.schedules import create_app


LOCAL_ORIGIN = "http://127.0.0.1:5500"
PAGES_ORIGIN = "https://example.github.io"


def make_client(tmp_path, monkeypatch, production_origin=None):
    monkeypatch.setenv("SCHEDULE_DB_PATH", str(tmp_path / "schedules.sqlite3"))
    if production_origin is None:
        monkeypatch.delenv("GITHUB_PAGES_ORIGIN", raising=False)
    else:
        monkeypatch.setenv("GITHUB_PAGES_ORIGIN", production_origin)
    return TestClient(create_app())


def test_local_frontend_origin_is_allowed_for_get_and_post(tmp_path, monkeypatch):
    client = make_client(tmp_path, monkeypatch)

    get_response = client.get("/health", headers={"Origin": LOCAL_ORIGIN})
    post_response = client.post(
        "/api/schedules/extract",
        headers={"Origin": LOCAL_ORIGIN, "Content-Type": "application/json"},
        json={"announcement": "synthetic announcement"},
    )

    assert get_response.headers["access-control-allow-origin"] == LOCAL_ORIGIN
    assert post_response.headers["access-control-allow-origin"] == LOCAL_ORIGIN


def test_configured_github_pages_origin_is_allowed(tmp_path, monkeypatch):
    client = make_client(tmp_path, monkeypatch, PAGES_ORIGIN)

    response = client.get("/health", headers={"Origin": PAGES_ORIGIN})

    assert response.headers["access-control-allow-origin"] == PAGES_ORIGIN


def test_unauthorized_origin_is_rejected_without_wildcard_access(tmp_path, monkeypatch):
    client = make_client(tmp_path, monkeypatch, PAGES_ORIGIN)

    response = client.get("/health", headers={"Origin": "https://malicious.example"})

    assert response.headers.get("access-control-allow-origin") is None
    assert response.headers.get("access-control-allow-origin") != "*"


def test_preflight_allows_json_content_type_for_required_methods(tmp_path, monkeypatch):
    client = make_client(tmp_path, monkeypatch)

    response = client.options(
        "/api/schedules/extract",
        headers={
            "Origin": LOCAL_ORIGIN,
            "Access-Control-Request-Method": "POST",
            "Access-Control-Request-Headers": "content-type",
        },
    )

    assert response.status_code == 200
    assert response.headers["access-control-allow-origin"] == LOCAL_ORIGIN
    assert "POST" in response.headers["access-control-allow-methods"]
    assert "GET" in response.headers["access-control-allow-methods"]
    assert "OPTIONS" in response.headers["access-control-allow-methods"]
    assert "content-type" in response.headers["access-control-allow-headers"].lower()
    assert response.headers["access-control-allow-origin"] != "*"


def test_frontend_backend_url_remains_configurable_without_browser_credentials():
    app_js = (Path(__file__).parents[1] / "app.js").read_text(encoding="utf-8")

    assert "KPOP_API_BASE_URL" in app_js
    assert "FACTCHAT_API_KEY" not in app_js
    assert "Authorization" not in app_js
