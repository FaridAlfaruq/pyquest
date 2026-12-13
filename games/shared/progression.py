"""Pure-Python player progression state with strict no-double-XP protection."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any


@dataclass
class PlayerProgress:
    """Tracks completed quests, total XP, and active quest selection."""

    completed_quests: set[str] = field(default_factory=set)
    xp: int = 0
    current_quest_id: str = "q01"
    world_state: dict[str, Any] = field(default_factory=dict)

    def record_completion(self, quest_id: str, xp_reward: int) -> tuple[bool, int]:
        """Award XP strictly once per unique quest_id; return (first_clear, awarded_xp)."""
        if xp_reward < 0:
            raise ValueError("xp_reward cannot be negative")
        if quest_id in self.completed_quests:
            return (False, 0)
        self.completed_quests.add(quest_id)
        self.xp += xp_reward
        return (True, xp_reward)

    def to_dict(self) -> dict[str, Any]:
        """Serialize progress into a JSON-compatible dictionary."""
        return {
            "completed_quests": sorted(self.completed_quests),
            "xp": self.xp,
            "current_quest_id": self.current_quest_id,
            "world_state": dict(self.world_state),
        }

    @classmethod
    def from_dict(cls, data: dict[str, Any] | None) -> PlayerProgress:
        """Deserialize saved progress defensively from JSON data."""
        if not isinstance(data, dict):
            return cls()
        raw_completed = data.get("completed_quests", [])
        completed = (
            {str(q) for q in raw_completed if isinstance(q, str)}
            if isinstance(raw_completed, list)
            else set()
        )
        raw_xp = data.get("xp", 0)
        xp = raw_xp if type(raw_xp) is int and raw_xp >= 0 else 0
        raw_cur = data.get("current_quest_id", "q01")
        current = raw_cur if isinstance(raw_cur, str) and raw_cur else "q01"
        raw_ws = data.get("world_state", {})
        world_state = dict(raw_ws) if isinstance(raw_ws, dict) else {}
        return cls(completed_quests=completed, xp=xp, current_quest_id=current, world_state=world_state)
