from fastapi import APIRouter

from app.core.config import get_settings

router = APIRouter()


@router.get("/health")
async def health() -> dict[str, str]:
    return {"status": "ok"}


@router.get("/providers")
async def providers() -> dict[str, list[str] | str]:
    settings = get_settings()
    return {
        "default": settings.model_provider,
        "available": ["openai_compatible"],
    }

