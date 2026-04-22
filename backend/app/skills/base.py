from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import Any, Literal


class SkillLoadError(RuntimeError):
    pass


@dataclass
class SkillInput:
    arguments: dict[str, Any] = field(default_factory=dict)


@dataclass
class SkillResult:
    success: bool
    output: Any


class Skill(ABC):
    name: str
    version: str
    kind: Literal["python", "config", "process"]
    description: str

    @abstractmethod
    async def invoke(self, input_data: SkillInput) -> SkillResult:
        raise NotImplementedError

