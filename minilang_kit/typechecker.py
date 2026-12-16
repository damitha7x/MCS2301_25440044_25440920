"""Type checker for MiniLang (Task 3).

Follows the attribute grammar: `env` is the inherited attribute
(variable name -> type) and the returned type is the synthesised attribute.
"""
from .ast_nodes import (
    BinOp, Bool, Call, FunDef, If, Let, Neg, Node, Not, Num, Var,
)
from .errors import TypeCheckError

INT, BOOL, FUN = "int", "bool", "int -> int"


def type_of(node: Node, env: dict[str, str]) -> str:
    if isinstance(node, Num):
        return INT
    if isinstance(node, Bool):
        return BOOL
    if isinstance(node, Var):
        if node.name not in env:
            raise TypeCheckError(f"undeclared variable '{node.name}'")
        return env[node.name]
    if isinstance(node, Neg):
        t = type_of(node.expr, env)
        if t != INT:
            raise TypeCheckError(f"unary '-' expects int, got {t}")
        return INT
    if isinstance(node, Not):
        t = type_of(node.expr, env)
        if t != BOOL:
            raise TypeCheckError(f"'not' expects bool, got {t}")
        return BOOL
    if isinstance(node, BinOp):
        lt = type_of(node.left, env)
        rt = type_of(node.right, env)
        if node.op in ("+", "-", "*", "/", "^"):
            if lt != INT or rt != INT:
                raise TypeCheckError(
                    f"operator '{node.op}' expects int operands, got {lt} and {rt}"
                )
            return INT
        if node.op in ("<", "<=", "=="):
            if lt != INT or rt != INT:
                raise TypeCheckError(
                    f"operator '{node.op}' expects int operands, got {lt} and {rt}"
                )
            return BOOL
        if node.op == "!=":
            if (lt, rt) not in ((INT, INT), (BOOL, BOOL)):
                raise TypeCheckError(
                    f"operator '!=' expects matching int or bool operands, got {lt} and {rt}"
                )
            return BOOL
        if node.op in ("and", "or"):
            if lt != BOOL or rt != BOOL:
                raise TypeCheckError(
                    f"operator '{node.op}' expects bool operands, got {lt} and {rt}"
                )
            return BOOL
        raise TypeCheckError(f"unknown operator '{node.op}'")
    if isinstance(node, Let):
        vt = type_of(node.value, env)
        return type_of(node.body, {**env, node.name: vt})
    if isinstance(node, If):
        ct = type_of(node.cond, env)
        if ct != BOOL:
            raise TypeCheckError(f"if condition must be bool, got {ct}")
        tt = type_of(node.then_branch, env)
        et = type_of(node.else_branch, env)
        if tt != et:
            raise TypeCheckError(
                f"if branches have different types: {tt} and {et}"
            )
        return tt
    if isinstance(node, FunDef):
        bt = type_of(node.body, {**env, node.param: INT})
        if bt != INT:
            raise TypeCheckError(
                f"function '{node.name}' body must return int, got {bt}"
            )
        return type_of(node.rest, {**env, node.name: FUN})
    if isinstance(node, Call):
        if node.name not in env:
            raise TypeCheckError(f"undeclared function '{node.name}'")
        if env[node.name] != FUN:
            raise TypeCheckError(f"'{node.name}' is not a function")
        at = type_of(node.arg, env)
        if at != INT:
            raise TypeCheckError(
                f"function '{node.name}' expects int argument, got {at}"
            )
        return INT
    raise TypeCheckError(f"unknown AST node: {type(node).__name__}")


def check(node: Node) -> str:
    return type_of(node, {})
