"""Automated tests for PyQuestEngine state, animations, persistence, and no-double-XP."""

from __future__ import annotations

import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parents[1]
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from games.pyquest.src.engine import PyQuestEngine  # noqa: E402


def test_list_and_get_quests_cover_15_quests_across_4_zones() -> None:
    engine = PyQuestEngine()
    quests = engine.list_quests()
    assert len(quests) == 15
    assert {q["zone"] for q in quests} == {1, 2, 3, 4}

    q1 = engine.get_quest("q01")
    assert q1["id"] == "q01"
    assert q1["completed"] is False


def test_no_double_xp_on_repeated_completions() -> None:
    engine = PyQuestEngine()
    first = engine.submit("q01", 'print("Hello Cobe!")')
    assert first["passed"] is True
    assert first["first_clear"] is True
    assert first["xp_awarded"] == 20
    assert first["total_xp"] == 20
    assert first["next_quest_id"] == "q02"

    replay = engine.submit("q01", 'print("Good morning Cobe!")')
    assert replay["passed"] is True
    assert replay["first_clear"] is False
    assert replay["xp_awarded"] == 0
    assert replay["total_xp"] == 20


def test_engine_emits_expected_in_stage_animation_events() -> None:
    engine = PyQuestEngine()

    fail = engine.submit("q01", 'print("Hello")')
    assert fail["passed"] is False
    assert fail["animations"][0]["type"] == "confused"

    syntax_fail = engine.submit("q01", 'x = 1\nprint("Hello"')
    assert syntax_fail["passed"] is False
    assert syntax_fail["error_line"] == 2

    q1 = engine.submit("q01", 'print("Hello Cobe")')
    assert [a["type"] for a in q1["animations"]] == [
        "hud_update",
        "world_state",
        "walk_to_prop",
        "prop_interact",
        "speech_lines",
        "wave",
        "npc_react",
    ]

    q5 = engine.submit("q05", 'bag = ["book", "pencil", "bottle"]\nprint(bag)')
    assert any(a["type"] == "item_pop" and a["items"] == ["book", "pencil", "bottle"] for a in q5["animations"])

    q12 = engine.submit("q12", "for i in range(1, 6):\n    print(i)")
    assert any(a["type"] == "walk_steps" and a["steps"] == 5 for a in q12["animations"])

    q15 = engine.submit("q15", "points = [15, 25, 30, 30]\nt = 0\nfor x in points:\n    t += x\nprint(t)")
    assert [a["type"] for a in q15["animations"]] == [
        "hud_update",
        "world_state",
        "speech_lines",
        "walk_steps",
        "collect",
        "celebrate",
        "npc_react",
    ]
    assert any(a.get("type") == "walk_steps" and a.get("target") == "crystal" for a in q15["animations"])


def test_progress_export_and_load_roundtrip() -> None:
    engine = PyQuestEngine()
    engine.submit("q01", 'print("Cobe!")')
    engine.submit("q02", 'name = "Cobe"\ncash = 5000\nprint(name, cash)')
    saved = engine.export_progress()

    restored = PyQuestEngine()
    restored.load_progress(saved)
    assert restored.progress.xp == 45
    assert restored.progress.completed_quests == {"q01", "q02"}
    assert restored.submit("q02", 'name = "Cobe"\ncash = 9000\nprint(name, cash)')["xp_awarded"] == 0

    restored.load_progress({"xp": -99, "completed_quests": "invalid"})
    assert restored.progress.xp == 0
    assert restored.progress.completed_quests == set()


def test_hard_mode_switching_progress_and_no_double_xp() -> None:
    engine = PyQuestEngine(mode="hard")
    assert engine.mode == "hard"
    quests = engine.list_quests()
    assert len(quests) == 15
    assert quests[0]["id"] == "h01"
    h1 = engine.get_quest("h01")
    assert h1["mode"] == "hard"
    assert h1["expected_output"] == "Buy"

    first = engine.submit("h01", 'coins = 12000\nprice = 8000\nif coins >= price:\n    print("Buy")\nelse:\n    print("Wait")')
    assert first["passed"] is True
    assert first["first_clear"] is True
    assert first["xp_awarded"] == 30
    assert first["total_xp"] == 30
    assert first["next_quest_id"] == "h02"

    replay = engine.submit("h01", 'coins = 12000\nprice = 8000\nif coins >= price:\n    print("Buy")\nelse:\n    print("Wait")')
    assert replay["passed"] is True
    assert replay["xp_awarded"] == 0
    assert replay["total_xp"] == 30

    hard_saved = engine.export_progress()
    engine.set_mode("normal", None)
    assert engine.mode == "normal"
    assert engine.progress.xp == 0
    assert engine.get_quest("q01")["id"] == "q01"

    engine.set_mode("hard", hard_saved)
    assert engine.progress.xp == 30
    assert engine.progress.completed_quests == {"h01"}


