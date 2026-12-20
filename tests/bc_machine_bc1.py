"""Machine checks of the eight pilot items of bc-1: each key recomputed by two distinct methods.

`python tests/bc_machine_bc1.py` prints the `machine` records the ledger holds; the test in
`tests/test_bc_machine_bc1.py` compares them with `reviews/calculus-bc/bc-1/checks.yaml`.

Each check reads the item record (the options, the figure's SVG, the long description) and decides
the key from the mathematics, not from the planned key. Two methods per item share no code:

* `exact` items (q05, q18, q23): exact rational arithmetic against a scan or a numeric limit.
* `structural` item (q07): the slope of every drawn segment against each option's equation, then
  the up/flat/down pattern of the long description against the same equations.
* `numeric` items (b-q09, b-q11): two integrals and two root finders (see bc_machine_lib.py), the
  three-decimal rounding, the truncation, the margin and the premature-rounding check.
* `editorial` items (q10, b-q04): no machine key; a supporting sanity check is run and the record
  is `none`.
"""

from __future__ import annotations

import math
import re
import sys
from collections.abc import Callable
from fractions import Fraction
from pathlib import Path
from typing import Any

import yaml
from apcy import bc_calc_expr
from bc_machine_lib import (
    agreement_text,
    bisect,
    derivative,
    gauss_kronrod,
    margin_distance,
    newton,
    reference_text,
    relative_gap,
    romberg,
    round_half,
    rounded_text,
    rounds_stably,
    truncated_text,
)

ITEMS = Path("items/calculus-bc/bc-1")
PI = math.pi


class CheckFailure(AssertionError):
    """A recomputation disagrees with the item."""


def need(condition: bool, message: str) -> None:
    if not condition:
        raise CheckFailure(message)


def load(item: str) -> dict[str, Any]:
    return yaml.safe_load((ITEMS / f"{item}.yaml").read_text(encoding="utf-8"))


def record(
    kind: str,
    reference: str | None = None,
    methods: list[str] | None = None,
    agreement: str | None = None,
    active: bool = False,
    **extra: Any,
) -> dict[str, Any]:
    """A ledger `machine` record; a passing check never writes `fail`."""
    out: dict[str, Any] = {
        "kind": kind,
        "reference": reference,
        "methods": methods or [],
        "agreement": agreement,
        "rounded": None,
        "truncated": None,
        "margin_ok": None,
        "calc_path": "pending" if active else "n/a",
        "result": "pass" if kind != "none" else "n/a",
    }
    out.update(extra)
    return out


def option_number(text: str) -> Fraction:
    return Fraction(text)


# -- polynomials over the rationals (q05) ---------------------------------------------------------


def poly_mul(a: list[Fraction], b: list[Fraction]) -> list[Fraction]:
    out = [Fraction(0)] * (len(a) + len(b) - 1)
    for i, p in enumerate(a):
        for j, q in enumerate(b):
            out[i + j] += p * q
    return out


def poly_eval(coeffs: list[Fraction], x: Fraction) -> Fraction:
    total = Fraction(0)
    for c in reversed(coeffs):
        total = total * x + c
    return total


def derivative_graph_polynomial() -> list[Fraction]:
    """f'(x) = -(x + 3)(x - 1)(x - 3)^2 / 40, read from the figure spec's expression."""
    spec = yaml.safe_load((ITEMS / "figures/bc-1-mcq-a-q05.fig.yaml").read_text(encoding="utf-8"))
    need(
        spec["curves"][0]["expr"] == "-(x+3)*(x-1)*(x-3)^2/40",
        "the figure's function is not the one this check recomputes",
    )
    poly = [Fraction(-1, 40)]
    for root in (-3, 1, 3, 3):
        poly = poly_mul(poly, [Fraction(-root), Fraction(1)])
    return poly


