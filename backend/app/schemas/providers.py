from pydantic import BaseModel, Field


class ChatRequest(BaseModel):
    messages: list[dict[str, str]]
    model: str | None = None


class ChatResponse(BaseModel):
    content: str
    raw: dict = Field(default_factory=dict)


class EmbeddingRequest(BaseModel):
    texts: list[str]
