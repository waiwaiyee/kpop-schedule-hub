"""OpenAI-compatible ChatKHU client interface.

The implementation is intentionally absent during the RED phase.
"""


class ChatKHUClient:
    """Injected-transport client compatible with ExtractionService.extract."""

    def __init__(self, transport=None, *, base_url=None, model=None, api_key=None):
        self.transport = transport
        self.base_url = base_url
        self.model = model
        self.api_key = api_key

    def extract(self, announcement: str):
        raise NotImplementedError("ChatKHU client is not implemented yet")
