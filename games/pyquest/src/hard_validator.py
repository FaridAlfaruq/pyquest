"""AST + runtime multi-case anti-bypass validator for Hard Mode quests (h01-h15)."""

from __future__ import annotations

import ast
from typing import Any, Callable

from games.pyquest.src.validator import (
    ValidationResult,
    _count_nodes,
    _extract_ints,
    _fail,
    _has_call,
    _has_node,
    _is_real_int,
    _pass,
)
from games.shared.sandbox import ExecutionResult, execute_user_code


def _has_if_else(tree: ast.AST) -> bool:
    return any(isinstance(node, ast.If) and bool(node.orelse) for node in ast.walk(tree))


def _has_elif_else(tree: ast.AST) -> bool:
    for node in ast.walk(tree):
        if (
            isinstance(node, ast.If)
            and len(node.orelse) == 1
            and isinstance(node.orelse[0], ast.If)
            and bool(node.orelse[0].orelse)
        ):
            return True
    return False


def _has_literal_int(tree: ast.AST, target: int) -> bool:
    return any(
        isinstance(node, ast.Constant) and _is_real_int(node.value) and node.value == target
        for node in ast.walk(tree)
    )


def _validate_h01(code: str, res: ExecutionResult) -> ValidationResult:
    assert res.tree is not None
    if _count_nodes(res.tree, ast.Assign) < 2:
        return _fail("h01", res, "Keep both coins and price as variables.")
    if not _has_if_else(res.tree) or not _has_node(res.tree, ast.Compare):
        return _fail("h01", res, "Use an if/else comparison between your two variables.")
    if not res.lines or res.lines[-1].strip().lower() != "buy":
        return _fail("h01", res, 'With coins=12000 and price=8000, print "Buy".')

    low = execute_user_code(code, replace_top_literals=[5000, 8000])
    eq = execute_user_code(code, replace_top_literals=[8000, 8000])
    if not low.ok or not low.lines or low.lines[-1].strip().lower() != "wait":
        return _fail("h01", res, 'When coins < price, your if/else must print "Wait".')
    if not eq.ok or not eq.lines or eq.lines[-1].strip().lower() != "buy":
        return _fail("h01", res, 'When coins == price, use >= so it prints "Buy".')

    return _pass("h01", res, "Gate check passed! Cobe can buy the pass.", coins=12000, world_patch={"gate_open": True, "coins": 12000})


def _validate_h02(code: str, res: ExecutionResult) -> ValidationResult:
    assert res.tree is not None
    if _count_nodes(res.tree, ast.Assign) < 1:
        return _fail("h02", res, "Keep your battery variable at the top.")
    if not _has_if_else(res.tree) or not _has_node(res.tree, ast.Compare):
        return _fail("h02", res, "Use if/else to compare battery >= 50.")
    if not res.lines or res.lines[-1].strip().lower() != "charge":
        return _fail("h02", res, 'With battery=35, print "Charge".')

    edge = execute_user_code(code, replace_top_literals=[50])
    high = execute_user_code(code, replace_top_literals=[85])
    if not edge.ok or not edge.lines or edge.lines[-1].strip().lower() != "go":
        return _fail("h02", res, 'When battery == 50, your code should print "Go".')
    if not high.ok or not high.lines or high.lines[-1].strip().lower() != "go":
        return _fail("h02", res, 'When battery >= 50, your code should print "Go".')

    return _pass("h02", res, "Visor power check working!", battery=35)


def _validate_h03(code: str, res: ExecutionResult) -> ValidationResult:
    assert res.tree is not None
    if _count_nodes(res.tree, ast.Assign) < 1:
        return _fail("h03", res, "Keep score in a variable at the top.")
    if not _has_elif_else(res.tree):
        return _fail("h03", res, "Use if / elif / else to handle all three medal tiers.")
    if not res.lines or res.lines[-1].strip().lower() != "silver":
        return _fail("h03", res, 'With score=78, print "Silver".')

    cases = [(90, "gold"), (85, "gold"), (60, "silver"), (45, "bronze")]
    for val, expected in cases:
        hidden = execute_user_code(code, replace_top_literals=[val])
        if not hidden.ok or not hidden.lines or hidden.lines[-1].strip().lower() != expected:
            return _fail("h03", res, f'For score={val}, your code should print "{expected.title()}".')

    return _pass("h03", res, "Medal tier logic verified!")


