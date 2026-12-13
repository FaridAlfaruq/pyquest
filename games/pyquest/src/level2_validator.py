"""AST + runtime anti-bypass validator for Level 2 Normal & Hard quests (l2n01-l2n15, l2h01-l2h15)."""

from __future__ import annotations

import ast
from typing import Any, Callable

from games.pyquest.src.hard_validator import _has_if_else, _has_literal_int
from games.pyquest.src.validator import (
    ValidationResult,
    _count_nodes,
    _extract_ints,
    _fail,
    _has_call,
    _has_node,
    _pass,
)
from games.shared.sandbox import ExecutionResult, call_user_function, execute_user_code


def _has_nested_if(tree: ast.AST) -> bool:
    """Return True if an ast.If contains another ast.If inside its body or else block."""
    for node in ast.walk(tree):
        if not isinstance(node, ast.If):
            continue
        if any(isinstance(child, ast.If) for stmt in node.body for child in ast.walk(stmt)):
            return True
        if len(node.orelse) == 1 and isinstance(node.orelse[0], ast.If):
            # Distinguish `else:\n    if ...` (indented) from `elif ...` (same col_offset).
            inner_if = node.orelse[0]
            if inner_if.col_offset > node.col_offset:
                return True
        elif any(isinstance(child, ast.If) for stmt in node.orelse for child in ast.walk(stmt)):
            return True
    return False


def _has_nested_loop(tree: ast.AST) -> bool:
    """Return True if a for/while loop contains another for/while loop inside its body."""
    for node in ast.walk(tree):
        if isinstance(node, (ast.For, ast.While)):
            for stmt in node.body:
                if any(isinstance(child, (ast.For, ast.While)) for child in ast.walk(stmt)):
                    return True
    return False


def _has_str_mul(tree: ast.AST) -> bool:
    """Return True if code multiplies a string literal (e.g. '*' * 3)."""
    for node in ast.walk(tree):
        if isinstance(node, ast.BinOp) and isinstance(node.op, ast.Mult):
            if (isinstance(node.left, ast.Constant) and isinstance(node.left.value, str)) or (
                isinstance(node.right, ast.Constant) and isinstance(node.right.value, str)
            ):
                return True
    return False


def _has_floor_div(tree: ast.AST) -> bool:
    return any(
        (isinstance(n, ast.BinOp) and isinstance(n.op, ast.FloorDiv))
        or (isinstance(n, ast.AugAssign) and isinstance(n.op, ast.FloorDiv))
        for n in ast.walk(tree)
    )


def _find_primary_function(
    tree: ast.Module,
    expected_args: int,
    min_defaults: int = 0,
) -> tuple[ast.FunctionDef | None, str | None]:
    """Locate a module-level function matching parameter requirements and top-level invocation."""
    func_defs = [stmt for stmt in tree.body if isinstance(stmt, ast.FunctionDef)]
    if not func_defs:
        return None, "Define a function using def before calling it."

    fn = func_defs[-1]
    if len(fn.args.args) != expected_args:
        return None, f"Your function '{fn.name}' must take exactly {expected_args} parameter(s)."
    if len(fn.args.defaults) < min_defaults:
        return None, f"Your function '{fn.name}' needs at least {min_defaults} default parameter value."

    body_names = {n.id for stmt in fn.body for n in ast.walk(stmt) if isinstance(n, ast.Name)}
    for arg in fn.args.args:
        if arg.arg not in body_names:
            return None, f"Use parameter '{arg.arg}' inside your function '{fn.name}'."

    called_top = any(
        isinstance(n, ast.Call) and isinstance(n.func, ast.Name) and n.func.id == fn.name
        for stmt in tree.body
        if not isinstance(stmt, ast.FunctionDef)
        for n in ast.walk(stmt)
    )
    if not called_top:
        return None, f"Call your function '{fn.name}(...)' so your code runs it."

    return fn, None


# ---------------------------------------------------------------------------
# Level 2 Normal Validators (l2n01 - l2n15)
# ---------------------------------------------------------------------------


def _validate_l2n01(code: str, res: ExecutionResult) -> ValidationResult:
    assert res.tree is not None
    if not _has_node(res.tree, ast.While):
        return _fail("l2n01", res, "Use a while loop to drain battery step by step.")
    if not (_has_node(res.tree, ast.AugAssign) or _has_node(res.tree, ast.BinOp)):
        return _fail("l2n01", res, "Subtract 20 from battery inside the while loop.")
    if _extract_ints(res.stdout) != [70, 50, 30]:
        return _fail("l2n01", res, "Starting from 90, print 70, 50, 30 while battery > 30.")

    hidden = execute_user_code(code, replace_top_literals=[70])
    if not hidden.ok or _extract_ints(hidden.stdout) != [50, 30]:
        return _fail("l2n01", res, "Use the battery variable in your while condition so other starting values work.")

    return _pass("l2n01", res, "Visor power drain test passed!", battery=30, battery_steps=[70, 50, 30])


