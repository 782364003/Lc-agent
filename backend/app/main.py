from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.routes import chat, skills, stream, system, tasks
from app.db.base import Base
from app.db.session import engine
from app.core.logging import configure_logging


def create_app() -> FastAPI:
    configure_logging()
    app = FastAPI(title="Lc-agent", version="0.1.0")
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    app.include_router(system.router, prefix="/api/system", tags=["system"])
    app.include_router(stream.router, prefix="/api/stream", tags=["stream"])
    app.include_router(chat.router, prefix="/api/chat", tags=["chat"])
    app.include_router(tasks.router, prefix="/api/tasks", tags=["tasks"])
    app.include_router(skills.router, prefix="/api/skills", tags=["skills"])

    @app.on_event("startup")
    async def on_startup() -> None:
        Base.metadata.create_all(bind=engine)

    return app


app = create_app()
