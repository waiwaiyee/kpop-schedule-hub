"""FastAPI endpoints for confirmation-ready schedule extraction."""

import os
from threading import Lock
from pathlib import Path

from fastapi import FastAPI, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

from ..chatkhu_client import ChatKHUClient
from ..extraction import ExtractionService
from ..repository import DuplicateScheduleError, SQLiteScheduleRepository


class ExtractionRequest(BaseModel):
    announcement: str = Field(..., min_length=1)
    source_url: str | None = None


class ScheduleRequest(BaseModel):
    artist: str
    title: str
    date: str
    time: str
    category: str
    application_deadline: str | None = None
    confirmed: bool = False


def create_app(extraction_service=None, repository=None, llm_client=None):
    app = FastAPI(title="K-POP Schedule Hub API")
    allowed_origins = ["http://127.0.0.1:5500"]
    pages_origin = os.getenv("GITHUB_PAGES_ORIGIN", "").strip().rstrip("/")
    if pages_origin and pages_origin != "*" and pages_origin.startswith("https://"):
        allowed_origins.append(pages_origin)
    app.add_middleware(
        CORSMiddleware,
        allow_origins=allowed_origins,
        allow_credentials=False,
        allow_methods=["GET", "POST", "OPTIONS"],
        allow_headers=["Content-Type"],
    )
    client = llm_client or ChatKHUClient(
        base_url=os.getenv("FACTCHAT_BASE_URL"),
        model=os.getenv("FACTCHAT_MODEL"),
    )
    service = extraction_service or ExtractionService(client)
    database_path = Path(os.getenv("SCHEDULE_DB_PATH", "data/schedules.sqlite3"))
    database_path.parent.mkdir(parents=True, exist_ok=True)
    schedule_repository = repository or SQLiteScheduleRepository(database_path)
    schedule_repository.initialize()
    metric_names = ("llm_calls", "llm_failures", "discarded_items", "fallback_count")
    metrics = {name: 0 for name in metric_names}
    metrics_lock = Lock()

    def record_metrics(extraction_metrics):
        with metrics_lock:
            for name in metric_names:
                metrics[name] += int(extraction_metrics.get(name, 0))

    @app.get("/health")
    def health():
        try:
            schedule_repository.list_schedules()
            database_status = "ok"
        except Exception:
            database_status = "unavailable"
        return {
            "status": "ok",
            "database": database_status,
            "version": os.getenv("GIT_COMMIT_SHA") or os.getenv("APP_VERSION") or "development",
        }

    @app.post("/api/schedules/extract")
    def extract_schedule(request: ExtractionRequest):
        result = service.extract(
            request.announcement,
            api_key=client.api_key,
            existing_schedules=[],
        )
        record_metrics(result.get("metrics", {}))
        schedules = [
            {**schedule, "timezone": "Asia/Seoul"}
            for schedule in result["schedules"]
        ]
        return {
            **result,
            "schedules": schedules,
            "saved": False,
        }

    @app.get("/api/metrics")
    def get_metrics():
        with metrics_lock:
            return {name: metrics[name] for name in metric_names}

    @app.get("/api/schedules")
    def list_schedules():
        return schedule_repository.list_schedules()

    @app.post("/api/schedules", status_code=status.HTTP_201_CREATED)
    def save_schedule(request: ScheduleRequest):
        if not request.confirmed:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="explicit confirmation is required before saving",
            )

        schedule = request.model_dump(exclude={"confirmed"})
        from ..validation import validate_schedule

        if not validate_schedule(schedule):
            raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail="invalid schedule")
        try:
            schedule_repository.save_confirmed(schedule, confirmed=True)
        except DuplicateScheduleError as exc:
            raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=str(exc)) from exc
        return {"saved": True, "schedule": schedule}

    return app
