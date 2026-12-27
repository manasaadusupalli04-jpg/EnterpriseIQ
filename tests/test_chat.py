
from fastapi import FastAPI
from fastapi.testclient import TestClient

import backend.api.chat as chat_module


app = FastAPI()
app.include_router(chat_module.router)

client = TestClient(app)


def test_chat_success(monkeypatch):
    async def fake_answer_question(message):
        assert message == "What is the leave policy?"

        return {
            "answer": "Employees can apply for leave.",
            "sources": ["employee_handbook.txt"],
        }

    monkeypatch.setattr(
        chat_module.rag_service,
        "answer_question",
        fake_answer_question,
    )

    response = client.post(
        "/api/chat",
        json={"message": "What is the leave policy?"},
    )

    assert response.status_code == 200
    assert response.json() == {
        "response": "Employees can apply for leave.",
        "sources": ["employee_handbook.txt"],
        "model": chat_module.settings.OLLAMA_MODEL,
    }


def test_chat_runtime_error(monkeypatch):
    async def fake_answer_question(message):
        raise RuntimeError("Ollama is unavailable.")

    monkeypatch.setattr(
        chat_module.rag_service,
        "answer_question",
        fake_answer_question,
    )

    response = client.post(
        "/api/chat",
        json={"message": "Test question"},
    )

    assert response.status_code == 503
    assert response.json()["detail"] == "Ollama is unavailable."


def test_chat_rejects_empty_message():
    response = client.post(
        "/api/chat",
        json={"message": ""},
    )

    assert response.status_code == 422


def test_chat_rejects_missing_message():
    response = client.post(
        "/api/chat",
        json={},
    )

    assert response.status_code == 422
