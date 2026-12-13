"""Pure-stdlib safe Python execution sandbox with AST security and loop guards."""

from __future__ import annotations

import ast
import builtins
import contextlib
import copy
import importlib
import io
import math
import random
import traceback
from dataclasses import dataclass, field
from typing import Any, Callable


class LoopLimitError(RuntimeError):
    """Raised when student code exceeds the maximum allowed loop iterations."""


class RecursionLimitError(RuntimeError):
    """Raised when student functions exceed the maximum allowed call depth."""


class SandboxSecurityError(ValueError):
    """Raised when student code attempts disallowed imports or unsafe builtins."""

    def __init__(self, message: str, lineno: int | None = None) -> None:
        super().__init__(message)
        self.lineno = lineno


FORBIDDEN_NAMES = {
    "eval",
    "exec",
    "open",
    "compile",
    "input",
    "__import__",
    "getattr",
    "setattr",
    "delattr",
    "globals",
    "locals",
    "vars",
    "dir",
    "breakpoint",
    "exit",
    "quit",
}

SAFE_DUNDERS = {"__init__", "__str__", "__repr__"}

SAFE_BUILTINS: dict[str, Any] = {
    "__build_class__": builtins.__build_class__,
    "object": object,
    "super": super,
    "isinstance": isinstance,
    "issubclass": issubclass,
    "print": print,
    "len": len,
    "sum": sum,
    "range": range,
    "int": int,
    "str": str,
    "float": float,
    "bool": bool,
    "list": list,
    "tuple": tuple,
    "set": set,
    "dict": dict,
    "min": min,
    "max": max,
    "abs": abs,
    "round": round,
    "enumerate": enumerate,
    "sorted": sorted,
    "type": type,
    "zip": zip,
    "any": any,
    "all": all,
    "True": True,
    "False": False,
    "None": None,
}


@dataclass
class ExecutionResult:
    """Structured output of executing student Python code inside the sandbox."""

    ok: bool
    stdout: str
    lines: list[str] = field(default_factory=list)
    namespace: dict[str, Any] = field(default_factory=dict)
    tree: ast.Module | None = None
    error_type: str | None = None
    error_message: str | None = None
    error_line: int | None = None
    loop_steps: int = 0
    return_value: Any = None


def _check_ast_safety(tree: ast.AST, allowed_imports: set[str] | None = None) -> None:
    """Reject disallowed imports, dunder accesses, and unsafe builtin calls."""
    for node in ast.walk(tree):
        lineno = getattr(node, "lineno", None)
        if isinstance(node, ast.Import):
            if allowed_imports is None:
                raise SandboxSecurityError(
                    "Imports and global statements are disabled in the PyQuest sandbox.",
                    lineno=lineno,
                )
            for alias in node.names:
                root_name = alias.name.split(".")[0]
                if root_name not in allowed_imports:
                    raise SandboxSecurityError(
                        f"Module '{alias.name}' is not allowed in the PyQuest sandbox.",
                        lineno=lineno,
                    )
        if isinstance(node, ast.ImportFrom):
            if allowed_imports is None:
                raise SandboxSecurityError(
                    "Imports and global statements are disabled in the PyQuest sandbox.",
                    lineno=lineno,
                )
            root_name = (node.module or "").split(".")[0]
            if node.level != 0 or root_name not in allowed_imports:
                raise SandboxSecurityError(
                    f"Module '{node.module}' is not allowed in the PyQuest sandbox.",
                    lineno=lineno,
                )
            if any(alias.name == "*" for alias in node.names):
                raise SandboxSecurityError(
                    "Wildcard imports (*) are not allowed. Import specific names instead.",
                    lineno=lineno,
                )
        if isinstance(node, (ast.Global, ast.Nonlocal)):
            raise SandboxSecurityError(
                "Imports and global statements are disabled in the PyQuest sandbox.",
                lineno=lineno,
            )
        if isinstance(node, (ast.AsyncFor, ast.AsyncWith, ast.With)):
            raise SandboxSecurityError(
                "That syntax is not used in this level. Stick to basic Python.",
                lineno=lineno,
            )
        if isinstance(node, ast.Name):
            if node.id.startswith("__") or node.id.startswith("_pq_") or node.id in FORBIDDEN_NAMES:
                raise SandboxSecurityError(
                    f"Name or function '{node.id}' is not allowed in the PyQuest sandbox.",
                    lineno=lineno,
                )
        if isinstance(node, ast.Attribute) and node.attr.startswith("__") and node.attr not in SAFE_DUNDERS:
            raise SandboxSecurityError(
                f"Internal attribute '{node.attr}' is not allowed in the PyQuest sandbox.",
                lineno=lineno,
            )