def _validate_l2n02(code: str, res: ExecutionResult) -> ValidationResult:
    assert res.tree is not None
    if not _has_node(res.tree, ast.For) or not _has_node(res.tree, ast.If) or not _has_node(res.tree, ast.Break):
        return _fail("l2n02", res, "Use a for loop with if and break.")
    if res.lines != ["pen", "book", "pass"]:
        return _fail("l2n02", res, 'Print pen, book, pass and stop at "pass".')

    hidden = execute_user_code(code, replace_first_list=["pass", "coin"])
    if not hidden.ok or hidden.lines != ["pass"]:
        return _fail("l2n02", res, 'Loop over the items list and break right after printing "pass".')

    return _pass("l2n02", res, "Gate pass found!", items=["pen", "book", "pass"], world_patch={"gate_open": True})


def _validate_l2n03(code: str, res: ExecutionResult) -> ValidationResult:
    assert res.tree is not None
    if not _has_node(res.tree, ast.For) or not _has_node(res.tree, ast.If) or not _has_node(res.tree, ast.Continue):
        return _fail("l2n03", res, "Use a for loop with if and continue.")
    if res.lines != ["bread", "milk", "apple"]:
        return _fail("l2n03", res, 'Skip "sold_out" and print bread, milk, apple.')

    hidden = execute_user_code(code, replace_first_list=["sold_out", "milk", "sold_out"])
    if not hidden.ok or hidden.lines != ["milk"]:
        return _fail("l2n03", res, 'Make sure your loop uses continue to skip any "sold_out" item.')

    return _pass("l2n03", res, "Available snacks listed!", items=["bread", "milk", "apple"])


def _validate_l2n04(code: str, res: ExecutionResult) -> ValidationResult:
    assert res.tree is not None
    if _count_nodes(res.tree, ast.Assign) < 2:
        return _fail("l2n04", res, "Keep both has_id and battery variables.")
    if not _has_nested_if(res.tree):
        return _fail("l2n04", res, "Use a nested if inside if has_id.")
    if not res.lines or res.lines[-1].strip().lower() != "charge":
        return _fail("l2n04", res, 'With has_id=True and battery=40, print "Charge".')

    for vals, expected in [
        ([True, 60], "enter"),
        ([True, 50], "enter"),
        ([False, 90], "no id"),
    ]:
        h = execute_user_code(code, replace_top_literals=vals)
        if not h.ok or not h.lines or h.lines[-1].strip().lower() != expected:
            return _fail("l2n04", res, f'For has_id={vals[0]}, battery={vals[1]}, expected "{expected.title()}".')

    return _pass("l2n04", res, "Canteen gate rules verified!", battery=40, world_patch={"gate_open": True})


def _validate_l2n05(code: str, res: ExecutionResult) -> ValidationResult:
    assert res.tree is not None
    if _count_nodes(res.tree, ast.Assign) < 2:
        return _fail("l2n05", res, "Keep both is_member and total variables.")
    if not _has_nested_if(res.tree):
        return _fail("l2n05", res, "Use a nested if inside if is_member.")
    if not res.lines or res.lines[-1].strip().lower() != "discount":
        return _fail("l2n05", res, 'With is_member=True and total=12000, print "Discount".')

    for vals, expected in [
        ([True, 10000], "discount"),
        ([True, 8000], "standard"),
        ([False, 15000], "guest"),
    ]:
        h = execute_user_code(code, replace_top_literals=vals)
        if not h.ok or not h.lines or h.lines[-1].strip().lower() != expected:
            return _fail("l2n05", res, f'For is_member={vals[0]}, total={vals[1]}, expected "{expected.title()}".')

    return _pass("l2n05", res, "Discount rules verified!", coins=12000)


def _validate_l2n06(code: str, res: ExecutionResult) -> ValidationResult:
    assert res.tree is not None
    if _count_nodes(res.tree, ast.Assign) < 2:
        return _fail("l2n06", res, "Keep both is_raining and has_umbrella variables.")
    if not _has_nested_if(res.tree):
        return _fail("l2n06", res, "Use a nested if inside if is_raining.")
    if not res.lines or res.lines[-1].strip().lower() != "wait":
        return _fail("l2n06", res, 'With is_raining=True and has_umbrella=False, print "Wait".')

    for vals, expected in [
        ([True, True], "walk"),
        ([False, False], "run"),
        ([False, True], "run"),
    ]:
        h = execute_user_code(code, replace_top_literals=vals)
        if not h.ok or not h.lines or h.lines[-1].strip().lower() != expected:
            return _fail("l2n06", res, f'For is_raining={vals[0]}, has_umbrella={vals[1]}, expected "{expected.title()}".')

    return _pass("l2n06", res, "Weather check complete!")


