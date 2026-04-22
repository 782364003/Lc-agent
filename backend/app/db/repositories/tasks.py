from datetime import datetime, timedelta

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db.models import CheckpointModel, TaskAttemptModel, TaskEventModel, TaskRunModel, TaskStatus


class TaskRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def create_task(
        self,
        session_id: str,
        role: str,
        name: str,
        payload: dict | None = None,
        parent_id: str | None = None,
        status: TaskStatus = TaskStatus.pending,
    ) -> TaskRunModel:
        task = TaskRunModel(
            session_id=session_id,
            parent_id=parent_id,
            role=role,
            name=name,
            payload=payload or {},
            status=status,
        )
        self.db.add(task)
        self.db.commit()
        self.db.refresh(task)
        return task

    def list_session_tasks(self, session_id: str) -> list[TaskRunModel]:
        statement = select(TaskRunModel).where(TaskRunModel.session_id == session_id).order_by(TaskRunModel.created_at.asc())
        return list(self.db.scalars(statement))

    def get_task(self, task_id: str) -> TaskRunModel | None:
        return self.db.get(TaskRunModel, task_id)

    def lease_task(self) -> TaskRunModel | None:
        now = datetime.utcnow()
        statement = (
            select(TaskRunModel)
            .where(TaskRunModel.status.in_([TaskStatus.pending, TaskStatus.queued, TaskStatus.retryable_failed]))
            .order_by(TaskRunModel.created_at.asc())
            .limit(1)
        )
        task = self.db.scalar(statement)
        if task is None:
            return None
        task.status = TaskStatus.running
        task.lease_until = now + timedelta(seconds=60)
        task.retry_count += 1
        self.db.add(task)
        self.db.commit()
        self.db.refresh(task)
        return task

    def update_status(self, task_id: str, status: TaskStatus, result: dict | None = None) -> TaskRunModel:
        task = self.db.get(TaskRunModel, task_id)
        if task is None:
            raise ValueError(f"Unknown task: {task_id}")
        task.status = status
        if result is not None:
            task.result = result
        self.db.add(task)
        self.db.commit()
        self.db.refresh(task)
        return task

    def add_event(self, task_id: str, event_type: str, summary: str, payload: dict | None = None) -> TaskEventModel:
        event = TaskEventModel(task_id=task_id, event_type=event_type, summary=summary, payload=payload or {})
        self.db.add(event)
        self.db.commit()
        self.db.refresh(event)
        return event

    def add_attempt(self, task_id: str, status: TaskStatus, error_message: str | None = None) -> TaskAttemptModel:
        attempt = TaskAttemptModel(task_id=task_id, status=status, error_message=error_message)
        self.db.add(attempt)
        self.db.commit()
        self.db.refresh(attempt)
        return attempt

    def save_checkpoint(self, task_id: str, state: dict) -> CheckpointModel:
        checkpoint = CheckpointModel(task_id=task_id, state=state)
        self.db.add(checkpoint)
        self.db.commit()
        self.db.refresh(checkpoint)
        task = self.db.get(TaskRunModel, task_id)
        if task is not None:
            task.checkpoint_ref = checkpoint.id
            self.db.add(task)
            self.db.commit()
        return checkpoint

    def get_checkpoint(self, checkpoint_id: str) -> CheckpointModel | None:
        return self.db.get(CheckpointModel, checkpoint_id)

    def recoverable_tasks(self) -> list[TaskRunModel]:
        now = datetime.utcnow()
        statement = select(TaskRunModel).where(
            TaskRunModel.status == TaskStatus.running,
            TaskRunModel.lease_until.is_not(None),
            TaskRunModel.lease_until < now,
        )
        return list(self.db.scalars(statement))

