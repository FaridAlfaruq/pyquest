"""Shared cross-game sandbox and progression primitives."""

from games.shared.progression import PlayerProgress
from games.shared.sandbox import (
    ExecutionResult,
    LoopLimitError,
    SandboxSecurityError,
    execute_user_code,
)

__all__ = [
    "ExecutionResult",
    "LoopLimitError",
    "PlayerProgress",
    "SandboxSecurityError",
    "execute_user_code",
]