def check_q05() -> dict[str, Any]:
    item = load("bc-1-mcq-a-q05")
    options = {k: option_number(v) for k, v in item["options"].items()}
    fprime = derivative_graph_polynomial()

    # Method 1: exact sign chart. The zeros of f' are found by exact search over the integers
    # of the window, the sign of f' is taken at the midpoint of each gap, and a relative maximum
    # is a zero where the sign goes from positive to negative.
    zeros = [Fraction(n) for n in range(-3, 4) if poly_eval(fprime, Fraction(n)) == 0]
    stops = [Fraction(-4), *zeros, Fraction(4)]
    signs = []
    for left, right in zip(stops, stops[1:], strict=False):
        mid = (left + right) / 2
        value = poly_eval(fprime, mid)
        signs.append((value > 0) - (value < 0))
    chart = {
        zero: (signs[i], signs[i + 1]) for i, zero in enumerate(zeros)
    }  # (sign before, sign after)
    by_chart = [z for z, (before, after) in chart.items() if before > 0 > after]

    # Method 2: antiderivative F with F(-4) = 0 (exact), scanned on a grid of 1/100 for strict
    # local maxima; it never looks at the zeros of f'.
    antiderivative = [Fraction(0)] + [c / (k + 1) for k, c in enumerate(fprime)]
    step = Fraction(1, 100)
    xs = [Fraction(-4) + step * i for i in range(801)]
    values = [poly_eval(antiderivative, x) for x in xs]
    by_scan = [
        xs[i]
        for i in range(1, len(xs) - 1)
        if values[i] > values[i - 1] and values[i] > values[i + 1]
    ]

    need(by_chart == by_scan == [Fraction(1)], f"maxima differ: chart {by_chart}, scan {by_scan}")
    keyed = [k for k, v in options.items() if v in by_chart]
    need(keyed == [item["key"]] == ["C"], f"the keyed option is {keyed}")
    # Each distractor is a named error and not a maximum.
    need(options["A"] in chart and chart[options["A"]][0] < 0 < chart[options["A"]][1], "A")
    need(chart[options["D"]] == (-1, -1), "D should touch the axis without a sign change")
    need(options["B"] not in zeros, "B should not be a zero of f'")
    return record("exact", "1", ["sign-chart-exact", "antiderivative-grid-scan"], "0")


# -- q07: slope field -----------------------------------------------------------------------------

Equation = Callable[[float, float], float]
Q07_OPTIONS: dict[str, tuple[str, Equation]] = {
    "A": (r"\(\frac{dy}{dx} = x(y + 1)\)", lambda x, y: x * (y + 1)),
    "B": (r"\(\frac{dy}{dx} = x(y - 1)\)", lambda x, y: x * (y - 1)),
    "C": (r"\(\frac{dy}{dx} = y(x - 1)\)", lambda x, y: y * (x - 1)),
    "D": (r"\(\frac{dy}{dx} = x + y - 1\)", lambda x, y: x + y - 1),
}


def drawn_slopes(svg: str) -> dict[tuple[int, int], float]:
    """The slope of every drawn segment, read from its end points (the y axis points down)."""
    out = {}
    pattern = re.compile(
        r'<line class="seg" data-x="(-?\d+)" data-y="(-?\d+)" x1="([^"]+)" y1="([^"]+)" '
        r'x2="([^"]+)" y2="([^"]+)"'
    )
    for match in pattern.finditer(svg):
        x, y, x1, y1, x2, y2 = match.groups()
        dx, dy = float(x2) - float(x1), -(float(y2) - float(y1))
        out[(int(x), int(y))] = dy / dx
    return out


def described_signs(text: str) -> dict[tuple[int, int], int]:
    """The up/flat/down word of every lattice point in the long description."""
    out = {}
    rows = re.findall(r"y = (−?\d+): ([a-z, ]+)\.", text)
    for y_text, words in rows:
        y = int(y_text.replace("−", "-"))
        for index, word in enumerate(w.strip() for w in words.split(",")):
            direction = word.split()[0]
            out[(index - 3, y)] = {"up": 1, "flat": 0, "down": -1}[direction]
    return out


