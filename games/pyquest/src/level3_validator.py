"""AST + runtime OOP/module anti-bypass validator for Level 3 Normal & Hard quests (l3n01-l3n20, l3h01-l3h20)."""

from __future__ import annotations

import ast
from typing import Any, Callable

from games.pyquest.src.validator import (
    ValidationResult,
    _extract_ints,
    _fail,
    _has_attr_call,
    _has_call,
    _has_node,
    _pass,
)
from games.shared.sandbox import ExecutionResult, execute_user_code, run_oop_probe

LEVEL3_ALLOWED_IMPORTS = {"math", "random", "pyquest_ui"}


def _find_classes(tree: ast.Module) -> list[ast.ClassDef]:
    return [stmt for stmt in tree.body if isinstance(stmt, ast.ClassDef)]


def _class_methods(cls_node: ast.ClassDef) -> list[ast.FunctionDef]:
    return [
        stmt
        for stmt in cls_node.body
        if isinstance(stmt, ast.FunctionDef) and not stmt.name.startswith("__")
    ]


def _get_init(cls_node: ast.ClassDef) -> ast.FunctionDef | None:
    for stmt in cls_node.body:
        if isinstance(stmt, ast.FunctionDef) and stmt.name == "__init__":
            return stmt
    return None


def _non_self_arity(fn: ast.FunctionDef) -> int:
    return max(0, len(fn.args.args) - 1)


def _has_import(tree: ast.AST, module_name: str) -> bool:
    for node in ast.walk(tree):
        if isinstance(node, ast.Import) and any(a.name.split(".")[0] == module_name for a in node.names):
            return True
        if isinstance(node, ast.ImportFrom) and (node.module or "").split(".")[0] == module_name:
            return True
    return False


def _uses_super_init(cls_node: ast.ClassDef) -> bool:
    return any(
        isinstance(n, ast.Call)
        and isinstance(n.func, ast.Attribute)
        and n.func.attr == "__init__"
        and isinstance(n.func.value, ast.Call)
        and isinstance(n.func.value.func, ast.Name)
        and n.func.value.func.id == "super"
        for n in ast.walk(cls_node)
    )


def _uses_super_method(cls_node: ast.ClassDef, method_name: str) -> bool:
    return any(
        isinstance(n, ast.Call)
        and isinstance(n.func, ast.Attribute)
        and n.func.attr == method_name
        and isinstance(n.func.value, ast.Call)
        and isinstance(n.func.value.func, ast.Name)
        and n.func.value.func.id == "super"
        for n in ast.walk(cls_node)
    )


def _probe(code: str, fn: Callable[[dict[str, Any]], Any], seed: int | None = None) -> ExecutionResult:
    return run_oop_probe(
        code,
        fn,
        allowed_imports=LEVEL3_ALLOWED_IMPORTS,
        random_seed=seed,
    )


def _find_single_class(
    tree: ast.Module,
    min_init_args: int,
    required_arities: list[int] | None = None,
) -> tuple[ast.ClassDef | None, list[ast.FunctionDef], str | None]:
    classes = _find_classes(tree)
    if not classes:
        return None, [], "Define a class using 'class ...:'."
    cls_node = classes[-1]
    init_fn = _get_init(cls_node)
    if init_fn is None or _non_self_arity(init_fn) < min_init_args:
        return None, [], f"Class '{cls_node.name}' needs __init__(self, ...) taking at least {min_init_args} argument(s)."

    methods = _class_methods(cls_node)
    if not required_arities:
        return cls_node, methods, None

    remaining = list(methods)
    matched: list[ast.FunctionDef] = []
    for arity in required_arities:
        found = next((m for m in remaining if _non_self_arity(m) == arity), None)
        if found is None:
            return None, [], f"Class '{cls_node.name}' needs a method taking {arity} parameter(s) besides self."
        matched.append(found)
        remaining.remove(found)
    return cls_node, matched, None


# ---------------------------------------------------------------------------
# Level 3 Normal Validators (l3n01 - l3n20)
# ---------------------------------------------------------------------------


def _validate_l3n01(code: str, res: ExecutionResult) -> ValidationResult:
    assert isinstance(res.tree, ast.Module)
    cls_node, _, err = _find_single_class(res.tree, min_init_args=2)
    if err or cls_node is None:
        return _fail("l3n01", res, err or "Define a class with __init__(self, name, energy).")
    if res.stdout.strip() != "Cobe 80":
        return _fail("l3n01", res, 'Create an object with ("Cobe", 80) and print "Cobe 80".')

    p = _probe(code, lambda ns: sorted((str(v) for v in vars(ns[cls_node.name]("Bunny", 55)).values())))
    if not p.ok or p.return_value != ["55", "Bunny"]:
        return _fail("l3n01", res, f"'{cls_node.name}' must store both parameters on self inside __init__.")

    return _pass("l3n01", res, f"Class {cls_node.name} blueprint works!")


def _validate_l3n02(code: str, res: ExecutionResult) -> ValidationResult:
    assert isinstance(res.tree, ast.Module)
    cls_node, methods, err = _find_single_class(res.tree, min_init_args=1, required_arities=[0])
    if err or cls_node is None:
        return _fail("l3n02", res, err or "Define a class with __init__(self, energy) and a 0-arg method.")
    if _extract_ints(res.stdout) != [80]:
        return _fail("l3n02", res, "Start energy at 60, call your method once, and print 80.")

    m_name = methods[0].name

    def _run(ns: dict[str, Any]) -> tuple[Any, Any]:
        obj = ns[cls_node.name](40)
        return getattr(obj, m_name)(), getattr(obj, m_name)()

    p = _probe(code, _run)
    if not p.ok or p.return_value != (60, 80):
        return _fail("l3n02", res, f"'{m_name}()' should add 20 to self.energy and return it each call.")

    return _pass("l3n02", res, "Instance method charge verified!", battery=80)


def _validate_l3n03(code: str, res: ExecutionResult) -> ValidationResult:
    assert isinstance(res.tree, ast.Module)
    cls_node, methods, err = _find_single_class(res.tree, min_init_args=1, required_arities=[1])
    if err or cls_node is None:
        return _fail("l3n03", res, err or "Define a class with __init__(self, coins) and a 1-arg add method.")
    if _extract_ints(res.stdout) != [1200, 500]:
        return _fail("l3n03", res, "Create objects (1000) and (500), add 200 to the first only, print 1200 500.")

    m_name = methods[0].name

    def _run(ns: dict[str, Any]) -> tuple[list[Any], list[Any]]:
        a = ns[cls_node.name](300)
        b = ns[cls_node.name](700)
        getattr(a, m_name)(150)
        return list(vars(a).values()), list(vars(b).values())

    p = _probe(code, _run)
    if not p.ok or 450 not in p.return_value[0] or 700 not in p.return_value[1]:
        return _fail("l3n03", res, "Store coins on self so each instance keeps its own separate balance.")

    return _pass("l3n03", res, "Multi-instance state isolation verified!", coins=1200)


