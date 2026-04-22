from __future__ import annotations

import asyncio
from datetime import datetime

from sqlalchemy.orm import Session

from app.core.events import event_hub
from app.db.models import TaskRunModel, TaskStatus
from app.db.repositories.chat import ChatRepository
from app.db.repositories.tasks import TaskRepository
from app.memory.retriever import MemoryRetriever
from app.providers.base import ModelProvider
from app.schemas.providers import ChatRequest
from app.tasks.checkpoint import CheckpointStore


class TaskWorker:
    def __init__(self, provider: ModelProvider, memory_retriever: MemoryRetriever) -> None:
        self.provider = provider
        self.memory_retriever = memory_retriever
        self.checkpoints = CheckpointStore()
        self.running = True

    async def process_once(self, db: Session) -> TaskRunModel | None:
        repo = TaskRepository(db)
        task = repo.lease_task()
        if task is None:
            return None

        await event_hub.for_session(task.session_id).publish(
            {
                "type": "task.running",
                "session_id": task.session_id,
                "task_id": task.id,
                "parent_id": task.parent_id,
                "role": task.role,
                "name": task.name,
                "status": task.status.value,
            }
        )
        repo.add_event(task.id, "task.running", f"Task started at {datetime.utcnow().isoformat()}")
        repo.add_attempt(task.id, TaskStatus.running)
        self.checkpoints.save(db, task.id, {"status": "running", "role": task.role})

        try:
            if task.role == "orchestrator":
                child_tasks = [item for item in repo.list_session_tasks(task.session_id) if item.parent_id == task.id]
                if all(child.status == TaskStatus.completed for child in child_tasks):
                    summaries = [child.result.get("content", "") for child in child_tasks]
                    response = await self.provider.chat(
                        ChatRequest(
                            messages=[
                                {"role": "system", "content": "Summarize multi-agent outputs into one user-facing answer."},
                                {"role": "user", "content": "\n\n".join(summaries)},
                            ]
                        )
                    )
                    ChatRepository(db).add_message(task.session_id, "assistant", response.content)
                    repo.update_status(task.id, TaskStatus.completed, {"content": response.content})
                    repo.add_event(task.id, "task.completed", "Orchestrator completed")
                else:
                    repo.update_status(task.id, TaskStatus.waiting_human, {"reason": "Waiting for child tasks"})
                    repo.add_event(task.id, "task.waiting", "Waiting for child tasks to complete")
            else:
                memory_hits = self.memory_retriever.retrieve(task.session_id, task.payload.get("prompt", ""), limit=3)
                prompt = (
                    f"Role: {task.role}\n"
                    f"Responsibility: {task.payload.get('responsibility', '')}\n"
                    f"User request: {task.payload.get('prompt', '')}\n"
                    f"Memory: {[hit.content for hit in memory_hits]}"
                )
                response = await self.provider.chat(
                    ChatRequest(
                        messages=[
                            {"role": "system", "content": "You are part of a coordinated multi-agent system."},
                            {"role": "user", "content": prompt},
                        ]
                    )
                )
                repo.update_status(task.id, TaskStatus.completed, {"content": response.content})
                repo.add_event(task.id, "task.completed", f"{task.role} completed")
                sibling_tasks = [item for item in repo.list_session_tasks(task.session_id) if item.parent_id == task.parent_id]
                if task.parent_id and sibling_tasks and all(item.status == TaskStatus.completed for item in sibling_tasks):
                    parent = repo.get_task(task.parent_id)
                    if parent is not None:
                        repo.update_status(parent.id, TaskStatus.queued, {"resumed_at": datetime.utcnow().isoformat()})
        except Exception as exc:
            repo.update_status(task.id, TaskStatus.retryable_failed, {"error": str(exc)})
            repo.add_event(task.id, "task.failed", str(exc))
            repo.add_attempt(task.id, TaskStatus.retryable_failed, error_message=str(exc))

        await event_hub.for_session(task.session_id).publish(
            {
                "type": "task.updated",
                "session_id": task.session_id,
                "task_id": task.id,
                "parent_id": task.parent_id,
                "role": task.role,
                "name": task.name,
                "status": repo.get_task(task.id).status.value,
            }
        )
        return repo.get_task(task.id)

    async def loop(self, db_factory, poll_interval: float = 1.5) -> None:
        while self.running:
            db = db_factory()
            try:
                task = await self.process_once(db)
            finally:
                db.close()
            if task is None:
                await asyncio.sleep(poll_interval)
