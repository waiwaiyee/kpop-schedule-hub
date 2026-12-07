"""Announcement extraction service interface.

The implementation is intentionally absent during the RED phase.
"""


class ExtractionService:
    """Coordinate injected LLM responses and deterministic fallback parsing."""

    def __init__(self, llm_client=None, fallback_parser=None):
        self.llm_client = llm_client
        self.fallback_parser = fallback_parser

    def extract(self, announcement: str, *, api_key=None, reference_time=None, existing_schedules=None):
        """Return schedules for user confirmation before persistence."""
        raise NotImplementedError("announcement extraction is not implemented yet")
