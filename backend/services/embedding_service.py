import httpx

from backend.core.config import settings


class EmbeddingService:
    def __init__(self):
        self.base_url = settings.OLLAMA_BASE_URL.rstrip("/")
        self.model = settings.EMBEDDING_MODEL

    async def generate_embedding(self, text: str) -> list[float]:
        payload = {
            "model": self.model,
            "input": text,
        }

        try:
            async with httpx.AsyncClient(timeout=120.0) as client:
                response = await client.post(
                    f"{self.base_url}/api/embed",
                    json=payload,
                )
                response.raise_for_status()

            result = response.json()
            embeddings = result.get("embeddings", [])

            if not embeddings or not embeddings[0]:
                raise RuntimeError("Ollama returned an empty embedding.")

            return embeddings[0]

        except httpx.HTTPError as error:
            raise RuntimeError(
                f"Could not generate embedding with Ollama: {error}"
            ) from error


embedding_service = EmbeddingService()