def _validate_l3n04(code: str, res: ExecutionResult) -> ValidationResult:
    assert isinstance(res.tree, ast.Module)
    cls_node, methods, err = _find_single_class(res.tree, min_init_args=1, required_arities=[1])
    if err or cls_node is None:
        return _fail("l3n04", res, err or "Define a class with __init__(self, coins) and a 1-arg spend method.")
    if _extract_ints(res.stdout) != [6500]:
        return _fail("l3n04", res, "Start with 10000, spend 3500, and print 6500.")

    m_name = methods[0].name

    def _run(ns: dict[str, Any]) -> tuple[Any, Any]:
        w = ns[cls_node.name](5000)
        r1 = getattr(w, m_name)(2000)
        r2 = getattr(w, m_name)(9000)
        return r1, r2

    p = _probe(code, _run)
    if not p.ok or p.return_value != (3000, 3000):
        return _fail("l3n04", res, f"'{m_name}(price)' must subtract only when self.coins >= price and return self.coins.")

    return _pass(
        "l3n04",
        res,
        "Spend method verified!",
        coins=6500,
        item_icon="bread",
        bought_count=1,
        world_patch={"canteen_bread_stock": 2, "carrying_item": "melon_bread", "coins": 6500},
    )


def _validate_l3n05(code: str, res: ExecutionResult) -> ValidationResult:
    assert isinstance(res.tree, ast.Module)
    classes = {c.name: c for c in _find_classes(res.tree)}
    if "Bot" not in classes or "TurboBot" not in classes:
        return _fail("l3n05", res, "Define both class Bot and class TurboBot(Bot).")
    if not any(isinstance(b, ast.Name) and b.id == "Bot" for b in classes["TurboBot"].bases):
        return _fail("l3n05", res, "TurboBot must inherit from Bot: class TurboBot(Bot):")
    if not _uses_super_init(classes["TurboBot"]):
        return _fail("l3n05", res, "Call super().__init__(name) inside TurboBot.__init__.")
    if _extract_ints(res.stdout) != [15]:
        return _fail("l3n05", res, 'Print TurboBot("Cobe").speed -> 15.')

    p = _probe(
        code,
        lambda ns: (
            ns["Bot"]("A").speed,
            ns["TurboBot"]("Z").name,
            ns["TurboBot"]("Z").speed,
            isinstance(ns["TurboBot"]("Z"), ns["Bot"]),
        ),
    )
    if not p.ok or p.return_value != (5, "Z", 15, True):
        return _fail("l3n05", res, "Bot should set speed=5 and TurboBot should set name via super() and speed=15.")

    return _pass("l3n05", res, "Inheritance with super() verified!")


def _validate_l3n06(code: str, res: ExecutionResult) -> ValidationResult:
    assert res.tree is not None
    if not _has_import(res.tree, "math") or not (_has_attr_call(res.tree, "ceil") or _has_call(res.tree, "ceil")):
        return _fail("l3n06", res, "Import math and call math.ceil(...).")
    if _extract_ints(res.stdout) != [3]:
        return _fail("l3n06", res, "Print 3 boxes for 11 snacks at 4 per box.")

    h = execute_user_code(code, replace_top_literals=[13, 4], allowed_imports=LEVEL3_ALLOWED_IMPORTS)
    if not h.ok or _extract_ints(h.stdout) != [4]:
        return _fail("l3n06", res, "Use the snacks and per_box variables with math.ceil().")

    return _pass("l3n06", res, "math.ceil module check passed!")


def _validate_l3n07(code: str, res: ExecutionResult) -> ValidationResult:
    assert isinstance(res.tree, ast.Module)
    if not _has_import(res.tree, "math") or not (_has_call(res.tree, "sqrt") or _has_attr_call(res.tree, "sqrt")):
        return _fail("l3n07", res, "Import sqrt from math and call it inside your class method.")
    cls_node, methods, err = _find_single_class(res.tree, min_init_args=2, required_arities=[0])
    if err or cls_node is None:
        return _fail("l3n07", res, err or "Define a class taking (x, y) with a 0-arg distance method.")
    if res.stdout.strip() != "5.0":
        return _fail("l3n07", res, "For Point(3, 4), print 5.0.")

    m_name = methods[0].name
    p = _probe(code, lambda ns: getattr(ns[cls_node.name](6, 8), m_name)())
    if not p.ok or p.return_value != 10.0:
        return _fail("l3n07", res, f"{cls_node.name}(6, 8).{m_name}() should return 10.0.")

    return _pass("l3n07", res, "math.sqrt + OOP verified!")


def _validate_l3n08(code: str, res: ExecutionResult) -> ValidationResult:
    assert isinstance(res.tree, ast.Module)
    if not _has_import(res.tree, "random") or not _has_attr_call(res.tree, "choice"):
        return _fail("l3n08", res, "Import random and call random.choice(...) inside your class.")
    cls_node, methods, err = _find_single_class(res.tree, min_init_args=1, required_arities=[0])
    if err or cls_node is None:
        return _fail("l3n08", res, err or "Define a class taking (items) and a 0-arg pick method.")
    if res.stdout.strip() not in {"bread", "milk", "apple"}:
        return _fail("l3n08", res, 'Print one randomly picked item from ["bread", "milk", "apple"].')

    m_name = methods[0].name

    def _run(ns: dict[str, Any]) -> set[Any]:
        picker = ns[cls_node.name](["bread", "milk", "apple"])
        return {getattr(picker, m_name)() for _ in range(12)}

    p = _probe(code, _run, seed=42)
    if not p.ok or not p.return_value.issubset({"bread", "milk", "apple"}) or len(p.return_value) < 2:
        return _fail("l3n08", res, "Your pick method must return random.choice(self.items) dynamically.")

    return _pass("l3n08", res, f"Random pick '{res.stdout.strip()}' verified!")


def _validate_l3n09(code: str, res: ExecutionResult) -> ValidationResult:
    assert isinstance(res.tree, ast.Module)
    if not _has_import(res.tree, "pyquest_ui"):
        return _fail("l3n09", res, "Use 'from pyquest_ui import Widget'.")
    classes = {c.name: c for c in _find_classes(res.tree)}
    if "Badge" not in classes:
        return _fail("l3n09", res, "Define class Badge(Widget):")
    if not _uses_super_init(classes["Badge"]):
        return _fail("l3n09", res, "Call super().__init__(x, y) inside Badge.__init__.")
    if res.stdout.strip() != "(30, 45)":
        return _fail("l3n09", res, "Create Badge(20, 40), move(10, 5), and print (30, 45).")

    def _run(ns: dict[str, Any]) -> tuple[int, int, bool]:
        b = ns["Badge"](50, 60)
        b.move(15, 25)
        return b.x, b.y, isinstance(b, ns["Widget"])

    p = _probe(code, _run)
    if not p.ok or p.return_value != (65, 85, True):
        return _fail("l3n09", res, "Badge must inherit Widget and move(dx, dy) cleanly.")

    return _pass(
        "l3n09",
        res,
        "pyquest_ui Widget subclass verified!",
        oop_overlay={"rects": [{"x": 30, "y": 45, "w": 80, "h": 30, "label": "Badge (30,45)", "color": "#38BDF8"}]},
    )


