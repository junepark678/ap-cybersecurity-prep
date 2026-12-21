"""Calculator expression strings of Calculus BC items: check them (ADR 0004) and evaluate them.

An active item records the exact text a student types into the calculator for each operation. This
module is the authoring-side check of that text. It reads the syntax of ADR 0004 section 2 that the
BC items use (numbers, `x`, `pi`, `e`, `+ - * / ^`, parentheses and the named calls) and its limits
(512 characters, 256 nodes, depth 32), and it evaluates the expression with the standard library so
that the figure generator and the machine checks can use the same string the student types.

It is not the calculator. Implicit multiplication is accepted by the real calculator and refused
here: BC items write `*` explicitly so that a string reads the same everywhere. A string this
module accepts is a string the calculator must accept; the converse is not claimed. Nothing here
differentiates, integrates or simplifies symbolically.
"""

from __future__ import annotations

import math
import re
from dataclasses import dataclass
from typing import Any

MAX_CHARS = 512
MAX_NODES = 256
MAX_DEPTH = 32
CONSTANTS = {"pi": math.pi, "e": math.e}
FUNCTIONS: dict[str, tuple[int, Any]] = {
    "sqrt": (1, math.sqrt),
    "abs": (1, abs),
    "exp": (1, math.exp),
    "ln": (1, math.log),
    "log": (1, math.log10),
    "sin": (1, math.sin),
    "cos": (1, math.cos),
    "tan": (1, math.tan),
    "asin": (1, math.asin),
    "acos": (1, math.acos),
    "atan": (1, math.atan),
}
TOKEN = re.compile(
    r"\s*(?:(?P<num>\d+(?:\.\d+)?(?:[eE][+-]?\d+)?|\.\d+)|(?P<name>[A-Za-z]+)|(?P<op>.))"
)


class ExprError(ValueError):
    """A string the calculator syntax of ADR 0004 does not allow (or that this checker refuses)."""


@dataclass(frozen=True)
class Node:
    kind: str  # num, var, const, neg, bin, call
    value: Any = None
    args: tuple[Node, ...] = ()


def _tokens(text: str) -> list[tuple[str, str]]:
    if len(text) > MAX_CHARS:
        raise ExprError(f"{len(text)} characters, limit {MAX_CHARS}")
    found: list[tuple[str, str]] = []
    at = 0
    while at < len(text):
        if not text[at:].strip():
            break
        match = TOKEN.match(text, at)
        assert match is not None
        at = match.end()
        for kind in ("num", "name", "op"):
            if match.group(kind) is not None:
                found.append((kind, match.group(kind)))
    return found


class _Parser:
    def __init__(self, text: str, variables: tuple[str, ...]) -> None:
        self.variables = variables
        self.tokens = _tokens(text)
        self.at = 0
        self.nodes = 0
        self.depth = 0

    def peek(self) -> tuple[str, str]:
        return self.tokens[self.at] if self.at < len(self.tokens) else ("end", "")

    def take(self) -> tuple[str, str]:
        token = self.peek()
        self.at += 1
        return token

    def node(self, kind: str, value: Any = None, args: tuple[Node, ...] = ()) -> Node:
        self.nodes += 1
        if self.nodes > MAX_NODES:
            raise ExprError(f"more than {MAX_NODES} syntax nodes")
        return Node(kind, value, args)

    def enter(self) -> None:
        self.depth += 1
        if self.depth > MAX_DEPTH:
            raise ExprError(f"nesting deeper than {MAX_DEPTH}")

    def expression(self) -> Node:
        self.enter()
        node = self.term()
        while self.peek() in (("op", "+"), ("op", "-")):
            op = self.take()[1]
            node = self.node("bin", op, (node, self.term()))
        self.depth -= 1
        return node

    def term(self) -> Node:
        node = self.unary()
        while self.peek() in (("op", "*"), ("op", "/")):
            op = self.take()[1]
            node = self.node("bin", op, (node, self.unary()))
        return node

    def unary(self) -> Node:
        if self.peek() in (("op", "-"), ("op", "+")):
            sign = self.take()[1]
            operand = self.unary()
            return self.node("neg", None, (operand,)) if sign == "-" else operand
        return self.power()

    def power(self) -> Node:
        base = self.atom()
        if self.peek() == ("op", "^"):
            self.take()
            self.enter()
            exponent = self.unary()  # right associative, and above a unary minus on the left
            self.depth -= 1
            return self.node("bin", "^", (base, exponent))
        return base

    def atom(self) -> Node:
        kind, text = self.take()
        if kind == "num":
            return self.node("num", float(text))
        if kind == "name":
            if text in self.variables:
                return self.node("var", text)
            if text in CONSTANTS:
                return self.node("const", text)
            if text in FUNCTIONS:
                if self.take() != ("op", "("):
                    raise ExprError(f"{text} needs parentheses")
                arguments = [self.expression()]
                if self.take() != ("op", ")"):
                    raise ExprError(f"{text}( is not closed")
                if FUNCTIONS[text][0] != len(arguments):
                    raise ExprError(f"{text} takes {FUNCTIONS[text][0]} argument(s)")
                return self.node("call", text, tuple(arguments))
            raise ExprError(f"unknown name {text!r}: use x, pi, e or a named function")
        if (kind, text) == ("op", "("):
            node = self.expression()
            if self.take() != ("op", ")"):
                raise ExprError("a parenthesis is not closed")
            return node
        if kind == "end":
            raise ExprError("the expression ends early")
        raise ExprError(f"unexpected {text!r}")


def parse(text: str, variables: tuple[str, ...] = ("x",)) -> Node:
    """The tree of one expression in `x`, or `ExprError` with the reason.

    The calculator has the variable `x` only. A figure spec for a slope field is not calculator
    input and may also use `y`: pass `variables=("x", "y")`.
    """
    if not isinstance(text, str) or not text.strip():
        raise ExprError("an empty expression")
    parser = _Parser(text, variables)
    node = parser.expression()
    kind, rest = parser.peek()
    if kind != "end":
        if kind == "num" or kind == "name" or rest == "(":
            raise ExprError(f"{rest!r}: write multiplication with * (no implicit products)")
        raise ExprError(f"unexpected {rest!r}")
    return node


def problems(text: str, variables: tuple[str, ...] = ("x",)) -> list[str]:
    """Why a string is not an allowed calculator expression; empty when it is."""
    try:
        parse(text, variables)
    except ExprError as error:
        return [str(error)]
    return []


def evaluate(node: Node, x: float, y: float = 0.0) -> float:
    if node.kind == "num":
        return node.value
    if node.kind == "var":
        return y if node.value == "y" else x
    if node.kind == "const":
        return CONSTANTS[node.value]
    if node.kind == "neg":
        return -evaluate(node.args[0], x, y)
    if node.kind == "call":
        return FUNCTIONS[node.value][1](evaluate(node.args[0], x, y))
    left, right = (evaluate(arg, x, y) for arg in node.args)
    if node.value == "+":
        return left + right
    if node.value == "-":
        return left - right
    if node.value == "*":
        return left * right
    if node.value == "/":
        return left / right
    return left**right


def compile_expr(text: str, variables: tuple[str, ...] = ("x",)):
    """A function for an allowed expression: `f(x)`, or `f(x, y)` when `y` is a variable."""
    tree = parse(text, variables)
    return lambda x, y=0.0: evaluate(tree, x, y)
