from dataclasses import dataclass
from datetime import datetime
from typing import Any


@dataclass
class TaskEnvelope:
    task_id: str
    session_id: str
    role: str
    name: str
    payload: dict[str, Any]
    created_at: datetime