def _validate_l3n10(code: str, res: ExecutionResult) -> ValidationResult:
    assert isinstance(res.tree, ast.Module)
    cls_node, methods, err = _find_single_class(res.tree, min_init_args=1, required_arities=[1])
    if err or cls_node is None:
        return _fail("l3n10", res, err or "Define a Label-style class with __init__(self, text) and a 1-arg setter.")
    if res.stdout.strip() != "Ready":
        return _fail("l3n10", res, 'Start with "Loading", update to "Ready", and print "Ready".')

    m_name = methods[0].name

    def _run(ns: dict[str, Any]) -> tuple[list[Any], list[Any]]:
        lbl = ns[cls_node.name]("Wait")
        before = list(vars(lbl).values())
        getattr(lbl, m_name)("Go!")
        after = list(vars(lbl).values())
        return before, after

    p = _probe(code, _run)
    if not p.ok or "Wait" not in p.return_value[0] or "Go!" not in p.return_value[1]:
        return _fail("l3n10", res, "Your setter method must update the text attribute on self.")

    return _pass(
        "l3n10",
        res,
        "Label widget class verified!",
        oop_overlay={"banner": "Label: Ready"},
    )


def _validate_l3n11(code: str, res: ExecutionResult) -> ValidationResult:
    assert isinstance(res.tree, ast.Module)
    cls_node, methods, err = _find_single_class(res.tree, min_init_args=1, required_arities=[0])
    if err or cls_node is None:
        return _fail("l3n11", res, err or "Define a Button-style class with clicks=0 and a 0-arg press method.")
    if _extract_ints(res.stdout) != [2]:
        return _fail("l3n11", res, "Press the button twice and print 2.")

    m_name = methods[0].name

    def _run(ns: dict[str, Any]) -> tuple[Any, Any, Any]:
        b = ns[cls_node.name]("OK")
        return getattr(b, m_name)(), getattr(b, m_name)(), getattr(b, m_name)()

    p = _probe(code, _run)
    if not p.ok or p.return_value != (1, 2, 3):
        return _fail("l3n11", res, f"'{m_name}()' must increment clicks by 1 and return the count.")

    return _pass("l3n11", res, "Button click counter verified!", oop_overlay={"banner": "Button [Start]: 2 clicks"})


def _validate_l3n12(code: str, res: ExecutionResult) -> ValidationResult:
    assert isinstance(res.tree, ast.Module)
    cls_node, methods, err = _find_single_class(res.tree, min_init_args=0, required_arities=[0])
    if err or cls_node is None:
        return _fail("l3n12", res, err or "Define an InputBox-style class with a 0-arg validation method.")
    if res.stdout.strip() != "True":
        return _fail("l3n12", res, 'Test with "Cobe" and print True.')

    m_name = methods[0].name

    def _run(ns: dict[str, Any]) -> tuple[Any, Any, Any]:
        ok_box = ns[cls_node.name]("Farid")
        empty_box = ns[cls_node.name]("")
        space_box = ns[cls_node.name]("   ")
        return getattr(ok_box, m_name)(), getattr(empty_box, m_name)(), getattr(space_box, m_name)()

    p = _probe(code, _run)
    if not p.ok or p.return_value != (True, False, False):
        return _fail("l3n12", res, "Validation method must return False for empty/whitespace strings and True otherwise.")

    return _pass("l3n12", res, "InputBox validator verified!", oop_overlay={"banner": "InputBox('Cobe') -> VALID"})


def _validate_l3n13(code: str, res: ExecutionResult) -> ValidationResult:
    assert isinstance(res.tree, ast.Module)
    cls_node, methods, err = _find_single_class(res.tree, min_init_args=4, required_arities=[2])
    if err or cls_node is None:
        return _fail("l3n13", res, err or "Define a class taking (x, y, width, height) and 2-arg move(dx, dy).")
    if res.stdout.strip() != "(70, 70)":
        return _fail("l3n13", res, "Start at (40, 50, 60, 40), move (30, 20), and print (70, 70).")

    m_name = methods[0].name
    p = _probe(code, lambda ns: getattr(ns[cls_node.name](10, 20, 30, 40), m_name)(5, -10))
    if not p.ok or p.return_value != (15, 10):
        return _fail("l3n13", res, f"'{m_name}(dx, dy)' must add dx to x, dy to y, and return (x, y).")

    return _pass(
        "l3n13",
        res,
        "SpriteBox coordinates verified!",
        oop_overlay={"rects": [{"x": 70, "y": 70, "w": 60, "h": 40, "label": "Sprite (70,70)", "color": "#22C55E"}]},
    )


def _validate_l3n14(code: str, res: ExecutionResult) -> ValidationResult:
    assert isinstance(res.tree, ast.Module)
    cls_node, methods, err = _find_single_class(res.tree, min_init_args=4, required_arities=[2])
    if err or cls_node is None:
        return _fail("l3n14", res, err or "Define a class taking (x, y, width, height) and 2-arg move(dx, dy).")
    if res.stdout.strip() != "(420, 220)":
        return _fail("l3n14", res, "Move (400, 200, 60, 50) by (100, 100) and print clamped (420, 220).")

    m_name = methods[0].name

    def _run(ns: dict[str, Any]) -> tuple[Any, Any]:
        b1 = ns[cls_node.name](10, 10, 50, 50)
        r_low = getattr(b1, m_name)(-50, -50)
        b2 = ns[cls_node.name](400, 200, 50, 50)
        r_high = getattr(b2, m_name)(200, 200)
        return r_low, r_high

    p = _probe(code, _run)
    if not p.ok or p.return_value != ((0, 0), (430, 220)):
        return _fail("l3n14", res, "Clamp x in 0..(480 - width) and y in 0..(270 - height).")

    return _pass(
        "l3n14",
        res,
        "480x270 canvas bounds verified!",
        oop_overlay={"rects": [{"x": 420, "y": 220, "w": 60, "h": 50, "label": "Clamped (420,220)", "color": "#F59E0B"}]},
    )


