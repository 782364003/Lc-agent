from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.core.runtime import get_dispatcher
from app.db.models import TaskStatus
from app.db.repositories.tasks import TaskRepository
from app.db.session import get_db
from app.schemas.tasks import TaskEventRead, TaskRead

router = APIRouter()


def _as_task_read(task) -> TaskRead:
    return TaskRead(
        id=task.id,
        parent_id=task.parent_id,
        session_id=task.session_id,
        role=task.role,
        name=task.name,
        status=task.status.value,
        payload=task.payload,
        result=task.result,
        retry_count=task.retry_count,
        created_at=task.created_at,
        updated_at=task.updated_at,
    )


@router.get("/{task_id}", response_model=TaskRead)
async def get_task(task_id: str, db: Session = Depends(get_db)) -> TaskRead:
    task = TaskRepository(db).get_task(task_id)
    if task is None:
        raise HTTPException(status_code=404, detail="Task not found")
    return _as_task_read(task)


@router.get("/{task_id}/tree")
async def get_task_tree(task_id: str, db: Session = Depends(get_db)) -> dict:
    repo = TaskRepository(db)
    task = repo.get_task(task_id)
    if task is None:
        raise HTTPException(status_code=404, detail="Task not found")
    tasks = repo.list_session_tasks(task.session_id)
    return {
        "root_task_id": task_id,
        "items": [
            {
                "id": item.id,
                "parent_id": item.parent_id,
                "role": item.role,
                "name": item.name,
                "status": item.status.value,
                "result": item.result,
            }
            for item in tasks
        ],
    }


@router.get("/{task_id}/events", response_model=list[TaskEventRead])
async def get_task_events(task_id: str, db: Session = Depends(get_db)) -> list[TaskEventRead]:
    task = TaskRepository(db).get_task(task_id)
    if task is None:
        raise HTTPException(status_code=404, detail="Task not found")
    return [
        TaskEventRead(
            id=event.id,
            task_id=event.task_id,
            event_type=event.event_type,
            summary=event.summary,
            payload=event.payload,
            created_at=event.created_at,
        )
        for event in task.events
    ]


@router.post("/{task_id}/retry")
async def retry_task(task_id: str, db: Session = Depends(get_db)) -> dict[str, str]:
    repo = TaskRepository(db)
    task = repo.get_task(task_id)
    if task is None:
        raise HTTPException(status_code=404, detail="Task not found")
    if task.status not in {TaskStatus.retryable_failed, TaskStatus.failed, TaskStatus.waiting_human}:
        raise HTTPException(status_code=409, detail="Task is not retryable")
    await get_dispatcher().queue(db, task_id)
    return {"status": "queued", "task_id": task_id}