def _validate_l2n07(code: str, res: ExecutionResult) -> ValidationResult:
    assert res.tree is not None
    if not _has_nested_loop(res.tree):
        return _fail("l2n07", res, "Use a nested for loop (one loop inside another).")
    expected = ["1-1", "1-2", "1-3", "2-1", "2-2", "2-3"]
    if [ln.strip() for ln in res.lines] != expected:
        return _fail("l2n07", res, 'Print "1-1" through "2-3", one per line.')
    return _pass("l2n07", res, "Locker grid labeled!", steps=6, step_labels=expected)


def _validate_l2n08(code: str, res: ExecutionResult) -> ValidationResult:
    assert res.tree is not None
    if _count_nodes(res.tree, ast.Assign) < 2:
        return _fail("l2n08", res, "Keep both prices and qty_list.")
    if not _has_nested_loop(res.tree):
        return _fail("l2n08", res, "Use nested loops over prices and qty_list.")
    if _extract_ints(res.stdout) != [2000, 4000, 3000, 6000]:
        return _fail("l2n08", res, "Print 2000, 4000, 3000, 6000 on separate lines.")

    hidden = execute_user_code(code, replace_top_literals=[[100, 200], [2, 3]])
    if not hidden.ok or _extract_ints(hidden.stdout) != [200, 300, 400, 600]:
        return _fail("l2n08", res, "Your nested loop must compute p * q dynamically for any lists.")

    return _pass("l2n08", res, "Combo price matrix verified!", coins=6000)


def _validate_l2n09(code: str, res: ExecutionResult) -> ValidationResult:
    assert res.tree is not None
    if not _has_nested_loop(res.tree):
        return _fail("l2n09", res, "Use nested loops to build each row of stars.")
    if _has_str_mul(res.tree):
        return _fail("l2n09", res, 'Do not use "*" * 3. Build each row character by character with an inner loop.')
    if [ln.strip() for ln in res.lines] != ["***", "***", "***"]:
        return _fail("l2n09", res, 'Print 3 rows of "***".')
    return _pass("l2n09", res, "3x3 star grid stamped!")


def _validate_l2n10(code: str, res: ExecutionResult) -> ValidationResult:
    assert res.tree is not None
    if not _has_nested_loop(res.tree):
        return _fail("l2n10", res, "Use nested loops over grid.")
    if _has_call(res.tree, "sum") or _has_literal_int(res.tree, 100):
        return _fail("l2n10", res, "Sum the 2D grid inside nested loops without sum() or 100.")
    nums = _extract_ints(res.stdout)
    if not nums or nums[-1] != 100:
        return _fail("l2n10", res, "Print the total sum (100).")

    hidden = execute_user_code(code, replace_first_list=[[5, 5], [10, 2]])
    h_ints = _extract_ints(hidden.stdout) if hidden.ok else []
    if not hidden.ok or not h_ints or h_ints[-1] != 22:
        return _fail("l2n10", res, "Your nested loop must sum any 2D grid dynamically.")

    return _pass("l2n10", res, "2D scoreboard totaled!")


def _validate_l2n11(code: str, res: ExecutionResult) -> ValidationResult:
    assert isinstance(res.tree, ast.Module)
    fn, err = _find_primary_function(res.tree, expected_args=0)
    if err or fn is None:
        return _fail("l2n11", res, err or "Define and call a 0-parameter function.")
    if not any(_has_call(stmt, "print") for stmt in fn.body):
        return _fail("l2n11", res, f"Put print(...) inside '{fn.name}'.")
    if res.stdout.strip() != "Ready, Cobe!":
        return _fail("l2n11", res, 'Calling your function should print "Ready, Cobe!".')

    isolated = call_user_function(code, fn.name)
    if not isolated.ok or isolated.stdout.strip() != "Ready, Cobe!":
        return _fail("l2n11", res, f"'{fn.name}()' must print \"Ready, Cobe!\" when called.")

    return _pass("l2n11", res, f"Function {fn.name}() works!")


def _validate_l2n12(code: str, res: ExecutionResult) -> ValidationResult:
    assert isinstance(res.tree, ast.Module)
    fn, err = _find_primary_function(res.tree, expected_args=1)
    if err or fn is None:
        return _fail("l2n12", res, err or "Define a 1-parameter function and call it.")
    if not any(_has_call(stmt, "print") for stmt in fn.body):
        return _fail("l2n12", res, f"Put print(...) inside '{fn.name}'.")
    if res.stdout.strip() != "Hello, Cobe!":
        return _fail("l2n12", res, 'Call your function with "Cobe" to print "Hello, Cobe!".')

    h1 = call_user_function(code, fn.name, ("Bunny",))
    if not h1.ok or h1.stdout.strip() != "Hello, Bunny!":
        return _fail("l2n12", res, f'Calling {fn.name}("Bunny") should print "Hello, Bunny!".')

    return _pass("l2n12", res, f"Parameter function {fn.name}(name) verified!")


