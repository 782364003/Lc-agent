from app.skills.base import Skill, SkillInput, SkillResult


class EchoSkill(Skill):
    name = "echo_python"
    version = "0.1.0"
    kind = "python"
    description = "Echoes arguments back from a local Python plugin."

    async def invoke(self, input_data: SkillInput) -> SkillResult:
        return SkillResult(success=True, output={"echo": input_data.arguments})


skill = EchoSkill()

