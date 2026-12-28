"""Independent closed-form oracle for the frozen calculus contract corpus (#359, PR #428).

Every expected value of `app/src/calculator/calculus-contract-corpus.json` is derived here from a
closed form or a convergent series evaluated with `decimal` at 120 digits. Nothing runs the app, and
nothing here is shipped: it is a test-local tool (ADR 0004 section 6). Binary64 literals are
converted exactly (`Decimal(float)`), so a subnormal width or a scaled product is the exact value of
the double the app reads.
"""

from __future__ import annotations

from collections.abc import Callable
from decimal import Decimal as D
from decimal import localcontext

PRECISION = 120


def _atan_inverse(n: int) -> D:
    """atan(1/n) by its Taylor series."""
    x = D(1) / n
    total = term = x
    k = 1
    while abs(term) > D(10) ** (-PRECISION - 5):
        term *= -(x * x)
        k += 2
        total += term / k
    return total


def pi() -> D:
    """Machin: pi = 16 atan(1/5) - 4 atan(1/239)."""
    return 16 * _atan_inverse(5) - 4 * _atan_inverse(239)


def _reduced(x: D) -> D:
    two_pi = 2 * pi()
    return x - two_pi * (x / two_pi).to_integral_value()


def sin(x: D) -> D:
    x = _reduced(x)
    term = total = x
    n = 1
    while abs(term) > D(10) ** (-PRECISION - 5):
        term *= -(x * x) / ((2 * n) * (2 * n + 1))
        total += term
        n += 1
    return total


def cos(x: D) -> D:
    x = _reduced(x)
    term = total = D(1)
    n = 1
    while abs(term) > D(10) ** (-PRECISION - 5):
        term *= -(x * x) / ((2 * n - 1) * (2 * n))
        total += term
        n += 1
    return total


def gaussian_unit() -> D:
    """Integral of exp(-x^2) on [0, 1]: sum (-1)^n / ((2n+1) n!), the error below the next term."""
    total = D(0)
    factorial = D(1)
    for n in range(0, 80):
        if n:
            factorial *= n
        total += D((-1) ** n) / ((2 * n + 1) * factorial)
    return total


def sine_integral_pi() -> D:
    """Si(pi) = sum (-1)^k pi^(2k+1) / ((2k+1) (2k+1)!)."""
    p = pi()
    total = D(0)
    power = p
    factorial = D(1)
    for k in range(0, 90):
        if k:
            power *= p * p
            factorial *= (2 * k) * (2 * k + 1)
        total += D((-1) ** k) * power / ((2 * k + 1) * factorial)
    return total


def _double(text: str) -> D:
    """The exact value of the binary64 nearest to the decimal literal, as the app reads it."""
    return D(float(text))


def oracle_table() -> dict[str, Callable[[], D]]:
    e = D(1).exp()
    p = pi()
    return {
        "zero": lambda: D(0),
        "one": lambda: D(1),
        "neg-one": lambda: D(-1),
        "two": lambda: D(2),
        "neg-four": lambda: D(-4),
        "twelve": lambda: D(12),
        "two-and-a-half": lambda: D("2.5"),
        "e": lambda: e,
        "two-point-two": lambda: D("2.2"),
        "two-e": lambda: 2 * e,
        "six-hundred": lambda: D(600),
        "thousand": lambda: D(1000),
        "inverse-sqrt-two": lambda: 1 / D(2).sqrt(),
        "exp-700": lambda: D(700).exp(),
        "pi-sqrt3-over-360": lambda: p * D(3).sqrt() / 360,
        "cos-one": lambda: cos(D(1)),
        "fifty-cos-two": lambda: 50 * cos(D(2)),
        "one-minus-exp-neg-10000": lambda: 1 - D(-10000).exp(),
        "ten-thousand-one-minus-exp": lambda: D(10001) - D(-10000).exp(),
        "one-over-10001": lambda: D(1) / 10001,
        "one-plus-one-over-10001": lambda: 1 + D(1) / 10001,
        "gaussian-unit": gaussian_unit,
        "third": lambda: D(1) / 3,
        "ln-one-and-a-half": lambda: D("1.5").ln(),
        "1e-12-third": lambda: D("1e-12") / 3,
        "wide-offset-1e-320": lambda: _double("1e300") * _double("1e-320"),
        "wide-offset-1e-320-scaled": lambda: _double("1e300") * _double("1e-320") * _double("1e20"),
        "wide-offset-1e-323": lambda: _double("1e300") * _double("1e-323"),
        "wide-offset-1e-323-scaled": lambda: _double("1e300") * _double("1e-323") * _double("1e20"),
        "sine-50": lambda: (1 - cos(D(500))) / 50,
        "sine-100": lambda: (1 - cos(D(1000))) / 100,
        "sine-integral-pi": sine_integral_pi,
        "sqrt-pi": lambda: p.sqrt(),
        "half-pi": lambda: p / 2,
        # floor(3x) on [0, 5/2]: (0+1+2+3+4+5+6)/3 on [0, 7/3), then 7 on [7/3, 5/2].
        "floor-3x-on-two-and-a-half": lambda: D(21) / 3 + 7 * (D(5) / 2 - D(7) / 3),
        # floor(x + c) is 1 on [1 - c, 1], 0 below: the integral over [0, 1] is c.
        "jump-0.749": lambda: _double("0.749"),
        "jump-0.749-plus-half": lambda: _double("0.749") + D(1) / 2,
    }


def evaluate(name: str) -> D:
    with localcontext() as context:
        context.prec = PRECISION
        return oracle_table()[name]()


def literal(value: D, digits: int = 30) -> str:
    """The value as a decimal string with `digits` significant digits."""
    with localcontext() as context:
        context.prec = digits
        return str(+value)