def _validate_l2n13(code: str, res: ExecutionResult) -> ValidationResult:
    assert isinstance(res.tree, ast.Module)
    fn, err = _find_primary_function(res.tree, expected_args=2)
    if err or fn is None:
        return _fail("l2n13", res, err or "Define a 2-parameter function and print a call.")
    if not any(isinstance(n, ast.Return) and n.value is not None for stmt in fn.body for n in ast.walk(stmt)):
        return _fail("l2n13", res, f"Use return inside '{fn.name}' instead of only print().")
    if _has_literal_int(res.tree, 12000):
        return _fail("l2n13", res, "Compute price * qty instead of hardcoding 12000.")
    nums = _extract_ints(res.stdout)
    if not nums or nums[-1] != 12000:
        return _fail("l2n13", res, "Print the result of calling your function with (4000, 3).")

    for args, expected in [((4000, 3), 12000), ((2500, 4), 10000), ((0, 5), 0)]:
        h = call_user_function(code, fn.name, args)
        if not h.ok or h.return_value != expected:
            return _fail("l2n13", res, f"{fn.name}{args} should return {expected}, got {h.return_value!r}.")

    return _pass("l2n13", res, f"Return function {fn.name} verified!", coins=12000)


def _validate_l2n14(code: str, res: ExecutionResult) -> ValidationResult:
    assert isinstance(res.tree, ast.Module)
    fn, err = _find_primary_function(res.tree, expected_args=2, min_defaults=1)
    if err or fn is None:
        return _fail("l2n14", res, err or "Define a function with a default second parameter (=500).")
    if not any(isinstance(n, ast.Return) and n.value is not None for stmt in fn.body for n in ast.walk(stmt)):
        return _fail("l2n14", res, f"Use return inside '{fn.name}'.")
    nums = _extract_ints(res.stdout)
    if not nums or nums[-1] != 3500:
        return _fail("l2n14", res, "Print the result of calling your function with (3000) -> 3500.")

    h_default = call_user_function(code, fn.name, (3000,))
    h_custom = call_user_function(code, fn.name, (3000, 700))
    if not h_default.ok or h_default.return_value != 3500:
        return _fail("l2n14", res, f"{fn.name}(3000) should return 3500 using the default bonus=500.")
    if not h_custom.ok or h_custom.return_value != 3700:
        return _fail("l2n14", res, f"{fn.name}(3000, 700) should return 3700 when bonus is passed.")

    return _pass("l2n14", res, "Default parameter verified!", coins=3500)


def _validate_l2n15(code: str, res: ExecutionResult) -> ValidationResult:
    assert isinstance(res.tree, ast.Module)
    fn, err = _find_primary_function(res.tree, expected_args=1)
    if err or fn is None:
        return _fail("l2n15", res, err or "Define a 1-parameter function and print its call.")
    fn_ast = ast.Module(body=[fn], type_ignores=[])
    if not (_has_node(fn_ast, ast.For) or _has_node(fn_ast, ast.While)) or not _has_node(fn_ast, ast.If):
        return _fail("l2n15", res, f"Inside '{fn.name}', use a loop with an if condition.")
    if _has_call(fn_ast, "sum") or _has_literal_int(res.tree, 7000):
        return _fail("l2n15", res, "Do not use sum() or hardcode 7000.")
    if not any(isinstance(n, ast.Return) and n.value is not None for stmt in fn.body for n in ast.walk(stmt)):
        return _fail("l2n15", res, f"Return the filtered sum from '{fn.name}'.")

    nums = _extract_ints(res.stdout)
    if not nums or nums[-1] != 7000:
        return _fail("l2n15", res, "Print the returned total (7000) for prices.")

    for sample, expected in [
        ([3000, 8000, 4000, 9000], 7000),
        ([5000, 5001, 1000], 6000),
        ([9000, 7000], 0),
    ]:
        h = call_user_function(code, fn.name, (sample,))
        if not h.ok or h.return_value != expected:
            return _fail("l2n15", res, f"{fn.name}({sample}) should return {expected}, got {h.return_value!r}.")

    return _pass("l2n15", res, "Level 2 Normal Boss cleared!", coins=7000, world_patch={"finish_celebrated": True, "coins": 7000})


# ---------------------------------------------------------------------------
# Level 2 Hard Validators (l2h01 - l2h15)
# ---------------------------------------------------------------------------


