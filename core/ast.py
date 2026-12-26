from __future__ import annotations

import math
from dataclasses import dataclass
from typing import Dict, List, Union


@dataclass(frozen=True)
class Const:
    value: float


@dataclass(frozen=True)
class Var:
    name: str


@dataclass(frozen=True)
class Unary:
    op: str
    child: "Expr"


@dataclass(frozen=True)
class Binary:
    op: str
    left: "Expr"
    right: "Expr"


@dataclass(frozen=True)
class Call:
    func: str
    arg: "Expr"


Expr = Union[Const, Var, Unary, Binary, Call]


def eval_expr(expr: Expr, env: Dict[str, float]) -> float:
    if isinstance(expr, Const):
        return expr.value
    if isinstance(expr, Var):
        if expr.name not in env:
            raise KeyError(f"Missing variable: {expr.name}")
        return env[expr.name]
    if isinstance(expr, Unary):
        v = eval_expr(expr.child, env)
        if expr.op == "-":
            return -v
        if expr.op == "+":
            return v
        raise ValueError(f"Unknown unary op: {expr.op}")
    if isinstance(expr, Binary):
        a = eval_expr(expr.left, env)
        b = eval_expr(expr.right, env)
        if expr.op == "+":
            return a + b
        if expr.op == "-":
            return a - b
        if expr.op == "*":
            return a * b
        if expr.op == "/":
            return a / b
        if expr.op == "^":
            return a**b
        raise ValueError(f"Unknown binary op: {expr.op}")
    if isinstance(expr, Call):
        v = eval_expr(expr.arg, env)
        funcs = {
            "sin": math.sin,
            "cos": math.cos,
            "tan": math.tan,
            "exp": math.exp,
            "log": math.log,
            "sqrt": math.sqrt,
        }
        if expr.func not in funcs:
            raise ValueError(f"Unknown function: {expr.func}")
        return funcs[expr.func](v)
    raise TypeError(f"Unsupported Expr node: {type(expr)}")


def traverse(expr: Expr, order: str = "preorder") -> List[str]:
    if isinstance(expr, Const):
        return [f"{expr.value:g}"]
    if isinstance(expr, Var):
        return [expr.name]
    if isinstance(expr, Unary):
        child_t = traverse(expr.child, order)
        node_t = [f"u{expr.op}"]
        if order == "postorder":
            return child_t + node_t
        return node_t + child_t
    if isinstance(expr, Binary):
        l_t = traverse(expr.left, order)
        r_t = traverse(expr.right, order)
        node_t = [expr.op]
        if order == "preorder":
            return node_t + l_t + r_t
        if order == "inorder":
            return l_t + node_t + r_t
        if order == "postorder":
            return l_t + r_t + node_t
        raise ValueError(f"Unknown traversal order: {order}")
    if isinstance(expr, Call):
        arg_t = traverse(expr.arg, order)
        node_t = [expr.func]
        if order == "postorder":
            return arg_t + node_t
        return node_t + arg_t
    raise TypeError(f"Unsupported Expr node: {type(expr)}")


def diff_expr(expr: Expr, var: str = "x") -> Expr:
    if isinstance(expr, Const):
        return Const(0.0)
    if isinstance(expr, Var):
        return Const(1.0 if expr.name == var else 0.0)
    if isinstance(expr, Unary):
        return Unary(expr.op, diff_expr(expr.child, var))
    if isinstance(expr, Binary):
        u, v = expr.left, expr.right
        du, dv = diff_expr(u, var), diff_expr(v, var)
        if expr.op == "+":
            return Binary("+", du, dv)
        if expr.op == "-":
            return Binary("-", du, dv)
        if expr.op == "*":
            return Binary("+", Binary("*", du, v), Binary("*", u, dv))
        if expr.op == "/":
            num = Binary("-", Binary("*", du, v), Binary("*", u, dv))
            return Binary("/", num, Binary("^", v, Const(2.0)))
        if expr.op == "^" and isinstance(v, Const):
            return Binary(
                "*",
                Binary("*", Const(v.value), Binary("^", u, Const(v.value - 1.0))),
                du,
            )
        raise ValueError(f"Unsupported differentiation rule for {expr.op}")
    if isinstance(expr, Call):
        du = diff_expr(expr.arg, var)
        if expr.func == "sin":
            return Binary("*", Call("cos", expr.arg), du)
        if expr.func == "cos":
            return Binary("*", Unary("-", Call("sin", expr.arg)), du)
        if expr.func == "exp":
            return Binary("*", Call("exp", expr.arg), du)
        if expr.func == "log":
            return Binary("/", du, expr.arg)
        raise ValueError(f"Unsupported derivative for function: {expr.func}")
    raise TypeError(f"Unsupported Expr node: {type(expr)}")

def iter_children(node):
    if node is None:
        return []
    if hasattr(node, "left") and hasattr(node, "right"):
        return [node.left, node.right]
    if hasattr(node, "arg"):
        return [node.arg]
    if hasattr(node, "args"):
        return list(node.args)
    return []