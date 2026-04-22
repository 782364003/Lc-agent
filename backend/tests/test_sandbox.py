from pathlib import Path

import pytest

from app.tools.sandbox import CommandSandbox, SandboxViolationError


def test_allows_whitelisted_command_inside_workdir() -> None:
    sandbox = CommandSandbox()
    resolved = sandbox.validate(["git", "status"], Path("."))
    assert resolved.exists()


def test_rejects_non_whitelisted_command() -> None:
    sandbox = CommandSandbox()
    with pytest.raises(SandboxViolationError):
        sandbox.validate(["curl", "https://example.com"], Path("."))