def check_q07() -> dict[str, Any]:
    item = load("bc-1-mcq-a-q07")
    for letter, (text, _) in Q07_OPTIONS.items():
        need(item["options"][letter] == text, f"option {letter} is not the equation checked here")
    svg = (ITEMS / item["figure"]["svg"]).read_text(encoding="utf-8")
    drawn = drawn_slopes(svg)
    need(len(drawn) == 49, f"{len(drawn)} segments drawn")

    # Method 1: the drawn slope equals the equation's slope at all 49 lattice points.
    by_slope = [
        letter
        for letter, (_, g) in Q07_OPTIONS.items()
        if all(abs(drawn[p] - g(*p)) < 5e-3 * max(1.0, abs(g(*p))) for p in drawn)
    ]

    # Method 2: the long description gives only up, flat or down; the sign of the equation must
    # match at every lattice point, and the flat points must be exactly the zero set.
    signs = described_signs(item["figure"]["long_description"])
    need(len(signs) == 49, f"{len(signs)} lattice points described")
    by_sign = [
        letter
        for letter, (_, g) in Q07_OPTIONS.items()
        if all((g(*p) > 0) - (g(*p) < 0) == s for p, s in signs.items())
    ]
    need(by_slope == by_sign == [item["key"]] == ["B"], f"slope {by_slope}, sign {by_sign}")
    return record("structural", "B", ["drawn-slope-at-every-lattice-point", "sign-pattern"], "0")


# -- q18: interval of convergence -----------------------------------------------------------------


def term(x: Fraction, n: int) -> Fraction:
    return (2 * x + 1) ** n / (n * Fraction(3) ** n)


def check_q18() -> dict[str, Any]:
    item = load("bc-1-mcq-a-q18")
    need(item["key"] == "B", "planned key")
    options = {
        "A": ("(", -2, 1, "]"),
        "B": ("[", -2, 1, ")"),
        "C": ("[", -4, 2, ")"),
        "D": ("[", -2, 1, "]"),
    }
    for letter, (lb, lo, hi, rb) in options.items():
        need(item["options"][letter] == rf"\({lb}{lo}, {hi}{rb}\)", f"option {letter}")

    # Method 1, exact: the ratio test gives |2x + 1| / 3 (checked on exact ratios), so the radius
    # is 3/2 about -1/2. Endpoint x = 1: n * a_n = 1 for every n, a p-series with p = 1, so
    # diverges. Endpoint x = -2: |a_n| = 1/n is strictly decreasing to 0 and the signs alternate,
    # so the Alternating Series Test gives convergence.
    ratio_ok = all(
        abs(term(x, n + 1) / term(x, n)) == abs(2 * x + 1) / 3 * Fraction(n, n + 1)
        for x in (Fraction(-1, 4), Fraction(1, 3), Fraction(-7, 5))
        for n in range(1, 40)
    )
    need(ratio_ok, "the ratio of consecutive terms is not |2x + 1| / 3 * n / (n + 1)")
    right_diverges = all(n * term(Fraction(1), n) == 1 for n in range(1, 400))
    left_terms = [term(Fraction(-2), n) for n in range(1, 400)]
    left_converges = all(
        abs(left_terms[i + 1]) < abs(left_terms[i]) and left_terms[i] * left_terms[i + 1] < 0
        for i in range(len(left_terms) - 1)
    ) and abs(left_terms[-1]) < Fraction(1, 300)
    need(right_diverges and left_converges, "endpoint behaviour by exact tests")
    exact_set = ("[" if left_converges else "(", -2, 1, ")" if right_diverges else "]")

    # Method 2, numeric: the root test limit |a_n|^(1/n) -> |2x + 1| / 3 (at n = 10^6), and partial
    # sums at each endpoint. At x = 1 the sums gain ln 10 from N to 10N (unbounded); at x = -2 the
    # sums settle near -ln 2 with a gap that shrinks like 1/N.
    def root(x: float, n: int = 10**6) -> float:
        return math.exp((n * math.log(abs(2 * x + 1)) - math.log(n) - n * math.log(3)) / n)

    need(all(abs(root(x) - abs(2 * x + 1) / 3) < 2e-5 for x in (-1.5, 0.3, 0.9)), "root test")

    def partial(x: float, n: int) -> float:
        total, power = 0.0, 1.0
        for k in range(1, n + 1):
            power *= (2 * x + 1) / 3
            total += power / k
        return total

    gain = partial(1.0, 100000) - partial(1.0, 10000)
    right_numeric_diverges = abs(gain - math.log(10)) < 1e-3
    s_even, s_odd = partial(-2.0, 100000), partial(-2.0, 100001)
    left_numeric_converges = (
        abs(s_even + math.log(2)) < 1e-4
        and abs(s_odd + math.log(2)) < 1e-4
        and abs(s_even - s_odd) < 1e-4
    )
    need(right_numeric_diverges and left_numeric_converges, "endpoint behaviour by partial sums")
    numeric_set = (
        "[" if left_numeric_converges else "(",
        -2,
        1,
        ")" if right_numeric_diverges else "]",
    )

    need(exact_set == numeric_set, f"methods disagree: {exact_set} and {numeric_set}")
    keyed = [k for k, v in options.items() if v == exact_set]
    need(keyed == [item["key"]], f"keyed option {keyed}")
    return record(
        "exact", "[-2, 1)", ["ratio-test-exact-endpoint-tests", "root-test-partial-sums"], "0"
    )


