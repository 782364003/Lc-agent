from __future__ import annotations

from sqlalchemy.orm import Session

from app.db.models import TaskStatus
from app.db.repositories.tasks import TaskRepository


class TaskRecoveryError(RuntimeError):
    pass


class RecoveryManager:
    def recover(self, db: Session) -> list[str]:
        repo = TaskRepository(db)
        recovered: list[str] = []
        for task in repo.recoverable_tasks():
            if task.checkpoint_ref:
                repo.update_status(task.id, TaskStatus.queued, {"recovered_from": task.checkpoint_ref})
            else:
                repo.update_status(task.id, TaskStatus.retryable_failed, {"error": "Lease expired without checkpoint"})
            recovered.append(task.id)
        return recovered

