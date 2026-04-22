from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.core.runtime import get_orchestrator
from app.db.repositories.chat import ChatRepository
from app.db.session import get_db
from app.schemas.chat import MessageCreate, MessageRead, SessionCreate, SessionRead

router = APIRouter()


@router.get("/sessions")
async def list_sessions(db: Session = Depends(get_db)) -> dict[str, list[SessionRead]]:
    repo = ChatRepository(db)
    sessions = repo.list_sessions()
    items = [
        SessionRead(
            id=session.id,
            title=session.title,
            created_at=session.created_at,
            updated_at=session.updated_at,
            messages=[],
        )
        for session in sessions
    ]
    return {"items": items}


@router.post("/sessions", response_model=SessionRead)
async def create_session(payload: SessionCreate, db: Session = Depends(get_db)) -> SessionRead:
    session = ChatRepository(db).create_session(title=payload.title)
    return SessionRead(id=session.id, title=session.title, created_at=session.created_at, updated_at=session.updated_at, messages=[])


@router.get("/sessions/{session_id}", response_model=SessionRead)
async def get_session(session_id: str, db: Session = Depends(get_db)) -> SessionRead:
    session = ChatRepository(db).get_session(session_id)
    if session is None:
        raise HTTPException(status_code=404, detail="Session not found")
    messages = [
        MessageRead(
            id=message.id,
            role=message.role,
            content=message.content,
            metadata=message.meta,
            created_at=message.created_at,
        )
        for message in sorted(session.messages, key=lambda item: item.created_at)
    ]
    return SessionRead(
        id=session.id,
        title=session.title,
        created_at=session.created_at,
        updated_at=session.updated_at,
        messages=messages,
    )


@router.post("/sessions/{session_id}/messages")
async def send_message(session_id: str, payload: MessageCreate, db: Session = Depends(get_db)) -> dict[str, str]:
    session = ChatRepository(db).get_session(session_id)
    if session is None:
        raise HTTPException(status_code=404, detail="Session not found")
    root_task_id = await get_orchestrator().start_run(db, session_id=session_id, prompt=payload.content)
    return {"task_id": root_task_id, "session_id": session_id}
