"""AST + runtime anti-bypass validator for all 15 PyQuest Level 1 quests."""

from __future__ import annotations

import ast
import re
from dataclasses import dataclass, field
from typing import Any, Callable

from games.shared.sandbox import ExecutionResult, execute_user_code


@dataclass
class ValidationResult:
    """Outcome of validating a student's code submission against a quest."""

    passed: bool
    quest_id: str
    feedback: str
    stdout: str = ""
    error_type: str | None = None
    error_line: int | None = None
    visual_data: dict[str, Any] = field(default_factory=dict)


def _has_node(tree: ast.AST, node_type: type[ast.AST]) -> bool:
    return any(isinstance(node, node_type) for node in ast.walk(tree))


def _count_nodes(tree: ast.AST, node_type: type[ast.AST]) -> int:
    return sum(1 for node in ast.walk(tree) if isinstance(node, node_type))


def _has_call(tree: ast.AST, func_name: str) -> bool:
    return any(
        isinstance(node, ast.Call)
        and isinstance(node.func, ast.Name)
        and node.func.id == func_name
        for node in ast.walk(tree)
    )


def _has_attr_call(tree: ast.AST, attr_name: str) -> bool:
    return any(
        isinstance(node, ast.Call)
        and isinstance(node.func, ast.Attribute)
        and node.func.attr == attr_name
        for node in ast.walk(tree)
    )


def _extract_ints(text: str) -> list[int]:
    return [int(match) for match in re.findall(r"-?\d+", text)]


def _is_real_int(value: Any) -> bool:
    return type(value) is int


def _fail(quest_id: str, res: ExecutionResult, msg: str, error_type: str = "ValidationError") -> ValidationResult:
    return ValidationResult(
        passed=False,
        quest_id=quest_id,
        feedback=msg,
        stdout=res.stdout,
        error_type=error_type,
    )


def _pass(quest_id: str, res: ExecutionResult, msg: str, **visual_data: Any) -> ValidationResult:
    return ValidationResult(
        passed=True,
        quest_id=quest_id,
        feedback=msg,
        stdout=res.stdout,
        visual_data=visual_data,
    )


def _validate_q01(code: str, res: ExecutionResult) -> ValidationResult:
    assert res.tree is not None
    if not _has_call(res.tree, "print"):
        return _fail("q01", res, "Use print(...) to greet your friend at the gate.")
    if not res.stdout.strip() or "cobe" not in res.stdout.lower():
        return _fail("q01", res, "Your print() output must include the word 'Cobe' to unlock the gate.")
    return _pass("q01", res, "School gate unlocked! Cobe waves hello.", speech=res.lines[0], world_patch={"gate_open": True})


def _validate_q02(code: str, res: ExecutionResult) -> ValidationResult:
    assert res.tree is not None
    if _count_nodes(res.tree, ast.Assign) < 2:
        return _fail("q02", res, "Create at least 2 variables first (1 text string and 1 pocket money number).")
    if not _has_call(res.tree, "print"):
        return _fail("q02", res, "Print both of your variables using print().")

    str_vals = [v for v in res.namespace.values() if isinstance(v, str) and v.strip()]
    int_vals = [v for v in res.namespace.values() if _is_real_int(v) and v > 0]
    if not str_vals:
        return _fail("q02", res, "Add a non-empty text (str) variable for your nickname.")
    if not int_vals:
        return _fail("q02", res, "Add a positive whole number (int > 0) variable for your pocket money.")

    printed_ints = set(_extract_ints(res.stdout))
    matched_coins = next((v for v in int_vals if v in printed_ints), None)
    if matched_coins is None:
        return _fail("q02", res, "Make sure your pocket money number appears in print().")

    return _pass(
        "q02",
        res,
        f"Nice! Cobe's AR wallet logged {matched_coins} coins.",
        coins=matched_coins,
        label=str_vals[0],
    )


