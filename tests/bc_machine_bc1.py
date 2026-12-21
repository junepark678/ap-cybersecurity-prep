"""Machine checks of the eight pilot items of bc-1: each key recomputed by two distinct methods.

`python tests/bc_machine_bc1.py` prints the `machine` records the ledger holds; the test in
`tests/test_bc_machine_bc1.py` compares them with `reviews/calculus-bc/bc-1/checks.yaml`.

Each check reads the item record and decides the key from the mathematics, not from the planned
key. The numeric inputs come from the record's `params` map (decision D3, #336), never from a
constant of this file: `inputs()` first runs the validator's `param_problems` (every number of the
stem and of the figure is a param, every param is written in one of them), and each check then
rebuilds the formula of the stem or the figure from the params and requires that exact text in
the stem or the figure spec. A coefficient changed in the stem, in the figure or in the params
alone therefore fails the check itself; a change of both that moves the answer fails the options.
Two methods per item share no code:

* `exact` items (q05, q18, q23): exact rational arithmetic against a scan or a numeric limit.
* `structural` item (q07): the slope of every drawn segment against each option's equation, then
  the up/flat/down pattern of the long description against the same equations.
* `numeric` items (b-q09, b-q11): two integrals and two root finders (see bc_machine_lib.py), the
  three-decimal rounding, the truncation, the margin and the premature-rounding check.
* `editorial` items (q10, b-q04): no machine key; a supporting sanity check is run and the record
  is `none`.
"""

from __future__ import annotations

import importlib
import math
import re
import sys
from collections.abc import Callable
from fractions import Fraction
from pathlib import Path
from typing import Any

import yaml
from apcy import bc_calc_expr, bc_items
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


def spec_of(item: dict[str, Any]) -> dict[str, Any]:
    return yaml.safe_load((ITEMS / item["figure"]["spec"]).read_text(encoding="utf-8"))


Binding = tuple[str, str, str]


def bound(kind: str, text: str, at: str = "") -> Binding:
    return (kind, at, text)


def inputs(item: dict[str, Any], *names: str, task: str, bindings: list[Binding]) -> list[Fraction]:
    """The params `names` of the item, after the validator's own check of the params against the
    stem and the figure (a number that is changed in one place and not the other fails here).

    `task` and `bindings` are constants of the check: the operation the question asks for, and
    the templates that give every number its role. The record must carry exactly these, so an
    edit of the stem that is made consistently in its template (a task word, an equation moved
    or exchanged, a unit, a direction, an extra binding) fails here and not only in the
    validator (second review of #355)."""
    problems = bc_items.param_problems(item, ITEMS)
    need(not problems, "; ".join(f"{p.where}: {p.measured}" for p in problems))
    need(item["task"] == task, f"the task is {item['task']!r}, not {task!r}")
    have = sorted((b["in"], b.get("at", ""), b["text"]) for b in item["bindings"])
    need(have == sorted(bindings), f"the bindings differ from the ones this check reads: {have}")
    values = bc_items.param_values(item)
    missing = [n for n in names if n not in values]
    need(not missing, f"{item['id']} has no param {', '.join(missing)}")
    return [values[n] for n in names]


def num(value: Fraction) -> str:
    """A param as the stem writes it: an integer or a plain decimal."""
    try:
        return bc_items.number_text(value)
    except ValueError as error:
        raise CheckFailure(str(error)) from error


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


def numeric_options(item: dict[str, Any]) -> dict[str, Fraction]:
    """The numbers the options state, written alike: plain decimals with one count of decimal
    places in every option, so `2.20` beside `3.0` (the same number with a trailing zero) is not
    an option."""
    texts = {k: bc_items.plain_option(v) for k, v in item["options"].items()}
    need(
        all(re.fullmatch(r"-?\d+(\.\d+)?", t) for t in texts.values()),
        f"the options are not plain numbers: {texts}",
    )
    need(len({len(t.partition(".")[2]) for t in texts.values()}) == 1, f"decimals differ: {texts}")
    return {k: Fraction(t) for k, t in texts.items()}


def keyed(item: dict[str, Any], matching: list[str]) -> None:
    need(
        matching == [item["key"]], f"the keyed option is {matching}, the record says {item['key']}"
    )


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


Q05_TASK = r"does \(f\) have a relative maximum?"
Q05_BINDINGS = [
    bound(
        "stem",
        r"The graph of \(f'\), the derivative of a function \(f\) that is continuous on the closed "
        r"interval \([<<lo>>, <<hi>>]\), is shown.",
    ),
    bound(
        "stem",
        r"At what value of \(x\) in the open interval \((<<lo>>, <<hi>>)\) does \(f\) have a "
        r"relative maximum?",
    ),
    bound(
        "figure",
        "-x*(x-<<zero_a>>)*(x-<<zero_b>>)^<<power>>/<<scale>>",
        "curves.fprime.expr",
    ),
    bound("figure", "y = f\u2032(x)", "curves.fprime.label"),
]


def written(value: Any) -> Fraction:
    """A coordinate of a figure spec (an integer or a quoted decimal) as an exact number."""
    return Fraction(str(value))