def _validate_l3n15(code: str, res: ExecutionResult) -> ValidationResult:
    assert isinstance(res.tree, ast.Module)
    cls_node, methods, err = _find_single_class(res.tree, min_init_args=4, required_arities=[2])
    if err or cls_node is None:
        return _fail("l3n15", res, err or "Define a class taking (x, y, width, height) and 2-arg contains(mx, my).")
    if res.stdout.strip() != "True":
        return _fail("l3n15", res, "Test box (100, 80, 120, 50) with click (150, 100) and print True.")

    m_name = methods[0].name

    def _run(ns: dict[str, Any]) -> tuple[Any, Any, Any, Any]:
        b = ns[cls_node.name](100, 80, 120, 50)
        return (
            getattr(b, m_name)(100, 80),
            getattr(b, m_name)(220, 130),
            getattr(b, m_name)(99, 100),
            getattr(b, m_name)(150, 131),
        )

    p = _probe(code, _run)
    if not p.ok or p.return_value != (True, True, False, False):
        return _fail("l3n15", res, "Check x <= mx <= x + width and y <= my <= y + height.")

    return _pass(
        "l3n15",
        res,
        "Mouse click hit-test verified!",
        oop_overlay={
            "rects": [{"x": 100, "y": 80, "w": 120, "h": 50, "label": "Button (100,80)", "color": "#38BDF8"}],
            "clicks": [{"x": 150, "y": 100, "hit": True, "label": "(150,100) HIT"}],
        },
    )


def _validate_l3n16(code: str, res: ExecutionResult) -> ValidationResult:
    assert isinstance(res.tree, ast.Module)
    cls_node, methods, err = _find_single_class(res.tree, min_init_args=0, required_arities=[1, 1, 0])
    if err or cls_node is None:
        return _fail("l3n16", res, err or "Define a Bag class with add(item), remove(item), and count().")
    if _extract_ints(res.stdout) != [1]:
        return _fail("l3n16", res, 'Add "book" and "pen", remove "book", and print 1.')

    m_one_a, m_one_b, m_count = methods

    def _run(ns: dict[str, Any]) -> bool:
        for adder, remover in ((m_one_a.name, m_one_b.name), (m_one_b.name, m_one_a.name)):
            bag = ns[cls_node.name]()
            getattr(bag, adder)("a")
            getattr(bag, adder)("b")
            c1 = getattr(bag, m_count.name)()
            getattr(bag, remover)("a")
            getattr(bag, remover)("missing")
            c2 = getattr(bag, m_count.name)()
            if c1 == 2 and c2 == 1:
                return True
        return False

    p = _probe(code, _run)
    if not p.ok or p.return_value is not True:
        return _fail("l3n16", res, "Bag must add items, remove safely if missing, and return count.")

    return _pass("l3n16", res, "Bag class verified!", items=["pen"])


def _validate_l3n17(code: str, res: ExecutionResult) -> ValidationResult:
    assert isinstance(res.tree, ast.Module)
    cls_node, methods, err = _find_single_class(res.tree, min_init_args=2, required_arities=[0, 0])
    if err or cls_node is None:
        return _fail("l3n17", res, err or "Define a StudentReport class with average() and grade() methods.")
    if res.stdout.strip() != "A":
        return _fail("l3n17", res, 'For ("Cobe", [80, 90, 70]), print grade "A".')

    m1, m2 = methods

    def _run(ns: dict[str, Any]) -> bool:
        hi = ns[cls_node.name]("A", [80, 90, 70])
        lo = ns[cls_node.name]("B", [60, 70, 75])
        v1, v2 = getattr(hi, m1.name)(), getattr(hi, m2.name)()
        avg_m, grade_m = (m1.name, m2.name) if isinstance(v1, (int, float)) else (m2.name, m1.name)
        return getattr(hi, avg_m)() == 80 and getattr(hi, grade_m)() == "A" and getattr(lo, grade_m)() == "B"

    p = _probe(code, _run)
    if not p.ok or p.return_value is not True:
        return _fail("l3n17", res, "StudentReport must compute average and return 'A' for >= 80 else 'B'.")

    return _pass("l3n17", res, "StudentReport class verified!")


def _validate_l3n18(code: str, res: ExecutionResult) -> ValidationResult:
    assert isinstance(res.tree, ast.Module)
    classes = {c.name for c in _find_classes(res.tree)}
    if "Coin" not in classes or "Player" not in classes:
        return _fail("l3n18", res, "Define both class Coin and class Player.")
    if res.stdout.strip() != "True":
        return _fail("l3n18", res, "Test Player(50, 50) collecting Coin(80, 70) and print True.")

    def _run(ns: dict[str, Any]) -> tuple[Any, Any, Any, Any]:
        p1 = ns["Player"](50, 50)
        c_near = ns["Coin"](80, 70)
        c_far = ns["Coin"](200, 200)
        return p1.collect(c_near), c_near.collected, p1.collect(c_far), c_far.collected

    p = _probe(code, _run)
    if not p.ok or p.return_value != (True, True, False, False):
        return _fail("l3n18", res, "Player.collect(coin) must set coin.collected=True and return True only when within size.")

    return _pass(
        "l3n18",
        res,
        "Player & Coin collision verified!",
        oop_overlay={
            "rects": [{"x": 50, "y": 50, "w": 40, "h": 40, "label": "Player", "color": "#38BDF8"}],
            "clicks": [{"x": 80, "y": 70, "hit": True, "label": "Coin"}],
        },
    )


def _validate_l3n19(code: str, res: ExecutionResult) -> ValidationResult:
    assert isinstance(res.tree, ast.Module)
    classes = {c.name for c in _find_classes(res.tree)}
    if "Wallet" not in classes or "VendingApp" not in classes:
        return _fail("l3n19", res, "Define both class Wallet and class VendingApp.")
    if res.stdout.strip() != "Bought":
        return _fail("l3n19", res, 'Print app.buy("bread") -> "Bought".')

    def _run(ns: dict[str, Any]) -> tuple[str, str, str, int]:
        w = ns["Wallet"](5000)
        app = ns["VendingApp"](w, {"bread": 4000, "milk": 3000})
        return app.buy("bread"), app.buy("milk"), app.buy("cake"), w.coins

    p = _probe(code, _run)
    if not p.ok or p.return_value != ("Bought", "Failed", "Failed", 1000):
        return _fail("l3n19", res, "VendingApp.buy(item) must check item existence and wallet.pay(price).")

    return _pass(
        "l3n19",
        res,
        "VendingApp composition verified!",
        coins=6000,
        item_icon="bread",
        bought_count=1,
        world_patch={"canteen_bread_stock": 2, "carrying_item": "melon_bread", "coins": 6000},
    )


