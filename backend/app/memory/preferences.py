from sqlalchemy.orm import Session

from app.db.repositories.memory import MemoryRepository


class PreferenceMemoryStore:
    def save(self, db: Session, key: str, value: str, metadata: dict | None = None) -> str:
        record = MemoryRepository(db).upsert_preference(key=key, value=value, metadata=metadata)
        return record.id

    def list_all(self, db: Session) -> list[dict]:
        records = MemoryRepository(db).list_preferences()
        return [{"key": item.key, "value": item.value, "metadata": item.meta} for item in records]