def _validate_l2h01(code: str, res: ExecutionResult) -> ValidationResult:
    assert res.tree is not None
    if _count_nodes(res.tree, ast.Assign) < 3:
        return _fail("l2h01", res, "Keep coins, price, and max_items variables.")
    if not _has_node(res.tree, ast.While) or not _has_node(res.tree, ast.If) or not _has_node(res.tree, ast.Break):
        return _fail("l2h01", res, "Use a while loop with if and break.")
    if _has_floor_div(res.tree) or _has_call(res.tree, "min"):
        return _fail("l2h01", res, "Do not use // or min(). Count purchases in the while loop.")
    nums = _extract_ints(res.stdout)
    if not nums or nums[-1] != 3:
        return _fail("l2h01", res, "With coins=17000, price=4000, max_items=3, print 3.")

    for vals, expected in [([7000, 4000, 3], 1), ([20000, 4000, 2], 2), ([3000, 4000, 3], 0)]:
        h = execute_user_code(code, replace_top_literals=vals)
        h_ints = _extract_ints(h.stdout) if h.ok else []
        if not h.ok or not h_ints or h_ints[-1] != expected:
            return _fail("l2h01", res, f"For {vals}, expected {expected}.")

    return _pass(
        "l2h01",
        res,
        "Limited bread run verified!",
        item_icon="bread",
        bought_count=3,
        world_patch={"canteen_bread_stock": 0, "carrying_item": "melon_bread"},
    )


def _validate_l2h02(code: str, res: ExecutionResult) -> ValidationResult:
    assert res.tree is not None
    if _count_nodes(res.tree, ast.Assign) < 2:
        return _fail("l2h02", res, "Keep both steps and limit variables.")
    if not (_has_node(res.tree, ast.For) or _has_node(res.tree, ast.While)) or not _has_node(res.tree, ast.Break):
        return _fail("l2h02", res, "Use a loop with if and break once total >= limit.")
    nums = _extract_ints(res.stdout)
    if not nums or nums[-1] != 3:
        return _fail("l2h02", res, "Print 3 (steps needed to reach 40).")

    for vals, expected in [([[50, 10], 40], 1), ([[10, 10, 10, 10], 40], 4)]:
        h = execute_user_code(code, replace_top_literals=vals)
        h_ints = _extract_ints(h.stdout) if h.ok else []
        if not h.ok or not h_ints or h_ints[-1] != expected:
            return _fail("l2h02", res, f"For steps={vals[0]}, limit={vals[1]}, expected {expected}.")

    return _pass("l2h02", res, "Threshold breaker verified!", steps=3)


def _validate_l2h03(code: str, res: ExecutionResult) -> ValidationResult:
    assert res.tree is not None
    if not _has_node(res.tree, ast.For) or not _has_node(res.tree, ast.Continue) or not _has_node(res.tree, ast.Break):
        return _fail("l2h03", res, "Use a for loop with both continue and break.")
    if _has_call(res.tree, "sum") or _has_literal_int(res.tree, 30):
        return _fail("l2h03", res, "Compute the sum inside your loop without sum() or 30.")
    nums = _extract_ints(res.stdout)
    if not nums or nums[-1] != 30:
        return _fail("l2h03", res, "Print the valid sensor sum (30).")

    for sample, expected in [([-1, 15, 25, 999, 100], 40), ([999, 20], 0)]:
        h = execute_user_code(code, replace_first_list=sample)
        h_ints = _extract_ints(h.stdout) if h.ok else []
        if not h.ok or not h_ints or h_ints[-1] != expected:
            return _fail("l2h03", res, f"For signals={sample}, expected {expected}.")

    return _pass("l2h03", res, "Sensor stream cleaned!")


def _validate_l2h04(code: str, res: ExecutionResult) -> ValidationResult:
    assert res.tree is not None
    if _count_nodes(res.tree, ast.Assign) < 2:
        return _fail("l2h04", res, "Keep both has_badge and level variables.")
    if not _has_nested_if(res.tree):
        return _fail("l2h04", res, "Use nested if/else inside both branches of if has_badge.")
    if not res.lines or res.lines[-1].strip().lower() != "lab b":
        return _fail("l2h04", res, 'With has_badge=True and level=2, print "Lab B".')

    for vals, expected in [
        ([True, 1], "lab a"),
        ([False, 2], "guest pass"),
        ([False, 1], "denied"),
    ]:
        h = execute_user_code(code, replace_top_literals=vals)
        if not h.ok or not h.lines or h.lines[-1].strip().lower() != expected:
            return _fail("l2h04", res, f"For has_badge={vals[0]}, level={vals[1]}, expected '{expected}'.")

    return _pass("l2h04", res, "4-tier lab clearance verified!")


def _validate_l2h05(code: str, res: ExecutionResult) -> ValidationResult:
    assert res.tree is not None
    if _count_nodes(res.tree, ast.Assign) < 2:
        return _fail("l2h05", res, "Keep both is_vip and amount variables.")
    if not _has_nested_if(res.tree):
        return _fail("l2h05", res, "Use nested if/else inside if is_vip and else.")
    nums = _extract_ints(res.stdout)
    if not nums or nums[-1] != 3000:
        return _fail("l2h05", res, "With is_vip=False and amount=18000, print 3000.")

    for vals, expected in [([True, 15000], 0), ([True, 12000], 1000), ([False, 20000], 0)]:
        h = execute_user_code(code, replace_top_literals=vals)
        h_ints = _extract_ints(h.stdout) if h.ok else []
        if not h.ok or not h_ints or h_ints[-1] != expected:
            return _fail("l2h05", res, f"For is_vip={vals[0]}, amount={vals[1]}, expected {expected}.")

    return _pass("l2h05", res, "Dynamic delivery tiers verified!", coins=3000)