def _validate_l3n20(code: str, res: ExecutionResult) -> ValidationResult:
    assert isinstance(res.tree, ast.Module)
    classes = {c.name for c in _find_classes(res.tree)}
    if "MiniGame" not in classes:
        return _fail("l3n20", res, "Define class MiniGame.")
    if _extract_ints(res.stdout) != [10]:
        return _fail("l3n20", res, "Click (230, 120) and print score 10.")

    def _run(ns: dict[str, Any]) -> tuple[Any, Any, int]:
        g = ns["MiniGame"]()
        miss = g.on_click(10, 10)
        hit = g.on_click(240, 130)
        return miss, hit, g.score

    p = _probe(code, _run)
    if not p.ok or p.return_value != (False, True, 10):
        return _fail("l3n20", res, "MiniGame.on_click(mx, my) must return False on miss and add +10 + return True on hit.")

    return _pass(
        "l3n20",
        res,
        "Level 3 Normal Boss cleared!",
        world_patch={"finish_celebrated": True},
        oop_overlay={
            "rects": [{"x": 200, "y": 100, "w": 80, "h": 60, "label": "Target (200,100)", "color": "#22C55E"}],
            "clicks": [{"x": 230, "y": 120, "hit": True, "label": "+10 SCORE"}],
        },
    )


# ---------------------------------------------------------------------------
# Level 3 Hard Validators (l3h01 - l3h20)
# ---------------------------------------------------------------------------


def _validate_l3h01(code: str, res: ExecutionResult) -> ValidationResult:
    assert isinstance(res.tree, ast.Module)
    cls_node, _, err = _find_single_class(res.tree, min_init_args=2)
    if err or cls_node is None:
        return _fail("l3h01", res, err or "Define a class clamping energy in __init__.")
    if _extract_ints(res.stdout) != [100]:
        return _fail("l3h01", res, 'For ("Cobe", 150), print 100.')

    def _run(ns: dict[str, Any]) -> tuple[list[Any], list[Any], list[Any]]:
        return (
            list(vars(ns[cls_node.name]("A", -20)).values()),
            list(vars(ns[cls_node.name]("B", 45)).values()),
            list(vars(ns[cls_node.name]("C", 999)).values()),
        )

    p = _probe(code, _run)
    if not p.ok or 0 not in p.return_value[0] or 45 not in p.return_value[1] or 100 not in p.return_value[2]:
        return _fail("l3h01", res, "__init__ must clamp energy to 0..100.")

    return _pass("l3h01", res, "Constructor clamping verified!", battery=100)


def _validate_l3h02(code: str, res: ExecutionResult) -> ValidationResult:
    assert isinstance(res.tree, ast.Module)
    cls_node, methods, err = _find_single_class(res.tree, min_init_args=1, required_arities=[1])
    if err or cls_node is None:
        return _fail("l3h02", res, err or "Define a class with 1-arg use(cost) method.")
    if _extract_ints(res.stdout) != [20]:
        return _fail("l3h02", res, "Start at 50, call use(30) twice, and print 20.")

    m_name = methods[0].name

    def _run(ns: dict[str, Any]) -> tuple[Any, Any, list[Any]]:
        obj = ns[cls_node.name](50)
        return getattr(obj, m_name)(30), getattr(obj, m_name)(30), list(vars(obj).values())

    p = _probe(code, _run)
    if not p.ok or p.return_value[0] is not True or p.return_value[1] is not False or 20 not in p.return_value[2]:
        return _fail("l3h02", res, "use(cost) must return True/False and never drop energy below 0.")

    return _pass("l3h02", res, "Guarded energy spend verified!", battery=20)


def _validate_l3h03(code: str, res: ExecutionResult) -> ValidationResult:
    assert isinstance(res.tree, ast.Module)
    cls_node, methods, err = _find_single_class(res.tree, min_init_args=1, required_arities=[1])
    if err or cls_node is None:
        return _fail("l3h03", res, err or "Define a class with a 1-arg comparison method.")
    if res.stdout.strip() != "True":
        return _fail("l3h03", res, "Compare (90) against (75) and print True.")

    m_name = methods[0].name

    def _run(ns: dict[str, Any]) -> tuple[Any, Any, Any]:
        c = ns[cls_node.name]
        return getattr(c(50), m_name)(c(40)), getattr(c(40), m_name)(c(40)), getattr(c(10), m_name)(c(40))

    p = _probe(code, _run)
    if not p.ok or p.return_value != (True, False, False):
        return _fail("l3h03", res, "Comparison method must return self.xp > other.xp.")

    return _pass("l3h03", res, "Object comparison verified!")


def _validate_l3h04(code: str, res: ExecutionResult) -> ValidationResult:
    assert isinstance(res.tree, ast.Module)
    cls_node, methods, err = _find_single_class(res.tree, min_init_args=1, required_arities=[2])
    if err or cls_node is None:
        return _fail("l3h04", res, err or "Define a class with 2-arg transfer(target, amount).")
    if _extract_ints(res.stdout) != [3000, 3000]:
        return _fail("l3h04", res, "Transfer 2000 from 5000 to 1000 and print 3000 3000.")

    m_name = methods[0].name

    def _run(ns: dict[str, Any]) -> tuple[Any, Any, list[Any], list[Any]]:
        a = ns[cls_node.name](1000)
        b = ns[cls_node.name](200)
        ok_t = getattr(a, m_name)(b, 400)
        bad_t = getattr(a, m_name)(b, 900)
        return ok_t, bad_t, list(vars(a).values()), list(vars(b).values())

    p = _probe(code, _run)
    if not p.ok or p.return_value[0] is not True or p.return_value[1] is not False or 600 not in p.return_value[2] or 600 not in p.return_value[3]:
        return _fail("l3h04", res, "transfer(target, amount) must move coins only when amount > 0 and self.coins >= amount.")

    return _pass("l3h04", res, "Safe object transfer verified!", coins=3000)


def _validate_l3h05(code: str, res: ExecutionResult) -> ValidationResult:
    assert isinstance(res.tree, ast.Module)
    classes = {c.name: c for c in _find_classes(res.tree)}
    if "Hero" not in classes or "BoostHero" not in classes:
        return _fail("l3h05", res, "Define both class Hero and class BoostHero(Hero).")
    if not _uses_super_init(classes["BoostHero"]) or not _uses_super_method(classes["BoostHero"], "attack"):
        return _fail("l3h05", res, "Use both super().__init__(...) and super().attack() inside BoostHero.")
    if _extract_ints(res.stdout) != [35]:
        return _fail("l3h05", res, 'Print BoostHero("Cobe", 20, 15).attack() -> 35.')

    p = _probe(code, lambda ns: (ns["Hero"]("A", 12).attack(), ns["BoostHero"]("B", 12, 8).attack()))
    if not p.ok or p.return_value != (12, 20):
        return _fail("l3h05", res, "Hero.attack() returns power; BoostHero.attack() returns super().attack() + bonus.")

    return _pass("l3h05", res, "Method override with super() verified!")


