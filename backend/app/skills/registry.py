from __future__ import annotations

from pathlib import Path

from app.skills.base import Skill
from app.skills.loaders.config_plugin import load_config_skills
from app.skills.loaders.process_plugin import load_process_skills
from app.skills.loaders.python_plugin import load_python_skills


class SkillRegistry:
    def __init__(self, base_dir: Path) -> None:
        self.base_dir = base_dir
        self.skills: dict[str, Skill] = {}

    def reload(self) -> list[Skill]:
        self.skills = {}
        for skill in load_python_skills(self.base_dir / "python"):
            self.skills[skill.name] = skill
        for skill in load_config_skills(self.base_dir / "config"):
            self.skills[skill.name] = skill
        for skill in load_process_skills(self.base_dir / "process"):
            self.skills[skill.name] = skill
        return list(self.skills.values())

    def list(self) -> list[Skill]:
        if not self.skills:
            self.reload()
        return list(self.skills.values())

    def get(self, name: str) -> Skill:
        if not self.skills:
            self.reload()
        return self.skills[name]

