r"""What the machine checks of the deepened unit 9 and unit 10 strands share.

Each check holds a pattern for every stem block: it leaves open only the numbers that the check
reads, so another wording is refused. A table is read cell by cell, a figure by its description.
Nothing here writes a question, and no template uses it.
"""

from __future__ import annotations

import re
from collections.abc import Callable
from fractions import Fraction

import mpmath

from apcy.trainer import mathread

NUMBER = r"(-?\d+(?:\.\d+)?)"


def _text(block: dict) -> str:
    if block["type"] == "table":
        cells = [*block["columns"], *(cell for row in block["rows"] for cell in row)]
        return " | ".join(str(cell) for cell in cells)
    if block["type"] == "figure":
        return f"{block['long_description']} {block['alt']}"
    return block.get("text") or block.get("tex") or ""


def _exact(value):
    """A computed number as the fraction it stands for."""
    if isinstance(value, int | Fraction | str):
        return value
    return Fraction(float(value)).limit_denominator(10**6)


def asked(patterns: list[str], solve: Callable) -> Callable:
    """``solve(numbers, q)``, refused unless every stem block fits its pattern."""

    def check(q):
        if len(q.stem) != len(patterns):
            raise ValueError("another question: the blocks differ")
        numbers: list[mpmath.mpf] = []
        for pattern, block in zip(patterns, q.stem, strict=True):
            found = re.fullmatch(pattern, _text(block))
            if found is None:
                raise ValueError(f"a sentence this does not know: {_text(block)!r}")
            numbers += [mpmath.mpf(group) for group in found.groups()]
        return _exact(solve(numbers, q))

    return check


def option(q, value) -> str:
    """The one option whose formula has this value."""
    found = []
    for key, content in q.options.items():
        (block,) = content
        tex = block.get("tex") or re.fullmatch(r"\\\((.*)\\\)", block["text"])[1]
        if abs(mathread.read_expr(tex)() - value) < mpmath.mpf("1e-9"):
            found.append(key)
    if len(found) != 1:
        raise ValueError(f"{len(found)} options have the value {value}")
    return found[0]


def _mp(value) -> mpmath.mpf:
    """A number of the page or of a computation, at full precision."""
    if isinstance(value, Fraction):
        return mpmath.mpf(value.numerator) / value.denominator
    return mpmath.mpf(value)


def formula(content: list, **values) -> mpmath.mpf:
    """The value of the one formula of an option."""
    (block,) = content
    return mathread.read_expr(block["tex"])(**values)


def root(f: Callable, low, high) -> mpmath.mpf:
    """The zero of ``f`` between two points where its sign differs."""
    low, high = _mp(low), _mp(high)
    start = f(low)
    if start * f(high) > 0:
        raise ValueError("no sign change")
    for _ in range(90):
        middle = (low + high) / 2
        if start * f(middle) > 0:
            low = middle
        else:
            high = middle
    return (low + high) / 2


def quad(f: Callable, *points) -> mpmath.mpf:
    return mpmath.quad(f, [_mp(p) for p in points])


def diff(f: Callable, at, order: int = 1) -> mpmath.mpf:
    return mpmath.diff(f, _mp(at), order)