def _validate_l3h06(code: str, res: ExecutionResult) -> ValidationResult:
    assert isinstance(res.tree, ast.Module)
    if not _has_import(res.tree, "math") or not (
        _has_attr_call(res.tree, "hypot") or _has_attr_call(res.tree, "sqrt") or _has_call(res.tree, "sqrt")
    ):
        return _fail("l3h06", res, "Import math and use math.hypot or math.sqrt.")
    if res.stdout.strip() != "5.0":
        return _fail("l3h06", res, "Print 5.0 for (10, 20) to (14, 23).")

    assigns = [s for s in res.tree.body if isinstance(s, ast.Assign)]
    repl: list[Any] = [(0, 0), (6, 8)] if assigns and isinstance(assigns[0].targets[0], ast.Tuple) else [0, 0, 6, 8]
    h = execute_user_code(code, replace_top_literals=repl, allowed_imports=LEVEL3_ALLOWED_IMPORTS)
    if not h.ok or h.stdout.strip() != "10.0":
        return _fail("l3h06", res, "Compute distance using x1, y1, x2, y2 dynamically.")

    return _pass("l3h06", res, "math distance rounder verified!")


def _validate_l3h07(code: str, res: ExecutionResult) -> ValidationResult:
    assert isinstance(res.tree, ast.Module)
    if not _has_import(res.tree, "math") or not (_has_call(res.tree, "sqrt") or _has_attr_call(res.tree, "sqrt")):
        return _fail("l3h07", res, "Import sqrt from math.")
    cls_node, methods, err = _find_single_class(res.tree, min_init_args=2, required_arities=[1])
    if err or cls_node is None:
        return _fail("l3h07", res, err or "Define a Point class with 1-arg distance_to(other).")
    if res.stdout.strip() != "10.0":
        return _fail("l3h07", res, "Print 10.0 for distance from (0, 0) to (6, 8).")

    m_name = methods[0].name
    p = _probe(code, lambda ns: getattr(ns[cls_node.name](1, 2), m_name)(ns[cls_node.name](4, 6)))
    if not p.ok or p.return_value != 5.0:
        return _fail("l3h07", res, "distance_to(other) must return rounded Euclidean distance.")

    return _pass("l3h07", res, "2D Point distance_to verified!")


def _validate_l3h08(code: str, res: ExecutionResult) -> ValidationResult:
    assert isinstance(res.tree, ast.Module)
    if not _has_import(res.tree, "random") or not _has_attr_call(res.tree, "choice"):
        return _fail("l3h08", res, "Import random and call random.choice(...).")
    cls_node, methods, err = _find_single_class(res.tree, min_init_args=1, required_arities=[0])
    if err or cls_node is None:
        return _fail("l3h08", res, err or "Define a class taking (items) and a 0-arg draw method.")
    if res.stdout.strip() not in {"bread", "milk", "apple"}:
        return _fail("l3h08", res, 'Print one pick from ["bread", "milk", "apple"].')

    m_name = methods[0].name

    def _run(ns: dict[str, Any]) -> tuple[bool, int]:
        box = ns[cls_node.name](["bread", "milk", "apple"])
        prev = None
        seen = set()
        for _ in range(25):
            cur = getattr(box, m_name)()
            if cur == prev:
                return False, len(seen)
            seen.add(cur)
            prev = cur
        return True, len(seen)

    p = _probe(code, _run, seed=99)
    if not p.ok or p.return_value[0] is not True or p.return_value[1] < 2:
        return _fail("l3h08", res, "draw() must never repeat the same item consecutively when len(items) > 1.")

    return _pass("l3h08", res, "No-repeat random draw verified!")


def _validate_l3h09(code: str, res: ExecutionResult) -> ValidationResult:
    assert isinstance(res.tree, ast.Module)
    if not _has_import(res.tree, "pyquest_ui"):
        return _fail("l3h09", res, "Import Rect from pyquest_ui.")
    classes = {c.name: c for c in _find_classes(res.tree)}
    if "MovingBox" not in classes:
        return _fail("l3h09", res, "Define class MovingBox(Rect):")
    if res.stdout.strip() != "(440, 230)":
        return _fail("l3h09", res, "Print MovingBox(430, 220, 40, 40).step_inside(30, 30) -> (440, 230).")

    p = _probe(code, lambda ns: (ns["MovingBox"](10, 10, 40, 40).step_inside(-50, 500), isinstance(ns["MovingBox"](0, 0, 10, 10), ns["Rect"])))
    if not p.ok or p.return_value != ((0, 230), True):
        return _fail("l3h09", res, "MovingBox must subclass Rect and return clamped (x, y).")

    return _pass(
        "l3h09",
        res,
        "MovingBox(Rect) verified!",
        oop_overlay={"rects": [{"x": 440, "y": 230, "w": 40, "h": 40, "label": "MovingBox (440,230)", "color": "#22C55E"}]},
    )


def _validate_l3h10(code: str, res: ExecutionResult) -> ValidationResult:
    assert isinstance(res.tree, ast.Module)
    cls_node, methods, err = _find_single_class(res.tree, min_init_args=2, required_arities=[1])
    if err or cls_node is None:
        return _fail("l3h10", res, err or "Define StatusPanel(title, limit) with 1-arg check(val).")
    if res.stdout.strip() != "Temp: ALERT":
        return _fail("l3h10", res, 'For ("Temp", 80) with 95, print "Temp: ALERT".')

    m_name = methods[0].name

    def _run(ns: dict[str, Any]) -> tuple[Any, Any]:
        sp = ns[cls_node.name]("Volt", 50)
        return getattr(sp, m_name)(50), getattr(sp, m_name)(51)

    p = _probe(code, _run)
    if not p.ok or p.return_value != ("Volt: OK", "Volt: ALERT"):
        return _fail("l3h10", res, "check(val) must return '<title>: ALERT' only when val > limit, else '<title>: OK'.")

    return _pass("l3h10", res, "Threshold StatusPanel verified!", oop_overlay={"banner": "Temp: ALERT"})


def _validate_l3h11(code: str, res: ExecutionResult) -> ValidationResult:
    assert isinstance(res.tree, ast.Module)
    cls_node, methods, err = _find_single_class(res.tree, min_init_args=1, required_arities=[0])
    if err or cls_node is None:
        return _fail("l3h11", res, err or "Define ToggleButton(label) with 0-arg press().")
    if res.stdout.strip() != "True 3":
        return _fail("l3h11", res, "Press 3 times and print True 3.")

    m_name = methods[0].name

    def _run(ns: dict[str, Any]) -> tuple[Any, Any, list[Any]]:
        b = ns[cls_node.name]("X")
        return getattr(b, m_name)(), getattr(b, m_name)(), list(vars(b).values())

    p = _probe(code, _run)
    if not p.ok or p.return_value[0] is not True or p.return_value[1] is not False or 2 not in p.return_value[2]:
        return _fail("l3h11", res, "press() must flip is_on and increment clicks each call.")

    return _pass("l3h11", res, "ToggleButton verified!", oop_overlay={"banner": "ToggleButton [AR]: ON (3)"})


