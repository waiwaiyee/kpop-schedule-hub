"""Offline-friendly announcement extraction orchestration."""

import json
import logging
import re
from datetime import datetime
from zoneinfo import ZoneInfo

from .duplicate_detection import is_duplicate
from .validation import validate_schedule

KST = ZoneInfo("Asia/Seoul")
logger = logging.getLogger(__name__)


class ExtractionService:
    """Coordinate injected LLM responses and deterministic fallback parsing."""

    def __init__(self, llm_client=None, fallback_parser=None):
        self.llm_client = llm_client
        self.fallback_parser = fallback_parser

    def extract(self, announcement: str, *, api_key=None, reference_time=None, existing_schedules=None):
        """Return schedules for user confirmation before persistence."""
        metrics = {"llm_calls": 0, "llm_failures": 0, "discarded_items": 0, "fallback_count": 0}
        existing_schedules = existing_schedules or []

        if not api_key or self.llm_client is None:
            raw_schedules, method = self._run_fallback(announcement, metrics)
        else:
            raw_schedules, method = self._call_llm_with_retry(announcement, metrics)
            if raw_schedules is None:
                raw_schedules, method = self._run_fallback(announcement, metrics)

        schedules = self._filter_valid(raw_schedules, existing_schedules, metrics)
        if not schedules and method == "llm":
            logger.warning("LLM returned no valid schedules; using fallback")
            raw_schedules, method = self._run_fallback(announcement, metrics)
            schedules = self._filter_valid(raw_schedules, existing_schedules, metrics)

        warnings = []
        if not schedules:
            warnings.append("Reliable schedule details could not be extracted; please enter the event manually.")
        return {
            "schedules": schedules,
            "requires_confirmation": bool(schedules),
            "manual_entry_required": not bool(schedules),
            "warnings": warnings,
            "extraction_method": method,
            "discarded_items": metrics["discarded_items"],
            "metrics": metrics,
        }

    def _call_llm_with_retry(self, announcement, metrics):
        for _ in range(2):
            metrics["llm_calls"] += 1
            try:
                response = self.llm_client.extract(announcement)
                parsed = self._parse_json_response(response)
                if parsed is not None:
                    return parsed, "llm"
            except (TimeoutError, OSError, RuntimeError) as exc:
                metrics["llm_failures"] += 1
                logger.warning("LLM extraction failure: %s", type(exc).__name__)
                return None, "fallback"
            metrics["llm_failures"] += 1
            logger.warning("LLM extraction failure: invalid JSON or response schema")
        return None, "fallback"

    @staticmethod
    def _parse_json_response(response):
        try:
            payload = response if isinstance(response, dict) else json.loads(response)
        except (TypeError, json.JSONDecodeError):
            return None
        schedules = payload.get("schedules") if isinstance(payload, dict) else None
        return schedules if isinstance(schedules, list) else None

    def _run_fallback(self, announcement, metrics):
        metrics["fallback_count"] += 1
        if self.fallback_parser is not None:
            return self.fallback_parser.parse(announcement) or [], "fallback"
        return self._parse_announcement(announcement), "fallback"

    @staticmethod
    def _filter_valid(items, existing_schedules, metrics):
        valid = []
        for item in items or []:
            if not isinstance(item, dict) or not ExtractionService._is_valid_item(item, existing_schedules):
                metrics["discarded_items"] += 1
                continue
            valid.append(item)
        return valid

    @staticmethod
    def _is_valid_item(item, existing_schedules):
        if not validate_schedule(item):
            return False
        deadline = item.get("application_deadline")
        if deadline:
            try:
                deadline_time = datetime.fromisoformat(deadline)
                event_time = datetime.fromisoformat(f"{item['date']}T{item['time']}").replace(tzinfo=KST)
                deadline_time = deadline_time.replace(tzinfo=KST) if deadline_time.tzinfo is None else deadline_time.astimezone(KST)
                if deadline_time > event_time:
                    return False
            except (TypeError, ValueError):
                return False
        return not is_duplicate(item, existing_schedules)

    @staticmethod
    def _parse_korean_announcement(announcement):
        date_match = re.search(r"(\d{4})년\s*(\d{1,2})월\s*(\d{1,2})일", announcement)
        time_match = re.search(r"(오전|오후)\s*(\d{1,2})시(?:\s*(\d{1,2})분)?", announcement)
        category_match = re.search(r"(컴백|콘서트|팬미팅|음악방송)", announcement)
        artist_match = re.search(r"([A-Za-z][A-Za-z0-9 ]+)\s+(?:컴백|콘서트|팬미팅|음악방송)", announcement)
        if not (date_match and time_match and category_match and artist_match):
            return []
        year, month, day = map(int, date_match.groups())
        hour = int(time_match.group(2)) % 12 + (12 if time_match.group(1) == "오후" else 0)
        minute = int(time_match.group(3) or 0)
        try:
            datetime(year, month, day, hour, minute)
        except ValueError:
            return []
        category = {"컴백": "comeback", "콘서트": "concert", "팬미팅": "fanmeeting", "음악방송": "musicshow"}[category_match.group(1)]
        return [{"artist": artist_match.group(1).strip(), "title": category_match.group(1), "date": f"{year:04d}-{month:02d}-{day:02d}", "time": f"{hour:02d}:{minute:02d}", "category": category, "application_deadline": None}]

    @staticmethod
    def _parse_announcement(announcement):
        korean_schedule = ExtractionService._parse_korean_announcement(announcement)
        if korean_schedule:
            return korean_schedule

        date_match = re.search(r"(\d{4})[./-](\d{1,2})[./-](\d{1,2})", announcement)
        time_match = re.search(r"(\d{1,2})(?::(\d{2}))?\s*(AM|PM)(?:\s*\(KST\))?", announcement, re.IGNORECASE)
        if not (date_match and time_match):
            return []
        year, month, day = map(int, date_match.groups())
        hour = int(time_match.group(1)) % 12 + (12 if time_match.group(3).upper() == "PM" else 0)
        minute = int(time_match.group(2) or 0)
        try:
            datetime(year, month, day, hour, minute)
        except ValueError:
            return []
        lines = [line.strip() for line in announcement.splitlines() if line.strip()]
        first_line = lines[0] if lines else announcement.strip()
        artist_match = re.match(r"([A-Za-z][A-Za-z0-9_-]*)\b", first_line)
        if not artist_match:
            return []
        lower_text = announcement.casefold()
        if any(term in lower_text for term in ("season's greetings", "season’s greetings", "merchandise", "merch", "sale start", "goods")):
            category = "merchandise"
        elif "concert" in lower_text:
            category = "concert"
        elif "fan meeting" in lower_text or "fanmeeting" in lower_text:
            category = "fanmeeting"
        elif "music show" in lower_text:
            category = "musicshow"
        elif "comeback" in lower_text or "album release" in lower_text:
            category = "comeback"
        else:
            return []
        title = " — ".join(lines[:2]) if len(lines) > 1 else first_line
        return [{"artist": artist_match.group(1), "title": title, "date": f"{year:04d}-{month:02d}-{day:02d}", "time": f"{hour:02d}:{minute:02d}", "category": category, "application_deadline": None}]
