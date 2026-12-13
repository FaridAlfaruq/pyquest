"""Automated tests for PyQuest Level 1 AST + runtime validator and anti-bypass rules."""

from __future__ import annotations

import sys
from pathlib import Path

import pytest

ROOT_DIR = Path(__file__).resolve().parents[1]
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from games.pyquest.src.validator import validate_quest_submission  # noqa: E402


@pytest.mark.parametrize(
    ("quest_id", "code"),
    [
        ("q01", 'print("Good morning everyone, I am Cobe!")'),
        ("q02", 'nickname = "Farid"\ncash = 1000\nprint(nickname, cash)'),
        ("q03", "wallet = 10000\nbread = 3500\nleft = wallet - bread\nprint(left)"),
        ("q04", 'power = 100\nprint(f"Energy: {power}%")'),
        ("q05", 'my_bag = ["book", "pencil", "bottle"]\nprint(my_bag)'),
        ("q06", 'snacks = ["bread", "chips", "iced_tea"]\nsnacks[1] = "apple"\nprint(snacks)'),
        (
            "q07",
            'items = ["pencil", "eraser", "ruler"]\nitems.append("book")\nitems.remove("eraser")\nprint(items)',
        ),
        ("q08", "points = [10, 25, 15, 30]\nprint(len(points), sum(points))"),
        ("q09", "locker_code = (4, 8, 2)\nprint(locker_code[0])"),
        ("q10", 'box = ["star", "robot", "star", "bolt", "robot"]\nunique_box = set(box)\nprint(len(unique_box))'),
        ("q11", 'prices = {"onigiri": 8000, "milk": 5000, "bread": 4000}\nprint(prices["onigiri"])'),
        ("q12", "for step in range(1, 6):\n    print(step)"),
        ("q13", 'pack = ["bread", "milk", "sticker", "book"]\nfor item in pack:\n    print(item)'),
        ("q14", "power = 20\nwhile power < 100:\n    power += 20\n    print(power)"),
        ("q15", "nums = [15, 25, 30, 30]\nacc = 0\nfor n in nums:\n    acc += n\nprint(acc)"),
    ],
)
def test_valid_solutions_all_15_quests_with_free_variable_names(quest_id: str, code: str) -> None:
    res = validate_quest_submission(quest_id, code)
    assert res.passed is True, f"{quest_id} unexpectedly failed: {res.feedback}"


def test_q03_allows_inplace_subtraction_and_exact_change_zero() -> None:
    res = validate_quest_submission("q03", "money = 4000\nprice = 4000\nmoney = money - price\nprint(money)")
    assert res.passed is True
    assert res.visual_data["coins"] == 0


def test_q03_rejects_insufficient_pocket_money_with_friendly_message() -> None:
    res = validate_quest_submission("q03", "money = 1000\nprice = 4000\nchange = money - price\nprint(change)")
    assert res.passed is False
    assert "enough" in res.feedback.lower()


def test_invalid_solutions_fail_gracefully() -> None:
    assert validate_quest_submission("q01", 'print("Hello friend!")').passed is False
    assert validate_quest_submission("q02", 'name = ""\ncash = 5000\nprint(cash)').passed is False
    assert validate_quest_submission("q05", 'bag = ["book", "pencil"]\nprint(bag)').passed is False
    assert validate_quest_submission("q11", 'menu = {"onigiri": 8000, "milk": 5000}\nprint(menu["onigiri"])').passed is False
    assert validate_quest_submission("q14", "battery = 20\nwhile battery < 80:\n    battery += 20\n    print(battery)").passed is False


def test_syntax_error_returns_structured_failure() -> None:
    res = validate_quest_submission("q01", 'print("Hello Cobe')
    assert res.passed is False
    assert res.error_type == "SyntaxError"
    assert res.error_line == 1
    assert "syntax" in res.feedback.lower()

    runtime_err = validate_quest_submission("q01", 'x = 1\nprint(missing_var)')
    assert runtime_err.passed is False
    assert runtime_err.error_type == "NameError"
    assert runtime_err.error_line == 2


def test_sandbox_blocks_imports_dunders_and_infinite_while_loops() -> None:
    imp = validate_quest_submission("q01", 'import os\nprint("Cobe")')
    assert imp.passed is False
    assert imp.error_type == "SecurityError"

    dunder = validate_quest_submission("q01", 'print((1).__class__.__subclasses__())')
    assert dunder.passed is False
    assert dunder.error_type == "SecurityError"

    inf = validate_quest_submission("q14", "battery = 20\nwhile battery < 100:\n    x = 1")
    assert inf.passed is False
    assert inf.error_type == "LoopLimitError"


@pytest.mark.parametrize(
    ("quest_id", "bypass_code"),
    [
        ("q03", "money = 15000\nprice = 4000\nprint(11000)"),
        ("q03", "money = 15000\nprice = 4000\nprint(15000 - 4000)"),
        ("q04", 'energy = 100\nprint("Energy: 100%")'),
        ("q06", 'menu = ["bread", "chips", "iced_tea"]\nmenu = ["bread", "apple", "iced_tea"]\nprint(menu)'),
        ("q08", "scores = [10, 25, 15, 30]\nprint(4, 80)"),
        ("q09", "pin = [4, 8, 2]\nprint(pin[0])"),
        ("q12", "print(1)\nprint(2)\nprint(3)\nprint(4)\nprint(5)"),
        (
            "q13",
            'pack = ["bread", "milk", "sticker", "book"]\nfor i in range(4):\n    pass\nprint("bread")\nprint("milk")\nprint("sticker")\nprint("book")',
        ),
        ("q14", "for b in [40, 60, 80, 100]:\n    print(b)"),
        ("q15", "points = [15, 25, 30, 30]\nprint(sum(points))"),
        ("q15", "points = [15, 25, 30, 30]\nfor p in points:\n    pass\nprint(100)"),
        ("q15", "points = [15, 25, 30, 30]\ntotal = 0\nfor p in points:\n    total += 25\nprint(total)"),
    ],
)
def test_anti_bypass_rejects_cheating_attempts(quest_id: str, bypass_code: str) -> None:
    res = validate_quest_submission(quest_id, bypass_code)
    assert res.passed is False, f"{quest_id} allowed bypass code:\n{bypass_code}"