# -- q23: related rates ---------------------------------------------------------------------------


def check_q23() -> dict[str, Any]:
    item = load("bc-1-mcq-a-q23")
    options = {k: option_number(v) for k, v in item["options"].items()}
    length, x0, dx = 10, Fraction(6), Fraction(4)

    # Method 1, exact: implicit differentiation of x^2 + y^2 = 100 and the product rule.
    y0 = Fraction(math.isqrt(length**2 - int(x0) ** 2))
    need(x0**2 + y0**2 == length**2, "the rod does not reach the wall at a lattice height")
    dy = -x0 * dx / y0
    exact = (dx * y0 + x0 * dy) / 2

    # Method 2, numeric: area as a function of x, differentiated by Richardson-extrapolated
    # central differences, times dx/dt.
    def area(x: float) -> float:
        return 0.5 * x * math.sqrt(length**2 - x**2)

    numeric = derivative(area, float(x0)) * float(dx)
    need(abs(numeric - float(exact)) < 1e-7, f"methods disagree: {exact} and {numeric}")

    # The distractors reproduce their named errors.
    need(dx * y0 + x0 * dy == 14 and options["B"] == 14, "omitted factor one half")
    need(Fraction(1, 2) * y0 * dx == 16 and options["C"] == 16, "held the height constant")
    need(Fraction(1, 2) * (dx * y0 - x0 * dy) == 25 and options["D"] == 25, "sign of dy/dt")
    keyed = [k for k, v in options.items() if v == exact]
    need(keyed == [item["key"]] == ["A"], f"keyed option {keyed}")
    return record("exact", "7", ["implicit-differentiation", "area-as-function-of-x"], "0")


# -- numeric items --------------------------------------------------------------------------------


def premature_rounding_ok(key: float, distractors: list[float], premature: float) -> bool:
    """A solver who rounds intermediates to three places still lands nearer the key than any
    distractor by more than half the gap between them."""
    return all(abs(premature - d) - abs(premature - key) >= abs(d - key) / 2 for d in distractors)


def decimal_options(item: dict[str, Any]) -> dict[str, float]:
    return {k: float(v) for k, v in item["options"].items()}


def numeric_record(
    value: float, second: float, methods: list[str], active: bool = True
) -> dict[str, Any]:
    gap = relative_gap(value, second)
    need(gap <= 1e-9, f"the methods differ by {gap}")
    need(rounds_stably(value), f"1000 x value is {margin_distance(value)} from a multiple of 0.5")
    return record(
        "numeric",
        reference_text(value),
        methods,
        agreement_text(gap),
        active=active,
        rounded=rounded_text(value),
        truncated=truncated_text(value),
        margin_ok=True,
    )


def calculator_path_value(item: dict[str, Any]) -> float:
    """Follow the item's calculator path with its exact strings: a root or intersection first,
    then an integral to the three-decimal key. The strings are the ADR 0004 expressions a student
    would type, so this is the check that they are right, short of the calculator UI (which keeps
    `calc_path` pending until the practice calculator exists)."""
    first, last = item["calculator_path"]
    interval = [float(v) for v in first["interval"]]
    if first["op"] == "intersect":
        f, g = (bc_calc_expr.compile_expr(t) for t in first["exprs"])
        point = bisect(lambda x: f(x) - g(x), *interval)
    else:
        point = bisect(bc_calc_expr.compile_expr(first["expr"]), *interval)
    typed = float(last["to"])
    need(abs(point - typed) < 5e-7, f"the typed limit {typed} is not the root {point}")
    integrand = bc_calc_expr.compile_expr(last["expr"])
    return gauss_kronrod(integrand, float(last["from"]), typed)


