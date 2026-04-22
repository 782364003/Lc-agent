from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from app.skills.base import Skill, SkillInput, SkillResult


@dataclass
class ConfigSkill(Skill):
    name: str
    version: str
    kind: str
    description: str
    response_template: str

    async def invoke(self, input_data: SkillInput) -> SkillResult:
        return SkillResult(success=True, output=self.response_template.format(**input_data.arguments))


def load_config_skills(directory: Path) -> list[Skill]:
    skills: list[Skill] = []
    if not directory.exists():
        return skills
    for file_path in directory.glob("*.json"):
        data: dict[str, Any] = json.loads(file_path.read_text(encoding="utf-8"))
        skills.append(
            ConfigSkill(
                name=data["name"],
                version=data.get("version", "0.1.0"),
                kind="config",
                description=data.get("description", ""),
                response_template=data.get("response_template", "{input}"),
            )
        )
    return skills

