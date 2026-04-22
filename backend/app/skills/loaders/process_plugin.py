from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path

from app.skills.base import Skill, SkillInput, SkillResult
from app.tools.cli_executor import CLIExecutor


@dataclass
class ProcessSkill(Skill):
    name: str
    version: str
    kind: str
    description: str
    command: list[str]
    workdir: str

    async def invoke(self, input_data: SkillInput) -> SkillResult:
        executor = CLIExecutor()
        result = await executor.run(self.command + [str(value) for value in input_data.arguments.values()], self.workdir)
        return SkillResult(success=result["return_code"] == 0, output=result)


def load_process_skills(directory: Path) -> list[Skill]:
    skills: list[Skill] = []
    if not directory.exists():
        return skills
    for file_path in directory.glob("*.json"):
        data = json.loads(file_path.read_text(encoding="utf-8"))
        skills.append(
            ProcessSkill(
                name=data["name"],
                version=data.get("version", "0.1.0"),
                kind="process",
                description=data.get("description", ""),
                command=data["command"],
                workdir=data.get("workdir", "."),
            )
        )
    return skills