def _validate_l2h06(code: str, res: ExecutionResult) -> ValidationResult:
    assert res.tree is not None
    if _count_nodes(res.tree, ast.Assign) < 3:
        return _fail("l2h06", res, "Keep a, b, and c variables.")
    if not _has_nested_if(res.tree):
        return _fail("l2h06", res, "Nest the equilateral check inside the triangle validity if.")
    if not res.lines or res.lines[-1].strip().lower() != "equal":
        return _fail("l2h06", res, 'With 5, 5, 5, print "Equal".')

    for vals, expected in [([3, 4, 5], "valid"), ([1, 2, 10], "invalid"), ([5, 5, 10], "invalid")]:
        h = execute_user_code(code, replace_top_literals=vals)
        if not h.ok or not h.lines or h.lines[-1].strip().lower() != expected:
            return _fail("l2h06", res, f"For sides={vals}, expected '{expected.title()}'.")

    return _pass("l2h06", res, "Triangle gate solved!")


def _validate_l2h07(code: str, res: ExecutionResult) -> ValidationResult:
    assert res.tree is not None
    if _count_nodes(res.tree, ast.Assign) < 1:
        return _fail("l2h07", res, "Keep rows as a variable.")
    if not _has_nested_loop(res.tree):
        return _fail("l2h07", res, "Use nested loops to build each digit row.")
    if [ln.strip() for ln in res.lines] != ["1", "12", "123", "1234"]:
        return _fail("l2h07", res, "Print 1, 12, 123, 1234 on separate lines.")

    hidden = execute_user_code(code, replace_top_literals=[3])
    if not hidden.ok or [ln.strip() for ln in hidden.lines] != ["1", "12", "123"]:
        return _fail("l2h07", res, "Use the rows variable dynamically in your outer loop.")

    return _pass("l2h07", res, "Number staircase built!")


def _validate_l2h08(code: str, res: ExecutionResult) -> ValidationResult:
    assert res.tree is not None
    if not _has_nested_loop(res.tree):
        return _fail("l2h08", res, "Use nested loops over grid.")
    if _has_call(res.tree, "max") or _has_call(res.tree, "sorted"):
        return _fail("l2h08", res, "Do not call max() or sorted(). Track each row max manually.")
    if not any(v == [9, 8, 5] for v in res.namespace.values()) or "9" not in res.stdout:
        return _fail("l2h08", res, "Build and print [9, 8, 5].")

    hidden = execute_user_code(code, replace_first_list=[[10, 3], [2, 15]])
    if not hidden.ok or not any(v == [10, 15] for v in hidden.namespace.values()):
        return _fail("l2h08", res, "Your nested loops must work on any 2D grid.")

    return _pass("l2h08", res, "2D row maximums found!")


def _validate_l2h09(code: str, res: ExecutionResult) -> ValidationResult:
    assert res.tree is not None
    if _count_nodes(res.tree, ast.Assign) < 2:
        return _fail("l2h09", res, "Keep nums and target variables.")
    if not _has_nested_loop(res.tree) or not _has_node(res.tree, ast.If):
        return _fail("l2h09", res, "Use nested loops with if to check pairs (i < j).")
    nums = _extract_ints(res.stdout)
    if not nums or nums[-1] != 4:
        return _fail("l2h09", res, "Print 4 qualifying pairs for [2, 4, 6, 3] with target=7.")

    for vals, expected in [([[1, 2, 3], 5], 1), ([[5, 5, 5], 10], 3)]:
        h = execute_user_code(code, replace_top_literals=vals)
        h_ints = _extract_ints(h.stdout) if h.ok else []
        if not h.ok or not h_ints or h_ints[-1] != expected:
            return _fail("l2h09", res, f"For nums={vals[0]}, target={vals[1]}, expected {expected} pairs.")

    return _pass("l2h09", res, "Distinct pair count verified!")


def _validate_l2h10(code: str, res: ExecutionResult) -> ValidationResult:
    assert res.tree is not None
    if _count_nodes(res.tree, ast.Assign) < 2:
        return _fail("l2h10", res, "Keep stock and limit variables.")
    if not _has_nested_loop(res.tree) or not _has_node(res.tree, ast.If):
        return _fail("l2h10", res, "Use nested loops with if inside.")
    nums = _extract_ints(res.stdout)
    if not nums or nums[-1] != 3:
        return _fail("l2h10", res, "Print 3 for items <= 2.")

    for vals, expected in [([[[1, 2], [5, 6]], 2], 2), ([[[9, 8]], 3], 0)]:
        h = execute_user_code(code, replace_top_literals=vals)
        h_ints = _extract_ints(h.stdout) if h.ok else []
        if not h.ok or not h_ints or h_ints[-1] != expected:
            return _fail("l2h10", res, f"For stock={vals[0]}, limit={vals[1]}, expected {expected}.")

    return _pass("l2h10", res, "2D low-stock audit complete!")