def _validate_q03(code: str, res: ExecutionResult) -> ValidationResult:
    assert res.tree is not None
    if _count_nodes(res.tree, ast.Assign) < 2:
        return _fail("q03", res, "Store your pocket money and bread price in variables first.")
    if not _has_call(res.tree, "print"):
        return _fail("q03", res, "Print your remaining balance using print().")

    has_var_sub = any(
        isinstance(node, ast.BinOp)
        and isinstance(node.op, ast.Sub)
        and any(isinstance(child, ast.Name) for child in ast.walk(node))
        for node in ast.walk(res.tree)
    ) or any(
        isinstance(node, ast.AugAssign) and isinstance(node.op, ast.Sub)
        for node in ast.walk(res.tree)
    )
    if not has_var_sub:
        return _fail(
            "q03",
            res,
            "Subtract your variables with '-' instead of writing the final answer directly.",
        )

    printed_ints = _extract_ints(res.stdout)
    int_items = [(k, v) for k, v in res.namespace.items() if _is_real_int(v)]
    if any(x < 0 for x in printed_ints) or any(v < 0 for _, v in int_items):
        return _fail(
            "q03",
            res,
            "Not enough pocket money for that bread! Raise your money or pick a cheaper bread price.",
        )

    remaining: int | None = None
    for i, (_, money) in enumerate(int_items):
        for j, (_, price) in enumerate(int_items):
            if i != j and money >= price > 0 and (money - price) in printed_ints:
                remaining = money - price
                break
        if remaining is not None:
            break

    if remaining is None:
        has_two_name_sub = any(
            isinstance(node, ast.BinOp)
            and isinstance(node.op, ast.Sub)
            and any(isinstance(c, ast.Name) for c in ast.walk(node.left))
            and any(isinstance(c, ast.Name) for c in ast.walk(node.right))
            for node in ast.walk(res.tree)
        ) or any(
            isinstance(node, ast.AugAssign) and isinstance(node.op, ast.Sub)
            for node in ast.walk(res.tree)
        )
        if has_two_name_sub and len(int_items) >= 2:
            remaining = next((v for _, v in int_items if v >= 0 and v in printed_ints), None)

    if remaining is None:
        return _fail(
            "q03",
            res,
            "Make sure the remaining change from money - bread price is printed with print().",
        )

    return _pass(
        "q03",
        res,
        f"Bread bought! Cobe has {remaining} left.",
        coins=remaining,
        item_icon="bread",
        bought_count=1,
        world_patch={"canteen_bread_stock": 2, "carrying_item": "melon_bread", "coins": remaining},
    )


def _validate_q04(code: str, res: ExecutionResult) -> ValidationResult:
    assert res.tree is not None
    if _count_nodes(res.tree, ast.Assign) < 1:
        return _fail("q04", res, "Store 100 inside a variable first.")

    print_uses_var = any(
        isinstance(node, ast.Call)
        and isinstance(node.func, ast.Name)
        and node.func.id == "print"
        and any(isinstance(sub, ast.Name) for arg in node.args for sub in ast.walk(arg))
        for node in ast.walk(res.tree)
    )
    if not print_uses_var:
        return _fail(
            "q04",
            res,
            "Print 'Energy: 100%' using an f-string or variable inside print(), not a plain hardcoded string.",
        )

    if not any(_is_real_int(v) and v == 100 for v in res.namespace.values()):
        return _fail("q04", res, "Make sure a variable holds the integer value 100.")
    if res.stdout.strip() != "Energy: 100%":
        return _fail("q04", res, "Output must match 'Energy: 100%' exactly.")

    return _pass("q04", res, "Gate crystal powered! AR visor at 100%.", battery=100, world_patch={"crystal_powered": True, "battery": 100})


def _validate_q05(code: str, res: ExecutionResult) -> ValidationResult:
    assert res.tree is not None
    if not _has_node(res.tree, ast.List):
        return _fail("q05", res, "Create your backpack list using square brackets [...].")
    if not _has_call(res.tree, "print") or not res.stdout.strip():
        return _fail("q05", res, "Print your backpack list with print().")

    valid_list = next(
        (
            v
            for v in res.namespace.values()
            if isinstance(v, list) and len(v) == 3 and all(isinstance(item, str) and item.strip() for item in v)
        ),
        None,
    )
    if valid_list is None:
        return _fail("q05", res, "Your list must contain exactly 3 non-empty text (str) items.")

    return _pass("q05", res, "Backpack packed and ready!", bag_items=valid_list, world_patch={"bag_items": list(valid_list)})


def _validate_q06(code: str, res: ExecutionResult) -> ValidationResult:
    assert res.tree is not None
    has_subscript_assign = any(
        isinstance(node, ast.Assign) and any(isinstance(t, ast.Subscript) for t in node.targets)
        for node in ast.walk(res.tree)
    )
    if not has_subscript_assign:
        return _fail(
            "q06",
            res,
            "Update index 1 using menu[1] = 'apple' instead of rewriting the whole list.",
        )

    valid_list = next(
        (v for v in res.namespace.values() if isinstance(v, list) and len(v) == 3 and v[1] == "apple"),
        None,
    )
    if valid_list is None:
        return _fail("q06", res, "Make sure index 1 (the second item) is set to 'apple'.")
    if "apple" not in res.stdout:
        return _fail("q06", res, "Print the updated menu list with print().")

    return _pass("q06", res, "Canteen menu updated with fresh apple!", menu_items=valid_list, world_patch={"counter_items": list(valid_list)})