def _validate_h04(code: str, res: ExecutionResult) -> ValidationResult:
    assert res.tree is not None
    if _count_nodes(res.tree, ast.Assign) < 2:
        return _fail("h04", res, "Keep both has_pass and battery variables.")
    has_and = any(isinstance(n, ast.BoolOp) and isinstance(n.op, ast.And) for n in ast.walk(res.tree))
    if not _has_if_else(res.tree) or not has_and:
        return _fail("h04", res, 'Use if ... and ... with else to check both conditions.')
    if not res.lines or res.lines[-1].strip().lower() != "open":
        return _fail("h04", res, 'With has_pass=True and battery=90, print "Open".')

    c1 = execute_user_code(code, replace_top_literals=[False, 90])
    c2 = execute_user_code(code, replace_top_literals=[True, 60])
    c3 = execute_user_code(code, replace_top_literals=[True, 80])
    if not c1.ok or not c1.lines or c1.lines[-1].strip().lower() != "locked":
        return _fail("h04", res, 'When has_pass is False, print "Locked".')
    if not c2.ok or not c2.lines or c2.lines[-1].strip().lower() != "locked":
        return _fail("h04", res, 'When battery < 80, print "Locked".')
    if not c3.ok or not c3.lines or c3.lines[-1].strip().lower() != "open":
        return _fail("h04", res, 'When has_pass is True and battery == 80, print "Open".')

    return _pass("h04", res, "Gate crystal unlocked!", battery=90)


def _validate_h05(code: str, res: ExecutionResult) -> ValidationResult:
    assert res.tree is not None
    has_for_range = any(
        isinstance(n, ast.For)
        and isinstance(n.iter, ast.Call)
        and isinstance(n.iter.func, ast.Name)
        and n.iter.func.id == "range"
        for n in ast.walk(res.tree)
    )
    if not has_for_range:
        return _fail("h05", res, "Use a for loop with range(...) instead of multiple print() calls.")

    nums = _extract_ints(res.stdout)
    if len(res.lines) != 5 or nums != [2, 4, 6, 8, 10]:
        return _fail("h05", res, "Print 2, 4, 6, 8, 10 on separate lines.")

    return _pass("h05", res, "Nice even steps!", steps=5, step_labels=res.lines[:5])


def _validate_h06(code: str, res: ExecutionResult) -> ValidationResult:
    assert res.tree is not None
    if not _has_node(res.tree, ast.For):
        return _fail("h06", res, "Use a for loop to double each value.")
    if _has_literal_int(res.tree, 40):
        return _fail("h06", res, "Compute the doubled list in a loop instead of hardcoding 40.")

    matched = next((v for v in res.namespace.values() if v == [10, 20, 30, 40]), None)
    if matched is None or "40" not in res.stdout:
        return _fail("h06", res, "Build and print [10, 20, 30, 40].")

    hidden = execute_user_code(code, replace_first_list=[3, 7])
    if not hidden.ok or not any(v == [6, 14] for v in hidden.namespace.values()) or "14" not in hidden.stdout:
        return _fail("h06", res, "Your loop should work for any numbers inside the input list.")

    return _pass("h06", res, "Coins doubled!", coins=40)


def _validate_h07(code: str, res: ExecutionResult) -> ValidationResult:
    assert res.tree is not None
    if not (_has_node(res.tree, ast.For) or _has_node(res.tree, ast.While)):
        return _fail("h07", res, "Use a loop to search for the highest score.")
    if _has_call(res.tree, "max") or _has_call(res.tree, "sorted"):
        return _fail("h07", res, "Do not call max() or sorted(). Track the best value in a loop.")
    if not _has_node(res.tree, ast.If):
        return _fail("h07", res, "Use an if comparison inside your loop to update the best score.")

    printed = _extract_ints(res.stdout)
    if not printed or printed[-1] != 91:
        return _fail("h07", res, "Print the highest score (91).")

    hidden = execute_user_code(code, replace_first_list=[12, 55, 30])
    h_ints = _extract_ints(hidden.stdout) if hidden.ok else []
    if not hidden.ok or not h_ints or h_ints[-1] != 55:
        return _fail("h07", res, "Your loop did not find the max dynamically on another list.")

    return _pass("h07", res, "Top score 91 found without max()!")


def _validate_h08(code: str, res: ExecutionResult) -> ValidationResult:
    assert res.tree is not None
    if _count_nodes(res.tree, ast.Assign) < 2:
        return _fail("h08", res, "Keep both prices and counts lists.")
    if not (_has_node(res.tree, ast.For) or _has_node(res.tree, ast.While)):
        return _fail("h08", res, "Use a for or while loop to total price * count.")
    if _has_call(res.tree, "sum") or _has_literal_int(res.tree, 22000):
        return _fail("h08", res, "Compute the total inside your loop without sum() or 22000.")

    printed = _extract_ints(res.stdout)
    if not printed or printed[-1] != 22000:
        return _fail("h08", res, "Print the total receipt cost (22000).")

    hidden = execute_user_code(code, replace_top_literals=[[1000, 2000], [3, 2]])
    h_ints = _extract_ints(hidden.stdout) if hidden.ok else []
    if not hidden.ok or not h_ints or h_ints[-1] != 7000:
        return _fail("h08", res, "Your loop must multiply each paired price and count.")

    return _pass("h08", res, "Receipt crystal charged!", coins=22000)


