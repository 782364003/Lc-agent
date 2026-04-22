from __future__ import annotations

import importlib.util
from pathlib import Path

from app.skills.base import Skill, SkillLoadError


def load_python_skills(directory: Path) -> list[Skill]:
    skills: list[Skill] = []
    if not directory.exists():
        return skills
    for file_path in directory.glob("*.py"):
        spec = importlib.util.spec_from_file_location(file_path.stem, file_path)
        if spec is None or spec.loader is None:
            raise SkillLoadError(f"Cannot load skill module from {file_path}")
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        skill = getattr(module, "skill", None)
        if skill is not None:
            skills.append(skill)
    return skills

