from pathlib import Path
from datetime import timedelta

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.db.base import Base
from app.db.models import SessionModel, TaskRunModel, TaskStatus
from app.tasks.recovery import RecoveryManager


def test_recovery_moves_expired_tasks_to_retryable_without_checkpoint(tmp_path: Path) -> None:
    database_path = tmp_path / "test.db"
    engine = create_engine(f"sqlite:///{database_path}", future=True)
    Base.metadata.create_all(bind=engine)
    local_session = sessionmaker(bind=engine, future=True)

    with local_session() as db:
        session = SessionModel(title="test")
        db.add(session)
        db.commit()
        db.refresh(session)

        task = TaskRunModel(
            session_id=session.id,
            role="planner",
            name="planner task",
            status=TaskStatus.running,
            payload={},
            result={},
            retry_count=0,
        )
        db.add(task)
        db.commit()
        db.refresh(task)
        task_id = task.id

    with local_session() as db:
        task = db.get(TaskRunModel, task_id)
        assert task is not None
        task.lease_until = task.created_at - timedelta(days=1)
        db.add(task)
        db.commit()

    with local_session() as db:
        recovered = RecoveryManager().recover(db)
        assert task_id in recovered
        refreshed = db.get(TaskRunModel, task_id)
        assert refreshed is not None
        assert refreshed.status == TaskStatus.retryable_failed