def _validate_q07(code: str, res: ExecutionResult) -> ValidationResult:
    assert res.tree is not None
    if not _has_attr_call(res.tree, "append") or not _has_attr_call(res.tree, "remove"):
        return _fail("q07", res, "Use both .append(...) and .remove(...) methods on your list.")

    expected = ["pencil", "ruler", "book"]
    matched = next((v for v in res.namespace.values() if v == expected), None)
    if matched is None:
        return _fail("q07", res, "The final list must equal ['pencil', 'ruler', 'book'].")
    if "book" not in res.stdout or "ruler" not in res.stdout:
        return _fail("q07", res, "Print the final order list with print().")

    return _pass("q07", res, "Co-op order list updated!", coop_items=matched, world_patch={"counter_items": list(matched)})


def _validate_q08(code: str, res: ExecutionResult) -> ValidationResult:
    assert res.tree is not None
    if not _has_call(res.tree, "len") or not _has_call(res.tree, "sum"):
        return _fail("q08", res, "Use len(...) and sum(...) to calculate player count and total score.")

    printed_ints = _extract_ints(res.stdout)
    if 4 not in printed_ints or 80 not in printed_ints:
        return _fail("q08", res, "Print both the player count (4) and total score (80).")

    return _pass("q08", res, "Quiz scores verified! Second crystal collected.", count=4, total=80)


def _validate_q09(code: str, res: ExecutionResult) -> ValidationResult:
    assert res.tree is not None
    if not _has_node(res.tree, ast.Tuple):
        return _fail("q09", res, "Store the locker PIN inside a tuple (...), not a list [...].")
    if not _has_node(res.tree, ast.Subscript):
        return _fail("q09", res, "Access the first digit of your tuple using index [0].")

    matched = next(
        (v for v in res.namespace.values() if type(v) is tuple and v == (4, 8, 2)),
        None,
    )
    if matched is None:
        return _fail("q09", res, "Make sure your tuple is exactly (4, 8, 2).")
    if 4 not in _extract_ints(res.stdout):
        return _fail("q09", res, "Print the first PIN digit (4) using print().")

    return _pass("q09", res, "Click! Robotics locker unlocked.", pin=[4, 8, 2], locker_open=True, world_patch={"locker_open": True})


def _validate_q10(code: str, res: ExecutionResult) -> ValidationResult:
    assert res.tree is not None
    if not (_has_node(res.tree, ast.Set) or _has_call(res.tree, "set")):
        return _fail("q10", res, "Use set(...) or {...} to remove duplicate stickers.")

    expected = {"star", "robot", "bolt"}
    matched = next((v for v in res.namespace.values() if type(v) is set and v == expected), None)
    if matched is None:
        return _fail("q10", res, "Make sure your set holds {'star', 'robot', 'bolt'}.")
    if 3 not in _extract_ints(res.stdout):
        return _fail("q10", res, "Print the unique sticker count (3) using len(...).")

    return _pass("q10", res, "Duplicate stickers cleared!", stickers=sorted(matched))


def _validate_q11(code: str, res: ExecutionResult) -> ValidationResult:
    assert res.tree is not None
    if not _has_node(res.tree, ast.Dict):
        return _fail("q11", res, "Create a dictionary {...} for the menu prices.")
    if not _has_node(res.tree, ast.Subscript):
        return _fail("q11", res, "Look up 'onigiri' by dictionary key, like prices['onigiri'].")

    matched = next(
        (
            v
            for v in res.namespace.values()
            if isinstance(v, dict)
            and len(v) >= 3
            and v.get("onigiri") == 8000
            and v.get("milk") == 5000
        ),
        None,
    )
    if matched is None:
        return _fail(
            "q11",
            res,
            "Your dictionary needs at least 3 items including 'onigiri': 8000 and 'milk': 5000.",
        )
    if 8000 not in _extract_ints(res.stdout):
        return _fail("q11", res, "Print the price of 'onigiri' (8000) via key lookup.")

    return _pass("q11", res, "Digital menu online! Third crystal collected.", menu_dict=matched)


def _validate_q12(code: str, res: ExecutionResult) -> ValidationResult:
    assert res.tree is not None
    has_for_range = any(
        isinstance(node, ast.For)
        and isinstance(node.iter, ast.Call)
        and isinstance(node.iter.func, ast.Name)
        and node.iter.func.id == "range"
        for node in ast.walk(res.tree)
    )
    if not has_for_range:
        return _fail("q12", res, "Use a for loop with range(...) instead of writing 5 print() lines.")

    line_nums = [_extract_ints(line)[0] for line in res.lines if _extract_ints(line)]
    if len(res.lines) != 5 or line_nums != [1, 2, 3, 4, 5]:
        return _fail("q12", res, "Print exactly 5 lines counting 1 through 5.")

    return _pass("q12", res, "Cobe walked 5 steps along the park path!", steps=5, step_labels=res.lines[:5])


