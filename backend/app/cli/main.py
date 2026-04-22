from __future__ import annotations

import asyncio

import typer
import uvicorn

from app.core.runtime import get_skill_registry, get_worker
from app.db.base import Base
from app.db.session import SessionLocal, engine
from app.tasks.recovery import RecoveryManager

cli = typer.Typer(no_args_is_help=True)


@cli.command("server")
def serve() -> None:
    Base.metadata.create_all(bind=engine)
    uvicorn.run("app.main:app", host="127.0.0.1", port=8000, reload=False)


@cli.command("worker")
def worker() -> None:
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    try:
        RecoveryManager().recover(db)
    finally:
        db.close()
    asyncio.run(get_worker().loop(SessionLocal))


@cli.command("run")
def run(session_id: str, prompt: str) -> None:
    from app.agents.orchestrator import AgentOrchestrator
    from app.memory.retriever import MemoryRetriever

    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    try:
        orchestrator = AgentOrchestrator(MemoryRetriever())
        task_id = asyncio.run(orchestrator.start_run(db, session_id=session_id, prompt=prompt))
        typer.echo(task_id)
    finally:
        db.close()


skill_cli = typer.Typer(no_args_is_help=True)
task_cli = typer.Typer(no_args_is_help=True)


@skill_cli.command("list")
def list_skills() -> None:
    for skill in get_skill_registry().list():
        typer.echo(f"{skill.name} [{skill.kind}] {skill.version}")


@task_cli.command("retry")
def retry_task(task_id: str) -> None:
    from app.tasks.dispatcher import TaskDispatcher

    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    try:
        asyncio.run(TaskDispatcher().queue(db, task_id))
        typer.echo(f"Queued {task_id}")
    finally:
        db.close()


cli.add_typer(skill_cli, name="skill")
cli.add_typer(task_cli, name="task")


if __name__ == "__main__":
    cli()
