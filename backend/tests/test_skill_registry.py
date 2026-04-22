from pathlib import Path

from app.skills.registry import SkillRegistry


def test_registry_loads_all_skill_types() -> None:
    registry = SkillRegistry(Path("skills"))
    skills = registry.reload()
    names = {skill.name for skill in skills}
    assert "echo_python" in names
    assert "summary_config" in names
    assert "list_dir_process" in names

