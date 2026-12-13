"""Automated tests for Hard Mode quests (h01-h15), AST/runtime anti-bypass, and error cases."""

from __future__ import annotations

import sys
from pathlib import Path

import pytest

ROOT_DIR = Path(__file__).resolve().parents[1]
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from games.pyquest.src.hard_quests import HARD_QUESTS  # noqa: E402
from games.pyquest.src.hard_validator import validate_hard_submission  # noqa: E402


@pytest.mark.parametrize(
    ("quest_id", "code"),
    [
        ("h01", 'cash = 12000\ncost = 8000\nif cash >= cost:\n    print("Buy")\nelse:\n    print("Wait")'),
        ("h02", 'bat = 35\nif bat >= 50:\n    print("Go")\nelse:\n    print("Charge")'),
        ("h03", 'pts = 78\nif pts >= 85:\n    print("Gold")\nelif pts >= 60:\n    print("Silver")\nelse:\n    print("Bronze")'),
        ("h04", 'ok = True\nbat = 90\nif ok and bat >= 80:\n    print("Open")\nelse:\n    print("Locked")'),
        ("h05", "for n in range(2, 11, 2):\n    print(n)"),
        ("h06", "coins_list = [5, 10, 15, 20]\nout = []\nfor c in coins_list:\n    out.append(c * 2)\nprint(out)"),
        ("h07", "scores = [42, 88, 65, 91, 73]\nbest = scores[0]\nfor s in scores:\n    if s > best:\n        best = s\nprint(best)"),
        ("h08", "prices = [4000, 5000, 3000]\ncounts = [2, 1, 3]\ntotal = 0\nfor i in range(len(prices)):\n    total += prices[i] * counts[i]\nprint(total)"),
        ("h09", "prices = [3500, 9000, 4500, 12000, 5000]\ncheap = []\nfor p in prices:\n    if p <= 5000:\n        cheap.append(p)\nprint(cheap)"),
        ("h10", "coins = 14000\nbread_price = 4000\nbought = 0\nwhile coins >= bread_price:\n    coins -= bread_price\n    bought += 1\nprint(bought)"),
        ("h11", 'drawer = ["pen", "tape", "key", "eraser", "coin"]\nfor item in drawer:\n    print(item)\n    if item == "key":\n        break'),
        ("h12", 'boxes = ["robot", "empty", "star", "empty", "bolt"]\nfor b in boxes:\n    if b == "empty":\n        continue\n    print(b)'),
        ("h13", 'events = ["boost", "mud", "boost", "mud"]\nenergy = 50\nfor ev in events:\n    if ev == "boost":\n        energy += 20\n    elif ev == "mud":\n        energy -= 10\nprint(energy)'),
        ("h14", 'menu = {"bread": 4000, "milk": 5000, "cake": 9000}\ncart = ["bread", "cake", "milk", "bread"]\ntotal = 0\nfor item in cart:\n    if menu[item] <= 6000:\n        total += menu[item]\nprint(total)'),
        ("h15", "readings = [15, -5, 30, 40, 25, 20]\ntotal = 0\nfor r in readings:\n    if r <= 0:\n        continue\n    total += r\n    if total >= 80:\n        break\nprint(total)"),
    ],
)
def test_hard_valid_solutions_all_15_quests(quest_id: str, code: str) -> None:
    res = validate_hard_submission(quest_id, code)
    assert res.passed is True, f"{quest_id} unexpectedly failed: {res.feedback}"
    quest_map = {q.id: q for q in HARD_QUESTS}
    assert quest_map[quest_id].expected_output, f"{quest_id} missing expected_output"
    assert res.stdout.strip() == quest_map[quest_id].expected_output


def test_hard_invalid_and_syntax_errors() -> None:
    syn = validate_hard_submission("h01", 'coins = 12000\nprice = 8000\nif coins >= price\n    print("Buy")')
    assert syn.passed is False
    assert syn.error_type == "SyntaxError"
    assert syn.error_line == 3

    wrong_edge = validate_hard_submission(
        "h01",
        'coins = 12000\nprice = 8000\nif coins > price:\n    print("Buy")\nelse:\n    print("Wait")',
    )
    assert wrong_edge.passed is False

    wrong_tier = validate_hard_submission(
        "h03",
        'score = 78\nif score > 85:\n    print("Gold")\nelif score > 60:\n    print("Silver")\nelse:\n    print("Bronze")',
    )
    assert wrong_tier.passed is False


@pytest.mark.parametrize(
    ("quest_id", "bypass_code"),
    [
        ("h01", 'coins = 12000\nprice = 8000\nprint("Buy")'),
        ("h01", 'coins = 12000\nprice = 8000\nif True:\n    print("Buy")\nelse:\n    print("Wait")'),
        ("h03", 'score = 78\nif score >= 0:\n    print("Silver")\nelif score < 0:\n    print("Gold")\nelse:\n    print("Bronze")'),
        ("h04", 'has_pass = True\nbattery = 90\nif has_pass:\n    print("Open")\nelse:\n    print("Locked")'),
        ("h05", "print(2)\nprint(4)\nprint(6)\nprint(8)\nprint(10)"),
        ("h06", "coins_list = [5, 10, 15, 20]\nfor c in coins_list:\n    pass\nprint([10, 20, 30, 40])"),
        ("h07", "scores = [42, 88, 65, 91, 73]\nprint(max(scores))"),
        ("h08", "prices = [4000, 5000, 3000]\ncounts = [2, 1, 3]\nprint(sum(p * c for p, c in zip(prices, counts)))"),
        ("h09", "prices = [3500, 9000, 4500, 12000, 5000]\nfor p in prices:\n    pass\ncheap = [3500, 4500, 5000]\nprint(cheap)"),
        ("h10", "coins = 14000\nbread_price = 4000\nprint(coins // bread_price)"),
        ("h11", 'drawer = ["pen", "tape", "key", "eraser", "coin"]\nfor item in drawer:\n    if item in ["pen", "tape", "key"]:\n        print(item)'),
        ("h12", 'boxes = ["robot", "empty", "star", "empty", "bolt"]\nfor b in boxes:\n    if b != "empty":\n        print(b)'),
        ("h14", 'menu = {"bread": 4000, "milk": 5000, "cake": 9000}\ncart = ["bread", "cake", "milk", "bread"]\nprint(sum(menu[i] for i in cart if menu[i] <= 6000))'),
        ("h15", "readings = [15, -5, 30, 40, 25, 20]\nfor r in readings:\n    if r == 999:\n        break\nprint(85)"),
    ],
)
def test_hard_anti_bypass_rejects_cheating(quest_id: str, bypass_code: str) -> None:
    res = validate_hard_submission(quest_id, bypass_code)
    assert res.passed is False, f"{quest_id} allowed bypass code:\n{bypass_code}"
