from __future__ import annotations

import ast
import types
from typing import Callable, Dict, Set, Union, cast

import numpy as np

from app.services.data_pipeline.types import Float, Function

_ALLOWED_PARAMS: Set[str] = {"t"}

_ALLOWED_FUNCS: Dict[str, Callable] = {
    # trig
    "sin": np.sin,
    "cos": np.cos,
    "tan": np.tan,
    "asin": np.arcsin,
    "acos": np.arccos,
    "atan": np.arctan,
    # hyperbolic
    "sinh": np.sinh,
    "cosh": np.cosh,
    "tanh": np.tanh,
    # exp/log
    "exp": np.exp,
    "log": np.log,
    "log10": np.log10,
    # roots and powers
    "sqrt": np.sqrt,
    "pow": np.power,
    # misc
    "fabs": np.fabs,
    "floor": np.floor,
    "ceil": np.ceil,
    # optional convenience
    "abs": np.abs,
    "min": np.minimum,
    "max": np.maximum,
}

_ALLOWED_CONSTS: Dict[str, Float] = {"pi": Float(np.pi), "e": Float(np.e)}

_ALLOWED_NODES: tuple[type[ast.AST], ...] = (
    ast.Expression,
    ast.BinOp,
    ast.UnaryOp,
    ast.Call,
    ast.Load,
    ast.Name,
    ast.Constant,
    ast.Add,
    ast.Sub,
    ast.Mult,
    ast.Div,
    ast.Pow,
    ast.USub,
    ast.UAdd,
)


def compile_safe_expr(expr: str) -> types.CodeType:
    """Compile a math expression that may reference only t, allowed funcs, and allowed consts."""
    try:
        tree = ast.parse(expr, mode="eval")
    except SyntaxError as e:
        raise ValueError(f"Invalid expression: {e}") from e

    for node in ast.walk(tree):
        if not isinstance(node, _ALLOWED_NODES):
            raise ValueError(f"Disallowed syntax: {type(node).__name__}")
        if isinstance(node, ast.Call):
            if (
                not isinstance(node.func, ast.Name)
                or node.func.id not in _ALLOWED_FUNCS
            ):
                name = ast.unparse(node.func) if hasattr(ast, "unparse") else "func"
                raise ValueError(f"Function not allowed: {name}")
        if isinstance(node, ast.Name):
            if (
                node.id not in _ALLOWED_PARAMS
                and node.id not in _ALLOWED_FUNCS
                and node.id not in _ALLOWED_CONSTS
            ):
                raise ValueError(f"Name not allowed: {node.id}")

    return compile(tree, filename="<expr>", mode="eval")


def make_numeric_f(codeobj: types.CodeType) -> Function:
    env: Dict[str, Union[Function, Float]] = {**_ALLOWED_FUNCS, **_ALLOWED_CONSTS}

    illegal = [n for n in codeobj.co_names if n not in env and n not in _ALLOWED_PARAMS]
    if illegal:
        raise ValueError(f"Unknown names in expression: {illegal}")

    globals_dict: Dict[str, object] = {"__builtins__": {}}
    locals_dict: Dict[str, object] = dict(env)

    def f(t: Float) -> Float:
        locals_dict["t"] = t
        return cast(Float, Float(eval(codeobj, globals_dict, locals_dict)))

    return f
