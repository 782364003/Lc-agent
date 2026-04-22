from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db.models import MessageModel, SessionModel


class ChatRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def list_sessions(self) -> list[SessionModel]:
        statement = select(SessionModel).order_by(SessionModel.updated_at.desc())
        return list(self.db.scalars(statement))

    def get_session(self, session_id: str) -> SessionModel | None:
        return self.db.get(SessionModel, session_id)

    def create_session(self, title: str = "New session") -> SessionModel:
        session = SessionModel(title=title)
        self.db.add(session)
        self.db.commit()
        self.db.refresh(session)
        return session

    def add_message(self, session_id: str, role: str, content: str, metadata: dict | None = None) -> MessageModel:
        message = MessageModel(session_id=session_id, role=role, content=content, meta=metadata or {})
        self.db.add(message)
        self.db.commit()
        self.db.refresh(message)
        return message
