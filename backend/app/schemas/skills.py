from typing import Literal

from pydantic import BaseModel


class SkillRead(BaseModel):
    name: str
    version: str
    kind: Literal["python", "config", "process"]
    description: str

