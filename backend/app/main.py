"""Container entry point serving the API and the preserved static frontend."""

from pathlib import Path

from fastapi.staticfiles import StaticFiles

from .api.schedules import create_app


app = create_app()
frontend_root = Path(__file__).resolve().parents[2]
app.mount("/upload", StaticFiles(directory=frontend_root / "upload", html=True), name="upload")
app.mount("/", StaticFiles(directory=frontend_root, html=True), name="frontend")
