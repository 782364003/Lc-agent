from __future__ import annotations

from sqlalchemy.orm import Session

from app.agents.graph import build_state_graph
from app.core.events import event_hub
from app.db.models import TaskStatus
from app.db.repositories.chat import ChatRepository
from app.db.repositories.tasks import TaskRepository
from app.memory.retriever import MemoryRetriever


class AgentOrchestrator:
    def __init__(self, memory_retriever: MemoryRetriever) -> None:
        self.memory_retriever = memory_retriever
        self.graph = build_state_graph()

    async def start_run(self, db: Session, session_id: str, prompt: str) -> str:
        chat_repo = ChatRepository(db)
        task_repo = TaskRepository(db)
        chat_repo.add_message(session_id, "user", prompt)

        memory_hits = self.memory_retriever.retrieve(session_id=session_id, query=prompt, limit=5)
        graph_state = self.graph.invoke({"prompt": prompt, "memory_summary": "", "role_plan": [], "final_prompt": ""})
        root_task = task_repo.create_task(
            session_id=session_id,
            role="orchestrator",
            name="Coordinate agent run",
            payload={
                "prompt": prompt,
                "memory_hits": [hit.model_dump() for hit in memory_hits],
                "final_prompt": graph_state["final_prompt"],
            },
            status=TaskStatus.queued,
        )

        roles = graph_state["role_plan"]
        for role_info in roles:
            task_repo.create_task(
                session_id=session_id,
                parent_id=root_task.id,
                role=role_info["role"],
                name=f"{role_info['role']} task",
                payload={
                    "prompt": prompt,
                    "responsibility": role_info["responsibility"],
                    "memory_hits": [hit.model_dump() for hit in memory_hits],
                },
                status=TaskStatus.queued,
            )
        task_repo.add_event(root_task.id, "task.created", "Created root orchestration task", {"prompt": prompt})
        await event_hub.for_session(session_id).publish(
            {
                "type": "task.created",
                "session_id": session_id,
                "task_id": root_task.id,
                "parent_id": root_task.parent_id,
                "role": root_task.role,
                "name": root_task.name,
                "status": root_task.status.value,
            }
        )
        return root_task.id