class _LoopGuardTransformer(ast.NodeTransformer):
    """Instrument loops with iteration ticks and functions with call-depth guards."""

    def _call_stmt(self, name: str) -> ast.Expr:
        return ast.Expr(
            value=ast.Call(
                func=ast.Name(id=name, ctx=ast.Load()),
                args=[],
                keywords=[],
            )
        )

    def visit_For(self, node: ast.For) -> ast.AST:
        self.generic_visit(node)
        node.body.insert(0, self._call_stmt("_pq_tick"))
        return node

    def visit_While(self, node: ast.While) -> ast.AST:
        self.generic_visit(node)
        node.body.insert(0, self._call_stmt("_pq_tick"))
        return node

    def visit_FunctionDef(self, node: ast.FunctionDef) -> ast.AST:
        self.generic_visit(node)
        enter_call = self._call_stmt("_pq_enter")
        exit_call = self._call_stmt("_pq_exit")
        guarded_try = ast.Try(
            body=node.body,
            handlers=[],
            orelse=[],
            finalbody=[exit_call],
        )
        node.body = [enter_call, guarded_try]
        return node


def _replace_first_list_literal(tree: ast.Module, replacement: list[Any]) -> ast.Module:
    """Replace the first top-level list assignment value for hidden test validation."""
    cloned = copy.deepcopy(tree)
    replacement_node = ast.parse(repr(replacement), mode="eval").body
    for stmt in cloned.body:
        if isinstance(stmt, ast.Assign) and isinstance(stmt.value, ast.List):
            stmt.value = replacement_node
            return cloned
    return cloned


def _is_literal_expr(node: ast.AST) -> bool:
    """Return True if node is a pure literal or container of literals."""
    if isinstance(node, ast.Constant):
        return True
    if isinstance(node, ast.UnaryOp) and isinstance(node.op, (ast.UAdd, ast.USub)):
        return isinstance(node.operand, ast.Constant)
    if isinstance(node, (ast.List, ast.Tuple, ast.Set)):
        return all(_is_literal_expr(elt) for elt in node.elts)
    if isinstance(node, ast.Dict):
        return all(
            k is not None and _is_literal_expr(k) and _is_literal_expr(v)
            for k, v in zip(node.keys, node.values)
        )
    return False


def _replace_top_literals(tree: ast.Module, replacements: list[Any]) -> ast.Module:
    """Replace sequential top-level literal assignments for hidden multi-case validation."""
    cloned = copy.deepcopy(tree)
    idx = 0
    for stmt in cloned.body:
        if idx >= len(replacements):
            break
        if isinstance(stmt, ast.Assign) and _is_literal_expr(stmt.value):
            stmt.value = ast.parse(repr(replacements[idx]), mode="eval").body
            idx += 1
    return cloned


