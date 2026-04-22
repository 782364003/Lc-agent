from __future__ import annotations

from pathlib import Path

from app.core.config import get_settings


class SandboxViolationError(RuntimeError):
    pass


class CommandSandbox:
    def __init__(self) -> None:
        self.settings = get_settings()

    def validate(self, command: list[str], workdir: str | Path) -> Path:
        if not command:
            raise SandboxViolationError("Command is empty")
        executable = command[0]
        if executable not in self.settings.allowed_commands:
            raise SandboxViolationError(f"Command '{executable}' is not allowed")

        resolved = Path(workdir).resolve()
        if not any(str(resolved).startswith(str(allowed)) for allowed in self.settings.allowed_workdirs):
            raise SandboxViolationError(f"Working directory '{resolved}' is not allowed")
        return resolved

