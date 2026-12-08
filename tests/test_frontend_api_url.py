from pathlib import Path


ROOT = Path(__file__).parents[1]


def test_local_frontend_config_points_port_5500_to_backend_port_8000_before_app_loads():
    html = (ROOT / "index.html").read_text(encoding="utf-8")
    config_position = html.index("window.KPOP_API_BASE_URL")
    app_position = html.index('<script src="app.js"></script>')

    assert "http://127.0.0.1:8000" in html
    assert config_position < app_position


def test_upload_frontend_uses_the_same_api_url_configuration():
    root_html = (ROOT / "index.html").read_text(encoding="utf-8")
    upload_html = (ROOT / "upload" / "index.html").read_text(encoding="utf-8")

    assert "window.KPOP_API_BASE_URL" in upload_html
    assert "http://127.0.0.1:8000" in upload_html
    assert upload_html.count('<script src="app.js"></script>') == 1
    assert root_html[root_html.index("window.KPOP_API_BASE_URL"):].split("</script>", 1)[0] == upload_html[upload_html.index("window.KPOP_API_BASE_URL"):].split("</script>", 1)[0]
