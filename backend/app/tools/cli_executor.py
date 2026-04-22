from __future__ import annotations

import asyncio
from datetime import datetime
from pathlib import Path

from app.core.config import get_settings
from app.tools.sandbox import CommandSandbox


class CLIExecutor:
    def __init__(self) -> None:
        self.settings = get_settings()
        self.sandbox = CommandSandbox()
        self.audit_log = Path(".logs/cli_audit.log")
        self.audit_log.parent.mkdir(parents=True, exist_ok=True)

    async def run(self, command: list[str], workdir: str | Path) -> dict:
        resolved_workdir = self.sandbox.validate(command, workdir)
        process = await asyncio.create_subprocess_exec(
            *command,
            cwd=str(resolved_workdir),
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.PIPE,
        )
        try:
            stdout, stderr = await asyncio.wait_for(process.communicate(), timeout=self.settings.cli_timeout_seconds)
        except TimeoutError:
            process.kill()
            await process.wait()
            raise

        result = {
            "command": command,
            "workdir": str(resolved_workdir),
            "return_code": process.returncode,
            "stdout": stdout.decode("utf-8", errors="ignore"),
            "stderr": stderr.decode("utf-8", errors="ignore"),
            "completed_at": datetime.utcnow().isoformat(),
        }
        with self.audit_log.open("a", encoding="utf-8") as handle:
            handle.write(f"{result}\n")
        return result
