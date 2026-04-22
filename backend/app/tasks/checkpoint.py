from sqlalchemy.orm import Session

from app.db.repositories.tasks import TaskRepository


class CheckpointStore:
    def save(self, db: Session, task_id: str, state: dict) -> str:
        checkpoint = TaskRepository(db).save_checkpoint(task_id, state)
        return checkpoint.id

    def load(self, db: Session, checkpoint_id: str) -> dict:
        checkpoint = TaskRepository(db).get_checkpoint(checkpoint_id)
        return checkpoint.state if checkpoint else {}

