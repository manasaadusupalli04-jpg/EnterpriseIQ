
import asyncio

import httpx
import pytest

from backend.services.ollama_service import OllamaService


def test_generate_response_success(monkeypatch):
    service = OllamaService()

    class MockResponse:
        def raise_for_status(self):
            pass

        def json(self):
            return {
                "message": {
                    "content": "  EnterpriseIQ is working!  "
                }
            }

    class MockAsyncClient:
        def __init__(self, timeout):
            assert timeout == 120.0

        async def __aenter__(self):
            return self

        async def __aexit__(self, *args):
            pass

        async def post(self, url, json):
            assert url.endswith("/api/chat")
            assert json["model"] == service.model
            assert json["messages"][0]["role"] == "user"
            assert json["messages"][0]["content"] == "Test prompt"
            assert json["stream"] is False

            return MockResponse()

    monkeypatch.setattr(
        "backend.services.ollama_service.httpx.AsyncClient",
        MockAsyncClient,
    )

    result = asyncio.run(
        service.generate_response("Test prompt")
    )

    assert result == "EnterpriseIQ is working!"


def test_generate_response_empty_response(monkeypatch):
    service = OllamaService()

    class MockResponse:
        def raise_for_status(self):
            pass

        def json(self):
            return {
                "message": {
                    "content": ""
                }
            }

    class MockAsyncClient:
        def __init__(self, timeout):
            pass

        async def __aenter__(self):
            return self

        async def __aexit__(self, *args):
            pass

        async def post(self, url, json):
            return MockResponse()

    monkeypatch.setattr(
        "backend.services.ollama_service.httpx.AsyncClient",
        MockAsyncClient,
    )

    with pytest.raises(
        RuntimeError,
        match="Ollama returned an empty response",
    ):
        asyncio.run(
            service.generate_response("Test prompt")
        )


def test_generate_response_http_error(monkeypatch):
    service = OllamaService()

    class MockAsyncClient:
        def __init__(self, timeout):
            pass

        async def __aenter__(self):
            return self

        async def __aexit__(self, *args):
            pass

        async def post(self, url, json):
            raise httpx.ConnectError("Connection failed")

    monkeypatch.setattr(
        "backend.services.ollama_service.httpx.AsyncClient",
        MockAsyncClient,
    )

    with pytest.raises(
        RuntimeError,
        match="Could not connect to Ollama",
    ):
        asyncio.run(
            service.generate_response("Test prompt")
        )

