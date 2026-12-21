"""Numerical helpers for the Calculus BC machine checks, standard library only.

The checks recompute a key by two methods that share no code: an adaptive Gauss-Kronrod rule with
bisection, and Romberg (Simpson with Richardson extrapolation) with Newton's method. Nothing here
imports the item records or the ledger validator, so a mistake in either shows as a disagreement.
"""

from __future__ import annotations

import math
import re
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


# -- structural checks: equation, expression and setup answers compared by substitution ------------
#
# A `structural` answer is a formula, not a number, so the key cannot be compared as a value. Each
# option is turned into a function (the check holds the option's text beside it and compares the
# two) and is substituted at many points; two options are the same answer when they agree at every
# point. Everything is numeric: nothing here rewrites, expands or simplifies a formula.

Value = float | tuple[float, ...]
Answer = Callable[[float], Value]


def sample_points(
    lo: float, hi: float, count: int = 25, avoid: tuple[float, ...] = (), margin: float = 1e-2
) -> list[float]:
    """`count` deterministic points inside (lo, hi): a golden-ratio sequence, so no sample sits on a
    zero, a break or a lattice point by accident. A point within `margin` of a value in `avoid`
    (a singularity of an option, an end of the domain) is dropped and the next one is used."""
    points: list[float] = []
    step = 0
    while len(points) < count:
        step += 1
        fraction = (0.5 + step * 0.6180339887498949) % 1.0
        x = lo + (hi - lo) * (0.02 + 0.96 * fraction)
        if all(abs(x - bad) > margin for bad in avoid):
            points.append(x)
        if step > 100 * count:
            raise ValueError("no sample points outside the avoided values")
    return sorted(points)


def _parts(value: Value) -> tuple[float, ...]:
    return tuple(value) if isinstance(value, tuple) else (value,)


def close(first: float, second: float, rel: float = 1e-8) -> bool:
    """Equal to a relative 1e-8 (absolute below 1), the gap `relative_gap` measures."""
    return relative_gap(first, second) <= rel


def same_value(first: Value, second: Value, rel: float = 1e-8) -> bool:
    """Two values, or two vectors componentwise, agree."""
    a, b = _parts(first), _parts(second)
    return len(a) == len(b) and all(close(p, q, rel) for p, q in zip(a, b, strict=True))


def same_function(f: Answer, g: Answer, points: list[float], rel: float = 1e-8) -> bool:
    """f and g agree at every sample point."""
    return all(same_value(f(x), g(x), rel) for x in points)


def same_up_to_constant(f: Answer, g: Answer, points: list[float], rel: float = 1e-8) -> bool:
    """f - g is one constant at every sample point (two antiderivatives of one function). Use
    `pieces` of one connected interval each when the function has a break."""
    gaps = [tuple(p - q for p, q in zip(_parts(f(x)), _parts(g(x)), strict=True)) for x in points]
    return all(same_value(gap, gaps[0], rel) for gap in gaps)


def matching(
    options: dict[str, Answer],
    reference: Answer,
    points: list[float],
    same: Callable[[Answer, Answer, list[float]], bool] = same_function,
) -> list[str]:
    """The letters of the options that agree with the reference at every point."""
    return [letter for letter, option in options.items() if same(option, reference, points)]


def all_different(
    options: dict[str, Answer],
    points: list[float],
    same: Callable[[Answer, Answer, list[float]], bool] = same_function,
) -> bool:
    """No two options agree at every point: four answers, not one answer in two forms."""
    letters = sorted(options)
    return not any(
        same(options[a], options[b], points)
        for i, a in enumerate(letters)
        for b in letters[i + 1 :]
    )


def numeric_derivative(f: Answer, x: float, h: float = 1e-2) -> Value:
    """The derivative of a scalar or vector function at x (Richardson central difference; use a
    smaller step h near a point where the function turns sharply)."""
    probe = f(x)
    if isinstance(probe, tuple):
        return tuple(derivative(lambda t, k=k: _parts(f(t))[k], x, h) for k in range(len(probe)))
    return derivative(lambda t: float(f(t)), x, h)  # type: ignore[arg-type]


def derivative_function(f: Answer, h: float = 1e-2) -> Answer:
    """f' as a function, by `numeric_derivative`."""
    return lambda x: numeric_derivative(f, x, h)


def accumulation(f: Callable[[float], float], start: float) -> Callable[[float], float]:
    """x -> the integral of f from `start` to x (adaptive Gauss-Kronrod), so an antiderivative
    can be compared with f without differentiating it."""
    return lambda x: gauss_kronrod(f, start, x)


def series_sum(
    term: Callable[[int, float], float], x: float, first: int = 0, last: int = 80
) -> float:
    """Partial sum of a series in x from n = first to n = last, for a point inside its interval of
    convergence."""
    return math.fsum(term(n, x) for n in range(first, last + 1))


