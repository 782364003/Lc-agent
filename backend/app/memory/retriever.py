from __future__ import annotations

from pydantic import BaseModel
from sqlalchemy.orm import Session

from app.db.repositories.memory import MemoryRepository
from app.db.session import SessionLocal


class RetrievedMemory(BaseModel):
    id: str
    memory_type: str
    content: str
    score: float


class MemoryRetriever:
    def retrieve(self, session_id: str, query: str, limit: int = 5) -> list[RetrievedMemory]:
        del query
        with SessionLocal() as db:
            return self.retrieve_with_db(db, session_id, limit)

    def retrieve_with_db(self, db: Session, session_id: str, limit: int = 5) -> list[RetrievedMemory]:
        repo = MemoryRepository(db)
        items = repo.list_memories(session_id=session_id)[:limit]
        preferences = repo.list_preferences()[: max(0, limit - len(items))]
        results = [
            RetrievedMemory(id=item.id, memory_type=item.memory_type, content=item.content, score=1.0)
            for item in items
        ]
        for pref in preferences:
            results.append(
                RetrievedMemory(
                    id=pref.id,
                    memory_type="preference_memory",
                    content=f"{pref.key}: {pref.value}",
                    score=0.9,
                )
            )
        return results[:limit]

