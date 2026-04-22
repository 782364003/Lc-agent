from sqlalchemy.orm import Session

from app.db.repositories.chat import ChatRepository


class ShortTermMemory:
    def fetch_window(self, db: Session, session_id: str, limit: int = 12) -> list[dict[str, str]]:
        session = ChatRepository(db).get_session(session_id)
        if session is None:
            return []
        messages = sorted(session.messages, key=lambda item: item.created_at)[-limit:]
        return [{"role": item.role, "content": item.content} for item in messages]

