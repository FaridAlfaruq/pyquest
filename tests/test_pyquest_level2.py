"""Automated tests for Level 2 quests (Normal l2n01-l2n15 & Hard l2h01-l2h15), AST/runtime anti-bypass, and sandbox guards."""

from __future__ import annotations

import sys
from pathlib import Path

import pytest

ROOT_DIR = Path(__file__).resolve().parents[1]
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from games.pyquest.src.level2_quests import LEVEL2_HARD_QUESTS, LEVEL2_NORMAL_QUESTS  # noqa: E402
from games.pyquest.src.level2_validator import validate_level2_submission  # noqa: E402


@pytest.mark.parametrize(
    ("quest_id", "code"),
    [
        ("l2n01", "bat = 90\nwhile bat > 30:\n    bat -= 20\n    print(bat)"),
        ("l2n02", 'bag = ["pen", "book", "pass", "coin"]\nfor x in bag:\n    print(x)\n    if x == "pass":\n        break'),
        ("l2n03", 'snacks = ["bread", "sold_out", "milk", "sold_out", "apple"]\nfor s in snacks:\n    if s == "sold_out":\n        continue\n    print(s)'),
        ("l2n04", 'ok = True\npower = 40\nif ok:\n    if power >= 50:\n        print("Enter")\n    else:\n        print("Charge")\nelse:\n    print("No ID")'),
        ("l2n05", 'member = True\ncost = 12000\nif member:\n    if cost >= 10000:\n        print("Discount")\n    else:\n        print("Standard")\nelse:\n    print("Guest")'),
        ("l2n06", 'rain = True\numb = False\nif rain:\n    if umb:\n        print("Walk")\n    else:\n        print("Wait")\nelse:\n    print("Run")'),
        ("l2n07", 'for row in range(1, 3):\n    for col in range(1, 4):\n        print(f"{row}-{col}")'),
        ("l2n08", "p_list = [2000, 3000]\nq_list = [1, 2]\nfor p in p_list:\n    for q in q_list:\n        print(p * q)"),
        ("l2n09", 'for r in range(3):\n    row_text = ""\n    for c in range(3):\n        row_text += "*"\n    print(row_text)'),
        ("l2n10", "board = [[10, 20], [30, 40]]\nsum_val = 0\nfor row in board:\n    for val in row:\n        sum_val += val\nprint(sum_val)"),
        ("l2n11", 'def my_custom_signal():\n    print("Ready, Cobe!")\n\nmy_custom_signal()'),
        ("l2n12", 'def welcome_pal(friend):\n    print(f"Hello, {friend}!")\n\nwelcome_pal("Cobe")'),
        ("l2n13", "def multiply_snack(p, q):\n    return p * q\n\nprint(multiply_snack(4000, 3))"),
        ("l2n14", "def give_extra(c, b=500):\n    return c + b\n\nprint(give_extra(3000))"),
        ("l2n15", "prices = [3000, 8000, 4000, 9000]\ndef cheap_total(arr):\n    acc = 0\n    for v in arr:\n        if v <= 5000:\n            acc += v\n    return acc\n\nprint(cheap_total(prices))"),
    ],
)
def test_level2_normal_valid_solutions(quest_id: str, code: str) -> None:
    res = validate_level2_submission("normal", quest_id, code)
    assert res.passed is True, f"{quest_id} failed unexpectedly: {res.feedback}"
    qmap = {q.id: q for q in LEVEL2_NORMAL_QUESTS}
    assert qmap[quest_id].expected_output
    assert res.stdout.strip() == qmap[quest_id].expected_output


