
import httpx

from backend.core.config import settings


class OllamaService:

    def __init__(self):
        self.base_url = settings.OLLAMA_BASE_URL.rstrip("/")
        self.model = settings.OLLAMA_MODEL

    async def generate_response(self, prompt: str) -> str:

        payload = {
            "model": self.model,
            "messages": [
                {
                    "role": "user",
                    "content": prompt,
                }
            ],
            "stream": False,
            "options": {
                "temperature": 0.1,
            },
        }

        try:
            async with httpx.AsyncClient(timeout=120.0) as client:
                response = await client.post(
                    f"{self.base_url}/api/chat",
                    json=payload,
                )
                response.raise_for_status()

            result = response.json()
            answer = result.get("message", {}).get("content")

            if not answer:
                raise RuntimeError("Ollama returned an empty response.")

            return answer.strip()

        except httpx.HTTPError as error:
            raise RuntimeError(
                f"Could not connect to Ollama: {error}"
            ) from error

    async def generate_structured_response(self, prompt: str) -> str:

        response_schema = {
            "type": "object",
            "properties": {
                "claims": {
                    "type": "array",
                    "items": {
                        "type": "object",
                        "properties": {
                            "text": {
                                "type": "string"
                            },
                            "source_ids": {
                                "type": "array",
                                "items": {
                                    "type": "string"
                                }
                            }
                        },
                        "required": ["text", "source_ids"]
                    }
                }
            },
            "required": ["claims"]
        }

        payload = {
            "model": self.model,
            "messages": [
                {
                    "role": "user",
                    "content": prompt,
                }
            ],
            "format": response_schema,
            "stream": False,
            "options": {
                "temperature": 0,
            },
        }

        try:
            async with httpx.AsyncClient(timeout=120.0) as client:
                response = await client.post(
                    f"{self.base_url}/api/chat",
                    json=payload,
                )
                response.raise_for_status()

            result = response.json()
            answer = result.get("message", {}).get("content")

            if not answer:
                raise RuntimeError(
                    "Ollama returned an empty structured response."
                )

            return answer.strip()

        except httpx.HTTPError as error:
            raise RuntimeError(
                f"Could not connect to Ollama: {error}"
            ) from error

    async def validate_claims(self, prompt: str) -> str:

        validation_schema = {
            "type": "object",
            "properties": {
                "results": {
                    "type": "array",
                    "items": {
                        "type": "object",
                        "properties": {
                            "claim_index": {
                                "type": "integer"
                            },
                            "relevant": {
                                "type": "boolean"
                            },
                            "supported": {
                                "type": "boolean"
                            },
                            "reason": {
                                "type": "string"
                            }
                        },
                        "required": [
                            "claim_index",
                            "relevant",
                            "supported",
                            "reason"
                        ]
                    }
                }
            },
            "required": ["results"]
        }

        payload = {
            "model": self.model,
            "messages": [
                {
                    "role": "user",
                    "content": prompt,
                }
            ],
            "format": validation_schema,
            "stream": False,
            "options": {
                "temperature": 0,
            },
        }

        try:
            async with httpx.AsyncClient(timeout=120.0) as client:
                response = await client.post(
                    f"{self.base_url}/api/chat",
                    json=payload,
                )
                response.raise_for_status()

            result = response.json()
            answer = result.get("message", {}).get("content")

            if not answer:
                raise RuntimeError(
                    "Ollama returned an empty validation response."
                )

            return answer.strip()

        except httpx.HTTPError as error:
            raise RuntimeError(
                f"Could not validate answer claims: {error}"
            ) from error

    async def get_status(self):

        try:
            async with httpx.AsyncClient(timeout=5.0) as client:
                response = await client.get(
                    f"{self.base_url}/api/tags"
                )
                response.raise_for_status()

            models = response.json().get("models", [])

            installed_models = [
                model.get("name", "")
                for model in models
            ]

            model_available = any(
                name == self.model
                or name.startswith(f"{self.model}:")
                for name in installed_models
            )

            return {
                "status": "online",
                "provider": "Ollama",
                "model": self.model,
                "model_available": model_available,
                "installed_models": installed_models,
                "base_url": self.base_url,
            }

        except (httpx.HTTPError, ValueError):
            return {
                "status": "offline",
                "provider": "Ollama",
                "model": self.model,
                "model_available": False,
                "installed_models": [],
                "base_url": self.base_url,
            }


ollama_service = OllamaService()