def _validate_q13(code: str, res: ExecutionResult) -> ValidationResult:
    assert res.tree is not None
    has_for_over_name = any(
        isinstance(node, ast.For) and isinstance(node.iter, ast.Name)
        for node in ast.walk(res.tree)
    )
    if not has_for_over_name:
        return _fail("q13", res, "Use 'for item in list_name:' to print each souvenir.")

    expected_items = ["bread", "milk", "sticker", "book"]
    if len(res.lines) != 4 or not all(exp in line.lower() for exp, line in zip(expected_items, res.lines)):
        return _fail("q13", res, "Print all 4 souvenirs one per line in order.")

    hidden = execute_user_code(code, replace_first_list=["apple", "pencil"])
    if not hidden.ok or len(hidden.lines) != 2 or "apple" not in hidden.lines[0].lower() or "pencil" not in hidden.lines[1].lower():
        return _fail(
            "q13",
            res,
            "Your loop must read items dynamically from the list instead of printing hardcoded words.",
        )

    return _pass("q13", res, "All souvenirs checked across the wooden bridge!", items=expected_items)


def _validate_q14(code: str, res: ExecutionResult) -> ValidationResult:
    assert res.tree is not None
    if _has_node(res.tree, ast.For):
        return _fail("q14", res, "This quest practices while loops, not for loops.")
    if not _has_node(res.tree, ast.While):
        return _fail("q14", res, "Use a while loop to charge the battery step by step.")
    if not (_has_node(res.tree, ast.AugAssign) or _has_node(res.tree, ast.BinOp)):
        return _fail("q14", res, "Increase the battery variable inside the while loop (e.g. battery += 20).")

    printed_ints = _extract_ints(res.stdout)
    if (
        len(printed_ints) < 3
        or not all(a < b for a, b in zip(printed_ints, printed_ints[1:]))
        or printed_ints[-1] != 100
    ):
        return _fail("q14", res, "Print each step as the battery climbs (e.g. 40, 60, 80, 100) ending at 100.")

    return _pass("q14", res, "AR visor charged to 100%!", battery_steps=printed_ints, world_patch={"battery": 100, "lamps_lit": True})


def _validate_q15(code: str, res: ExecutionResult) -> ValidationResult:
    assert res.tree is not None
    if not (_has_node(res.tree, ast.For) or _has_node(res.tree, ast.While)):
        return _fail("q15", res, "Use a for or while loop to sum the points list.")
    if _has_call(res.tree, "sum"):
        return _fail("q15", res, "sum() is offline! Add up the list manually with a total variable and a loop.")

    has_literal_100 = any(
        isinstance(node, ast.Constant) and _is_real_int(node.value) and node.value == 100
        for node in ast.walk(res.tree)
    )
    if has_literal_100:
        return _fail("q15", res, "Do not hardcode 100 in your code! Compute the sum from the list.")

    printed_ints = _extract_ints(res.stdout)
    if not printed_ints or printed_ints[-1] != 100:
        return _fail("q15", res, "Print the final summed total (100) with print().")

    hidden = execute_user_code(code, replace_first_list=[10, 20, 5])
    hidden_ints = _extract_ints(hidden.stdout) if hidden.ok else []
    if not hidden.ok or not hidden_ints or hidden_ints[-1] != 35:
        return _fail(
            "q15",
            res,
            "Your loop did not sum the list dynamically. Start total at 0 and add each element inside the loop.",
        )

    return _pass("q15", res, "CONGRATULATIONS! Level 1 Complete!", total=100, boss_cleared=True, world_patch={"finish_celebrated": True})


QUEST_VALIDATORS: dict[str, Callable[[str, ExecutionResult], ValidationResult]] = {
    "q01": _validate_q01,
    "q02": _validate_q02,
    "q03": _validate_q03,
    "q04": _validate_q04,
    "q05": _validate_q05,
    "q06": _validate_q06,
    "q07": _validate_q07,
    "q08": _validate_q08,
    "q09": _validate_q09,
    "q10": _validate_q10,
    "q11": _validate_q11,
    "q12": _validate_q12,
    "q13": _validate_q13,
    "q14": _validate_q14,
    "q15": _validate_q15,
}


def validate_quest_submission(quest_id: str, code: str) -> ValidationResult:
    """Execute student code in the sandbox and run quest-specific AST/runtime checks."""
    if quest_id not in QUEST_VALIDATORS:
        raise KeyError(f"Unknown quest id: {quest_id}")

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

    return QUEST_VALIDATORS[quest_id](code, exec_res)
