from __future__ import annotations

from pathlib import Path
from typing import Any

import lancedb
from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.db.repositories.memory import MemoryRepository


class LongTermMemoryStore:
    def __init__(self) -> None:
        settings = get_settings()
        self.path = Path(settings.vector_db_path)
        self.db = lancedb.connect(self.path)
        self.table_name = "memory_embeddings"

    def _ensure_table(self, embedding: list[float]):
        if self.table_name not in self.db.table_names():
            return self.db.create_table(
                self.table_name,
                data=[
                    {
                        "id": "bootstrap",
                        "vector": embedding,
                        "content": "",
                        "memory_type": "bootstrap",
                        "session_id": "",
                    }
                ],
            )
        return self.db.open_table(self.table_name)

    def save_record(
        self,
        db: Session,
        session_id: str | None,
        memory_type: str,
        content: str,
        embedding: list[float] | None,
        metadata: dict[str, Any] | None = None,
    ) -> str:
        record = MemoryRepository(db).create_memory(session_id=session_id, memory_type=memory_type, content=content, metadata=metadata)
        if embedding:
            table = self._ensure_table(embedding)
            table.add([{"id": record.id, "vector": embedding, "content": content, "memory_type": memory_type, "session_id": session_id or ""}])
        return record.id
