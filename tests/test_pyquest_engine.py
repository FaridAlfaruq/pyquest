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

    # l3n15 is in Zone 3: zone lock (F2.1) needs Zones 1-2 cleared first.
    earlier = {q["id"] for q in quests if q["zone"] < 3}
    engine.progress.completed_quests |= earlier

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
    assert engine.progress.completed_quests == earlier | {"l3n15"}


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


ZONE4_NPC_BY_LEVEL = {1: "npc_owl_ranger", 2: "npc_owl_ranger", 3: "npc_turtle_judge", 4: "npc_badger_guard", 5: "npc_dragon_ember"}

# Roadmap F1.3: themed levels give each zone's quests to exactly one guest NPC (must match LEVEL_THEMES in world_map.js).
GUEST_NPCS_BY_LEVEL = {
    3: {1: "npc_beaver_builder", 2: "npc_hamster_coder", 3: "npc_parrot_designer", 4: "npc_turtle_judge"},
    4: {1: "npc_meerkat_detective", 2: "npc_robo_hedgehog", 3: "npc_bat_nightvision", 4: "npc_badger_guard"},
    5: {1: "npc_firefly_tracker", 2: "npc_gecko_painter", 3: "npc_chameleon_maskmaker", 4: "npc_dragon_ember"},
}


def test_themed_levels_assign_each_zone_to_its_guest_npc() -> None:
    for level, guests in GUEST_NPCS_BY_LEVEL.items():
        for mode in ("normal", "hard"):
            for q in PyQuestEngine(level=level, mode=mode).list_quests():
                assert q["npc_id"] == guests[q["zone"]], f"{q['id']} ({mode}) should belong to {guests[q['zone']]}"


def test_list_quests_exposes_zone_dedicated_npc_ids_across_all_levels_and_modes() -> None:
    for level in (1, 2, 3, 4, 5):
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
            assert zone_npcs[4] == {ZONE4_NPC_BY_LEVEL[level]}
            for npc_id, zones in npc_zones.items():
                assert len(zones) == 1, f"{npc_id} spans multiple zones in L{level} {mode}: {zones}"


def test_ai1_and_ai2_normal_hard_isolation_and_no_double_xp() -> None:
    engine = PyQuestEngine(level=4, mode="normal")
    assert engine.default_quest_id() == "ai1n01"
    assert len(engine.list_quests()) == 16

    code = 'def predict_ripe(s, c):\n    return "Ripe" if s >= 7 and c >= 6 else "Unripe"\nprint(predict_ripe(8, 7))'
    r1 = engine.submit("ai1n01", code)
    assert r1["passed"] is True and r1["first_clear"] is True and r1["xp_awarded"] == 40
    r2 = engine.submit("ai1n01", code)
    assert r2["passed"] is True and r2["first_clear"] is False and r2["xp_awarded"] == 0
    assert r2["total_xp"] == 40

    ai1_saved = engine.export_progress()
    engine.set_level_mode(5, "hard", None)
    assert engine.default_quest_id() == "ai2h01"
    assert engine.progress.xp == 0
    assert len(engine.list_quests()) == 16

    engine.set_level_mode(4, "normal", ai1_saved)
    assert engine.progress.xp == 40
    assert engine.progress.completed_quests == {"ai1n01"}


def test_engine_boot_levels_1_to_3_does_not_import_numpy() -> None:
    import subprocess

    script = (
        "import sys; "
        "from games.pyquest.src.engine import PyQuestEngine; "
        "e = PyQuestEngine(level=1, mode='normal'); "
        "e.submit('q01', 'print(\"Hello Cobe\")'); "
        "e.set_level_mode(2, 'normal', None); "
        "e.set_level_mode(3, 'normal', None); "
        "assert 'numpy' not in sys.modules; "
        "assert 'games.pyquest.src.ai1_validator' not in sys.modules; "
        "assert 'games.pyquest.src.ai2_validator' not in sys.modules"
    )
    proc = subprocess.run([sys.executable, "-c", script], cwd=str(ROOT_DIR), capture_output=True, text=True, check=False)
    assert proc.returncode == 0, proc.stderr


def test_quest_dialogue_fields_default_empty_and_serialize() -> None:
    import dataclasses

    engine = PyQuestEngine(level=1)
    q = engine.get_quest("q01")
    assert q["dialogue_intro"] == [] and q["dialogue_done"] == ""

    base = engine._quest_list()[0]
    talky = dataclasses.replace(base, dialogue_intro=("Hi Cobe!", "Ready?"), dialogue_done="Great job!")
    data = engine._serialize_quest(talky)
    assert data["dialogue_intro"] == ["Hi Cobe!", "Ready?"]
    assert data["dialogue_done"] == "Great job!"