def check_b_q09() -> dict[str, Any]:
    item = load("bc-1-mcq-b-q09")
    options = decimal_options(item)

    def curve(x: float) -> float:
        return math.exp(x / 2)

    def line(x: float) -> float:
        return 6 - x

    # Method 1: washers about y = -2, bisection for the intersection, adaptive Gauss-Kronrod.
    c1 = bisect(lambda x: curve(x) - line(x), 0.0, 4.0)
    washers = PI * gauss_kronrod(lambda x: (line(x) + 2) ** 2 - (curve(x) + 2) ** 2, 0.0, c1)

    # Method 2: shells about y = -2 over the height y, Newton for the intersection, Romberg. The
    # region at height y spans x from 0 to 2 ln y (below the meeting height) or to 6 - y (above).
    c2 = newton(lambda x: curve(x) - line(x), lambda x: curve(x) / 2 + 1, 2.0)
    top = line(c2)
    shells = (
        2
        * PI
        * (
            romberg(lambda y: (y + 2) * 2 * math.log(y), 1.0, top)
            + romberg(lambda y: (y + 2) * (6 - y), top, 6.0)
        )
    )
    result = numeric_record(
        washers, shells, ["washers-bisection-gauss-kronrod", "shells-newton-romberg"]
    )

    typed = calculator_path_value(item)
    need(rounded_text(typed) == item["options"][item["key"]], f"typed path gives {typed}")

    # The distractors reproduce their named errors.
    wrong_square = PI * gauss_kronrod(lambda x: ((line(x) + 2) - (curve(x) + 2)) ** 2, 0.0, c1)
    about_x_axis = PI * gauss_kronrod(lambda x: line(x) ** 2 - curve(x) ** 2, 0.0, c1)
    wrong_inner = PI * gauss_kronrod(lambda x: (line(x) + 2) ** 2 - (curve(x) - 2) ** 2, 0.0, c1)
    named = {"A": wrong_square, "B": about_x_axis, "D": wrong_inner}
    for letter, value in named.items():
        need(rounded_text(value) == item["options"][letter], f"{letter}: {value}")
    need(rounded_text(washers) == item["options"][item["key"]] and item["key"] == "C", "the key")

    # Rounding the meeting point to three places first must not move a solver to a distractor.
    c3 = round_half(c1)
    early = PI * gauss_kronrod(lambda x: (line(x) + 2) ** 2 - (curve(x) + 2) ** 2, 0.0, c3)
    others = [v for k, v in options.items() if k != item["key"]]
    need(premature_rounding_ok(options["C"], others, early), "premature rounding")
    return result