def _validate_l2h11(code: str, res: ExecutionResult) -> ValidationResult:
    assert isinstance(res.tree, ast.Module)
    fn, err = _find_primary_function(res.tree, expected_args=2)
    if err or fn is None:
        return _fail("l2h11", res, err or "Define a 2-parameter function and print a call.")
    fn_ast = ast.Module(body=[fn], type_ignores=[])
    if not _has_if_else(fn_ast) or not any(isinstance(n, ast.Return) for n in ast.walk(fn_ast)):
        return _fail("l2h11", res, f"Use if/elif/else and return inside '{fn.name}'.")
    if not res.lines or res.lines[-1].strip() != "Pass":
        return _fail("l2h11", res, 'Print the call for (75, True) -> "Pass".')

    for args, expected in [
        ((90, True), "Bonus"),
        ((90, False), "Pass"),
        ((75, True), "Pass"),
        ((60, False), "Pass"),
        ((40, True), "Retry"),
    ]:
        h = call_user_function(code, fn.name, args)
        if not h.ok or h.return_value != expected:
            return _fail("l2h11", res, f"{fn.name}{args} should return {expected!r}, got {h.return_value!r}.")

    return _pass("l2h11", res, f"Function {fn.name} tier logic verified!")


def _validate_l2h12(code: str, res: ExecutionResult) -> ValidationResult:
    assert isinstance(res.tree, ast.Module)
    fn, err = _find_primary_function(res.tree, expected_args=2, min_defaults=1)
    if err or fn is None:
        return _fail("l2h12", res, err or "Define a function with (price, discount=1000).")
    fn_ast = ast.Module(body=[fn], type_ignores=[])
    if _has_call(fn_ast, "max") or not _has_node(fn_ast, ast.If):
        return _fail("l2h12", res, "Use if/else (no max()) inside your function.")
    nums = _extract_ints(res.stdout)
    if not nums or nums[-1] != 4000:
        return _fail("l2h12", res, "Print the call for (5000) -> 4000.")

    for args, expected in [((5000,), 4000), ((500,), 0), ((5000, 2000), 3000), ((1000, 1500), 0)]:
        h = call_user_function(code, fn.name, args)
        if not h.ok or h.return_value != expected:
            return _fail("l2h12", res, f"{fn.name}{args} should return {expected}, got {h.return_value!r}.")

    return _pass("l2h12", res, "Safe voucher function verified!", coins=4000)


def _validate_l2h13(code: str, res: ExecutionResult) -> ValidationResult:
    assert isinstance(res.tree, ast.Module)
    fn, err = _find_primary_function(res.tree, expected_args=2)
    if err or fn is None:
        return _fail("l2h13", res, err or "Define a 2-parameter function taking (nums, stop_at).")
    fn_ast = ast.Module(body=[fn], type_ignores=[])
    if not (_has_node(fn_ast, ast.For) or _has_node(fn_ast, ast.While)):
        return _fail("l2h13", res, "Use a loop inside your function.")
    if not _has_node(fn_ast, ast.Continue) or not _has_node(fn_ast, ast.Break):
        return _fail("l2h13", res, "Use both continue (skip <= 0) and break (at stop_at).")
    if _has_call(fn_ast, "sum"):
        return _fail("l2h13", res, "Do not call sum(). Accumulate in the loop.")
    nums = _extract_ints(res.stdout)
    if not nums or nums[-1] != 15:
        return _fail("l2h13", res, "Print the result for ([5, -2, 10, 99, 20], 99) -> 15.")

    for args, expected in [
        (([5, -2, 10, 99, 20], 99), 15),
        (([3, 4, -1, 5], 0), 12),
        (([99, 10], 99), 0),
    ]:
        h = call_user_function(code, fn.name, args)
        if not h.ok or h.return_value != expected:
            return _fail("l2h13", res, f"{fn.name}{args} should return {expected}, got {h.return_value!r}.")

    return _pass("l2h13", res, "Sentinel sum function verified!")


