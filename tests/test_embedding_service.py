
import asyncio

import httpx
import pytest

from backend.services.embedding_service import EmbeddingService


def test_generate_embedding_success(monkeypatch):
    service = EmbeddingService()

    expected_embedding = [0.1, 0.2, 0.3]

    class MockResponse:
        def raise_for_status(self):
            pass

        def json(self):
            return {
                "embeddings": [expected_embedding]
            }

    class MockAsyncClient:
        def __init__(self, timeout):
            assert timeout == 120.0

        async def __aenter__(self):
            return self

        async def __aexit__(self, *args):
            pass

        async def post(self, url, json):
            assert url.endswith("/api/embed")
            assert json["model"] == service.model
            assert json["input"] == "EnterpriseIQ test"

            return MockResponse()

    monkeypatch.setattr(
        "backend.services.embedding_service.httpx.AsyncClient",
        MockAsyncClient,
    )

    result = asyncio.run(
        service.generate_embedding("EnterpriseIQ test")
    )

    assert result == expected_embedding


def test_generate_embedding_empty_response(monkeypatch):
    service = EmbeddingService()

    class MockResponse:
        def raise_for_status(self):
            pass

        def json(self):
            return {"embeddings": []}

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
        "backend.services.embedding_service.httpx.AsyncClient",
        MockAsyncClient,
    )

    with pytest.raises(
        RuntimeError,
        match="Ollama returned an empty embedding",
    ):
        asyncio.run(
            service.generate_embedding("Test")
        )


def test_generate_embedding_http_error(monkeypatch):
    service = EmbeddingService()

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
        "backend.services.embedding_service.httpx.AsyncClient",
        MockAsyncClient,
    )

    with pytest.raises(
        RuntimeError,
        match="Could not generate embedding with Ollama",
    ):
        asyncio.run(
            service.generate_embedding("Test")
        )
