# Lc-agent

`Lc-agent` is a local-first Python agent runtime with a React frontend, a FastAPI backend, multi-agent orchestration, task recovery, a plugin system, and hybrid memory.

## Architecture

- `backend`: FastAPI app, agent orchestration, task runtime, memory, provider abstraction, CLI, sandboxed tool execution.
- `frontend`: React task-aware chat UI.
- `skills`: Python, config, and process plugin examples.

## Local development

### Backend

```powershell
uv sync --dev
uv run alembic upgrade head
uv run agent-server
```

### Worker

```powershell
uv run agent-worker
```

### Run a task from terminal

```powershell
uv run agent-run <session_id> "<prompt>"
```

### Frontend

```powershell
cd frontend
npm install
npm run dev
```

## Configuration

Copy `.env.example` to `.env` and adjust the values for your OpenAI-compatible endpoint, storage paths, and CLI sandbox settings.

## Test

```powershell
uv run pytest backend/tests
```