def check_q05() -> dict[str, Any]:
    """f'(x) = -x (x - a) (x - b)^p / k, the curve of the figure, rebuilt from the params."""
    item = load("bc-1-mcq-a-q05")
    lo, hi, a, b, power, scale = inputs(
        item,
        "lo",
        "hi",
        "zero_a",
        "zero_b",
        "power",
        "scale",
        task=Q05_TASK,
        bindings=Q05_BINDINGS,
    )
    options = numeric_options(item)
    expr = f"-x*(x-{num(a)})*(x-{num(b)})^{num(power)}/{num(scale)}"
    spec = spec_of(item)
    need(spec["curves"][0]["expr"] == expr, f"the figure's function is not {expr}")
    need([Fraction(v) for v in spec["curves"][0]["domain"]] == [lo, hi], "the figure's domain")

    fprime = [-1 / scale]
    for root, times in ((Fraction(0), 1), (a, 1), (b, int(power))):
        for _ in range(times):
            fprime = poly_mul(fprime, [-root, Fraction(1)])

    # The marked points of the figure are on the graph of f' exactly (no grid tolerance): the end
    # points and the three zeros, every one filled, so a zero cannot move along the axis, leave
    # the axis or become a hollow point.
    marks = spec["points"]
    need(
        sorted(written(m["x"]) for m in marks) == sorted([lo, Fraction(0), a, b, hi]),
        "the marked points are the two end points and the three zeros of f'",
    )
    for mark in marks:
        need(mark["curve"] == "fprime" and mark["mark"] == "filled", f"mark {mark}")
        need(
            written(mark["y"]) == poly_eval(fprime, written(mark["x"])),
            f"the point at x = {mark['x']} is not on the graph of f'",
        )

    # Method 1: exact sign chart. The zeros of f' are found by exact search over the integers
    # inside the interval, the sign of f' is taken at the midpoint of each gap, and a relative
    # maximum is a zero where the sign goes from positive to negative.
    zeros = [
        Fraction(n) for n in range(int(lo) + 1, int(hi)) if poly_eval(fprime, Fraction(n)) == 0
    ]
    stops = [lo, *zeros, hi]
    signs = []
    for left, right in zip(stops, stops[1:], strict=False):
        value = poly_eval(fprime, (left + right) / 2)
        signs.append((value > 0) - (value < 0))
    chart = {zero: (signs[i], signs[i + 1]) for i, zero in enumerate(zeros)}
    by_chart = [z for z, (before, after) in chart.items() if before > 0 > after]

    # Method 2: antiderivative F with F(lo) = 0 (exact), scanned on a grid of 1/100 for strict
    # local maxima; it never looks at the zeros of f'.
    antiderivative = [Fraction(0)] + [c / (k + 1) for k, c in enumerate(fprime)]
    step = Fraction(1, 100)
    xs = [lo + step * i for i in range(int((hi - lo) / step) + 1)]
    values = [poly_eval(antiderivative, x) for x in xs]
    by_scan = [
        xs[i]
        for i in range(1, len(xs) - 1)
        if values[i] > values[i - 1] and values[i] > values[i + 1]
    ]

    need(
        by_chart == by_scan and len(by_chart) == 1,
        f"maxima differ: chart {by_chart}, scan {by_scan}",
    )
    keyed(item, [k for k, v in options.items() if v in by_chart])
    # Each distractor is a named error and not a maximum: A is the zero where f' goes from
    # negative to positive, B the highest point of the graph of f' (found on a grid of 1/100 over
    # the whole interval; it is not a zero), D the zero where f' touches the axis.
    need(chart.get(options["A"], (0, 0))[0] < 0 < chart.get(options["A"], (0, 0))[1], "A")
    heights = [poly_eval(fprime, x) for x in xs]
    peak = xs[heights.index(max(heights))]
    need(options["B"] == peak and peak not in zeros, f"B should be the peak of f' ({peak})")
    need(chart.get(options["D"]) == (-1, -1), "D should touch the axis without a sign change")
    return record("exact", num(by_chart[0]), ["sign-chart-exact", "antiderivative-grid-scan"], "0")


# -- q07: slope field -----------------------------------------------------------------------------

Equation = Callable[[float, float], float]


