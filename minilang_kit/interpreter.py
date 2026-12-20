"""Interpreter for MiniLang (Task 4).

Supports both 'static' and 'dynamic' scoping.
Integer division rounds toward zero; negative exponent and division by zero
raise RuntimeErrorML.
"""
from dataclasses import dataclass

from .ast_nodes import (
    BinOp, Bool, Call, FunDef, If, Let, Neg, Node, Not, Num, Var,
)
from .errors import RuntimeErrorML


@dataclass
class Closure:
    param: str
    body: Node
    env: dict


def _type_name(value) -> str:
    if isinstance(value, bool):
        return "bool"
    return "function" if isinstance(value, Closure) else "int"


def _expect(value, wanted: str, what: str):
    """Return value if it has the wanted type, else raise a run-time error.

    The type checker follows static scoping, so under dynamic scoping a name
    can hold a value of another type when a function body runs. Python also
    treats True as 1, so without this check 1 + true would give 2.
    """
    actual = _type_name(value)
    if actual != wanted:
        raise RuntimeErrorML(f"{what} expects {wanted}, got {actual}")
    return value


def _div_toward_zero(a: int, b: int) -> int:
    if b == 0:
        raise RuntimeErrorML("division by zero")
    sign = -1 if (a < 0) ^ (b < 0) else 1
    return sign * (abs(a) // abs(b))


def evaluate(node: Node, env: dict, scope: str):
    if isinstance(node, Num):
        return node.value
    if isinstance(node, Bool):
        return node.value
    if isinstance(node, Var):
        if node.name not in env:
            raise RuntimeErrorML(f"undeclared variable '{node.name}'")
        return env[node.name]
    if isinstance(node, Neg):
        return -_expect(evaluate(node.expr, env, scope), "int", "unary '-'")
    if isinstance(node, Not):
        return not _expect(evaluate(node.expr, env, scope), "bool", "'not'")
    if isinstance(node, BinOp):
        lv = evaluate(node.left, env, scope)
        rv = evaluate(node.right, env, scope)
        what = f"operator '{node.op}'"
        if node.op in ("and", "or"):
            wanted = "bool"
        elif node.op == "!=" and isinstance(lv, bool):
            wanted = "bool"            # != also compares two booleans
        else:
            wanted = "int"
        _expect(lv, wanted, what)
        _expect(rv, wanted, what)
        if node.op == "+":
            return lv + rv
        if node.op == "-":
            return lv - rv
        if node.op == "*":
            return lv * rv
        if node.op == "/":
            return _div_toward_zero(lv, rv)
        if node.op == "^":
            if rv < 0:
                raise RuntimeErrorML("negative exponent")
            return lv ** rv
        if node.op == "<":
            return lv < rv
        if node.op == "<=":
            return lv <= rv
        if node.op == "==":
            return lv == rv
        if node.op == "!=":
            return lv != rv
        if node.op == "and":
            return lv and rv
        if node.op == "or":
            return lv or rv
        raise RuntimeErrorML(f"unknown operator '{node.op}'")
    if isinstance(node, Let):
        val = evaluate(node.value, env, scope)
        return evaluate(node.body, {**env, node.name: val}, scope)
    if isinstance(node, If):
        cond = _expect(evaluate(node.cond, env, scope), "bool", "if condition")
        branch = node.then_branch if cond else node.else_branch
        return evaluate(branch, env, scope)
    if isinstance(node, FunDef):
        closure = Closure(node.param, node.body, env)
        return evaluate(node.rest, {**env, node.name: closure}, scope)
    if isinstance(node, Call):
        if node.name not in env:
            raise RuntimeErrorML(f"undeclared function '{node.name}'")
        fn = env[node.name]
        if not isinstance(fn, Closure):
            raise RuntimeErrorML(f"'{node.name}' is not a function")
        arg_val = evaluate(node.arg, env, scope)
        base_env = fn.env if scope == "static" else env
        return evaluate(fn.body, {**base_env, fn.param: arg_val}, scope)
    raise RuntimeErrorML(f"unknown AST node: {type(node).__name__}")


def format_value(value) -> str:
    """Print values as required: 7, true or false."""
    if isinstance(value, Closure):
        return "<function>"
    if isinstance(value, bool):
        return "true" if value else "false"
    return str(value)
