import json

from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session

from app.core.events import event_hub
from app.db.repositories.chat import ChatRepository
from app.db.repositories.tasks import TaskRepository
from app.db.session import get_db

router = APIRouter()


@router.get("/sessions/{session_id}")
async def stream_session(session_id: str, db: Session = Depends(get_db)) -> StreamingResponse:
    session = ChatRepository(db).get_session(session_id)
    if session is None:
        raise HTTPException(status_code=404, detail="Session not found")
    task_repo = TaskRepository(db)

    async def event_generator():
        initial_tasks = task_repo.list_session_tasks(session_id)
        initial_payload = {
            "type": "snapshot",
            "session_id": session_id,
            "tasks": [
                {
                    "id": task.id,
                    "parent_id": task.parent_id,
                    "role": task.role,
                    "name": task.name,
                    "status": task.status.value,
                }
                for task in initial_tasks
            ],
        }
        yield f"data: {json.dumps(initial_payload)}\n\n"
        async for event in event_hub.for_session(session_id).subscribe():
            yield f"data: {json.dumps(event)}\n\n"

    return StreamingResponse(event_generator(), media_type="text/event-stream")