def q07_options(shift: Fraction) -> dict[str, tuple[str, Equation]]:
    s = num(shift)
    k = float(shift)
    return {
        "A": (rf"\(\frac{{dy}}{{dx}} = x(y + {s})\)", lambda x, y: x * (y + k)),
        "B": (rf"\(\frac{{dy}}{{dx}} = x(y - {s})\)", lambda x, y: x * (y - k)),
        "C": (rf"\(\frac{{dy}}{{dx}} = y(x - {s})\)", lambda x, y: y * (x - k)),
        "D": (rf"\(\frac{{dy}}{{dx}} = x + y - {s}\)", lambda x, y: x + y - k),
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


Q07_TASK = "Which of the following could be the differential equation?"
Q07_BINDINGS = [
    bound(
        "stem",
        r"A slope field for a differential equation \(\frac{dy}{dx} = g(x, y)\) is shown.",
    ),
    bound("figure", "x*(y-<<shift>>)", "field.expr"),
]


def check_q07() -> dict[str, Any]:
    item = load("bc-1-mcq-a-q07")
    (shift,) = inputs(item, "shift", task=Q07_TASK, bindings=Q07_BINDINGS)
    equations = q07_options(shift)
    need(spec_of(item)["field"]["expr"] == f"x*(y-{num(shift)})", "the figure's field")
    for letter, (text, _) in equations.items():
        need(item["options"][letter] == text, f"option {letter} is not the equation checked here")
    svg = (ITEMS / item["figure"]["svg"]).read_text(encoding="utf-8")
    drawn = drawn_slopes(svg)
    need(len(drawn) == 49, f"{len(drawn)} segments drawn")

    # Method 1: the drawn slope equals the equation's slope at all 49 lattice points.
    by_slope = [
        letter
        for letter, (_, g) in equations.items()
        if all(abs(drawn[p] - g(*p)) < 5e-3 * max(1.0, abs(g(*p))) for p in drawn)
    ]

    # Method 2: the long description gives only up, flat or down; the sign of the equation must
    # match at every lattice point, and the flat points must be exactly the zero set.
    signs = described_signs(item["figure"]["long_description"])
    need(len(signs) == 49, f"{len(signs)} lattice points described")
    by_sign = [
        letter
        for letter, (_, g) in equations.items()
        if all((g(*p) > 0) - (g(*p) < 0) == s for p, s in signs.items())
    ]
    need(by_slope == by_sign, f"slope {by_slope}, sign {by_sign}")
    keyed(item, by_slope)
    return record(
        "structural", item["key"], ["drawn-slope-at-every-lattice-point", "sign-pattern"], "0"
    )


# -- q18: interval of convergence -----------------------------------------------------------------


Q18_TASK = r"For which values of \(x\) does the series converge?"
Q18_BINDINGS = [
    bound(
        "stem",
        r"\(\sum_{n=<<start>>}^{\infty} "
        r"\frac{(<<coefficient>>x + <<offset>>)^n}{n \cdot <<base>>^n}\)",
    ),
]


def check_q18() -> dict[str, Any]:
    """The series sum_{n=1} (a x + b)^n / (n c^n)."""
    item = load("bc-1-mcq-a-q18")
    start, a, b, c = inputs(
        item, "start", "coefficient", "offset", "base", task=Q18_TASK, bindings=Q18_BINDINGS
    )
    need(start == 1, "the check reads the series from n = 1")

    def term(x: Fraction, n: int) -> Fraction:
        return (a * x + b) ** n / (n * c**n)

    centre = -b / a
    lo, hi = (-b - c) / a, (c - b) / a
    need(lo.denominator == hi.denominator == 1, f"the end points {lo}, {hi} are not integers")
    options = {
        "A": ("(", lo, hi, "]"),
        "B": ("[", lo, hi, ")"),
        "C": ("[", -c - 1, c - 1, ")"),  # the base x + 1 for the base 2x + 1
        "D": ("[", lo, hi, "]"),
    }
    for letter, (lb, left, right, rb) in options.items():
        need(
            item["options"][letter] == rf"\({lb}{num(left)}, {num(right)}{rb}\)",
            f"option {letter}",
        )

    # Method 1, exact: the ratio test gives |ax + b| / c (checked on exact ratios), so the radius
    # is c / a about -b / a; every term is 0 at the centre, so the series converges there. Right
    # end point: n * a_n = 1 for every n, a p-series with p = 1, so diverges. Left end point:
    # |a_n| = 1/n is strictly decreasing to 0 and the signs alternate, so the Alternating Series
    # Test gives convergence.
    ratio_ok = all(
        abs(term(x, n + 1) / term(x, n)) == abs(a * x + b) / c * Fraction(n, n + 1)
        for x in (Fraction(-1, 4), Fraction(1, 3), Fraction(-7, 5))
        for n in range(1, 40)
    )
    need(ratio_ok, "the ratio of consecutive terms is not |ax + b| / c * n / (n + 1)")
    need(all(term(centre, n) == 0 for n in range(1, 400)) and lo < centre < hi, "the centre")
    right_diverges = all(n * term(hi, n) == 1 for n in range(1, 400))
    left_terms = [term(lo, n) for n in range(1, 400)]
    left_converges = all(
        abs(left_terms[i + 1]) < abs(left_terms[i]) and left_terms[i] * left_terms[i + 1] < 0
        for i in range(len(left_terms) - 1)
    ) and abs(left_terms[-1]) < Fraction(1, 300)
    need(right_diverges and left_converges, "endpoint behaviour by exact tests")
    exact_set = ("[" if left_converges else "(", lo, hi, ")" if right_diverges else "]")

    # Method 2, numeric: the root test limit |a_n|^(1/n) -> |ax + b| / c (at n = 10^6), and
    # partial sums at each endpoint. At the right end the sums gain ln 10 from N to 10N
    # (unbounded); at the left end they settle near -ln 2 with a gap that shrinks like 1/N.
    af, bf, cf = float(a), float(b), float(c)

    def root(x: float, n: int = 10**6) -> float:
        return math.exp((n * math.log(abs(af * x + bf)) - math.log(n) - n * math.log(cf)) / n)

    need(
        all(abs(root(x) - abs(af * x + bf) / cf) < 2e-5 for x in (-1.5, 0.3, 0.9)),
        "root test",
    )

    def partial(x: float, n: int) -> float:
        total, power = 0.0, 1.0
        for k in range(1, n + 1):
            power *= (af * x + bf) / cf
            total += power / k
        return total

    gain = partial(float(hi), 100000) - partial(float(hi), 10000)
    right_numeric_diverges = abs(gain - math.log(10)) < 1e-3
    s_even, s_odd = partial(float(lo), 100000), partial(float(lo), 100001)
    left_numeric_converges = (
        abs(s_even + math.log(2)) < 1e-4
        and abs(s_odd + math.log(2)) < 1e-4
        and abs(s_even - s_odd) < 1e-4
    )
    need(right_numeric_diverges and left_numeric_converges, "endpoint behaviour by partial sums")
    numeric_set = (
        "[" if left_numeric_converges else "(",
        lo,
        hi,
        ")" if right_numeric_diverges else "]",
    )

    need(exact_set == numeric_set, f"methods disagree: {exact_set} and {numeric_set}")
    keyed(item, [k for k, v in options.items() if v == exact_set])
    return record(
        "exact",
        f"[{num(lo)}, {num(hi)})",
        ["ratio-test-exact-endpoint-tests", "root-test-partial-sums"],
        "0",
    )


# -- q23: related rates ---------------------------------------------------------------------------


Q23_TASK = (
    "At that instant, at what rate, in feet per second, is the distance between the dolly and "
    "the spotlight increasing?"
)
Q23_BINDINGS = [
    bound(
        "stem", "moving away from the foot of a vertical mast at <<dolly_speed>> feet per second."
    ),
    bound(
        "stem",
        "At one instant the dolly is <<dolly_distance>> feet from the foot of the mast and the "
        "spotlight is <<height>> feet above it.",
    ),
    bound(
        "stem",
        "A steel cable joins the spotlight to a fixed anchor on the track, <<anchor_distance>> "
        "feet from the foot of the mast, and the length of the cable is decreasing at "
        "<<cable_rate>> feet per second.",
    ),
]


def check_q23() -> dict[str, Any]:
    item = load("bc-1-mcq-a-q23")
    speed, dist, height, anchor, rate = inputs(
        item,
        "dolly_speed",
        "dolly_distance",
        "height",
        "anchor_distance",
        "cable_rate",
        task=Q23_TASK,
        bindings=Q23_BINDINGS,
    )
    options = numeric_options(item)

    # Method 1, exact: implicit differentiation of L^2 = anchor^2 + y^2 gives the rate of the
    # height from the cable, then of s^2 = x^2 + y^2 gives the rate of the separation.
    cable = Fraction(math.isqrt(int(anchor**2 + height**2)))
    need(cable**2 == anchor**2 + height**2, "the cable is not a whole number of feet")
    sep = Fraction(math.isqrt(int(dist**2 + height**2)))
    need(sep**2 == dist**2 + height**2, "the separation is not a whole number of feet")
    dy = cable / height * -rate
    exact = (dist * speed + height * dy) / sep

    # Method 2, numeric: the whole motion as functions of t, the separation differentiated by
    # Richardson-extrapolated central differences at t = 0.
    def separation(t: float) -> float:
        length = float(cable) - float(rate) * t
        y = math.sqrt(length**2 - float(anchor) ** 2)
        x = float(dist) + float(speed) * t
        return math.hypot(x, y)

    numeric = derivative(separation, 0.0)
    need(abs(numeric - float(exact)) < 1e-7, f"methods disagree: {exact} and {numeric}")

    # The distractors reproduce their named errors.
    need(options["B"] == (dist * speed - height * rate) / sep, "the cable rate as the height rate")
    need(options["C"] == dist * speed / sep, "ignored the motion of the spotlight")
    need(options["D"] == (dist * speed - height * dy) / sep, "dropped the sign of the height")
    keyed(item, [k for k, v in options.items() if v == exact])
    return record(
        "exact",
        num(exact),
        ["two-stage-implicit-differentiation", "separation-as-a-function-of-t"],
        "0",
    )


# -- numeric items --------------------------------------------------------------------------------


def premature_rounding_ok(key: float, distractors: list[float], premature: float) -> bool:
    """A solver who rounds intermediates to three places still lands nearer the key than any
    distractor by more than half the gap between them."""
    return all(abs(premature - d) - abs(premature - key) >= abs(d - key) / 2 for d in distractors)


def decimal_options(item: dict[str, Any]) -> dict[str, float]:
    return {k: float(bc_items.plain_option(v)) for k, v in item["options"].items()}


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


def calculator_path_value(
    item: dict[str, Any], first_step: list[str], integrand: str, lower: str
) -> float:
    """Follow the item's calculator path with its exact strings: a root or intersection first,
    then an integral to the three-decimal key. The strings are the ADR 0004 expressions a student
    would type, and each must equal the one rebuilt from the params (`first_step`: the expressions
    of the first step; `integrand` and the `lower` limit of the integral), so this is the check
    that they are right, short of the calculator UI (which keeps `calc_path` pending until the
    practice calculator exists)."""
    first, last = item["calculator_path"]
    interval = [float(v) for v in first["interval"]]
    given = first["exprs"] if first["op"] == "intersect" else [first["expr"]]
    need(given == first_step, f"calculator path {given} is not {first_step}")
    need(last["expr"] == integrand, f"calculator path {last['expr']} is not {integrand}")
    need(last["from"] == lower, f"calculator path starts at {last['from']}, not {lower}")
    compiled = [bc_calc_expr.compile_expr(t) for t in given]
    if first["op"] == "intersect":
        point = bisect(lambda x: compiled[0](x) - compiled[1](x), *interval)
    else:
        point = bisect(compiled[0], *interval)
    typed = float(last["to"])
    need(abs(point - typed) < 5e-7, f"the typed limit {typed} is not the root {point}")
    return gauss_kronrod(bc_calc_expr.compile_expr(last["expr"]), float(last["from"]), typed)


B09_TASK = "What is the volume, in cubic units, of the solid generated?"
B09_BINDINGS = [
    bound(
        "stem",
        r"Let \(R\) be the region in the first quadrant bounded by the \(y\)-axis and the graphs "
        r"of \(y = e^{x/<<exp_divisor>>}\) and \(y = <<line_intercept>> - x\), as shown.",
    ),
    bound("stem", r"Region \(R\) is revolved about the line \(y = <<axis_offset>>\)."),
    bound("figure", "<<line_intercept>>-x", "curves.upper.expr"),
    bound("figure", "exp(x/<<exp_divisor>>)", "curves.lower.expr"),
    bound("figure", "y = <<line_intercept>> - x", "curves.upper.label"),
    bound("figure", "y = e^(x/<<exp_divisor>>)", "curves.lower.label"),
    bound("figure", "<<axis_offset>>", "axis.y"),
    bound("figure", "line y = <<axis_offset>>", "axis.label"),
    bound("figure", "<<region_from>>", "region.from"),
    bound("figure", "intersection", "region.to"),
    bound("path", "exp(x/<<exp_divisor>>)"),
    bound("path", "<<line_intercept>>-x"),
]


def check_b_q09() -> dict[str, Any]:
    """The region between y = e^(x/d) and y = c - x, revolved about y = k."""
    item = load("bc-1-mcq-b-q09")
    d, c, k, a = inputs(
        item,
        "exp_divisor",
        "line_intercept",
        "axis_offset",
        "region_from",
        task=B09_TASK,
        bindings=B09_BINDINGS,
    )
    options = decimal_options(item)
    df, cf, kf, af = float(d), float(c), float(k), float(a)
    # The region the figure shades is the one integrated below: its upper and lower curves are the
    # line and the exponential, it starts at x = a and ends where they meet, and the axis of
    # revolution is y = k. (Opened by the J2 finding: `region.from` was in no check.)
    spec = spec_of(item)
    curves = {curve["id"]: curve["expr"] for curve in spec["curves"]}
    region = spec["region"]
    need(curves[region["upper"]] == f"{num(c)}-x", "the figure's upper curve is not the line")
    need(curves[region["lower"]] == f"exp(x/{num(d)})", "the figure's lower curve")
    need(Fraction(str(region["from"])) == a, f"the region starts at {region['from']}, not {a}")
    need(region["to"] == "intersection", "the region ends where the curves meet")
    need(Fraction(str(spec["axis"]["y"])) == k and "x" not in spec["axis"], "the figure's axis")
    need(a == 0, "the stem names the y-axis as the left edge, so the region starts at x = 0")
    # Every marked point is on its curve (to 1e-9, the spec writes ten decimals), filled, and at the
    # start of the region or the end of the curve's drawn domain; the edge points of both curves
    # and the start of the region are all marked.
    domains = {c_["id"]: [written(v) for v in c_["domain"]] for c_ in spec["curves"]}
    shown = {"upper": lambda x: float(c) - x, "lower": lambda x: math.exp(x / float(d))}
    marked = sorted((m["curve"], written(m["x"])) for m in spec["points"])
    wanted = sorted((cid, x) for cid, ends in domains.items() for x in {*ends, a})
    need(marked == wanted, f"the marked points {marked} are not the start and the ends {wanted}")
    for mark in spec["points"]:
        need(mark["mark"] == "filled", f"mark {mark} is not filled")
        at = float(written(mark["x"]))
        need(
            abs(float(written(mark["y"])) - shown[mark["curve"]](at)) < 1e-9,
            f"the point at x = {mark['x']} is not on its curve",
        )

    def curve(x: float) -> float:
        return math.exp(x / df)

    def line(x: float) -> float:
        return cf - x

    # Method 1: washers about y = k, bisection for the intersection, adaptive Gauss-Kronrod.
    c1 = bisect(lambda x: curve(x) - line(x), af, cf)
    washers = PI * gauss_kronrod(lambda x: (line(x) - kf) ** 2 - (curve(x) - kf) ** 2, af, c1)

    # Method 2: shells about y = k over the height y, Newton for the intersection, Romberg. The
    # region at height y spans x from a to d ln y (below the meeting height) or to c - y (above),
    # for y from the curve at a to the line at a.
    c2 = newton(lambda x: curve(x) - line(x), lambda x: curve(x) / df + 1, 2.0)
    top, floor, ceiling = line(c2), curve(af), line(af)
    shells = (
        2
        * PI
        * (
            romberg(lambda y: (y - kf) * (df * math.log(y) - af), floor, top)
            + romberg(lambda y: (y - kf) * (cf - y - af), top, ceiling)
        )
    )
    result = numeric_record(
        washers, shells, ["washers-bisection-gauss-kronrod", "shells-newton-romberg"]
    )

    outer, inner = num(c - k), num(-k)
    typed = calculator_path_value(
        item,
        [f"exp(x/{num(d)})", f"{num(c)}-x"],
        f"pi*(({outer}-x)^2-(exp(x/{num(d)})+{inner})^2)",
        num(a),
    )
    need(rounded_text(typed) == bc_items.plain_option(item["options"][item["key"]]), "path")

    # The distractors reproduce their named errors.
    wrong_square = PI * gauss_kronrod(lambda x: (line(x) - curve(x)) ** 2, af, c1)
    about_x_axis = PI * gauss_kronrod(lambda x: line(x) ** 2 - curve(x) ** 2, af, c1)
    wrong_inner = PI * gauss_kronrod(lambda x: (line(x) - kf) ** 2 - (curve(x) + kf) ** 2, af, c1)
    named = {"A": wrong_square, "B": about_x_axis, "D": wrong_inner}
    for letter, value in named.items():
        need(rounded_text(value) == bc_items.plain_option(item["options"][letter]), f"{letter}")
    keyed(item, [k_ for k_, v in options.items() if rounded_text(washers) == f"{v:.3f}"])

    # Rounding the meeting point to three places first must not move a solver to a distractor.
    early = PI * gauss_kronrod(
        lambda x: (line(x) - kf) ** 2 - (curve(x) - kf) ** 2, af, round_half(c1)
    )
    others = [v for letter, v in options.items() if letter != item["key"]]
    need(premature_rounding_ok(options[item["key"]], others, early), "premature rounding")
    return result


B11_TASK = (
    "What is the area of the region enclosed by the large loop, including the points inside the "
    "small loop?"
)
B11_BINDINGS = [
    bound(
        "stem",
        r"The graph of the polar curve \(r = <<base>> + <<amplitude>>\cos\theta\) for "
        r"\(<<theta_start>> \le \theta \le <<periods>>\pi\) is shown.",
    ),
    bound("stem", "The curve has a large loop that contains a small loop."),
    bound("figure", "<<base>>+<<amplitude>>*cos(x)", "polar.expr"),
    bound("figure", "<<theta_start>>", "polar.theta.0"),
    bound("figure", "<<periods>>*pi", "polar.theta.1"),
    bound("figure", "r = <<base>> + <<amplitude>> cos \u03b8", "polar.label"),
    bound("path", "<<base>>+<<amplitude>>*cos(x)"),
    bound("path", "(<<base>>+<<amplitude>>*cos(x))^2"),
]


def check_b_q11() -> dict[str, Any]:
    """The polar curve r = a + b cos(theta), and the area of the loop that contains the other."""
    item = load("bc-1-mcq-b-q11")
    a, b, start, periods = inputs(
        item, "base", "amplitude", "theta_start", "periods", task=B11_TASK, bindings=B11_BINDINGS
    )
    # The pilot draws exactly one turn, 0 to 2 pi: both loops are traced once, and every marked
    # angle (0, pi / 2, pi, 3 pi / 2) lies in the range. A shorter or longer range changes what
    # the figure shows, so it is not a binding to vary but a fact of this item.
    need(
        start == 0 and periods == 2,
        f"the range is {num(start)} to {num(periods)} pi, not 0 to 2 pi",
    )
    options = decimal_options(item)
    af, bf = float(a), float(b)
    spec = spec_of(item)["polar"]
    need(spec["expr"] == f"{num(a)}+{num(b)}*cos(x)", "the figure's curve")
    need(
        [str(v) for v in spec["theta"]] == [num(start), f"{num(periods)}*pi"], "the figure's range"
    )

    def r(theta: float) -> float:
        return af + bf * math.cos(theta)

    angles = {"0": 0.0, "pi/2": PI / 2, "pi": PI, "3*pi/2": 3 * PI / 2}
    marks = spec_of(item)["points"]
    need(sorted(str(m["theta"]) for m in marks) == sorted(angles), "the marked angles")
    for mark in marks:
        theta = angles[str(mark["theta"])]
        need(mark["mark"] == "filled", f"mark {mark} is not filled")
        need(abs(float(written(mark["r"])) - r(theta)) < 1e-9, f"the point at {mark['theta']}")

    # Method 1: bisection for the first zero of r, then adaptive Gauss-Kronrod on the area
    # integral (1/2) * 2 * integral of r^2 from 0 to the zero, the large loop being symmetric.
    zero = bisect(r, PI / 2, PI)
    by_quadrature = gauss_kronrod(lambda t: r(t) ** 2, 0.0, zero)

    # Method 2: the closed form from arccos(-a/b) and the antiderivative of
    # (a + b cos t)^2, which is a^2 t + 2ab sin t + b^2 (t / 2 + sin 2t / 4).
    c = math.acos(-af / bf)

    def anti(t: float) -> float:
        return af * af * t + 2 * af * bf * math.sin(t) + bf * bf * (t / 2 + math.sin(2 * t) / 4)

    closed = anti(c) - anti(0.0)
    result = numeric_record(
        by_quadrature, closed, ["bisection-gauss-kronrod", "arccos-closed-form"]
    )

    # A third check, not recorded: Newton and Romberg.
    third = romberg(lambda t: r(t) ** 2, 0.0, newton(r, lambda t: -bf * math.sin(t), 2.3))
    need(relative_gap(by_quadrature, third) < 1e-9, "Newton and Romberg disagree")

    typed = calculator_path_value(
        item,
        [f"{num(a)}+{num(b)}*cos(x)"],
        f"({num(a)}+{num(b)}*cos(x))^2",
        num(start),
    )
    need(rounded_text(typed) == bc_items.plain_option(item["options"][item["key"]]), "path")

    # The distractors reproduce their named errors: A integrates r, not r^2; B one half of r^2
    # from 0 to pi; D r^2 up to 2 pi - c, the second crossing of the pole, not c.
    length = gauss_kronrod(r, 0.0, zero)
    half_period = gauss_kronrod(lambda t: r(t) ** 2, 0.0, PI) / 2
    other_crossing = gauss_kronrod(lambda t: r(t) ** 2, 0.0, 2 * PI - zero)
    for letter, value in {"A": length, "B": half_period, "D": other_crossing}.items():
        need(rounded_text(value) == bc_items.plain_option(item["options"][letter]), f"{letter}")
    keyed(item, [k for k, v in options.items() if rounded_text(by_quadrature) == f"{v:.3f}"])

    early_zero = round_half(zero)
    early = gauss_kronrod(lambda t: round_half(r(t)) ** 2, 0.0, early_zero)
    others = [v for letter, v in options.items() if letter != item["key"]]
    need(premature_rounding_ok(options[item["key"]], others, early), "premature rounding")
    return result


# -- editorial items ------------------------------------------------------------------------------


Q10_TASK = "Which of the following statements describes the series?"
Q10_BINDINGS = [
    bound(
        "stem",
        r"\(\sum_{n=<<start>>}^{\infty} (-1)^{n+<<sign_offset>>} "
        r"\frac{n}{n^<<power>> + <<shift>>}\)",
    ),
]
# The four statements, whole: a check that reads a part of an option ("approach 0") accepts
# "approach 0.5", and one that drops a word ("absolutely") accepts a second true option.
Q10_STATEMENTS = {
    "A": "The series converges absolutely, since the absolute values of its terms approach 0 and "
    "eventually decrease.",
    "B": "The series diverges, since the absolute values of its terms increase from the first term "
    "to the second.",
    "C": "The series diverges, since the series of the absolute values of its terms behaves like a "
    "divergent harmonic series.",
    "D": "The series converges conditionally, since the alternating series test applies but the "
    "series of absolute values diverges.",
}


def check_q10() -> dict[str, Any]:
    """Supporting sanity check of the alternating-series statement; the check is editorial.
    The series is sum (-1)^(n + s) n / (n^p + h) from n = 1."""
    item = load("bc-1-mcq-a-q10")
    start, sign_offset, power, shift = inputs(
        item,
        "start",
        "sign_offset",
        "power",
        "shift",
        task=Q10_TASK,
        bindings=Q10_BINDINGS,
    )
    need(
        all(v.denominator == 1 for v in (start, sign_offset, power, shift)),
        "the start, the sign offset, the power and the shift are integers",
    )
    first, s0, p0 = int(start), int(sign_offset), int(power)
    need(p0 >= 2 and shift > 0, "the power is at least 2 and the shift is positive")
    terms = {n: Fraction(n) / (Fraction(n) ** p0 + shift) for n in range(first, 2000)}
    # The terms alternate in sign: (-1)^(n + s) with an integer offset s.
    signed = {n: (-1) ** (n + s0) * t for n, t in terms.items()}
    need(
        all(signed[n] * signed[n + 1] < 0 for n in range(first, 1999)), "the signs do not alternate"
    )
    # The absolute values increase from the first term to the second (option B's premise: a
    # finite number of early terms does not matter), then decrease from the second term on, and
    # approach 0.
    need(terms[first] < terms[first + 1], "the terms do not increase from the first to the second")
    need(
        all(terms[n + 1] < terms[n] for n in range(first + 1, 1999)),
        "the terms do not decrease from the second",
    )
    need(terms[1999] < Fraction(1, 1000), "the terms approach 0")
    # n * a_n >= 1/2 from the second term on, so the terms compare with the harmonic series.
    need(all(n * t >= Fraction(1, 2) for n, t in terms.items() if n > first), "absolute divergence")
    # The statements about the terms are the facts just checked: they approach 0, they increase
    # from the first term to the second, they decrease from the second, and the series of absolute
    # values diverges (a comparison with the harmonic series); so the series converges, by the
    # alternating series test, and not absolutely: it converges conditionally. Each option is
    # compared whole, after the whitespace is collapsed.
    options = item["options"]
    for letter, statement in Q10_STATEMENTS.items():
        need(
            " ".join(options[letter].split()) == statement, f"option {letter} is not {statement!r}"
        )
    keyed(item, ["D"])
    return record("none")


B04_TASK = (
    "Which of the following is the strongest statement about the number of distinct solutions "
    "that must be true?"
)
B04_BINDINGS = [
    bound(
        "stem",
        r"The function \(f\) is continuous on the closed interval \([<<x_0>>, <<x_4>>]\).",
        "0",
    ),
    bound(
        "stem",
        r"Consider the solutions of \(f(x) = <<level>>\) in the open interval "
        r"\((<<x_0>>, <<x_4>>)\).",
        "0",
    ),
    bound("stem", r"\(x\)", "1.columns.0"),
    bound("stem", r"\(f(x)\)", "1.rows.0.0"),
    *[
        bound("stem", rf"\(<<{v}_{i}>>\)", at)
        for i in range(5)
        for v, at in (("x", f"1.columns.{i + 1}"), ("f", f"1.rows.0.{i + 1}"))
    ],
]


def check_b_q04() -> dict[str, Any]:
    """Supporting sanity check of the tabular IVT statement; the check is editorial. The question
    asks for the solutions of f(x) = level, and the sign changes are those of f(x) - level."""
    item = load("bc-1-mcq-b-q04")
    names = [f"{v}_{i}" for v in "xf" for i in range(5)]
    *values, level = inputs(item, *names, "level", task=B04_TASK, bindings=B04_BINDINGS)
    xs, fs = values[:5], values[5:]
    table = item["stem"][1]
    need(
        [bc_items.plain_option(cell) for cell in table["columns"][1:]] == [num(v) for v in xs],
        "the table's x values",
    )
    need(
        [bc_items.plain_option(cell) for cell in table["rows"][0][1:]] == [num(v) for v in fs],
        "the table's f values",
    )
    need(xs == sorted(set(xs)), "the x values increase")
    heights = [f - level for f in fs]

    def sign_changes(points: list[tuple[Fraction, Fraction]]) -> int:
        return sum(1 for (_, p), (_, q) in zip(points, points[1:], strict=False) if p * q < 0)

    points = list(zip(xs, heights, strict=True))
    guaranteed = sign_changes(points)
    # The piecewise-linear function through the table has exactly `guaranteed` solutions of
    # f(x) = level. Adding a dip across the level in the middle of a subinterval without a sign
    # change gives two more, so no count other than the guaranteed minimum is forced, and "at
    # least that many" is the strongest true statement.
    flat = [i for i in range(4) if points[i][1] * points[i + 1][1] > 0]
    need(flat, "the table has no subinterval without a sign change to dip in")
    i = flat[0]
    middle = (xs[i] + xs[i + 1]) / 2
    dipped = sorted([*points, (middle, -heights[i] / abs(heights[i]))])
    possible = {guaranteed, sign_changes(dipped)}
    need(possible == {guaranteed, guaranteed + 2}, f"zero counts {possible}")
    words = {3: "three", 4: "four"}
    need(guaranteed in words and guaranteed + 1 in words, "the count has no word here")
    statements = {
        "A": ("at least", guaranteed),
        "B": ("exactly", guaranteed),
        "C": ("at least", guaranteed + 1),
        "D": ("at most", guaranteed),
    }

    def forced(kind: str, count: int) -> bool:
        holds = {"at least": lambda n: n >= count, "exactly": lambda n: n == count}
        holds["at most"] = lambda n: n <= count
        return all(holds[kind](n) for n in possible)

    for letter, (kind, count) in statements.items():
        need(
            item["options"][letter] == f"There are {kind} {words[count]} distinct solutions.",
            f"option {letter}",
        )
    true = [letter for letter, (kind, count) in statements.items() if forced(kind, count)]
    need(true == ["A"], f"the statements that must be true: {true}")
    keyed(item, true)
    return record("none")


PILOT_CHECKS = {
    "bc-1-mcq-a-q05": check_q05,
    "bc-1-mcq-a-q07": check_q07,
    "bc-1-mcq-a-q10": check_q10,
    "bc-1-mcq-a-q18": check_q18,
    "bc-1-mcq-a-q23": check_q23,
    "bc-1-mcq-b-q04": check_b_q04,
    "bc-1-mcq-b-q09": check_b_q09,
    "bc-1-mcq-b-q11": check_b_q11,
}


# -- the checks of the drafting batches (issue #355) ----------------------------------------------
# A batch lives in `tests/bc_machine_bc1_<batch>.py`, imports this module for its helpers and holds
# its own `CHECKS`. This module never imports a batch while it is being imported, so the import
# order of the two does not matter: the batches are found the first time `CHECKS` (or the name of
# a batch's check) is read.


def batch_modules() -> dict[str, Any]:
    """Every batch module by name, imported on demand."""
    found = sorted(Path(__file__).parent.glob("bc_machine_bc1_*.py"))
    return {path.stem: importlib.import_module(path.stem) for path in found}


def registries() -> dict[str, dict[str, Any]]:
    """The check registry of the pilot and of each batch, by name."""
    found = {"pilot": dict(PILOT_CHECKS)}
    found.update({name: dict(module.CHECKS) for name, module in batch_modules().items()})
    return found


def fold_in_batches() -> dict[str, Any]:
    """The checks of the pilot and of every batch as one map of item id to check. An item id in
    two registries is a conflict, not a choice."""
    merged: dict[str, Any] = {}
    for name, registry in registries().items():
        repeated = sorted(set(merged) & set(registry))
        if repeated:
            raise CheckFailure(f"{name} registers {', '.join(repeated)} again")
        merged.update(registry)
    return merged


def __getattr__(name: str) -> Any:
    """`CHECKS`, and the check functions of the batches, as names of this module (the guards read
    `machine.CHECKS` and call `getattr(machine, check.__name__)`)."""
    if name == "CHECKS":
        return fold_in_batches()
    if not name.startswith("_"):
        for module in batch_modules().values():
            if name in vars(module):
                return vars(module)[name]
    raise AttributeError(f"module {__name__!r} has no attribute {name!r}")


def records() -> dict[str, dict[str, Any]]:
    """Run every check; the result is the `machine` record of each drafted item."""
    return {item: check() for item, check in fold_in_batches().items()}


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