# -- an option's own text as a function ------------------------------------------------------------
#
# A structural check must judge the formula the student reads, not a copy the check holds.
# `tex_function` evaluates the subset of ADR 0005 that structural option texts use:
# numbers, names, `+ - * /`, implicit products (`3x`, `2n+1`), `^`, `\frac`, `\sqrt`, `|...|`,
# parentheses and `\left \right`, `!`, `\sin \cos \tan \ln \exp`, `e` and `\pi`, vectors
# `\langle a, b \rangle`, and, around a formula, `\sum_{n=0}^{\infty}` and `\int_a^b ... \,dx`.
# Braces group only where TeX shows the grouping (`\frac`, `\sqrt`, an exponent); a bare `{...}`
# prints no parentheses, so it is no stand-in for them and raises `TexError`.
# It only evaluates: nothing is expanded, simplified or solved. Text outside the subset raises
# `TexError`, so a mutated option cannot be silently read as something else.


class TexError(ValueError):
    """Option text the evaluator cannot read."""


Env = dict[str, float]
Node = Callable[[Env], Value]
_TOKEN = re.compile(r"\s*(?:(\d+(?:\.\d+)?)|\\([A-Za-z]+)|\\([,;:! ])|\\([{}()|])|([A-Za-z])|(\S))")
_SKIP = frozenset({"left", "right", "quad", "qquad"})
_FUNCTIONS: dict[str, Callable[[float], float]] = {
    "sin": math.sin,
    "cos": math.cos,
    "tan": math.tan,
    "ln": math.log,
    "exp": math.exp,
}


def _tex_tokens(text: str) -> list[tuple[str, str]]:
    out: list[tuple[str, str]] = []
    position = 0
    while position < len(text.rstrip()):
        match = _TOKEN.match(text, position)
        if match is None:
            raise TexError(f"cannot read {text[position : position + 10]!r}")
        position = match.end()
        number, command, spacing, escaped, name, symbol = match.groups()
        if number is not None:
            out.append(("num", number))
        elif command is not None:
            if command not in _SKIP:
                out.append(("cmd", command))
        elif spacing is not None:
            continue
        elif escaped is not None:
            out.append(("sym", escaped))
        elif name is not None:
            out.append(("name", name))
        else:
            out.append(("sym", symbol))
    return out


def _mul(a: Node, b: Node) -> Node:
    return lambda env: a(env) * b(env)  # type: ignore[operator]


class _TexParser:
    def __init__(self, text: str, names: tuple[str, ...], constants: dict[str, float]) -> None:
        self.tokens = _tex_tokens(text)
        self.at = 0
        self.names = names
        self.constants = constants
        self.bars = 0

    def peek(self) -> tuple[str, str] | None:
        return self.tokens[self.at] if self.at < len(self.tokens) else None

    def take(self) -> tuple[str, str]:
        token = self.peek()
        if token is None:
            raise TexError("the formula ends too soon")
        self.at += 1
        return token

    def expect(self, value: str) -> None:
        if self.take()[1] != value:
            raise TexError(f"expected {value!r}")

    def finished(self) -> bool:
        return self.at == len(self.tokens)

    def expression(self) -> Node:
        node = self.term()
        while self.peek() in (("sym", "+"), ("sym", "-")):
            sign = 1.0 if self.take()[1] == "+" else -1.0
            node = (lambda a, b, s: lambda env: a(env) + s * b(env))(node, self.term(), sign)
        return node

    def starts_atom(self) -> bool:
        token = self.peek()
        if token is None:
            return False
        kind, value = token
        if kind in ("num", "name"):
            return True
        if kind == "sym":
            return value == "(" or (value == "|" and self.bars == 0)
        return value in {"frac", "sqrt", "pi", "langle", *_FUNCTIONS}

    def term(self) -> Node:
        node = self.factor()
        while True:
            token = self.peek()
            if token in (("sym", "*"), ("cmd", "cdot"), ("cmd", "times")):
                self.take()
                node = _mul(node, self.factor())
            elif token == ("sym", "/"):
                self.take()
                node = (lambda a, b: lambda env: a(env) / b(env))(node, self.factor())
            elif self.starts_atom():
                node = _mul(node, self.power())
            else:
                return node

    def factor(self) -> Node:
        if self.peek() == ("sym", "-"):
            self.take()
            inner = self.factor()
            return lambda env: -inner(env)  # type: ignore[operator]
        return self.power()

    def power(self) -> Node:
        base = self.postfix()
        if self.peek() == ("sym", "^"):
            self.take()
            exponent = self.exponent()

            def raised(env: Env, left: Node = base, right: Node = exponent) -> float:
                value = left(env) ** right(env)  # type: ignore[operator]
                if isinstance(value, complex):
                    raise TexError("a power with no real value")
                return value

            return raised
        return base

    def exponent(self) -> Node:
        kind, value = self.take()
        if value == "{":
            node = self.expression()
            self.expect("}")
            return node
        if kind == "num":
            return lambda env: float(value)
        if kind == "name":
            return self.name(value)
        if value == "-":
            inner = self.exponent()
            return lambda env: -inner(env)  # type: ignore[operator]
        raise TexError(f"cannot use {value!r} as an exponent")

    def postfix(self) -> Node:
        node = self.atom()
        while self.peek() == ("sym", "!"):
            self.take()

            def factorial(env: Env, inner: Node = node) -> float:
                value = inner(env)
                if abs(value - round(value)) > 1e-9 or value < 0:  # type: ignore[operator]
                    raise TexError("a factorial of a value that is no whole number")
                return float(math.factorial(round(value)))  # type: ignore[arg-type]

            node = factorial
        return node

    def name(self, value: str) -> Node:
        if value in self.names:
            return lambda env: env[value]
        if value in self.constants:
            return lambda env: self.constants[value]
        if value == "e":
            return lambda env: math.e
        raise TexError(f"the name {value!r} is not a variable here")

    def braced(self) -> Node:
        self.expect("{")
        node = self.expression()
        self.expect("}")
        return node

    def atom(self) -> Node:
        kind, value = self.take()
        if kind == "num":
            return lambda env: float(value)
        if kind == "name":
            return self.name(value)
        if kind == "sym" and value == "(":
            node = self.expression()
            self.expect(")")
            return node
        if kind == "sym" and value == "|":
            self.bars += 1
            node = self.expression()
            self.expect("|")
            self.bars -= 1
            return lambda env: abs(node(env))  # type: ignore[arg-type]
        if kind == "cmd" and value == "frac":
            top, bottom = self.braced(), self.braced()
            return lambda env: top(env) / bottom(env)  # type: ignore[operator]
        if kind == "cmd" and value == "sqrt":
            inner = self.braced()
            return lambda env: math.sqrt(inner(env))  # type: ignore[arg-type]
        if kind == "cmd" and value == "pi":
            return lambda env: math.pi
        if kind == "cmd" and value in _FUNCTIONS:
            function, argument = _FUNCTIONS[value], self.power()
            while self.starts_atom():
                argument = _mul(argument, self.power())
            return lambda env: function(argument(env))  # type: ignore[arg-type]
        if kind == "cmd" and value == "langle":
            parts = [self.expression()]
            while self.peek() == ("sym", ","):
                self.take()
                parts.append(self.expression())
            self.expect("rangle")
            return lambda env: tuple(part(env) for part in parts)  # type: ignore[misc]
        raise TexError(f"cannot read {value!r} here")


