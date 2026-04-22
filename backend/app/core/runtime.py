from functools import lru_cache
from pathlib import Path

from app.agents.orchestrator import AgentOrchestrator
from app.memory.retriever import MemoryRetriever
from app.providers.base import ModelProvider
from app.providers.openai_compatible import OpenAICompatibleProvider
from app.skills.registry import SkillRegistry
from app.tasks.dispatcher import TaskDispatcher
from app.tasks.worker import TaskWorker


@lru_cache
def get_provider() -> ModelProvider:
    return OpenAICompatibleProvider()


@lru_cache
def get_memory_retriever() -> MemoryRetriever:
    return MemoryRetriever()


@lru_cache
def get_orchestrator() -> AgentOrchestrator:
    return AgentOrchestrator(get_memory_retriever())


@lru_cache
def get_dispatcher() -> TaskDispatcher:
    return TaskDispatcher()


@lru_cache
def get_worker() -> TaskWorker:
    return TaskWorker(get_provider(), get_memory_retriever())


@lru_cache
def get_skill_registry() -> SkillRegistry:
    return SkillRegistry(Path("skills"))
