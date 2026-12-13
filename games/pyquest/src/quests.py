"""Quest definitions and processed asset mappings for PyQuest Level 1."""

from __future__ import annotations

from dataclasses import dataclass, field, replace


@dataclass(frozen=True)
class QuestDefinition:
    """Immutable metadata and visual configuration for one PyQuest challenge."""

    id: str
    order: int
    zone: int
    title: str
    topic: str
    xp_reward: int
    story: str
    instruction: str
    hint: str
    starter_code: str
    npc_id: str
    scene_props: list[str] = field(default_factory=list)
    hud_icons: list[str] = field(default_factory=list)
    success_animation: str = "wave"
    expected_output: str = ""
    # Optional NPC dialogue (roadmap F1.4): short lines before the quest and one reaction after passing.
    dialogue_intro: tuple[str, ...] = ()
    dialogue_done: str = ""
    # Closing cutscene lines shown once after the level's final quest is first cleared (roadmap F2.2).
    dialogue_finale: tuple[str, ...] = ()



def apply_story(
    quests: list[QuestDefinition],
    beats: dict[int, tuple[tuple[str, ...], str]],
    finale: tuple[str, ...],
) -> list[QuestDefinition]:
    """Attach per-zone story beats: intro on each zone's first quest, done line on its last, finale on the last quest."""
    by_order = sorted(quests, key=lambda q: q.order)
    first = {}
    last = {}
    for q in by_order:
        first.setdefault(q.zone, q.id)
        last[q.zone] = q.id
    final_id = by_order[-1].id
    out = []
    for q in quests:
        intro, done = beats.get(q.zone, ((), ""))
        changes = {}
        if q.id == first[q.zone] and intro:
            changes["dialogue_intro"] = intro
        if q.id == last[q.zone] and done:
            changes["dialogue_done"] = done
        if q.id == final_id:
            changes["dialogue_finale"] = finale
        out.append(replace(q, **changes) if changes else q)
    return out

