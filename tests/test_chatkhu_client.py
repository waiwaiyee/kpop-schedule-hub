import logging

import pytest

from backend.app.chatkhu_client import ChatKHUClient


class FakeHTTPTransport:
    def __init__(self, response=None, error=None):
        self.response = response
        self.error = error
        self.calls = []

    def post(self, url, *, headers, json, timeout):
        self.calls.append({"url": url, "headers": headers, "json": json, "timeout": timeout})
        if self.error:
            raise self.error
        return self.response


def successful_response(content='{"schedules": []}'):
    return {"choices": [{"message": {"content": content}}]}


def test_api_key_is_read_from_factchat_environment_variable(monkeypatch):
    monkeypatch.setenv("FACTCHAT_API_KEY", "test-key")
    transport = FakeHTTPTransport(successful_response())

    client = ChatKHUClient(transport=transport, base_url="https://configured.example", model="configured-model")

    assert client.api_key == "test-key"


def test_api_base_url_and_model_name_are_configurable():
    client = ChatKHUClient(
        transport=FakeHTTPTransport(successful_response()),
        base_url="https://configured.example/v1",
        model="configured-model",
        api_key="test-key",
    )

    assert client.base_url == "https://configured.example/v1"
    assert client.model == "configured-model"


def test_request_uses_openai_compatible_chat_completions_format():
    transport = FakeHTTPTransport(successful_response())
    client = ChatKHUClient(
        transport=transport,
        base_url="https://configured.example/v1",
        model="configured-model",
        api_key="test-key",
    )

    client.extract("Korean announcement")

    request = transport.calls[0]
    assert request["url"].endswith("/chat/completions")
    assert request["json"]["model"] == "configured-model"
    assert request["json"]["messages"][-1]["role"] == "user"
    assert "Korean announcement" in request["json"]["messages"][-1]["content"]


def test_api_key_is_sent_only_in_authorization_header():
    transport = FakeHTTPTransport(successful_response())
    client = ChatKHUClient(
        transport=transport,
        base_url="https://configured.example/v1",
        model="configured-model",
        api_key="test-key",
    )

    client.extract("announcement")

    request = transport.calls[0]
    assert request["headers"]["Authorization"] == "Bearer test-key"
    assert "test-key" not in str(request["json"])


def test_assistant_message_content_is_extracted_from_successful_response():
    content = '{"schedules": [{"artist": "PLAVE"}]}'
    client = ChatKHUClient(
        transport=FakeHTTPTransport(successful_response(content)),
        base_url="https://configured.example/v1",
        model="configured-model",
        api_key="test-key",
    )

    assert client.extract("announcement") == content


@pytest.mark.parametrize("error", [TimeoutError("timed out"), RuntimeError("HTTP 500")])
def test_network_timeout_and_http_error_are_handled_safely(error):
    client = ChatKHUClient(
        transport=FakeHTTPTransport(error=error),
        base_url="https://configured.example/v1",
        model="configured-model",
        api_key="test-key",
    )

    with pytest.raises(Exception) as raised:
        client.extract("announcement")

    assert "test-key" not in str(raised.value)


def test_missing_api_configuration_does_not_call_network(monkeypatch):
    monkeypatch.delenv("FACTCHAT_API_KEY", raising=False)
    transport = FakeHTTPTransport(successful_response())
    client = ChatKHUClient(transport=transport, base_url=None, model=None)

    with pytest.raises(Exception):
        client.extract("announcement")

    assert transport.calls == []


def test_api_key_is_never_in_logs_or_error_messages(caplog):
    secret = "test-key"
    transport = FakeHTTPTransport(error=RuntimeError("HTTP 500"))
    client = ChatKHUClient(
        transport=transport,
        base_url="https://configured.example/v1",
        model="configured-model",
        api_key=secret,
    )

    with caplog.at_level(logging.INFO):
        with pytest.raises(Exception) as raised:
            client.extract("announcement")

    assert secret not in str(raised.value)
    assert secret not in caplog.text
