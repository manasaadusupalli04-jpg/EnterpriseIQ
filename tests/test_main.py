
from fastapi.testclient import TestClient

from backend.main import app
from backend.core.config import settings


client = TestClient(app)


def test_root_endpoint():
    response = client.get("/")

    assert response.status_code == 200
    assert response.json() == {
        "application": settings.APP_NAME,
        "message": "EnterpriseIQ API is running",
        "status": "online",
    }


def test_health_endpoint():
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {
        "status": "healthy",
        "ai_provider": settings.AI_PROVIDER,
        "model": settings.OLLAMA_MODEL,
    }
