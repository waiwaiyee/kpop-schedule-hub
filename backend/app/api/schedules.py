"""FastAPI endpoints for confirmation-ready schedule extraction."""

import os

from fastapi import FastAPI
from pydantic import BaseModel, Field

from ..chatkhu_client import ChatKHUClient
from ..extraction import ExtractionService


class ExtractionRequest(BaseModel):
    announcement: str = Field(..., min_length=1)
    source_url: str | None = None


def create_app(extraction_service=None):
    app = FastAPI(title="K-POP Schedule Hub API")
    client = ChatKHUClient(
        base_url=os.getenv("FACTCHAT_BASE_URL"),
        model=os.getenv("FACTCHAT_MODEL"),
    )
    service = extraction_service or ExtractionService(client)

    @app.get("/health")
    def health():
        return {
            "status": "ok",
            "version": os.getenv("GIT_COMMIT_SHA") or os.getenv("APP_VERSION") or "development",
        }

    @app.post("/api/schedules/extract")
    def extract_schedule(request: ExtractionRequest):
        result = service.extract(
            request.announcement,
            api_key=client.api_key,
            existing_schedules=[],
        )
        schedules = [
            {**schedule, "timezone": "Asia/Seoul"}
            for schedule in result["schedules"]
        ]
        return {
            **result,
            "schedules": schedules,
            "saved": False,
        }

    return app