def _validate_h09(code: str, res: ExecutionResult) -> ValidationResult:
    assert res.tree is not None
    if not _has_node(res.tree, ast.For) or not _has_node(res.tree, ast.If):
        return _fail("h09", res, "Use a for loop with an if check inside it.")

    matched = next((v for v in res.namespace.values() if v == [3500, 4500, 5000]), None)
    if matched is None or "3500" not in res.stdout or "5000" not in res.stdout:
        return _fail("h09", res, "Build and print [3500, 4500, 5000].")

    hidden = execute_user_code(code, replace_first_list=[2000, 7000, 5000])
    if not hidden.ok or not any(v == [2000, 5000] for v in hidden.namespace.values()):
        return _fail("h09", res, "Filter items dynamically with <= 5000 inside the loop.")

    return _pass("h09", res, "Filtered affordable snacks!", item_icon="bread")


def _validate_h10(code: str, res: ExecutionResult) -> ValidationResult:
    assert res.tree is not None
    if _count_nodes(res.tree, ast.Assign) < 2:
        return _fail("h10", res, "Keep coins and bread_price variables.")
    if not _has_node(res.tree, ast.While):
        return _fail("h10", res, "Use a while loop to buy breads one at a time.")
    if _has_node(res.tree, ast.FloorDiv) or _has_call(res.tree, "divmod") or _has_literal_int(res.tree, 3):
        return _fail("h10", res, "Count breads with a while loop, not with // division or hardcoded 3.")

    printed = _extract_ints(res.stdout)
    if not printed or printed[-1] != 3:
        return _fail("h10", res, "Print how many breads Cobe bought (3).")

    h1 = execute_user_code(code, replace_top_literals=[9000, 4000])
    h2 = execute_user_code(code, replace_top_literals=[3000, 4000])
    i1 = _extract_ints(h1.stdout) if h1.ok else []
    i2 = _extract_ints(h2.stdout) if h2.ok else []
    if not h1.ok or not i1 or i1[-1] != 2 or not h2.ok or not i2 or i2[-1] != 0:
        return _fail("h10", res, "Check your while condition (coins >= bread_price) and counter.")

    return _pass(
        "h10",
        res,
        "Bought 3 breads with 2000 left!",
        coins=2000,
        item_icon="bread",
        bought_count=3,
        world_patch={"canteen_bread_stock": 0, "carrying_item": "melon_bread", "coins": 2000},
    )


def _validate_h11(code: str, res: ExecutionResult) -> ValidationResult:
    assert res.tree is not None
    if not _has_node(res.tree, ast.For) or not _has_node(res.tree, ast.If) or not _has_node(res.tree, ast.Break):
        return _fail("h11", res, 'Use for, if, and break to stop once "key" is printed.')

    got = [ln.strip().lower() for ln in res.lines]
    if got != ["pen", "tape", "key"]:
        return _fail("h11", res, 'Print "pen", "tape", "key" and stop right at "key".')

    hidden = execute_user_code(code, replace_first_list=["card", "key", "ruler"])
    h_got = [ln.strip().lower() for ln in hidden.lines] if hidden.ok else []
    if not hidden.ok or h_got != ["card", "key"]:
        return _fail("h11", res, "Your break condition must stop right after printing 'key'.")

    return _pass("h11", res, "Found the locker key!", items=["pen", "tape", "key"], locker_open=True, world_patch={"locker_open": True})


def _validate_h12(code: str, res: ExecutionResult) -> ValidationResult:
    assert res.tree is not None
    if not _has_node(res.tree, ast.For) or not _has_node(res.tree, ast.If) or not _has_node(res.tree, ast.Continue):
        return _fail("h12", res, 'Use for, if, and continue to skip "empty".')

    got = [ln.strip().lower() for ln in res.lines]
    if got != ["robot", "star", "bolt"]:
        return _fail("h12", res, 'Print "robot", "star", "bolt" while skipping "empty".')

    hidden = execute_user_code(code, replace_first_list=["empty", "coin", "empty"])
    h_got = [ln.strip().lower() for ln in hidden.lines] if hidden.ok else []
    if not hidden.ok or h_got != ["coin"]:
        return _fail("h12", res, 'Skip any "empty" item dynamically with continue.')

    return _pass("h12", res, "Skipped all empty boxes!", stickers=["robot", "star", "bolt"])


