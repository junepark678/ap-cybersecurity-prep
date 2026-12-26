"""Solving helpers for the differential equation skills of unit 7: they try a printed function in
a printed equation. No draw uses them."""

from __future__ import annotations

from collections.abc import Callable

import mpmath

from apcy.trainer import mathread

TOLERANCE = mpmath.mpf("1e-9")


def function_of(tex: str, **constants) -> Callable:
    """``y = ...`` as a function of x, with its other letters fixed."""
    head, _, body = tex.partition(" = ")
    expr = mathread.read_expr(body or head)

    def y(x):
        given = {"x": x, **constants}
        values = {name: given[name] for name in expr.variables}
        return expr(**values)

    return y


def rate_of(tex: str) -> Callable:
    """The right side of ``\\frac{dy}{dx} = ...`` as a function of x and y."""
    expr = mathread.read_ode(tex)

    def rate(x, y):
        values = {name: {"x": x, "y": y}[name] for name in expr.variables}
        return expr(**values) if values else expr()

    return rate


def solves(y: Callable, rate: Callable, points) -> bool:
    """Whether y' = rate(x, y) at every point where y is defined; three points at least."""
    seen = 0
    with mpmath.workdps(30):
        for point in points:
            try:
                value = y(point)
                slope = mathread.derivative(y, point)
                target = rate(point, value)
            except (mathread.ReadError, ZeroDivisionError, ValueError):
                continue
            if abs(slope - target) > TOLERANCE * max(1, abs(target)):
                return False
            seen += 1
    if seen < 3:
        raise ValueError("too few points to try the function at")
    return True


def near(start) -> list:
    """Points close to where the initial value stands, on both sides."""
    return [mpmath.mpf(start) + mpmath.mpf(n) / 97 for n in (-7, -3, -1, 1, 2, 5, 9)]