def _friendly_runtime_error(exc: Exception) -> tuple[str, str]:
    """Translate Python runtime exceptions into clear beginner-friendly English hints."""
    if isinstance(exc, LoopLimitError):
        return (
            "LoopLimitError",
            "Your loop ran too many times without stopping! Check your while condition or counter update.",
        )
    if isinstance(exc, (RecursionLimitError, RecursionError)):
        return (
            "RecursionLimitError",
            "Your function called itself too many times! Check your function call or stopping condition.",
        )
    if isinstance(exc, NameError):
        return (
            "NameError",
            f"Unknown variable or function ({exc}). Check your spelling and letter case.",
        )
    if isinstance(exc, TypeError):
        return (
            "TypeError",
            f"Type mismatch during an operation ({exc}). For example, convert numbers with str() or use an f-string.",
        )
    if isinstance(exc, IndexError):
        return (
            "IndexError",
            "List or tuple index out of range! Remember that Python indexes start at 0.",
        )
    if isinstance(exc, KeyError):
        return (
            "KeyError",
            f"Dictionary key {exc} was not found. Double-check the spelling and quotes.",
        )
    if isinstance(exc, ZeroDivisionError):
        return ("ZeroDivisionError", "You cannot divide a number by 0.")
    if isinstance(exc, ValueError):
        return (
            "ValueError",
            f"That value did not match what was expected ({exc}). Check your data or .remove() item.",
        )
    return (type(exc).__name__, f"Something went wrong while running your code: {exc}")


def _make_safe_importer(allowed_imports: set[str]) -> Callable[..., Any]:
    """Return a restricted __import__ implementation for whitelisted modules."""

    def _safe_import(
        name: str,
        globals_: Any = None,
        locals_: Any = None,
        fromlist: tuple[str, ...] = (),
        level: int = 0,
    ) -> Any:
        root_name = name.split(".")[0]
        if level != 0 or root_name not in allowed_imports:
            raise ImportError(f"Module '{name}' is not allowed in the PyQuest sandbox.")
        if root_name == "math":
            return math
        if root_name == "random":
            return random
        if root_name == "itertools":
            return importlib.import_module("itertools")
        if root_name == "numpy":
            return importlib.import_module("numpy")
        if root_name == "cv2":
            return importlib.import_module("games.pyquest.src.cv2_sim")
        if root_name == "mediapipe":
            return importlib.import_module("games.pyquest.src.mediapipe_sim")
        if root_name == "ai_vision":
            return importlib.import_module("games.pyquest.src.ai_vision")
        if root_name == "pyquest_ui":
            return importlib.import_module("games.pyquest.src.pyquest_ui")
        raise ImportError(f"Module '{name}' is not available.")

    return _safe_import


def _build_guarded_env(
    max_steps: int,
    max_depth: int,
    allowed_imports: set[str] | None = None,
) -> tuple[dict[str, Any], dict[str, int]]:
    counters = {"steps": 0, "depth": 0}

    def _tick() -> None:
        counters["steps"] += 1
        if counters["steps"] > max_steps:
            raise LoopLimitError(f"Exceeded max loop steps ({max_steps})")

    def _enter() -> None:
        counters["depth"] += 1
        if counters["depth"] > max_depth:
            raise RecursionLimitError(f"Exceeded max call depth ({max_depth})")

    def _exit() -> None:
        counters["depth"] = max(0, counters["depth"] - 1)

    builtins_dict = dict(SAFE_BUILTINS)
    if allowed_imports is not None:
        builtins_dict["__import__"] = _make_safe_importer(allowed_imports)

    env: dict[str, Any] = {
        "__builtins__": builtins_dict,
        "__name__": "__main__",
        "_pq_tick": _tick,
        "_pq_enter": _enter,
        "_pq_exit": _exit,
    }
    return env, counters