def _validate_l2h14(code: str, res: ExecutionResult) -> ValidationResult:
    assert isinstance(res.tree, ast.Module)
    fn, err = _find_primary_function(res.tree, expected_args=1)
    if err or fn is None:
        return _fail("l2h14", res, err or "Define a 1-parameter function taking a 2D list.")
    fn_ast = ast.Module(body=[fn], type_ignores=[])
    if not _has_nested_loop(fn_ast) or not _has_node(fn_ast, ast.If):
        return _fail("l2h14", res, "Use nested loops with if inside your function.")
    if _has_call(fn_ast, "sum"):
        return _fail("l2h14", res, "Do not call sum(). Add even numbers in your nested loop.")
    nums = _extract_ints(res.stdout)
    if not nums or nums[-1] != 12:
        return _fail("l2h14", res, "Print the call on [[1, 4], [6, 3, 2]] -> 12.")

    for sample, expected in [([[1, 4], [6, 3, 2]], 12), ([[1, 3], [5]], 0), ([[2, 8], [10, 1]], 20)]:
        h = call_user_function(code, fn.name, (sample,))
        if not h.ok or h.return_value != expected:
            return _fail("l2h14", res, f"{fn.name}({sample}) should return {expected}, got {h.return_value!r}.")

    return _pass("l2h14", res, "2D even sum function verified!")


def _validate_l2h15(code: str, res: ExecutionResult) -> ValidationResult:
    assert isinstance(res.tree, ast.Module)
    fn, err = _find_primary_function(res.tree, expected_args=2)
    if err or fn is None:
        return _fail("l2h15", res, err or "Define a 2-parameter function taking (grid, min_val).")
    fn_ast = ast.Module(body=[fn], type_ignores=[])
    if not _has_nested_loop(fn_ast):
        return _fail("l2h15", res, "Use nested loops inside your function.")
    if not _has_nested_if(fn_ast):
        return _fail("l2h15", res, "Use a nested if (> 0, then >= min_val) inside your loop.")
    if not any(isinstance(n, ast.Return) and n.value is not None for n in ast.walk(fn_ast)):
        return _fail("l2h15", res, f"Return the count from '{fn.name}'.")
    nums = _extract_ints(res.stdout)
    if not nums or nums[-1] != 2:
        return _fail("l2h15", res, "Print the call for ([[10, -5, 25], [30, 15, 0]], 20) -> 2.")

    for args, expected in [
        (([[10, -5, 25], [30, 15, 0]], 20), 2),
        (([[5, 5], [-1, 10]], 5), 3),
        (([[-3, 0], [1, 2]], 5), 0),
    ]:
        h = call_user_function(code, fn.name, args)
        if not h.ok or h.return_value != expected:
            return _fail("l2h15", res, f"{fn.name}{args} should return {expected}, got {h.return_value!r}.")

    return _pass("l2h15", res, "Level 2 Hard Boss mastered!", world_patch={"finish_celebrated": True})


_LEVEL2_NORMAL_VALIDATORS: dict[str, Callable[[str, ExecutionResult], ValidationResult]] = {
    "l2n01": _validate_l2n01,
    "l2n02": _validate_l2n02,
    "l2n03": _validate_l2n03,
    "l2n04": _validate_l2n04,
    "l2n05": _validate_l2n05,
    "l2n06": _validate_l2n06,
    "l2n07": _validate_l2n07,
    "l2n08": _validate_l2n08,
    "l2n09": _validate_l2n09,
    "l2n10": _validate_l2n10,
    "l2n11": _validate_l2n11,
    "l2n12": _validate_l2n12,
    "l2n13": _validate_l2n13,
    "l2n14": _validate_l2n14,
    "l2n15": _validate_l2n15,
}

_LEVEL2_HARD_VALIDATORS: dict[str, Callable[[str, ExecutionResult], ValidationResult]] = {
    "l2h01": _validate_l2h01,
    "l2h02": _validate_l2h02,
    "l2h03": _validate_l2h03,
    "l2h04": _validate_l2h04,
    "l2h05": _validate_l2h05,
    "l2h06": _validate_l2h06,
    "l2h07": _validate_l2h07,
    "l2h08": _validate_l2h08,
    "l2h09": _validate_l2h09,
    "l2h10": _validate_l2h10,
    "l2h11": _validate_l2h11,
    "l2h12": _validate_l2h12,
    "l2h13": _validate_l2h13,
    "l2h14": _validate_l2h14,
    "l2h15": _validate_l2h15,
}


def validate_level2_submission(mode: str, quest_id: str, code: str) -> ValidationResult:
    """Validate a Level 2 (normal or hard) submission."""
    table = _LEVEL2_HARD_VALIDATORS if mode == "hard" else _LEVEL2_NORMAL_VALIDATORS
    if quest_id not in table:
        raise KeyError(f"Unknown Level 2 {mode} quest id: {quest_id}")

    exec_res = execute_user_code(code)
    if not exec_res.ok:
        return ValidationResult(
            passed=False,
            quest_id=quest_id,
            feedback=exec_res.error_message or "Could not run your Python code.",
            stdout=exec_res.stdout,
            error_type=exec_res.error_type,
            error_line=exec_res.error_line,
        )

    return table[quest_id](code, exec_res)
