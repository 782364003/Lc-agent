from abc import ABC, abstractmethod

from app.schemas.providers import ChatRequest, ChatResponse


class ProviderError(RuntimeError):
    pass


class ModelProvider(ABC):
    @abstractmethod
    async def chat(self, request: ChatRequest) -> ChatResponse:
        raise NotImplementedError

    @abstractmethod
    async def embed(self, texts: list[str]) -> list[list[float]]:
        raise NotImplementedError

