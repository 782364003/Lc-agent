from datetime import datetime
from typing import Any

from pydantic import BaseModel, Field


class TaskRead(BaseModel):
    id: str
    parent_id: str | None
    session_id: str
    role: str
    name: str
    status: str
    payload: dict[str, Any] = Field(default_factory=dict)
    result: dict[str, Any] = Field(default_factory=dict)
    retry_count: int
    created_at: datetime
    updated_at: datetime


class TaskEventRead(BaseModel):
    id: str
    task_id: str
    event_type: str
    summary: str
    payload: dict[str, Any] = Field(default_factory=dict)
    created_at: datetime