def tex_inner(text: str) -> str:
    """The formula between one pair of `\\( \\)` delimiters (a text without them is returned
    trimmed)."""
    stripped = text.strip()
    if stripped.startswith("\\(") and stripped.endswith("\\)"):
        stripped = stripped[2:-2]
    return stripped.strip()


def tex_function(
    text: str, names: tuple[str, ...] = ("x",), constants: dict[str, float] | None = None
) -> Callable[..., Value]:
    """The formula `text` (with or without its delimiters) as a function of `names`, in order, so
    `tex_function("3x - 2")(2.0)` is 4.0. `constants` gives the value of a letter that is no
    variable (a constant of integration `C` is 0)."""
    parser = _TexParser(tex_inner(text), names, constants or {})
    node = parser.expression()
    if not parser.finished():
        raise TexError(f"text left over after the formula: {parser.tokens[parser.at :]}")

    def function(*args: float) -> Value:
        return node(dict(zip(names, args, strict=True)))

    return function


def tex_equation(text: str) -> tuple[str, str]:
    """An equation `left = right` split at its first `=` (both sides trimmed)."""
    left, sign, right = tex_inner(text).partition("=")
    if not sign:
        raise TexError("no equals sign")
    return left.strip(), right.strip()


def tex_series(text: str) -> tuple[int, Callable[[int, float], float]]:
    """`\\sum_{n=a}^{\\infty} term` as (a, term(n, x))."""
    match = re.fullmatch(r"\\sum_\{n=(\d+)\}\^\{\\infty\}\s*(.*)", tex_inner(text), re.DOTALL)
    if match is None:
        raise TexError("not a series in n with limits n = a to infinity")
    term = tex_function(match.group(2), ("n", "x"))
    return int(match.group(1)), lambda n, x: term(float(n), x)  # type: ignore[return-value]


def tex_integral(text: str, variable: str) -> tuple[float, float, Callable[[float], float]]:
    """`\\int_a^b f \\,dv` as (a, b, f as a function of v); the bounds are numbers."""
    match = re.fullmatch(
        r"\\int_(\{[^{}]*\}|\S)\^(\{[^{}]*\}|\S)\s*(.*?)\s*(?:\\,)?\s*d" + variable,
        tex_inner(text),
        re.DOTALL,
    )
    if match is None:
        raise TexError(f"not a definite integral in {variable}")
    low, high = (float(tex_function(g.strip("{}"), ())()) for g in match.groups()[:2])  # type: ignore[arg-type]
    return low, high, tex_function(match.group(3), (variable,))  # type: ignore[return-value]
