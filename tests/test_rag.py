
import asyncio

import backend.services.rag_service as rag_module
from backend.services.rag_service import RAGService


def test_no_retrieved_chunks_returns_fallback(monkeypatch):
    async def fake_retrieve(query, top_k=5):
        return []

    monkeypatch.setattr(
        rag_module.retrieval_service,
        "retrieve",
        fake_retrieve,
    )

    result = asyncio.run(
        RAGService().answer_question("What is the bonus policy?")
    )

    assert result["sources"] == []
    assert "couldn't find relevant information" in result["answer"]


def test_only_cited_sources_are_returned(monkeypatch):
    async def fake_retrieve(query, top_k=5):
        return [
            {
                "document": "Employees receive 18 paid leave days.",
                "metadata": {"source": "employee_handbook.txt"},
                "distance": 0.1,
            },
            {
                "document": "MFA is mandatory.",
                "metadata": {"source": "it_security.txt"},
                "distance": 0.2,
            },
        ]

    async def fake_generate_response(prompt):
        return (
            "Employees receive 18 paid leave days. "
            "Source: employee_handbook.txt"
        )

    monkeypatch.setattr(
        rag_module.retrieval_service,
        "retrieve",
        fake_retrieve,
    )
    monkeypatch.setattr(
        rag_module.ollama_service,
        "generate_response",
        fake_generate_response,
    )

    result = asyncio.run(
        RAGService().answer_question("What is the leave policy?")
    )

    assert result["sources"] == ["employee_handbook.txt"]


def test_multiple_cited_sources_are_returned(monkeypatch):
    async def fake_retrieve(query, top_k=5):
        return [
            {
                "document": "Employees receive paid leave.",
                "metadata": {"source": "employee_handbook.txt"},
                "distance": 0.1,
            },
            {
                "document": "MFA is mandatory.",
                "metadata": {"source": "it_security.txt"},
                "distance": 0.2,
            },
        ]

    async def fake_generate_response(prompt):
        return (
            "Employees receive paid leave according to employee_handbook.txt. "
            "MFA is mandatory according to it_security.txt."
        )

    monkeypatch.setattr(
        rag_module.retrieval_service,
        "retrieve",
        fake_retrieve,
    )
    monkeypatch.setattr(
        rag_module.ollama_service,
        "generate_response",
        fake_generate_response,
    )

    result = asyncio.run(
        RAGService().answer_question("Explain company policies.")
    )

    assert set(result["sources"]) == {
        "employee_handbook.txt",
        "it_security.txt",
    }


def test_uncited_sources_are_excluded(monkeypatch):
    async def fake_retrieve(query, top_k=5):
        return [
            {
                "document": "Customer requests must be acknowledged.",
                "metadata": {"source": "customer_support_policy.txt"},
                "distance": 0.1,
            }
        ]

    async def fake_generate_response(prompt):
        return "I couldn't find enough information to answer."

    monkeypatch.setattr(
        rag_module.retrieval_service,
        "retrieve",
        fake_retrieve,
    )
    monkeypatch.setattr(
        rag_module.ollama_service,
        "generate_response",
        fake_generate_response,
    )

    result = asyncio.run(
        RAGService().answer_question("What is the policy?")
    )

    assert result["sources"] == []