def _validate_l3h12(code: str, res: ExecutionResult) -> ValidationResult:
    assert isinstance(res.tree, ast.Module)
    cls_node, methods, err = _find_single_class(res.tree, min_init_args=0, required_arities=[0])
    if err or cls_node is None:
        return _fail("l3h12", res, err or "Define PinInputBox with 0-arg is_valid().")
    if res.stdout.strip() != "True":
        return _fail("l3h12", res, 'Test "4820" and print True.')

    m_name = methods[0].name

    def _run(ns: dict[str, Any]) -> tuple[Any, Any, Any, Any]:
        c = ns[cls_node.name]
        return (
            getattr(c("0123"), m_name)(),
            getattr(c("123"), m_name)(),
            getattr(c("12a4"), m_name)(),
            getattr(c("12345"), m_name)(),
        )

    p = _probe(code, _run)
    if not p.ok or p.return_value != (True, False, False, False):
        return _fail("l3h12", res, "Only 4-character all-digit strings should return True.")

    return _pass("l3h12", res, "PinInputBox verified!")


def _validate_l3h13(code: str, res: ExecutionResult) -> ValidationResult:
    assert isinstance(res.tree, ast.Module)
    cls_node, methods, err = _find_single_class(res.tree, min_init_args=2, required_arities=[2])
    if err or cls_node is None:
        return _fail("l3h13", res, err or "Define PathSprite(x, y) with 2-arg move(dx, dy).")
    if _extract_ints(res.stdout) != [25]:
        return _fail("l3h13", res, "Move (10, 5) then (-4, 6) and print 25.")

    m_name = methods[0].name

    def _run(ns: dict[str, Any]) -> list[Any]:
        s = ns[cls_node.name](0, 0)
        getattr(s, m_name)(-3, -4)
        getattr(s, m_name)(2, 1)
        return list(vars(s).values())

    p = _probe(code, _run)
    if not p.ok or 10 not in p.return_value:
        return _fail("l3h13", res, "Add abs(dx) + abs(dy) to total_dist on every move.")

    return _pass("l3h13", res, "Manhattan path distance verified!")


def _validate_l3h14(code: str, res: ExecutionResult) -> ValidationResult:
    assert isinstance(res.tree, ast.Module)
    cls_node, methods, err = _find_single_class(res.tree, min_init_args=6, required_arities=[0])
    if err or cls_node is None:
        return _fail("l3h14", res, err or "Define BounceBox(x, y, width, height, vx, vy) with 0-arg step().")
    if res.stdout.strip() != "(440, -20)":
        return _fail("l3h14", res, "Test (430, 100, 40, 40, 20, 0), call step(), and print (440, -20).")

    m_name = methods[0].name

    def _run(ns: dict[str, Any]) -> tuple[list[Any], list[Any]]:
        b1 = ns[cls_node.name](5, 5, 40, 40, -20, 0)
        getattr(b1, m_name)()
        b2 = ns[cls_node.name](100, 220, 40, 40, 0, 30)
        getattr(b2, m_name)()
        return list(vars(b1).values()), list(vars(b2).values())

    p = _probe(code, _run)
    if not p.ok or 20 not in p.return_value[0] or 230 not in p.return_value[1] or -30 not in p.return_value[1]:
        return _fail("l3h14", res, "Clamp x/y and flip vx/vy when hitting any wall of 480x270.")

    return _pass(
        "l3h14",
        res,
        "Wall bounce physics verified!",
        oop_overlay={"rects": [{"x": 440, "y": 100, "w": 40, "h": 40, "label": "Bounce (vx=-20)", "color": "#F59E0B"}]},
    )


def _validate_l3h15(code: str, res: ExecutionResult) -> ValidationResult:
    assert isinstance(res.tree, ast.Module)
    classes = {c.name for c in _find_classes(res.tree)}
    if "Button" not in classes or "Screen" not in classes:
        return _fail("l3h15", res, "Define both class Button and class Screen.")
    if res.stdout.strip() != "Play":
        return _fail("l3h15", res, 'Print click(120, 90) -> "Play".')

    def _run(ns: dict[str, Any]) -> tuple[str, str, str]:
        s = ns["Screen"]()
        s.add_button(ns["Button"]("A", 10, 10, 50, 30))
        s.add_button(ns["Button"]("B", 100, 10, 50, 30))
        return s.click(20, 20), s.click(120, 20), s.click(300, 200)

    p = _probe(code, _run)
    if not p.ok or p.return_value != ("A", "B", "None"):
        return _fail("l3h15", res, 'Screen.click(mx, my) must return matching button.name or "None".')

    return _pass(
        "l3h15",
        res,
        "Multi-button click router verified!",
        oop_overlay={
            "rects": [
                {"x": 100, "y": 80, "w": 120, "h": 50, "label": "Play", "color": "#22C55E"},
                {"x": 250, "y": 80, "w": 120, "h": 50, "label": "Quit", "color": "#94A3B8"},
            ],
            "clicks": [{"x": 120, "y": 90, "hit": True, "label": "Play"}],
        },
    )


def _validate_l3h16(code: str, res: ExecutionResult) -> ValidationResult:
    assert isinstance(res.tree, ast.Module)
    classes = {c.name for c in _find_classes(res.tree)}
    if "Inventory" not in classes:
        return _fail("l3h16", res, "Define class Inventory(capacity).")
    if _extract_ints(res.stdout) != [2]:
        return _fail("l3h16", res, "Print count() == 2.")

    def _run(ns: dict[str, Any]) -> tuple[Any, Any, Any, Any, int]:
        inv = ns["Inventory"](2)
        return inv.add("a"), inv.add("a"), inv.add("b"), inv.add("c"), inv.count()

    p = _probe(code, _run)
    if not p.ok or p.return_value != (True, False, True, False, 2):
        return _fail("l3h16", res, "Inventory.add must reject duplicates and overflow past capacity.")

    return _pass("l3h16", res, "Bounded Inventory verified!")


def _validate_l3h17(code: str, res: ExecutionResult) -> ValidationResult:
    assert isinstance(res.tree, ast.Module)
    classes = {c.name: c for c in _find_classes(res.tree)}
    if "Student" not in classes or "Leaderboard" not in classes:
        return _fail("l3h17", res, "Define both class Student and class Leaderboard.")
    lb_ast = ast.Module(body=[classes["Leaderboard"]], type_ignores=[])
    if _has_call(lb_ast, "max") or _has_call(lb_ast, "sorted"):
        return _fail("l3h17", res, "Do not call max() or sorted() in Leaderboard.")
    if res.stdout.strip() != "Cobe":
        return _fail("l3h17", res, 'Print top_name() -> "Cobe".')

    def _run(ns: dict[str, Any]) -> str:
        lb = ns["Leaderboard"]()
        lb.add(ns["Student"]("One", [50, 60]))
        lb.add(ns["Student"]("Two", [90, 90]))
        lb.add(ns["Student"]("Three", [80, 70]))
        return lb.top_name()

    p = _probe(code, _run)
    if not p.ok or p.return_value != "Two":
        return _fail("l3h17", res, "Leaderboard.top_name() must pick the Student with highest average().")

    return _pass("l3h17", res, "OOP Leaderboard verified!")