def test_all_quest_dialogue_follows_age_guardrails() -> None:
    # Roadmap §4: players are 10-14, so dialogue stays short (max 3 lines, max 15 words each).
    for level in (1, 2, 3, 4, 5):
        for mode in ("normal", "hard"):
            engine = PyQuestEngine(level=level, mode=mode)
            for quest in engine._quest_list():
                assert isinstance(quest.dialogue_intro, tuple)
                assert len(quest.dialogue_intro) <= 3, quest.id
                assert len(quest.dialogue_finale) <= 3, quest.id
                for line in (*quest.dialogue_intro, quest.dialogue_done, *quest.dialogue_finale):
                    assert len(line.split()) <= 15, f"{quest.id}: dialogue line too long: {line!r}"


def test_themed_levels_tell_a_story_per_zone_with_one_finale() -> None:
    for level in (3, 4, 5):
        for mode in ("normal", "hard"):
            quests = sorted(PyQuestEngine(level=level, mode=mode)._quest_list(), key=lambda q: q.order)
            for zone in (1, 2, 3, 4):
                in_zone = [q for q in quests if q.zone == zone]
                assert in_zone[0].dialogue_intro, f"L{level} {mode} Z{zone}: first quest needs a story intro"
                assert in_zone[-1].dialogue_done, f"L{level} {mode} Z{zone}: last quest needs a done line"
            finales = [q.id for q in quests if q.dialogue_finale]
            assert finales == [quests[-1].id], f"L{level} {mode}: finale only on the final quest"
            assert PyQuestEngine(level=level, mode=mode).get_quest(quests[-1].id)["dialogue_finale"]
            listed = {q["id"]: q for q in PyQuestEngine(level=level, mode=mode).list_quests()}
            assert listed[quests[0].id]["dialogue_intro"] == list(quests[0].dialogue_intro)
    for level in (1, 2):
        assert not any(q.dialogue_finale or q.dialogue_intro for q in PyQuestEngine(level=level)._quest_list())


L3N15_SOLUTION = "class Box:\n    def __init__(self, x, y, w, h):\n        self.x = x\n        self.y = y\n        self.w = w\n        self.h = h\n    def hit(self, mx, my):\n        return self.x <= mx <= self.x + self.w and self.y <= my <= self.y + self.h\nprint(Box(100, 80, 120, 50).hit(150, 100))"


def _zone_ids(engine: PyQuestEngine, zone: int) -> set[str]:
    return {q["id"] for q in engine.list_quests() if q["zone"] == zone}


def test_zone_lock_blocks_valid_code_and_grants_no_xp() -> None:
    engine = PyQuestEngine(level=3, mode="normal")
    res = engine.submit("l3n15", L3N15_SOLUTION)  # correct code, but Zone 3 is locked
    assert res["passed"] is False
    assert res["error_type"] == "ZoneLocked"
    assert "Zone 1" in res["feedback"]
    assert res["xp_awarded"] == 0 and res["total_xp"] == 0
    assert "l3n15" not in engine.progress.completed_quests
    assert engine.get_quest("l3n15")["locked_by_zone"] == 1


def test_zone_lock_rejects_before_running_code() -> None:
    engine = PyQuestEngine(level=4, mode="normal")
    zone2_quest = sorted(_zone_ids(engine, 2))[0]
    res = engine.submit(zone2_quest, "def broken(:\n")  # syntax error must not even be parsed
    assert res["error_type"] == "ZoneLocked"
    assert res["stdout"] == ""


def test_zone_lock_opens_zone_by_zone_and_still_blocks_double_xp() -> None:
    engine = PyQuestEngine(level=3, mode="normal")
    flags = {q["id"]: q["locked_by_zone"] for q in engine.list_quests()}
    assert all(flags[qid] is None for qid in _zone_ids(engine, 1))
    assert all(flags[qid] == 1 for qid in _zone_ids(engine, 3))

    engine.progress.completed_quests |= _zone_ids(engine, 1)
    flags = {q["id"]: q["locked_by_zone"] for q in engine.list_quests()}
    assert all(flags[qid] is None for qid in _zone_ids(engine, 2))
    assert all(flags[qid] == 2 for qid in _zone_ids(engine, 3))  # one unfinished zone still blocks
    assert engine.submit("l3n15", L3N15_SOLUTION)["error_type"] == "ZoneLocked"

    engine.progress.completed_quests |= _zone_ids(engine, 2)
    first = engine.submit("l3n15", L3N15_SOLUTION)
    again = engine.submit("l3n15", L3N15_SOLUTION)
    assert first["passed"] is True and first["xp_awarded"] == 80
    assert again["passed"] is True and again["xp_awarded"] == 0 and again["total_xp"] == 80


def test_zone_lock_wrong_code_in_open_zone_still_fails_normally() -> None:
    engine = PyQuestEngine(level=3, mode="normal")
    engine.progress.completed_quests |= _zone_ids(engine, 1) | _zone_ids(engine, 2)
    res = engine.submit("l3n15", 'print("True")')  # hardcoded output, no class
    assert res["passed"] is False and res["error_type"] != "ZoneLocked" and res["xp_awarded"] == 0


def test_levels_1_and_2_have_no_zone_lock() -> None:
    for level in (1, 2):
        for mode in ("normal", "hard"):
            engine = PyQuestEngine(level=level, mode=mode)
            assert all(q["locked_by_zone"] is None for q in engine.list_quests())