def _validate_h13(code: str, res: ExecutionResult) -> ValidationResult:
    assert res.tree is not None
    if _count_nodes(res.tree, ast.Assign) < 2:
        return _fail("h13", res, "Keep both events and energy variables.")
    if not _has_node(res.tree, ast.For) or not _has_node(res.tree, ast.If):
        return _fail("h13", res, "Use a for loop with if/elif to update energy.")

    printed = _extract_ints(res.stdout)
    if not printed or printed[-1] != 70:
        return _fail("h13", res, "Print the final energy (70).")

    hidden = execute_user_code(code, replace_top_literals=[["mud", "mud", "boost"], 40])
    h_ints = _extract_ints(hidden.stdout) if hidden.ok else []
    if not hidden.ok or not h_ints or h_ints[-1] != 40:
        return _fail("h13", res, "Make sure each boost adds 20 and each mud subtracts 10.")

    return _pass("h13", res, "Park obstacle run finished at 70%!", battery=70, steps=4, step_labels=["boost", "mud", "boost", "mud"])


def _validate_h14(code: str, res: ExecutionResult) -> ValidationResult:
    assert res.tree is not None
    if _count_nodes(res.tree, ast.Assign) < 2:
        return _fail("h14", res, "Keep both menu and cart variables.")
    if not _has_node(res.tree, ast.For) or not _has_node(res.tree, ast.If):
        return _fail("h14", res, "Use for + if to add items priced <= 6000.")
    if _has_call(res.tree, "sum") or _has_literal_int(res.tree, 13000):
        return _fail("h14", res, "Compute the total inside your loop without sum() or 13000.")

    printed = _extract_ints(res.stdout)
    if not printed or printed[-1] != 13000:
        return _fail("h14", res, "Print the filtered cart total (13000).")

    hidden = execute_user_code(
        code,
        replace_top_literals=[{"bread": 3000, "milk": 7000, "cake": 2000}, ["milk", "cake", "bread"]],
    )
    h_ints = _extract_ints(hidden.stdout) if hidden.ok else []
    if not hidden.ok or not h_ints or h_ints[-1] != 5000:
        return _fail("h14", res, "Look up each item in menu and add only if <= 6000.")

    return _pass("h14", res, "Cart total calculated: 13000!", coins=13000, items=["bread", "milk", "bread"])


def _validate_h15(code: str, res: ExecutionResult) -> ValidationResult:
    assert res.tree is not None
    if not (_has_node(res.tree, ast.For) or _has_node(res.tree, ast.While)):
        return _fail("h15", res, "Use a loop over readings.")
    if not _has_node(res.tree, ast.If) or not _has_node(res.tree, ast.Break):
        return _fail("h15", res, "Use if to ignore negatives and break once total >= 80.")
    if _has_call(res.tree, "sum") or _has_literal_int(res.tree, 85):
        return _fail("h15", res, "Do not call sum() or hardcode 85.")

    printed = _extract_ints(res.stdout)
    if not printed or printed[-1] != 85:
        return _fail("h15", res, "Print the final total (85).")

    h1 = execute_user_code(code, replace_first_list=[-10, 50, 30, 90])
    h2 = execute_user_code(code, replace_first_list=[20, 20, 10])
    i1 = _extract_ints(h1.stdout) if h1.ok else []
    i2 = _extract_ints(h2.stdout) if h2.ok else []
    if not h1.ok or not i1 or i1[-1] != 80:
        return _fail("h15", res, "Skip negatives and stop with break once total >= 80.")
    if not h2.ok or not i2 or i2[-1] != 50:
        return _fail("h15", res, "Print the accumulated total even if it stays below 80.")

    return _pass("h15", res, "HARD MODE COMPLETE!", total=85, boss_cleared=True, world_patch={"finish_celebrated": True})


HARD_VALIDATORS: dict[str, Callable[[str, ExecutionResult], ValidationResult]] = {
    "h01": _validate_h01,
    "h02": _validate_h02,
    "h03": _validate_h03,
    "h04": _validate_h04,
    "h05": _validate_h05,
    "h06": _validate_h06,
    "h07": _validate_h07,
    "h08": _validate_h08,
    "h09": _validate_h09,
    "h10": _validate_h10,
    "h11": _validate_h11,
    "h12": _validate_h12,
    "h13": _validate_h13,
    "h14": _validate_h14,
    "h15": _validate_h15,
}


def validate_hard_submission(quest_id: str, code: str) -> ValidationResult:
    """Execute student code in the sandbox and run Hard Mode AST/runtime checks."""
    if quest_id not in HARD_VALIDATORS:
        raise KeyError(f"Unknown hard quest id: {quest_id}")

    exec_res = execute_user_code(code)
    if not exec_res.ok:
        return ValidationResult(
            passed=False,
            quest_id=quest_id,
            feedback=exec_res.error_message or "Something went wrong while running your code.",
            stdout=exec_res.stdout,
            error_type=exec_res.error_type,
            error_line=exec_res.error_line,
        )

    return HARD_VALIDATORS[quest_id](code, exec_res)