def execute_user_code(
    code: str,
    max_steps: int = 500,
    replace_first_list: list[Any] | None = None,
    replace_top_literals: list[Any] | None = None,
    max_depth: int = 64,
    allowed_imports: set[str] | None = None,
    random_seed: int | None = None,
) -> ExecutionResult:
    """Parse, validate AST safety, instrument loops, and run code in a restricted env."""
    if not isinstance(code, str) or not code.strip():
        return ExecutionResult(
            ok=False,
            stdout="",
            error_type="EmptyCodeError",
            error_message="Your code editor is empty. Write some Python code first, then click Run Code.",
        )

    try:
        original_tree = ast.parse(code, filename="<student_code>")
    except SyntaxError as exc:
        line_no = exc.lineno or 1
        return ExecutionResult(
            ok=False,
            stdout="",
            error_type="SyntaxError",
            error_message=(
                f"Syntax error on line {line_no} ({exc.msg}). "
                "Check your quotes, parentheses, or colons (:)."
            ),
            error_line=line_no,
        )

    try:
        _check_ast_safety(original_tree, allowed_imports=allowed_imports)
    except SandboxSecurityError as exc:
        return ExecutionResult(
            ok=False,
            stdout="",
            tree=original_tree,
            error_type="SecurityError",
            error_message=str(exc),
            error_line=exc.lineno,
        )

    if replace_top_literals is not None:
        exec_tree = _replace_top_literals(original_tree, replace_top_literals)
    elif replace_first_list is not None:
        exec_tree = _replace_first_list_literal(original_tree, replace_first_list)
    else:
        exec_tree = copy.deepcopy(original_tree)
    exec_tree = _LoopGuardTransformer().visit(exec_tree)
    ast.fix_missing_locations(exec_tree)

    exec_env, counters = _build_guarded_env(
        max_steps=max_steps,
        max_depth=max_depth,
        allowed_imports=allowed_imports,
    )
    buf = io.StringIO()

    try:
        compiled = compile(exec_tree, "<student_code>", "exec")
        if random_seed is not None:
            random.seed(random_seed)
        with contextlib.redirect_stdout(buf):
            exec(compiled, exec_env, exec_env)
    except Exception as exc:  # noqa: BLE001 - intentional sandbox boundary
        err_type, err_msg = _friendly_runtime_error(exc)
        err_line = next(
            (frame.lineno for frame in reversed(traceback.extract_tb(exc.__traceback__)) if frame.filename == "<student_code>"),
            None,
        )
        stdout_text = buf.getvalue()
        return ExecutionResult(
            ok=False,
            stdout=stdout_text,
            lines=[line for line in stdout_text.splitlines() if line.strip()],
            tree=original_tree,
            error_type=err_type,
            error_message=err_msg,
            error_line=err_line,
            loop_steps=counters["steps"],
        )

    user_ns = {
        k: v
        for k, v in exec_env.items()
        if not k.startswith("__") and not k.startswith("_pq_")
    }
    stdout_text = buf.getvalue()
    return ExecutionResult(
        ok=True,
        stdout=stdout_text,
        lines=[line for line in stdout_text.splitlines() if line.strip()],
        namespace=user_ns,
        tree=original_tree,
        loop_steps=counters["steps"],
    )


def call_user_function(
    code: str,
    func_name: str,
    args: tuple[Any, ...] = (),
    kwargs: dict[str, Any] | None = None,
    max_steps: int = 500,
    max_depth: int = 64,
) -> ExecutionResult:
    """Execute top-level def(s) in isolation and invoke func_name(*args, **kwargs)."""
    try:
        original_tree = ast.parse(code, filename="<student_code>")
        _check_ast_safety(original_tree)
    except (SyntaxError, SandboxSecurityError) as exc:
        line_no = getattr(exc, "lineno", None)
        return ExecutionResult(
            ok=False,
            stdout="",
            error_type=type(exc).__name__,
            error_message=str(exc),
            error_line=line_no,
        )

    func_defs = [stmt for stmt in original_tree.body if isinstance(stmt, ast.FunctionDef)]
    isolated_module = ast.Module(body=copy.deepcopy(func_defs), type_ignores=[])
    guarded_tree = _LoopGuardTransformer().visit(isolated_module)
    ast.fix_missing_locations(guarded_tree)

    exec_env, counters = _build_guarded_env(max_steps=max_steps, max_depth=max_depth)
    buf = io.StringIO()
    try:
        compiled = compile(guarded_tree, "<student_code>", "exec")
        with contextlib.redirect_stdout(buf):
            exec(compiled, exec_env, exec_env)
            target_fn = exec_env.get(func_name)
            if not callable(target_fn):
                raise NameError(f"Function '{func_name}' was not found.")
            ret = target_fn(*args, **(kwargs or {}))
    except Exception as exc:  # noqa: BLE001 - intentional sandbox boundary
        err_type, err_msg = _friendly_runtime_error(exc)
        err_line = next(
            (frame.lineno for frame in reversed(traceback.extract_tb(exc.__traceback__)) if frame.filename == "<student_code>"),
            None,
        )
        stdout_text = buf.getvalue()
        return ExecutionResult(
            ok=False,
            stdout=stdout_text,
            lines=[line for line in stdout_text.splitlines() if line.strip()],
            tree=original_tree,
            error_type=err_type,
            error_message=err_msg,
            error_line=err_line,
            loop_steps=counters["steps"],
        )

    stdout_text = buf.getvalue()
    return ExecutionResult(
        ok=True,
        stdout=stdout_text,
        lines=[line for line in stdout_text.splitlines() if line.strip()],
        namespace={k: v for k, v in exec_env.items() if not k.startswith("__") and not k.startswith("_pq_")},
        tree=original_tree,
        loop_steps=counters["steps"],
        return_value=ret,
    )