def _validate_l3h18(code: str, res: ExecutionResult) -> ValidationResult:
    assert isinstance(res.tree, ast.Module)
    classes = {c.name for c in _find_classes(res.tree)}
    if "Coin" not in classes or "Player" not in classes:
        return _fail("l3h18", res, "Define both class Coin and class Player.")
    if _extract_ints(res.stdout) != [30]:
        return _fail("l3h18", res, "Print score == 30.")

    def _run(ns: dict[str, Any]) -> tuple[int, bool, bool]:
        pl = ns["Player"](100, 100, 30)
        c1 = ns["Coin"](110, 120, 15)
        c2 = ns["Coin"](200, 100, 50)
        pl.collect_all([c1, c2])
        pl.collect_all([c1, c2])
        return pl.score, c1.collected, c2.collected

    p = _probe(code, _run)
    if not p.ok or p.return_value != (15, True, False):
        return _fail("l3h18", res, "collect_all must collect uncollected coins in range once and add coin.value.")

    return _pass("l3h18", res, "Multi-coin sweep verified!", coins=30)


def _validate_l3h19(code: str, res: ExecutionResult) -> ValidationResult:
    assert isinstance(res.tree, ast.Module)
    classes = {c.name for c in _find_classes(res.tree)}
    if "Wallet" not in classes or "ShopApp" not in classes:
        return _fail("l3h19", res, "Define both class Wallet and class ShopApp.")
    if res.stdout.strip() != "OK":
        return _fail("l3h19", res, 'Print app.buy("bread") -> "OK".')

    def _run(ns: dict[str, Any]) -> tuple[str, str, str, int]:
        w = ns["Wallet"](10000)
        s = ns["ShopApp"](w, {"bread": [4000, 1], "milk": [5000, 0]})
        return s.buy("bread"), s.buy("bread"), s.buy("milk"), w.coins

    p = _probe(code, _run)
    if not p.ok or p.return_value != ("OK", "Fail", "Fail", 6000):
        return _fail("l3h19", res, "ShopApp.buy must check stock > 0, pay via wallet, and decrement stock.")

    return _pass(
        "l3h19",
        res,
        "ShopApp stock & wallet verified!",
        coins=6000,
        item_icon="bread",
        bought_count=1,
        world_patch={"canteen_bread_stock": 2, "carrying_item": "melon_bread", "coins": 6000},
    )


def _validate_l3h20(code: str, res: ExecutionResult) -> ValidationResult:
    assert isinstance(res.tree, ast.Module)
    classes = {c.name for c in _find_classes(res.tree)}
    if "ArenaGame" not in classes:
        return _fail("l3h20", res, "Define class ArenaGame.")
    if _extract_ints(res.stdout) != [10]:
        return _fail("l3h20", res, "Click (200, 110) twice and print score 10.")

    def _run(ns: dict[str, Any]) -> tuple[int, int, int, int, int]:
        g = ns["ArenaGame"](10, 10)
        g.move_player(-50, 500)
        s1 = g.on_click(200, 110)
        s2 = g.on_click(200, 110)
        s3 = g.on_click(320, 140)
        return g.px, g.py, s1, s2, s3

    p = _probe(code, _run)
    if not p.ok or p.return_value != (0, 230, 10, 10, 20):
        return _fail("l3h20", res, "ArenaGame must clamp move_player and prevent double-scoring on the same box.")

    return _pass(
        "l3h20",
        res,
        "Level 3 Hard Boss mastered!",
        world_patch={"finish_celebrated": True},
        oop_overlay={
            "rects": [
                {"x": 180, "y": 90, "w": 60, "h": 60, "label": "Box 1 (Cleared)", "color": "#22C55E"},
                {"x": 300, "y": 120, "w": 50, "h": 50, "label": "Box 2", "color": "#38BDF8"},
            ],
            "clicks": [{"x": 200, "y": 110, "hit": True, "label": "+10"}],
        },
    )


_LEVEL3_NORMAL_VALIDATORS: dict[str, Callable[[str, ExecutionResult], ValidationResult]] = {
    "l3n01": _validate_l3n01,
    "l3n02": _validate_l3n02,
    "l3n03": _validate_l3n03,
    "l3n04": _validate_l3n04,
    "l3n05": _validate_l3n05,
    "l3n06": _validate_l3n06,
    "l3n07": _validate_l3n07,
    "l3n08": _validate_l3n08,
    "l3n09": _validate_l3n09,
    "l3n10": _validate_l3n10,
    "l3n11": _validate_l3n11,
    "l3n12": _validate_l3n12,
    "l3n13": _validate_l3n13,
    "l3n14": _validate_l3n14,
    "l3n15": _validate_l3n15,
    "l3n16": _validate_l3n16,
    "l3n17": _validate_l3n17,
    "l3n18": _validate_l3n18,
    "l3n19": _validate_l3n19,
    "l3n20": _validate_l3n20,
}

_LEVEL3_HARD_VALIDATORS: dict[str, Callable[[str, ExecutionResult], ValidationResult]] = {
    "l3h01": _validate_l3h01,
    "l3h02": _validate_l3h02,
    "l3h03": _validate_l3h03,
    "l3h04": _validate_l3h04,
    "l3h05": _validate_l3h05,
    "l3h06": _validate_l3h06,
    "l3h07": _validate_l3h07,
    "l3h08": _validate_l3h08,
    "l3h09": _validate_l3h09,
    "l3h10": _validate_l3h10,
    "l3h11": _validate_l3h11,
    "l3h12": _validate_l3h12,
    "l3h13": _validate_l3h13,
    "l3h14": _validate_l3h14,
    "l3h15": _validate_l3h15,
    "l3h16": _validate_l3h16,
    "l3h17": _validate_l3h17,
    "l3h18": _validate_l3h18,
    "l3h19": _validate_l3h19,
    "l3h20": _validate_l3h20,
}


def validate_level3_submission(mode: str, quest_id: str, code: str) -> ValidationResult:
    """Validate a Level 3 (normal or hard) OOP/module submission."""
    table = _LEVEL3_HARD_VALIDATORS if mode == "hard" else _LEVEL3_NORMAL_VALIDATORS
    if quest_id not in table:
        raise KeyError(f"Unknown Level 3 {mode} quest id: {quest_id}")

    exec_res = execute_user_code(code, allowed_imports=LEVEL3_ALLOWED_IMPORTS)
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
