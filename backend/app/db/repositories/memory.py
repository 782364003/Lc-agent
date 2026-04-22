from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db.models import MemoryRecordModel, PreferenceMemoryModel


class MemoryRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def create_memory(self, session_id: str | None, memory_type: str, content: str, metadata: dict | None = None) -> MemoryRecordModel:
        record = MemoryRecordModel(session_id=session_id, memory_type=memory_type, content=content, meta=metadata or {})
        self.db.add(record)
        self.db.commit()
        self.db.refresh(record)
        return record

    def list_memories(self, session_id: str | None = None, memory_type: str | None = None) -> list[MemoryRecordModel]:
        statement = select(MemoryRecordModel).order_by(MemoryRecordModel.created_at.desc())
        if session_id:
            statement = statement.where(MemoryRecordModel.session_id == session_id)
        if memory_type:
            statement = statement.where(MemoryRecordModel.memory_type == memory_type)
        return list(self.db.scalars(statement))

    def upsert_preference(self, key: str, value: str, metadata: dict | None = None) -> PreferenceMemoryModel:
        record = self.db.scalar(select(PreferenceMemoryModel).where(PreferenceMemoryModel.key == key))
        if record is None:
            record = PreferenceMemoryModel(key=key, value=value, meta=metadata or {})
        else:
            record.value = value
            record.meta = metadata or {}
        self.db.add(record)
        self.db.commit()
        self.db.refresh(record)
        return record

    def list_preferences(self) -> list[PreferenceMemoryModel]:
        statement = select(PreferenceMemoryModel).order_by(PreferenceMemoryModel.updated_at.desc())
        return list(self.db.scalars(statement))