def run_oop_probe(
    code: str,
    probe_fn: Callable[[dict[str, Any]], Any],
    allowed_imports: set[str] | None = None,
    random_seed: int | None = None,
    max_steps: int = 500,
    max_depth: int = 64,
) -> ExecutionResult:
    """Execute student imports/classes/functions in isolation and run probe_fn(namespace)."""
    try:
        original_tree = ast.parse(code, filename="<student_code>")
        _check_ast_safety(original_tree, allowed_imports=allowed_imports)
    except (SyntaxError, SandboxSecurityError) as exc:
        line_no = getattr(exc, "lineno", None)
        return ExecutionResult(
            ok=False,
            stdout="",
            error_type=type(exc).__name__,
            error_message=str(exc),
            error_line=line_no,
        )

    defs_only = [
        stmt
        for stmt in original_tree.body
        if isinstance(stmt, (ast.Import, ast.ImportFrom, ast.FunctionDef, ast.ClassDef))
    ]
    isolated_module = ast.Module(body=copy.deepcopy(defs_only), type_ignores=[])
    guarded_tree = _LoopGuardTransformer().visit(isolated_module)
    ast.fix_missing_locations(guarded_tree)

    exec_env, counters = _build_guarded_env(
        max_steps=max_steps,
        max_depth=max_depth,
        allowed_imports=allowed_imports,
    )
    buf = io.StringIO()
    try:
        compiled = compile(guarded_tree, "<student_code>", "exec")
        if random_seed is not None:
            random.seed(random_seed)
        with contextlib.redirect_stdout(buf):
            exec(compiled, exec_env, exec_env)
            user_ns = {k: v for k, v in exec_env.items() if not k.startswith("__")}
            ret = probe_fn(user_ns)
    except Exception as exc:  # noqa: BLE001 - intentional sandbox boundary
        err_type, err_msg = _friendly_runtime_error(exc)
        err_line = next(
            (frame.lineno for frame in reversed(traceback.extract_tb(exc.__traceback__)) if frame.filename == "<student_code>"),
            None,
        )
        stdout_text = buf.getvalue()
        return ExecutionResult(
            ok=False,
            stdout=stdout_text,
            lines=[line for line in stdout_text.splitlines() if line.strip()],
            tree=original_tree,
            error_type=err_type,
            error_message=err_msg,
            error_line=err_line,
            loop_steps=counters["steps"],
        )

    stdout_text = buf.getvalue()
    return ExecutionResult(
        ok=True,
        stdout=stdout_text,
        lines=[line for line in stdout_text.splitlines() if line.strip()],
        namespace={k: v for k, v in exec_env.items() if not k.startswith("__") and not k.startswith("_pq_")},
        tree=original_tree,
        loop_steps=counters["steps"],
        return_value=ret,
    )
