"""Headless PyQuest game engine driving progression, quest views, and in-stage animations."""

from __future__ import annotations

from typing import Any

from games.pyquest.src.ai1_quests import AI1_HARD_QUESTS, AI1_NORMAL_QUESTS
from games.pyquest.src.ai2_quests import AI2_HARD_QUESTS, AI2_NORMAL_QUESTS
from games.pyquest.src.hard_quests import HARD_QUESTS
from games.pyquest.src.hard_validator import validate_hard_submission
from games.pyquest.src.level2_quests import LEVEL2_HARD_QUESTS, LEVEL2_NORMAL_QUESTS
from games.pyquest.src.level2_validator import validate_level2_submission
from games.pyquest.src.level3_quests import LEVEL3_HARD_QUESTS, LEVEL3_NORMAL_QUESTS
from games.pyquest.src.level3_validator import validate_level3_submission
from games.pyquest.src.quests import LEVEL1_QUESTS, QuestDefinition
from games.pyquest.src.validator import ValidationResult, validate_quest_submission
from games.shared.progression import PlayerProgress


class PyQuestEngine:
    """UI-independent game state and submission coordinator for PyQuest."""

    def __init__(self, progress: PlayerProgress | None = None, level: int = 1, mode: str = "normal") -> None:
        self.level = level if level in (1, 2, 3, 4, 5) else 1
        self.mode = "hard" if mode == "hard" else "normal"
        self.progress = progress if progress is not None else PlayerProgress(current_quest_id=self.default_quest_id())
        if self.progress.current_quest_id not in self._quest_map():
            self.progress.current_quest_id = self.default_quest_id()

    def default_quest_id(self) -> str:
        if self.level == 5:
            return "ai2h01" if self.mode == "hard" else "ai2n01"
        if self.level == 4:
            return "ai1h01" if self.mode == "hard" else "ai1n01"
        if self.level == 3:
            return "l3h01" if self.mode == "hard" else "l3n01"
        if self.level == 2:
            return "l2h01" if self.mode == "hard" else "l2n01"
        return "h01" if self.mode == "hard" else "q01"

    def _quest_list(self) -> list[QuestDefinition]:
        if self.level == 5:
            return AI2_HARD_QUESTS if self.mode == "hard" else AI2_NORMAL_QUESTS
        if self.level == 4:
            return AI1_HARD_QUESTS if self.mode == "hard" else AI1_NORMAL_QUESTS
        if self.level == 3:
            return LEVEL3_HARD_QUESTS if self.mode == "hard" else LEVEL3_NORMAL_QUESTS
        if self.level == 2:
            return LEVEL2_HARD_QUESTS if self.mode == "hard" else LEVEL2_NORMAL_QUESTS
        return HARD_QUESTS if self.mode == "hard" else LEVEL1_QUESTS

    def _quest_map(self) -> dict[str, QuestDefinition]:
        return {q.id: q for q in self._quest_list()}

    def _get_quest_def(self, quest_id: str) -> QuestDefinition:
        qmap = self._quest_map()
        if quest_id not in qmap:
            raise KeyError(f"Unknown quest id for level {self.level} {self.mode} mode: {quest_id}")
        return qmap[quest_id]

    def _next_quest_id(self, quest_id: str) -> str | None:
        current = self._get_quest_def(quest_id)
        for quest in self._quest_list():
            if quest.order == current.order + 1:
                return quest.id
        return None

    def _locked_by_zone(self, zone: int) -> int | None:
        """Return the earliest unfinished earlier zone blocking `zone`, or None (roadmap F2.1).

        Only themed levels (Level 3, AI 1, AI 2) lock zones; Level 1/2 stay open.
        """
        if self.level < 3:
            return None
        unfinished = [q.zone for q in self._quest_list() if q.zone < zone and q.id not in self.progress.completed_quests]
        return min(unfinished) if unfinished else None

    def set_level_mode(self, level: int, mode: str, saved_data: dict[str, Any] | None = None) -> None:
        """Switch between Level 1-3 / AI 1-2 and normal/hard quest packs with isolated progress."""
        self.level = level if level in (1, 2, 3, 4, 5) else 1
        self.mode = "hard" if mode == "hard" else "normal"
        self.load_progress(saved_data)

    def set_mode(self, mode: str, saved_data: dict[str, Any] | None = None) -> None:
        """Switch between 'normal' and 'hard' quest packs for the active level."""
        self.set_level_mode(self.level, mode, saved_data)

    def list_quests(self) -> list[dict[str, Any]]:
        """Return summary metadata for all quests in the active mode."""
        return [
            {
                "id": q.id,
                "order": q.order,
                "zone": q.zone,
                "npc_id": q.npc_id,
                "title": q.title,
                "topic": q.topic,
                "xp_reward": q.xp_reward,
                "completed": q.id in self.progress.completed_quests,
                "locked_by_zone": self._locked_by_zone(q.zone),
                "dialogue_intro": list(q.dialogue_intro),  # NPC talk picks its target from this list
            }
            for q in self._quest_list()
        ]

    def get_quest(self, quest_id: str) -> dict[str, Any]:
        """Return full quest details and current progress snapshot."""
        quest = self._get_quest_def(quest_id)
        self.progress.current_quest_id = quest.id
        return self._serialize_quest(quest)

    def submit(self, quest_id: str, code: str) -> dict[str, Any]:
        """Validate submission, update XP once per quest, and emit animation events."""
        quest = self._get_quest_def(quest_id)
        blocking_zone = self._locked_by_zone(quest.zone)
        if blocking_zone is not None:
            # Enforced here, not only in the UI: locked quests never run code or grant XP.
            result = ValidationResult(
                passed=False,
                quest_id=quest.id,
                feedback=f"This zone is locked. Finish all Zone {blocking_zone} quests first!",
                error_type="ZoneLocked",
            )
        elif self.level == 5:
            from games.pyquest.src.ai2_validator import validate_ai2_submission

            result = validate_ai2_submission(self.mode, quest_id, code)
        elif self.level == 4:
            from games.pyquest.src.ai1_validator import validate_ai1_submission

            result = validate_ai1_submission(self.mode, quest_id, code)
        elif self.level == 3:
            result = validate_level3_submission(self.mode, quest_id, code)
        elif self.level == 2:
            result = validate_level2_submission(self.mode, quest_id, code)
        elif self.mode == "hard":
            result = validate_hard_submission(quest_id, code)
        else:
            result = validate_quest_submission(quest_id, code)

        first_clear = False
        xp_awarded = 0
        next_quest_id = self._next_quest_id(quest.id)

        if result.passed:
            first_clear, xp_awarded = self.progress.record_completion(quest.id, quest.xp_reward)
            world_patch = result.visual_data.get("world_patch")
            if isinstance(world_patch, dict):
                self.progress.world_state.update(world_patch)
            if next_quest_id is not None:
                self.progress.current_quest_id = next_quest_id

        animations = self._build_animations(quest, result)
        return {
            "level": self.level,
            "mode": self.mode,
            "passed": result.passed,
            "quest_id": quest.id,
            "feedback": result.feedback,
            "stdout": result.stdout,
            "error_type": result.error_type,
            "error_line": result.error_line,
            "xp_awarded": xp_awarded,
            "first_clear": first_clear,
            "total_xp": self.progress.xp,
            "completed_quests": sorted(self.progress.completed_quests),
            "next_quest_id": next_quest_id,
            "visual_data": result.visual_data,
            "world_state": dict(self.progress.world_state),
            "animations": animations,
            "progress": self.progress.to_dict(),
        }

    def export_progress(self) -> dict[str, Any]:
        """Return JSON-serializable progress snapshot."""
        return self.progress.to_dict()

    def load_progress(self, data: dict[str, Any] | None) -> None:
        """Restore progress safely from serialized JSON data."""
        loaded = PlayerProgress.from_dict(data)
        if loaded.current_quest_id not in self._quest_map():
            loaded.current_quest_id = self.default_quest_id()
        self.progress = loaded

    def reset_progress(self) -> dict[str, Any]:
        """Reset active mode progress back to its first quest with 0 XP."""
        self.progress = PlayerProgress(current_quest_id=self.default_quest_id())
        return self.export_progress()

    def _serialize_quest(self, quest: QuestDefinition) -> dict[str, Any]:
        return {
            "level": self.level,
            "mode": self.mode,
            "id": quest.id,
            "order": quest.order,
            "zone": quest.zone,
            "title": quest.title,
            "topic": quest.topic,
            "xp_reward": quest.xp_reward,
            "story": quest.story,
            "instruction": quest.instruction,
            "hint": quest.hint,
            "starter_code": quest.starter_code,
            "npc_id": quest.npc_id,
            "scene_props": list(quest.scene_props),
            "hud_icons": list(quest.hud_icons),
            "expected_output": quest.expected_output,
            "dialogue_intro": list(quest.dialogue_intro),
            "dialogue_done": quest.dialogue_done,
            "dialogue_finale": list(quest.dialogue_finale),
            "locked_by_zone": self._locked_by_zone(quest.zone),
            "completed": quest.id in self.progress.completed_quests,
            "world_state": dict(self.progress.world_state),
            "progress": self.progress.to_dict(),
        }

    def _extract_pop_items(self, visual_data: dict[str, Any]) -> list[str]:
        for key in ("bag_items", "menu_items", "coop_items", "stickers", "items"):
            val = visual_data.get(key)
            if isinstance(val, list) and val:
                return [str(item) for item in val]
        menu_dict = visual_data.get("menu_dict")
        if isinstance(menu_dict, dict) and menu_dict:
            return [str(k) for k in menu_dict.keys()]
        item_icon = visual_data.get("item_icon")
        if isinstance(item_icon, str) and item_icon:
            return [item_icon]
        return []

    def _build_animations(self, quest: QuestDefinition, result: ValidationResult) -> list[dict[str, Any]]:
        stdout_lines = [ln.strip()[:60] for ln in result.stdout.splitlines() if ln.strip()][:6]

        if not result.passed:
            return [
                {
                    "type": "confused",
                    "text": result.feedback,
                    "stdout_lines": stdout_lines[:3],
                }
            ]

        events: list[dict[str, Any]] = [
            {"type": "hud_update", "visual_data": result.visual_data},
            {"type": "world_state", "world_state": dict(self.progress.world_state)},
        ]

        world_patch = result.visual_data.get("world_patch")
        if isinstance(world_patch, dict):
            if "canteen_bread_stock" in world_patch:
                events.append({"type": "walk_to_prop", "prop": "canteen_display"})
                events.append({"type": "prop_interact", "prop": "canteen_display", "carrying": world_patch.get("carrying_item")})
            elif world_patch.get("gate_open"):
                events.append({"type": "walk_to_prop", "prop": "school_gate"})
                events.append({"type": "prop_interact", "prop": "school_gate"})
            elif world_patch.get("locker_open"):
                events.append({"type": "walk_to_prop", "prop": "club_lockers"})
                events.append({"type": "prop_interact", "prop": "club_lockers"})
            elif world_patch.get("counter_items"):
                events.append({"type": "walk_to_prop", "prop": "canteen_counter"})
                events.append({"type": "prop_interact", "prop": "canteen_counter"})

        oop_overlay = result.visual_data.get("oop_overlay")
        if isinstance(oop_overlay, dict):
            events.append({"type": "oop_overlay", "overlay": oop_overlay})

        pop_items = self._extract_pop_items(result.visual_data)
        if pop_items and quest.id != "q13":
            events.append({"type": "item_pop", "items": pop_items})

        # Quests that print step-by-step during walk/battery animations speak inside those events.
        if stdout_lines and quest.id not in {"q12", "q13", "q14", "h05", "h13", "l2n01", "l2n07"}:
            events.append({"type": "speech_lines", "lines": stdout_lines})

        if quest.id in {"q12", "h05", "h13", "l2n07", "l2h02"}:
            events.append(
                {
                    "type": "walk_steps",
                    "steps": result.visual_data.get("steps", 5),
                    "labels": result.visual_data.get("step_labels", []),
                }
            )
        elif quest.id == "q13":
            items = result.visual_data.get("items", [])
            events.append(
                {
                    "type": "walk_steps",
                    "steps": max(1, len(items)),
                    "labels": items,
                    "pop_items": items,
                }
            )
        elif quest.id in {"q14", "l2n01"}:
            events.append(
                {
                    "type": "battery_steps",
                    "steps": result.visual_data.get("battery_steps", [40, 60, 80, 100]),
                }
            )
            events.append({"type": "collect"})
        elif quest.success_animation == "walk":
            events.append({"type": "walk_steps", "steps": 3, "labels": []})
        elif quest.success_animation == "collect":
            events.append({"type": "walk_steps", "steps": 3, "target": "crystal", "labels": []})
            events.append({"type": "collect"})
        elif quest.success_animation == "celebrate":
            events.append({"type": "walk_steps", "steps": 3, "target": "crystal", "labels": []})
            events.append({"type": "collect"})
            events.append({"type": "celebrate"})
        else:
            events.append({"type": "wave"})

        events.append({"type": "npc_react", "pose": "celebrate"})
        return events
