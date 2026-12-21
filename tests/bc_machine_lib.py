"""Numerical helpers for the Calculus BC machine checks, standard library only.

The checks recompute a key by two methods that share no code: an adaptive Gauss-Kronrod rule with
bisection, and Romberg (Simpson with Richardson extrapolation) with Newton's method. Nothing here
imports the item records or the ledger validator, so a mistake in either shows as a disagreement.
"""

from __future__ import annotations

import math
from collections.abc import Callable
from decimal import ROUND_DOWN, ROUND_HALF_UP, Decimal

Function = Callable[[float], float]

# Gauss-Kronrod 7-15 nodes (the abscissae are positive halves, the last is the centre) and weights.
_XGK = (
    0.991455371120812639206854697526329,
    0.949107912342758524526189684047851,
    0.864864423359769072789712788640926,
    0.741531185599394439863864773280788,
    0.586087235467691130294144838258730,
    0.405845151377397166906606412076961,
    0.207784955007898467600689403773245,
    0.000000000000000000000000000000000,
)
_WGK = (
    0.022935322010529224963732008058970,
    0.063092092629978553290700663189204,
    0.104790010322250183839876322541518,
    0.140653259715525918745189590510238,
    0.169004726639267902826583426598550,
    0.190350578064785409913256402421014,
    0.204432940075298892414161999234649,
    0.209482141084727828012999174891714,
)
_WG = (
    0.129484966168869693270611432679082,
    0.279705391489276667901467771423780,
    0.381830050505118944950369775488975,
    0.417959183673469387755102040816327,
)


def _gk15(f: Function, a: float, b: float) -> tuple[float, float]:
    """One 15-point Kronrod panel: the estimate and the gap to the embedded 7-point rule."""
    centre, half = (a + b) / 2, (b - a) / 2
    kronrod = _WGK[7] * f(centre)
    gauss = _WG[3] * f(centre)
    for i in range(7):
        offset = half * _XGK[i]
        pair = f(centre - offset) + f(centre + offset)
        kronrod += _WGK[i] * pair
        if i % 2 == 1:
            gauss += _WG[i // 2] * pair
    return kronrod * half, abs((kronrod - gauss) * half)


def gauss_kronrod(f: Function, a: float, b: float, tol: float = 1e-13, depth: int = 40) -> float:
    """Adaptive Gauss-Kronrod 7-15 integral of f over [a, b]."""
    value, error = _gk15(f, a, b)
    if error <= tol or depth == 0:
        return value
    mid = (a + b) / 2
    return gauss_kronrod(f, a, mid, tol / 2, depth - 1) + gauss_kronrod(
        f, mid, b, tol / 2, depth - 1
    )


def romberg(f: Function, a: float, b: float, levels: int = 14, tol: float = 1e-14) -> float:
    """Romberg integral: composite Simpson refined by Richardson extrapolation."""
    h = b - a
    table = [[h * (f(a) + f(b)) / 2]]
    for k in range(1, levels):
        h /= 2
        panels = 2 ** (k - 1)
        mids = sum(f(a + (2 * j - 1) * h) for j in range(1, panels + 1))
        row = [table[-1][0] / 2 + h * mids]
        for m in range(1, k + 1):
            row.append(row[m - 1] + (row[m - 1] - table[-1][m - 1]) / (4**m - 1))
        table.append(row)
        if k > 3 and abs(row[-1] - table[-2][-1]) < tol * max(1.0, abs(row[-1])):
            return row[-1]
    return table[-1][-1]


def bisect(f: Function, lo: float, hi: float, steps: int = 200) -> float:
    """A root of f in [lo, hi] by bisection; f must change sign on the interval."""
    flo = f(lo)
    if flo * f(hi) > 0:
        raise ValueError("no sign change on the interval")
    for _ in range(steps):
        mid = (lo + hi) / 2
        fmid = f(mid)
        if fmid == 0:
            return mid
        if (fmid < 0) == (flo < 0):
            lo, flo = mid, fmid
        else:
            hi = mid
    return (lo + hi) / 2


def newton(f: Function, df: Function, x: float, steps: int = 60) -> float:
    """Newton's method from the starting point x."""
    for _ in range(steps):
        step = f(x) / df(x)
        x -= step
        if abs(step) < 1e-15 * max(1.0, abs(x)):
            break
    return x


def derivative(f: Function, x: float, h: float = 1e-2) -> float:
    """Central difference with two Richardson steps (error of order h^6)."""

    def d(step: float) -> float:
        return (f(x + step) - f(x - step)) / (2 * step)

    r1 = (4 * d(h / 2) - d(h)) / 3
    r2 = (4 * d(h / 4) - d(h / 2)) / 3
    return (16 * r2 - r1) / 15


def reference_text(value: float, digits: int = 13) -> str:
    """A reference with `digits` significant digits, as the ledger writes it."""
    return f"{value:.{digits}g}"


def rounded_text(value: float) -> str:
    """The value rounded half away from zero to three decimals."""
    return str(Decimal(repr(value)).quantize(Decimal("0.001"), rounding=ROUND_HALF_UP))


def truncated_text(value: float) -> str:
    """The value cut toward zero at three decimals."""
    return str(Decimal(repr(value)).quantize(Decimal("0.001"), rounding=ROUND_DOWN))


def margin_distance(value: float) -> float:
    """Distance of 1000 x value from the nearest multiple of 0.5."""
    scaled = 1000 * value
    return abs(scaled - round(scaled * 2) / 2)


def rounds_stably(value: float, margin: float = 0.05) -> bool:
    """True when the fourth decimal cannot decide between two three-decimal answers."""
    return margin_distance(value) >= margin


def relative_gap(first: float, second: float) -> float:
    """The disagreement of two methods: relative to the value, absolute below one."""
    return abs(first - second) / max(1.0, abs(first))


def agreement_text(gap: float) -> str:
    return "0" if gap == 0 else f"{gap:.1e}"


def round_half(value: float, places: int = 3) -> float:
    """A float rounded half away from zero, for the premature-rounding check."""
    scale = 10**places
    return math.copysign(math.floor(abs(value) * scale + 0.5) / scale, value)
