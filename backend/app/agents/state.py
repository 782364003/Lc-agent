from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any


@dataclass
class MessageRecord:
    role: str
    content: str


@dataclass
class MemoryHit:
    memory_id: str
    memory_type: str
    content: str
    score: float


@dataclass
class RoleAssignment:
    task_id: str
    role: str
    responsibility: str


@dataclass
class TaskRef:
    task_id: str
    role: str
    name: str
    status: str


@dataclass
class AgentContext:
    session_id: str
    run_id: str
    messages: list[MessageRecord] = field(default_factory=list)
    shared_facts: dict[str, Any] = field(default_factory=dict)
    task_queue: list[TaskRef] = field(default_factory=list)
    memory_hits: list[MemoryHit] = field(default_factory=list)
    role_assignments: list[RoleAssignment] = field(default_factory=list)

