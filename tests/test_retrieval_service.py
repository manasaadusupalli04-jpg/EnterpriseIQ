
import asyncio

import backend.services.retrieval_service as retrieval_module
from backend.services.retrieval_service import RetrievalService


def test_retrieve_success(monkeypatch):
    service = RetrievalService()

    expected_embedding = [0.1, 0.2, 0.3]

    expected_results = [
        {
            "document": "Employee leave policy",
            "metadata": {
                "source": "employee_handbook.txt",
                "chunk_index": 0,
            },
            "distance": 0.15,
        }
    ]

    async def fake_generate_embedding(query):
        assert query == "What is the leave policy?"
        return expected_embedding

    def fake_search(query_embedding, n_results):
        assert query_embedding == expected_embedding
        assert n_results == 5
        return expected_results

    monkeypatch.setattr(
        retrieval_module.embedding_service,
        "generate_embedding",
        fake_generate_embedding,
    )

    monkeypatch.setattr(
        retrieval_module.vector_store,
        "search",
        fake_search,
    )

    result = asyncio.run(
        service.retrieve("What is the leave policy?")
    )

    assert result == expected_results


def test_retrieve_custom_top_k(monkeypatch):
    service = RetrievalService()

    expected_embedding = [0.4, 0.5, 0.6]
    captured = {}

    async def fake_generate_embedding(query):
        return expected_embedding

    def fake_search(query_embedding, n_results):
        captured["embedding"] = query_embedding
        captured["n_results"] = n_results
        return []

    monkeypatch.setattr(
        retrieval_module.embedding_service,
        "generate_embedding",
        fake_generate_embedding,
    )

    monkeypatch.setattr(
        retrieval_module.vector_store,
        "search",
        fake_search,
    )

    result = asyncio.run(
        service.retrieve("Find security policy", top_k=3)
    )

    assert result == []
    assert captured["embedding"] == expected_embedding
    assert captured["n_results"] == 3


def test_retrieve_empty_results(monkeypatch):
    service = RetrievalService()

    async def fake_generate_embedding(query):
        return [0.1, 0.2, 0.3]

    def fake_search(query_embedding, n_results):
        return []

    monkeypatch.setattr(
        retrieval_module.embedding_service,
        "generate_embedding",
        fake_generate_embedding,
    )

    monkeypatch.setattr(
        retrieval_module.vector_store,
        "search",
        fake_search,
    )

    result = asyncio.run(
        service.retrieve("Unknown information")
    )

    assert result == []
