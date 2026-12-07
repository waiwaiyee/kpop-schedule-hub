"""Small OpenAI-compatible client with an injectable HTTP transport."""

import json as jsonlib
import os
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen


class ChatKHUClientError(RuntimeError):
    """Safe client error that never contains credentials or response bodies."""


class _UrllibTransport:
    def post(self, url, *, headers, json, timeout):
        request = Request(
            url,
            data=jsonlib.dumps(json).encode("utf-8"),
            headers=headers,
            method="POST",
        )
        with urlopen(request, timeout=timeout) as response:
            return jsonlib.loads(response.read().decode("utf-8"))


class ChatKHUClient:
    """Injected-transport client compatible with ExtractionService.extract."""

    def __init__(self, transport=None, *, base_url=None, model=None, api_key=None, timeout=15.0):
        self.transport = transport or _UrllibTransport()
        self.base_url = base_url
        self.model = model
        self.api_key = api_key if api_key is not None else os.getenv("FACTCHAT_API_KEY")
        self.timeout = timeout

    def extract(self, announcement: str):
        if not self.api_key or not self.base_url or not self.model:
            raise ChatKHUClientError("ChatKHU API configuration is incomplete")

        url = self.base_url.rstrip("/") + "/chat/completions"
        payload = {
            "model": self.model,
            "messages": [
                {"role": "system", "content": "Return only the requested structured schedule JSON."},
                {"role": "user", "content": announcement},
            ],
        }
        try:
            response = self.transport.post(
                url,
                headers={"Authorization": f"Bearer {self.api_key}", "Content-Type": "application/json"},
                json=payload,
                timeout=self.timeout,
            )
        except (TimeoutError, HTTPError, URLError, OSError, RuntimeError) as exc:
            raise ChatKHUClientError("ChatKHU request failed") from exc

        try:
            content = response["choices"][0]["message"]["content"]
        except (KeyError, IndexError, TypeError):
            raise ChatKHUClientError("ChatKHU response was malformed")
        if not isinstance(content, str):
            raise ChatKHUClientError("ChatKHU response was malformed")
        return content