@pytest.mark.parametrize(
    ("quest_id", "code"),
    [
        ("l2h01", "cash = 17000\ncost = 4000\ncap = 3\ncnt = 0\nwhile cash >= cost:\n    if cnt == cap:\n        break\n    cash -= cost\n    cnt += 1\nprint(cnt)"),
        ("l2h02", "pads = [12, 18, 25, 10, 30]\ngoal = 40\ntot = 0\ncnt = 0\nfor s in pads:\n    tot += s\n    cnt += 1\n    if tot >= goal:\n        break\nprint(cnt)"),
        ("l2h03", "vals = [10, -5, 20, 0, 999, 50]\nacc = 0\nfor v in vals:\n    if v == 999:\n        break\n    if v <= 0:\n        continue\n    acc += v\nprint(acc)"),
        ("l2h04", 'badge = True\nlvl = 2\nif badge:\n    if lvl >= 2:\n        print("Lab B")\n    else:\n        print("Lab A")\nelse:\n    if lvl >= 2:\n        print("Guest Pass")\n    else:\n        print("Denied")'),
        ("l2h05", "vip = False\ntotal = 18000\nif vip:\n    if total >= 15000:\n        print(0)\n    else:\n        print(1000)\nelse:\n    if total >= 20000:\n        print(0)\n    else:\n        print(3000)"),
        ("l2h06", 'x = 5\ny = 5\nz = 5\nif x + y > z and x + z > y and y + z > x:\n    if x == y == z:\n        print("Equal")\n    else:\n        print("Valid")\nelse:\n    print("Invalid")'),
        ("l2h07", 'n = 4\nfor r in range(1, n + 1):\n    out = ""\n    for c in range(1, r + 1):\n        out += str(c)\n    print(out)'),
        ("l2h08", "mat = [[4, 9, 2], [7, 1, 8], [5, 5, 3]]\ntops = []\nfor row in mat:\n    best = row[0]\n    for val in row:\n        if val > best:\n            best = val\n    tops.append(best)\nprint(tops)"),
        ("l2h09", "arr = [2, 4, 6, 3]\ntarget = 7\npairs = 0\nfor i in range(len(arr)):\n    for j in range(i + 1, len(arr)):\n        if arr[i] + arr[j] >= target:\n            pairs += 1\nprint(pairs)"),
        ("l2h10", "inv = [[5, 1, 4], [0, 3, 2]]\ncut = 2\ncnt = 0\nfor row in inv:\n    for item in row:\n        if item <= cut:\n            cnt += 1\nprint(cnt)"),
        ("l2h11", 'def tier_fn(pts, bonus):\n    if pts >= 80 and bonus:\n        return "Bonus"\n    elif pts >= 60:\n        return "Pass"\n    return "Retry"\n\nprint(tier_fn(75, True))'),
        ("l2h12", "def voucher(p, d=1000):\n    if p <= d:\n        return 0\n    return p - d\n\nprint(voucher(5000))"),
        ("l2h13", "def scan_until(arr, stop):\n    tot = 0\n    for x in arr:\n        if x == stop:\n            break\n        if x <= 0:\n            continue\n        tot += x\n    return tot\n\nprint(scan_until([5, -2, 10, 99, 20], 99))"),
        ("l2h14", "def even_matrix(g):\n    tot = 0\n    for row in g:\n        for v in row:\n            if v % 2 == 0:\n                tot += v\n    return tot\n\nprint(even_matrix([[1, 4], [6, 3, 2]]))"),
        ("l2h15", "def count_ok(g, mn):\n    cnt = 0\n    for row in g:\n        for x in row:\n            if x > 0:\n                if x >= mn:\n                    cnt += 1\n    return cnt\n\nprint(count_ok([[10, -5, 25], [30, 15, 0]], 20))"),
    ],
)
def test_level2_hard_valid_solutions(quest_id: str, code: str) -> None:
    res = validate_level2_submission("hard", quest_id, code)
    assert res.passed is True, f"{quest_id} failed unexpectedly: {res.feedback}"
    qmap = {q.id: q for q in LEVEL2_HARD_QUESTS}
    assert qmap[quest_id].expected_output
    assert res.stdout.strip() == qmap[quest_id].expected_output


def test_level2_errors_and_recursion_guard() -> None:
    syn = validate_level2_submission("normal", "l2n11", "def f(\n    print('hi')")
    assert syn.passed is False
    assert syn.error_type == "SyntaxError"
    assert syn.error_line == 1

    rec = validate_level2_submission("normal", "l2n11", "def f():\n    f()\nf()")
    assert rec.passed is False
    assert rec.error_type == "RecursionLimitError"

    wrong_args = validate_level2_submission("normal", "l2n13", "def mul(a):\n    return a * 3\nprint(mul(4000))")
    assert wrong_args.passed is False


@pytest.mark.parametrize(
    ("mode", "quest_id", "cheating_code"),
    [
        # Hardcoded output without nested if (flattened and)
        ("normal", "l2n04", 'has_id = True\nbattery = 40\nif has_id and battery >= 50:\n    print("Enter")\nelif has_id:\n    print("Charge")\nelse:\n    print("No ID")'),
        # String multiplication bypass on nested loop pattern
        ("normal", "l2n09", 'for r in range(3):\n    for c in range(1):\n        print("*" * 3)'),
        # sum() bypass on 2D sum
        ("normal", "l2n10", "grid = [[10, 20], [30, 40]]\nfor row in grid:\n    for _ in row:\n        pass\nprint(sum([10, 20, 30, 40]))"),
        # Function defined but never called
        ("normal", "l2n11", 'def greet():\n    print("Ready, Cobe!")'),
        # Function ignores parameter and hardcodes output
        ("normal", "l2n12", 'def say(name):\n    print("Hello, Cobe!")\nsay("Cobe")'),
        # Function reads top-level global instead of parameter (caught by isolated execution!)
        ("normal", "l2n13", "price = 4000\nqty = 3\ndef mul(a, b):\n    _ = a + b\n    return price * qty\nprint(mul(4000, 3))"),
        # Function missing default parameter value
        ("normal", "l2n14", "def add(c, b):\n    return c + b\nprint(add(3000, 500))"),
        # Floor division bypass in l2h01
        ("hard", "l2h01", "coins = 17000\nprice = 4000\nmax_items = 3\nwhile False:\n    if True:\n        break\nprint(coins // price)"),
        # max() bypass in l2h08
        ("hard", "l2h08", "grid = [[4, 9, 2], [7, 1, 8], [5, 5, 3]]\nfor r in grid:\n    for _ in r:\n        pass\nprint([max(r) for r in grid])"),
        # sum() bypass in l2h14
        ("hard", "l2h14", "def f(g):\n    for r in g:\n        for _ in r:\n            pass\n    return sum(sum(r) for r in g)\nprint(f([[1, 4], [6, 3, 2]]))"),
        # Flattened condition instead of nested if in l2h15
        ("hard", "l2h15", "def f(g, m):\n    c = 0\n    for r in g:\n        for x in r:\n            if x > 0 and x >= m:\n                c += 1\n    return c\nprint(f([[10, -5, 25], [30, 15, 0]], 20))"),
    ],
)
def test_level2_anti_bypass_rejects_cheating(mode: str, quest_id: str, cheating_code: str) -> None:
    res = validate_level2_submission(mode, quest_id, cheating_code)
    assert res.passed is False, f"{quest_id} ({mode}) allowed bypass: {cheating_code}"
