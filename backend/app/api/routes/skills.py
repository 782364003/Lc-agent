from fastapi import APIRouter

from app.core.runtime import get_skill_registry
from app.schemas.skills import SkillRead

router = APIRouter()


@router.get("")
async def list_skills() -> dict[str, list[SkillRead]]:
    items = [
        SkillRead(name=skill.name, version=skill.version, kind=skill.kind, description=skill.description)
        for skill in get_skill_registry().list()
    ]
    return {"items": items}


@router.post("/reload")
async def reload_skills() -> dict[str, int]:
    count = len(get_skill_registry().reload())
    return {"count": count}
