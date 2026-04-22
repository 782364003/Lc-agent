from typing import Any

import httpx
from tenacity import retry, stop_after_attempt, wait_exponential

from app.core.config import get_settings
from app.providers.base import ModelProvider, ProviderError
from app.schemas.providers import ChatRequest, ChatResponse


class OpenAICompatibleProvider(ModelProvider):
    def __init__(self) -> None:
        self.settings = get_settings()

    @retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=1, max=8))
    async def chat(self, request: ChatRequest) -> ChatResponse:
        payload = {
            "model": request.model or self.settings.model_name,
            "messages": request.messages,
        }
        headers = {
            "Authorization": f"Bearer {self.settings.model_api_key}",
            "Content-Type": "application/json",
        }
        async with httpx.AsyncClient(base_url=self.settings.model_base_url, timeout=self.settings.model_timeout_seconds) as client:
            response = await client.post("/chat/completions", json=payload, headers=headers)
        if response.is_error:
            raise ProviderError(response.text)
        data = response.json()
        content = data["choices"][0]["message"]["content"]
        return ChatResponse(content=content, raw=data)

    @retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=1, max=8))
    async def embed(self, texts: list[str]) -> list[list[float]]:
        payload: dict[str, Any] = {
            "model": self.settings.embedding_model,
            "input": texts,
        }
        headers = {
            "Authorization": f"Bearer {self.settings.model_api_key}",
            "Content-Type": "application/json",
        }
        async with httpx.AsyncClient(base_url=self.settings.model_base_url, timeout=self.settings.model_timeout_seconds) as client:
            response = await client.post("/embeddings", json=payload, headers=headers)
        if response.is_error:
            raise ProviderError(response.text)
        data = response.json()
        return [item["embedding"] for item in data["data"]]