def check_b_q11() -> dict[str, Any]:
    item = load("bc-1-mcq-b-q11")
    options = decimal_options(item)

    def r(theta: float) -> float:
        return 2 + 3 * math.cos(theta)

    # Method 1: bisection for the first zero of r, then adaptive Gauss-Kronrod on the area
    # integral (1/2) * 2 * integral of r^2 from 0 to the zero, the large loop being symmetric.
    zero = bisect(r, 2.0, 2.6)
    by_quadrature = gauss_kronrod(lambda t: r(t) ** 2, 0.0, zero)

    # Method 2: the closed form from arccos(-2/3) and the antiderivative of
    # 4 + 12 cos t + 9 cos^2 t, which is 4t + 12 sin t + 9 (t / 2 + sin 2t / 4).
    c = math.acos(-2 / 3)

    def anti(t: float) -> float:
        return 4 * t + 12 * math.sin(t) + 9 * (t / 2 + math.sin(2 * t) / 4)

    closed = anti(c) - anti(0.0)
    result = numeric_record(
        by_quadrature, closed, ["bisection-gauss-kronrod", "arccos-closed-form"]
    )

    # A third check, not recorded: Newton and Romberg.
    third = romberg(lambda t: r(t) ** 2, 0.0, newton(r, lambda t: -3 * math.sin(t), 2.3))
    need(relative_gap(by_quadrature, third) < 1e-9, "Newton and Romberg disagree")

    typed = calculator_path_value(item)
    need(rounded_text(typed) == item["options"][item["key"]], f"typed path gives {typed}")

    # The distractors reproduce their named errors.
    small = gauss_kronrod(lambda t: r(t) ** 2, zero, PI)
    half = gauss_kronrod(lambda t: r(t) ** 2, 0.0, zero) / 2
    whole = gauss_kronrod(lambda t: r(t) ** 2, 0.0, 2 * PI) / 2
    for letter, value in {"A": small, "B": half, "D": whole}.items():
        need(rounded_text(value) == item["options"][letter], f"{letter}: {value}")
    need(rounded_text(by_quadrature) == item["options"]["C"] and item["key"] == "C", "the key")

    early_zero = round_half(zero)
    early = gauss_kronrod(lambda t: round_half(r(t)) ** 2, 0.0, early_zero)
    others = [v for k, v in options.items() if k != item["key"]]
    need(premature_rounding_ok(options["C"], others, early), "premature rounding")
    return result


# -- editorial items ------------------------------------------------------------------------------


def check_q10() -> dict[str, Any]:
    """Supporting sanity check of the alternating-series statement; the check is editorial."""
    item = load("bc-1-mcq-a-q10")
    terms = [Fraction(n, n * n + 4) for n in range(1, 2000)]  # terms[0] is n = 1
    need(terms[0] < terms[1], "the terms do not decrease from n = 1 to n = 2")
    need(all(terms[i + 1] < terms[i] for i in range(1, len(terms) - 1)), "decrease from n = 2")
    need(terms[-1] < Fraction(1, 1000), "the terms approach 0")
    # n * a_n >= 1/2 from n = 2 on, so the terms compare with the harmonic series.
    need(
        all(n * t >= Fraction(1, 2) for n, t in enumerate(terms, start=1) if n >= 2),
        "absolute divergence",
    )
    need(item["key"] == "D", "planned key")
    return record("none")


def check_b_q04() -> dict[str, Any]:
    """Supporting sanity check of the tabular IVT statement; the check is editorial."""
    item = load("bc-1-mcq-b-q04")
    table = [(0, -3), (2, 5), (4, 1), (6, -2), (8, 4)]

    def sign_changes(points: list[tuple[int, int]]) -> int:
        return sum(1 for (_, a), (_, b) in zip(points, points[1:], strict=False) if a * b < 0)

    # The piecewise-linear function through the table has exactly 3 zeros, so "at least 4",
    # "exactly 2" are not guaranteed; adding a dip below 0 on [2, 4] gives 5, so no count above 3
    # is guaranteed either and the statement "at least 3" is the strongest true one.
    dipped = sorted([*table, (3, -1)])
    need(sign_changes(table) == 3 and sign_changes(dipped) == 5, "zero counts")
    need(item["key"] == "A", "planned key")
    return record("none")


CHECKS = {
    "bc-1-mcq-a-q05": check_q05,
    "bc-1-mcq-a-q07": check_q07,
    "bc-1-mcq-a-q10": check_q10,
    "bc-1-mcq-a-q18": check_q18,
    "bc-1-mcq-a-q23": check_q23,
    "bc-1-mcq-b-q04": check_b_q04,
    "bc-1-mcq-b-q09": check_b_q09,
    "bc-1-mcq-b-q11": check_b_q11,
}


def records() -> dict[str, dict[str, Any]]:
    """Run every check; the result is the `machine` record of each pilot item."""
    return {item: check() for item, check in CHECKS.items()}


def main() -> int:
    try:
        found = records()
    except CheckFailure as error:
        print(f"machine check failed: {error}", file=sys.stderr)
        return 1
    print(yaml.safe_dump(found, sort_keys=False, width=100), end="")
    return 0


if __name__ == "__main__":
    sys.exit(main())