LEVEL1_QUESTS: list[QuestDefinition] = [
    QuestDefinition(
        id="q01",
        order=1,
        zone=1,
        title="Morning Greeting at the Gate",
        topic="print() & Strings",
        xp_reward=20,
        story="Calico Cat is waving by the school gate. Print a greeting with 'Cobe' to open it.",
        instruction="Use print(...) to say hello and include the word 'Cobe'.",
        hint='print("Good morning, I am Cobe!")',
        starter_code='# Say hello using print()\nprint("...")\n',
        npc_id="npc_cat_scarf",
        scene_props=["bg_zone1_gate"],
        hud_icons=["icon_ar_glasses"],
        success_animation="wave",
    ),
    QuestDefinition(
        id="q02",
        order=2,
        zone=1,
        title="Check Pocket Money",
        topic="str & int Variables",
        xp_reward=25,
        story="Cobe writes down his nickname and today's pocket money before entering school.",
        instruction="Make 2 variables with any names: one text (str) and one whole number above 0 (int), then print both.",
        hint='nickname = "Cobe"\npocket_money = 15000\nprint(nickname, pocket_money)',
        starter_code="# Pick any variable names you want\n",
        npc_id="npc_cat_scarf",
        scene_props=["bg_zone1_gate"],
        hud_icons=["icon_wallet", "icon_coin"],
        success_animation="wave",
    ),
    QuestDefinition(
        id="q03",
        order=3,
        zone=1,
        title="Buy Bread Before Class",
        topic="Variable Arithmetic",
        xp_reward=30,
        story="Cobe gets hungry near the notice board and wants to buy melon bread.",
        instruction="Save your pocket money and bread price in variables. Subtract with '-' and print what is left.",
        hint="money = 15000\nbread_price = 4000\nchange = money - bread_price\nprint(change)",
        starter_code="# Subtract bread price from your money\n",
        npc_id="npc_cat_scarf",
        scene_props=["bg_zone1_gate"],
        hud_icons=["icon_wallet", "icon_melon_bread", "icon_coin"],
        success_animation="walk",
    ),
    QuestDefinition(
        id="q04",
        order=4,
        zone=1,
        title="Power the Gate Crystal",
        topic="f-string & Variables",
        xp_reward=35,
        story="A blue crystal sits on a stand by the wall. Send a power message to turn it on.",
        instruction='Put 100 in a variable, then print "Energy: 100%" using that variable or an f-string.',
        hint='battery = 100\nprint(f"Energy: {battery}%")',
        starter_code='# Save 100 in a variable, print "Energy: 100%"\n',
        npc_id="npc_cat_scarf",
        scene_props=["bg_zone1_gate", "prop_crystal_pedestal"],
        hud_icons=["icon_battery_full", "icon_energy_shield"],
        success_animation="collect",
    ),
    QuestDefinition(
        id="q05",
        order=5,
        zone=2,
        title="Pack the School Bag",
        topic="Creating Lists",
        xp_reward=30,
        story="In the canteen, Bunny checks if Cobe packed his school bag.",
        instruction="Make a list of 3 school items (text strings) and print the list.",
        hint='bag = ["book", "pencil", "bottle"]\nprint(bag)',
        starter_code="# Make a list with 3 items and print it\n",
        npc_id="npc_bunny_ribbon",
        scene_props=["bg_zone2_canteen"],
        hud_icons=["icon_backpack_blue", "icon_notebook_closed", "icon_pencil", "icon_water_bottle"],
        success_animation="wave",
    ),
    QuestDefinition(
        id="q06",
        order=6,
        zone=2,
        title="Swap a Canteen Snack",
        topic="List Indexing & Update",
        xp_reward=35,
        story="Chef Panda hands over today's snack menu, but chips just sold out.",
        instruction='Replace index 1 in menu with "apple" using menu[1], then print menu.',
        hint='menu[1] = "apple"\nprint(menu)',
        starter_code='menu = ["bread", "chips", "iced_tea"]\n# Change index 1 to "apple" and print menu\n',
        npc_id="npc_panda_chef",
        scene_props=["bg_zone2_canteen"],
        hud_icons=["icon_sandwich", "icon_apple_red", "icon_iced_tea"],
        success_animation="wave",
    ),
    QuestDefinition(
        id="q07",
        order=7,
        zone=2,
        title="Co-op Order List",
        topic=".append() & .remove()",
        xp_reward=40,
        story="Raccoon at the snack counter has an updated order from your friends.",
        instruction='Add "book" to order with .append(), remove "eraser" with .remove(), then print order.',
        hint='order.append("book")\norder.remove("eraser")\nprint(order)',
        starter_code='order = ["pencil", "eraser", "ruler"]\n# Add "book" and remove "eraser"\n',
        npc_id="npc_raccoon_clerk",
        scene_props=["bg_zone2_canteen"],
        hud_icons=["icon_pencil", "icon_ruler", "icon_notebook_open"],
        success_animation="walk",
    ),
    QuestDefinition(
        id="q08",
        order=8,
        zone=2,
        title="Canteen Quiz Score",
        topic="len() & sum()",
        xp_reward=40,
        story="After lunch, Cobe and three friends play a quick quiz.",
        instruction="Use len(scores) and sum(scores) to print the player count and total score (4 and 80).",
        hint="print(len(scores), sum(scores))",
        starter_code="scores = [10, 25, 15, 30]\n# Print len(scores) and sum(scores)\n",
        npc_id="npc_panda_chef",
        scene_props=["bg_zone2_canteen", "prop_crystal_pedestal"],
        hud_icons=["icon_coin_stack", "icon_energy_shield"],
        success_animation="collect",
    ),
    QuestDefinition(
        id="q09",
        order=9,
        zone=3,
        title="Robotics Locker PIN",
        topic="Tuples",
        xp_reward=40,
        story="Fox guards the robotics club locker. Its PIN must never change, so use a tuple.",
        instruction="Save (4, 8, 2) in a tuple, then print the first number using [0].",
        hint="pin = (4, 8, 2)\nprint(pin[0])",
        starter_code="# Save (4, 8, 2) as a tuple and print [0]\n",
        npc_id="npc_fox_cap",
        scene_props=["bg_zone3_club"],
        hud_icons=["icon_locker_closed", "icon_locker_key"],
        success_animation="wave",
    ),
    QuestDefinition(
        id="q10",
        order=10,
        zone=3,
        title="Filter Duplicate Stickers",
        topic="Sets",
        xp_reward=45,
        story="The sticker box has duplicates mixed in. Clean it up with a set.",
        instruction="Turn stickers into a set with set(...), then print how many unique stickers remain using len(...).",
        hint="unique = set(stickers)\nprint(len(unique))",
        starter_code='stickers = ["star", "robot", "star", "bolt", "robot"]\n# Use set() and print the count\n',
        npc_id="npc_fox_cap",
        scene_props=["bg_zone3_club"],
        hud_icons=["icon_sticker_star", "icon_sticker_robot", "icon_sticker_bolt"],
        success_animation="wave",
    ),
    QuestDefinition(
        id="q11",
        order=11,
        zone=3,
        title="Canteen Price Lookup",
        topic="Dictionaries",
        xp_reward=50,
        story="Build a price list for the canteen using a dictionary so Cobe can look up any snack by name.",
        instruction='Make a dictionary with at least 3 items (including "onigiri": 8000 and "milk": 5000), then print the price of "onigiri".',
        hint='prices = {"onigiri": 8000, "milk": 5000, "bread": 4000}\nprint(prices["onigiri"])',
        starter_code='# Create a dict and print prices["onigiri"]\n',
        npc_id="npc_fox_cap",
        scene_props=["bg_zone3_club", "prop_crystal_pedestal"],
        hud_icons=["icon_onigiri", "icon_milk_strawberry", "icon_card_badge"],
        success_animation="collect",
    ),
    QuestDefinition(
        id="q12",
        order=12,
        zone=4,
        title="Five Steps Through the Park",
        topic="for Loop + range()",
        xp_reward=50,
        story="Class is done. Each number you print inside a for loop moves Cobe one step down the park path.",
        instruction="Use a for loop with range(...) to print numbers 1 to 5, one on each line.",
        hint="for step in range(1, 6):\n    print(step)",
        starter_code="# Print 1 to 5 with a for loop\n",
        npc_id="npc_owl_ranger",
        scene_props=["bg_zone4_park"],
        hud_icons=["icon_bolt_yellow"],
        success_animation="walk",
    ),
    QuestDefinition(
        id="q13",
        order=13,
        zone=4,
        title="Check Souvenirs on the Bridge",
        topic="for Loop over List",
        xp_reward=55,
        story="Before crossing the wooden bridge, Cobe checks every item in his bag.",
        instruction="Loop through souvenirs with a for loop and print each item on its own line.",
        hint="for item in souvenirs:\n    print(item)",
        starter_code='souvenirs = ["bread", "milk", "sticker", "book"]\n# Print each item with a for loop\n',
        npc_id="npc_owl_ranger",
        scene_props=["bg_zone4_park"],
        hud_icons=["icon_melon_bread", "icon_milk_chocolate", "icon_sticker_paw", "icon_notebook_closed"],
        success_animation="walk",
    ),
    QuestDefinition(
        id="q14",
        order=14,
        zone=4,
        title="Charge the AR Glasses",
        topic="while Loop",
        xp_reward=60,
        story="Cobe's AR glasses are down to 20% battery. Charge them by +20 each turn until they hit 100%.",
        instruction="Use a while loop to add 20 to battery each turn until it reaches 100, printing 40, 60, 80, 100.",
        hint="while battery < 100:\n    battery += 20\n    print(battery)",
        starter_code="battery = 20\n# Use while to charge up to 100\n",
        npc_id="npc_owl_ranger",
        scene_props=["bg_zone4_park"],
        hud_icons=["icon_battery_low", "icon_battery_mid", "icon_battery_full", "icon_battery_bolt"],
        success_animation="collect",
    ),
    QuestDefinition(
        id="q15",
        order=15,
        zone=4,
        title="Level 1 Boss: FINISH Arch",
        topic="Loop Accumulator (No sum)",
        xp_reward=100,
        story="One last crystal sits by the finish line. Add up the crystal points without using sum().",
        instruction="Add all numbers in points starting from 0 using a for or while loop (do not use sum() or type 100), then print the total.",
        hint="total = 0\nfor p in points:\n    total += p\nprint(total)",
        starter_code="points = [15, 25, 30, 30]\n# Add with a loop (no sum()), then print total\n",
        npc_id="npc_owl_ranger",
        scene_props=["bg_zone4_park", "prop_z4_finish_arch", "prop_crystal_pedestal"],
        hud_icons=["icon_medal_set", "icon_bolt_ar", "icon_energy_shield"],
        success_animation="celebrate",
    ),
]

QUEST_MAP: dict[str, QuestDefinition] = {q.id: q for q in LEVEL1_QUESTS}


def get_quest_by_id(quest_id: str) -> QuestDefinition:
    """Return QuestDefinition for quest_id or raise KeyError."""
    if quest_id not in QUEST_MAP:
        raise KeyError(f"Unknown quest id: {quest_id}")
    return QUEST_MAP[quest_id]


def get_next_quest_id(quest_id: str) -> str | None:
    """Return the following quest id in Level 1 or None at the end."""
    current = get_quest_by_id(quest_id)
    for quest in LEVEL1_QUESTS:
        if quest.order == current.order + 1:
            return quest.id
    return None
