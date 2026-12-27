
from backend.api.documents import router as documents_router
from backend.api.chat import router as chat_router
from backend.core.config import settings
from backend.services.vector_store import vector_store
from backend.services.ollama_service import ollama_service

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware


app = FastAPI(
    title=settings.APP_NAME,
    description="AI-powered Enterprise Knowledge Assistant",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(chat_router)
app.include_router(documents_router)


@app.get("/")
async def root():
    return {
        "application": settings.APP_NAME,
        "message": "EnterpriseIQ API is running",
        "status": "online",
    }


@app.get("/health")
async def health_check():
    return {
        "status": "healthy",
        "ai_provider": settings.AI_PROVIDER,
        "model": settings.OLLAMA_MODEL,
    }


@app.get("/api/system/stats")
async def system_stats():
    ollama_status = await ollama_service.get_status()
    vector_stats = vector_store.get_stats()

    return {
        "application": settings.APP_NAME,
        "backend": {
            "status": "online",
        },
        "ai": ollama_status,
        "knowledge_base": vector_stats,
    }
