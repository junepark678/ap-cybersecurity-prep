r"""What the solvers and machine checks of the unit 3 and unit 9 modules share.

Nothing here writes a question, and the draws use nothing from here.
"""

from __future__ import annotations

import re
from collections.abc import Callable

import mpmath

from apcy.trainer import mathread


def texts(q) -> list[str]:
    """The text or formula of each stem block; a table as its cells."""
    found = []
    for block in q.stem:
        if block["type"] == "table":
            found.append(" | ".join(str(c) for row in block["rows"] for c in row))
        else:
            found.append(block.get("text") or block.get("tex") or block.get("alt") or "")
    return found


def fit(pattern: str, text: str) -> re.Match:
    """``fullmatch``, or a refusal: nothing is read that is not known."""
    found = re.fullmatch(pattern, text)
    if found is None:
        raise ValueError(f"a sentence this does not know: {text!r}")
    return found


def when_asked(patterns: list[str], check: Callable) -> Callable:
    """``check``, refused unless every stem block fits its pattern. A pattern leaves open only
    what the check reads."""

    def read(q):
        found = texts(q)
        if len(found) != len(patterns):
            raise ValueError("another question: the blocks differ")
        for pattern, text in zip(patterns, found):
            fit(pattern, text)
        return check(q)

    return read


def options(q) -> list[tuple]:
    """``(id, blocks)`` of a printed question or of a hand-written one."""
    return list(q.options.items() if isinstance(q.options, dict) else q.options)


def formula(content) -> str:
    """The one formula of an option."""
    (block,) = content
    if "tex" in block:
        return block["tex"]
    return fit(r"\\\((.*)\\\)", block["text"])[1]


def said(content) -> str:
    (block,) = content
    return block.get("text") or block.get("tex")


def number(tex: str) -> mpmath.mpf:
    return mathread.read_expr(tex)()


def near(a, b, tolerance: str = "1e-12") -> bool:
    return abs(a - b) <= mpmath.mpf(tolerance) * max(1, abs(a), abs(b))


def one(found: list):
    if len(found) != 1:
        raise ValueError(f"{len(found)} answers: {found}")
    return found[0]


def function(tex: str, var: str = "x", **fixed) -> Callable:
    """A printed formula as a function of one variable."""
    expr = mathread.read_expr(tex)
    stray = set(expr.variables) - {var} - set(fixed)
    if stray:
        raise ValueError(f"unknown letters {stray} in {tex!r}")

    def at(value):
        given = {var: value, **fixed}
        return expr(**{n: given[n] for n in expr.variables})

    return at


def agrees(option: Callable, truth: Callable, points) -> bool:
    """Whether two functions take the same values at three points or more where both are
    defined."""
    judged = 0
    for point in points:
        point = mpmath.mpf(str(point))
        try:
            first, second = truth(point), option(point)
        except (mathread.ReadError, ZeroDivisionError, ValueError):
            continue
        judged += 1
        if not near(first, second, "1e-9"):
            return False
    if judged < 3:
        raise ValueError("too few points to judge")
    return True


def slope_of(function_: Callable, order: int = 1) -> Callable:
    """The numeric derivative as a function."""
    return lambda x: mathread.derivative(function_, x, order)


def vector(tex: str) -> tuple[str, str]:
    """The two printed components of a vector."""
    found = fit(r"\\left\\langle (.*) \\right\\rangle", tex)[1]
    depth = 0
    for i, char in enumerate(found):
        depth += {"{": 1, "(": 1, "}": -1, ")": -1}.get(char, 0)
        if char == "," and depth == 0:
            return found[:i].strip(), found[i + 1 :].strip()
    raise ValueError(f"not a vector: {tex!r}")


def rational(value) -> object:
    """A numeric result rounded for comparison with a typed key."""
    return mpmath.mpf(mpmath.nstr(value, 20))