def test_level2_normal_and_hard_isolation_and_progression() -> None:
    engine = PyQuestEngine(level=2, mode="normal")
    assert engine.level == 2
    assert engine.mode == "normal"
    quests = engine.list_quests()
    assert len(quests) == 15
    assert quests[0]["id"] == "l2n01"
    first_meta = engine.get_quest("l2n01")
    assert first_meta["level"] == 2
    assert first_meta["expected_output"] == "70\n50\n30"

    res = engine.submit("l2n01", "bat = 90\nwhile bat > 30:\n    bat -= 20\n    print(bat)")
    assert res["passed"] is True
    assert res["level"] == 2
    assert res["xp_awarded"] == 30
    assert res["next_quest_id"] == "l2n02"

    replay = engine.submit("l2n01", "bat = 90\nwhile bat > 30:\n    bat -= 20\n    print(bat)")
    assert replay["passed"] is True
    assert replay["xp_awarded"] == 0

    l2n_saved = engine.export_progress()
    engine.set_level_mode(2, "hard", None)
    assert engine.level == 2
    assert engine.mode == "hard"
    assert engine.progress.xp == 0
    assert engine.get_quest("l2h01")["id"] == "l2h01"

    engine.set_level_mode(2, "normal", l2n_saved)
    assert engine.progress.xp == 30
    assert engine.progress.completed_quests == {"l2n01"}


def test_level3_normal_and_hard_oop_overlay_and_isolation() -> None:
    engine = PyQuestEngine(level=3, mode="normal")
    assert engine.level == 3
    assert engine.mode == "normal"
    quests = engine.list_quests()
    assert len(quests) == 20
    assert quests[0]["id"] == "l3n01"
    assert engine.get_quest("l3n15")["level"] == 3

    res = engine.submit(
        "l3n15",
        "class Box:\n    def __init__(self, x, y, w, h):\n        self.x = x\n        self.y = y\n        self.w = w\n        self.h = h\n    def hit(self, mx, my):\n        return self.x <= mx <= self.x + self.w and self.y <= my <= self.y + self.h\nprint(Box(100, 80, 120, 50).hit(150, 100))",
    )
    assert res["passed"] is True
    assert res["level"] == 3
    assert res["xp_awarded"] == 80
    assert any(ev["type"] == "oop_overlay" for ev in res["animations"])

    l3n_saved = engine.export_progress()
    engine.set_level_mode(3, "hard", None)
    assert engine.level == 3
    assert engine.mode == "hard"
    assert len(engine.list_quests()) == 20
    assert engine.progress.xp == 0
    assert engine.get_quest("l3h01")["id"] == "l3h01"

    engine.set_level_mode(3, "normal", l3n_saved)
    assert engine.progress.xp == 80
    assert engine.progress.completed_quests == {"l3n15"}


def test_world_state_persistence_and_code_driven_prop_effects() -> None:
    engine = PyQuestEngine(level=1, mode="normal")
    assert engine.progress.world_state == {}

    # Buying bread updates canteen stock, carrying_item, and emits prop interaction animations.
    q03_res = engine.submit("q03", "money = 15000\nbread = 4000\nleft = money - bread\nprint(left)")
    assert q03_res["passed"] is True
    assert q03_res["world_state"]["canteen_bread_stock"] == 2
    assert q03_res["world_state"]["carrying_item"] == "melon_bread"
    assert q03_res["world_state"]["coins"] == 11000
    assert any(ev.get("type") == "walk_to_prop" and ev.get("prop") == "canteen_display" for ev in q03_res["animations"])
    assert any(ev.get("type") == "prop_interact" and ev.get("carrying") == "melon_bread" for ev in q03_res["animations"])

    # Roundtrip persistence retains world_state while backward-compatible with older dicts.
    saved = engine.export_progress()
    restored = PyQuestEngine(level=1, mode="normal")
    restored.load_progress(saved)
    assert restored.progress.world_state["canteen_bread_stock"] == 2
    assert restored.progress.world_state["carrying_item"] == "melon_bread"

    legacy = PyQuestEngine(level=1, mode="normal")
    legacy.load_progress({"completed_quests": ["q01"], "xp": 20, "current_quest_id": "q02"})
    assert legacy.progress.world_state == {}

    # Reset clears world_state back to empty.
    reset_snapshot = restored.reset_progress()
    assert reset_snapshot["world_state"] == {}


def test_list_quests_exposes_zone_dedicated_npc_ids_across_all_levels_and_modes() -> None:
    for level in (1, 2, 3):
        for mode in ("normal", "hard"):
            engine = PyQuestEngine(level=level, mode=mode)
            quests = engine.list_quests()
            npc_zones: dict[str, set[int]] = {}
            zone_npcs: dict[int, set[str]] = {}
            for q in quests:
                npc_id = q.get("npc_id")
                assert isinstance(npc_id, str) and npc_id
                npc_zones.setdefault(npc_id, set()).add(q["zone"])
                zone_npcs.setdefault(q["zone"], set()).add(npc_id)

            assert set(zone_npcs.keys()) == {1, 2, 3, 4}
            assert zone_npcs[4] == {"npc_owl_ranger"}
            for npc_id, zones in npc_zones.items():
                assert len(zones) == 1, f"{npc_id} spans multiple zones in L{level} {mode}: {zones}"
