"""Numeric reader for the deliberately small TeX language printed by templates."""

from __future__ import annotations

import re
from collections.abc import Callable

import mpmath

_TOKEN = re.compile(r"\s*(?:(\d+(?:\.\d*)?)|([A-Za-z]+)|([+*/^()-]))")


def _tokens(source: str) -> list[str]:
    source = source.strip().replace(r"\cdot", "*").replace(r"\times", "*")
    tokens = []
    pos = 0
    while pos < len(source):
        match = _TOKEN.match(source, pos)
        if not match:
            raise ValueError(f"unsupported TeX at column {pos + 1}: {source[pos : pos + 16]!r}")
        tokens.append(next(group for group in match.groups() if group is not None))
        pos = match.end()
    return tokens


class _Parser:
    def __init__(self, tokens: list[str]):
        self.tokens, self.pos = tokens, 0

    def take(self, expected: str | None = None) -> str:
        if self.pos >= len(self.tokens):
            raise ValueError("unexpected end of expression")
        token = self.tokens[self.pos]
        if expected is not None and token != expected:
            raise ValueError(f"expected {expected!r}, found {token!r}")
        self.pos += 1
        return token

    def expr(self) -> Callable[[mpmath.mpf], mpmath.mpf]:
        left = self.term()
        while self.pos < len(self.tokens) and self.tokens[self.pos] in ("+", "-"):
            op = self.take()
            right = self.term()
            old = left

            def combined(x, old=old, right=right, op=op):
                return old(x) + right(x) if op == "+" else old(x) - right(x)

            left = combined
        return left

    def term(self) -> Callable[[mpmath.mpf], mpmath.mpf]:
        left = self.power()
        while self.pos < len(self.tokens) and self.tokens[self.pos] in ("*", "/"):
            op = self.take()
            right = self.power()
            old = left

            def combined(x, old=old, right=right, op=op):
                return old(x) * right(x) if op == "*" else old(x) / right(x)

            left = combined
        return left

    def power(self) -> Callable[[mpmath.mpf], mpmath.mpf]:
        if self.pos < len(self.tokens) and self.tokens[self.pos] in ("+", "-"):
            sign = -1 if self.take() == "-" else 1
            inner = self.power()
            return lambda x: sign * inner(x)
        if self.pos < len(self.tokens) and self.tokens[self.pos] == "(":
            self.take("(")
            value = self.expr()
            self.take(")")
        elif self.pos < len(self.tokens) and self.tokens[self.pos].isdigit():
            number = mpmath.mpf(self.take())

            def value(x, number=number):
                return number
        elif self.pos < len(self.tokens) and self.tokens[self.pos] == "x":
            self.take("x")

            def value(x):
                return x
        else:
            raise ValueError("expected number, x, or parenthesized expression")
        if self.pos < len(self.tokens) and self.tokens[self.pos] == "^":
            self.take("^")
            exponent = self.power()(mpmath.mpf(0))
            if exponent != mpmath.floor(exponent):
                raise ValueError("only integer powers are supported")
            old = value

            def powered(x, old=old, exponent=int(exponent)):
                return old(x) ** exponent

            value = powered
        return value


def read_expr(tex: str) -> Callable[[mpmath.mpf], mpmath.mpf]:
    tokens = _tokens(tex)
    if not tokens:
        raise ValueError("empty expression")
    parser = _Parser(tokens)
    result = parser.expr()
    if parser.pos != len(tokens):
        raise ValueError(f"unsupported token {tokens[parser.pos]!r}")
    return result


def derivative(tex: str, x: float) -> mpmath.mpf:
    fn = read_expr(tex)
    return mpmath.diff(fn, x)


def integral(tex: str, a: float, b: float) -> mpmath.mpf:
    return mpmath.quad(read_expr(tex), [a, b])


def partial_sum(tex: str, start: int, end: int) -> mpmath.mpf:
    fn = read_expr(tex)
    return mpmath.fsum(fn(mpmath.mpf(n)) for n in range(start, end + 1))


def limit(tex: str, x: float, point: float) -> mpmath.mpf:
    return mpmath.limit(read_expr(tex), point)


def root(value: float, degree: int = 2) -> mpmath.mpf:
    if degree < 1 or (value < 0 and degree % 2 == 0):
        raise ValueError("root is not real for these inputs")
    return mpmath.sign(value) * mpmath.root(abs(value), degree)


def roots(tex: str, guesses: list[float]) -> list[mpmath.mpf]:
    fn = read_expr(tex)
    found = []
    for guess in guesses:
        try:
            candidate = mpmath.findroot(fn, guess)
        except (ValueError, ZeroDivisionError):
            continue
        if abs(fn(candidate)) <= mpmath.mpf("1e-20") and all(
            abs(candidate - existing) > mpmath.mpf("1e-20") for existing in found
        ):
            found.append(candidate)
    return sorted(found)
