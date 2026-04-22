from __future__ import annotations

from sqlalchemy.orm import Session

from app.core.events import event_hub
from app.db.models import TaskStatus
from app.db.repositories.tasks import TaskRepository


class TaskDispatcher:
    async def queue(self, db: Session, task_id: str) -> None:
        task = TaskRepository(db).update_status(task_id, TaskStatus.queued)
        await event_hub.for_session(task.session_id).publish(
            {
                "type": "task.queued",
                "session_id": task.session_id,
                "task_id": task.id,
                "parent_id": task.parent_id,
                "role": task.role,
                "name": task.name,
                "status": task.status.value,
            }
        )
