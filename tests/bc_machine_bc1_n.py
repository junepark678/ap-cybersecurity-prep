"""Machine checks of batch n of bc-1 (issue #355): the calculator-active numeric slots
b-q01, b-q03, b-q05, b-q07, b-q10, b-q12 and b-q13.

The checks follow `tests/bc_machine_bc1.py` (the pilot) and reuse its helpers (`inputs`, `record`,
`numeric_record`, `calculator_path_value`, ...) and `tests/bc_machine_lib.py`. Every helper is read
from the `bc_machine_bc1` module at call time, so the generic mutation guard of
`test_bc_machine_bc1.py`, which patches `machine.load` and `machine.ITEMS`, reaches these
checks too.
`bc_machine_bc1.py` finds `CHECKS` of every `bc_machine_bc1_<batch>.py` on demand (in either
import order), so `python tests/bc_machine_bc1.py` prints the records of all drafted items.

Each check takes its inputs from the record's `params` (decision D3), rebuilds the stem's formulas
and the calculator-path strings from them, computes the answer by two methods that share no code,
reproduces every distractor from its named error, runs the premature-rounding check and types the
item's `calculator_path` strings through the ADR 0004 parser. `calc_path` stays `pending`: only the
practice calculator can run the keystrokes.
"""

from __future__ import annotations

import functools
import math
from collections.abc import Callable
from fractions import Fraction
from typing import Any

import bc_machine_bc1 as base
from apcy import bc_calc_expr, bc_items
from bc_machine_lib import (
    bisect,
    derivative,
    gauss_kronrod,
    newton,
    relative_gap,
    romberg,
    round_half,
    rounded_text,
)

PI = math.pi


def guarded(check: Callable[[], dict[str, Any]]) -> Callable[[], dict[str, Any]]:
    """A recomputation that cannot run (no sign change, a zero divisor) is a failed check, not a
    crash, so the mutation guard counts it as caught."""

    @functools.wraps(check)
    def run() -> dict[str, Any]:
        try:
            return check()
        except (ArithmeticError, ValueError, KeyError, IndexError, TypeError) as error:
            raise base.CheckFailure(f"{check.__name__}: {type(error).__name__}: {error}") from error

    return run


def option_text(item: dict[str, Any], letter: str) -> str:
    return bc_items.plain_option(item["options"][letter])


def named_options(item: dict[str, Any], named: dict[str, float]) -> None:
    """Each distractor, recomputed from its named error, is the option the record gives it."""
    for letter, value in named.items():
        base.need(
            rounded_text(value) == option_text(item, letter),
            f"option {letter} is {option_text(item, letter)}, its named error gives "
            f"{rounded_text(value)}",
        )


def key_matches(item: dict[str, Any], value: float) -> None:
    options = base.decimal_options(item)
    base.keyed(item, [k for k, v in options.items() if rounded_text(value) == f"{v:.3f}"])


def path_steps(item: dict[str, Any], ops: list[str]) -> list[dict[str, Any]]:
    steps = item["calculator_path"]
    base.need([s["op"] for s in steps] == ops, f"the calculator path is {[s['op'] for s in steps]}")
    return steps


def compiled(text: str) -> Callable[[float], float]:
    return bc_calc_expr.compile_expr(text)


def premature(value: float, item: dict[str, Any]) -> None:
    """A solver who rounds an intermediate to three places still lands nearer the key than any
    distractor by more than half the gap between them."""
    options = base.decimal_options(item)
    others = [v for letter, v in options.items() if letter != item["key"]]
    base.need(
        base.premature_rounding_ok(options[item["key"]], others, value),
        f"premature rounding gives {value}",
    )


# -- b-q01: the derivative of x e^(x/d) at a point -------------------------------------------------

B01_TASK = r"what is the instantaneous rate of change of \(f\) with respect to \(x\)?"
B01_BINDINGS = [
    base.bound("stem", r"Let \(f\) be the function defined by \(f(x) = x e^{x/<<exp_divisor>>}\)."),
    base.bound("stem", r"At \(x = <<point>>\),"),
    base.bound("path", "x*exp(x/<<exp_divisor>>)"),
]


@guarded
def check_b_q01() -> dict[str, Any]:
    """The instantaneous rate of change of f(x) = x e^(x/d) at x = p, from the product rule and
    from a central difference with Richardson steps."""
    item = base.load("bc-1-mcq-b-q01")
    d, p = base.inputs(item, "exp_divisor", "point", task=B01_TASK, bindings=B01_BINDINGS)
    df, pf = float(d), float(p)

    def f(x: float) -> float:
        return x * math.exp(x / df)

    # Method 1: the product and chain rules, f'(x) = e^(x/d) (1 + x/d).
    by_rules = math.exp(pf / df) * (1 + pf / df)
    # Method 2: central differences with two Richardson steps, which use no derivative formula.
    by_difference = derivative(f, pf)
    result = base.numeric_record(
        by_rules, by_difference, ["product-and-chain-rule", "richardson-central-difference"]
    )

    steps = path_steps(item, ["derivative"])
    step = steps[0]
    base.need(step["expr"] == f"x*exp(x/{base.num(d)})", f"calculator path {step['expr']}")
    base.need(step["at"] == base.num(p), f"calculator path at {step['at']}")
    typed = derivative(compiled(step["expr"]), float(step["at"]))
    base.need(rounded_text(typed) == option_text(item, item["key"]), "the path gives another key")

    # The distractors reproduce their named errors: the average rate of change from p to p + 1,
    # the function value, and the derivative without the chain-rule factor 1/d.
    named = {
        "B": f(pf + 1) - f(pf),
        "C": f(pf),
        "D": (1 + pf) * math.exp(pf / df),
    }
    named_options(item, named)
    key_matches(item, by_rules)

    # Rounding e^(p/d) to three places before multiplying must not move the answer.
    early = round_half(math.exp(pf / df)) * (1 + pf / df)
    premature(early, item)
    return result


# -- b-q03: the number of relative minima of f, from f' --------------------------------------------

B03_TASK = r"How many relative minima does \(f\) have on this interval?"
B03_BINDINGS = [
    base.bound(
        "stem",
        r"The derivative of a function \(f\) is given by \(f'(x) = "
        r"\frac{x}{<<slope_divisor>>} - <<amplitude>>\sin(<<frequency>>x)\) for "
        r"\(<<lower>> \le x \le <<upper>>\).",
    ),
    base.bound("stem", r"Consider the open interval \((<<lower>>, <<upper>>)\)."),
    base.bound("path", "x/<<slope_divisor>>-<<amplitude>>*sin(<<frequency>>*x)"),
]
# The windows of the two window errors: the starting window shows x up to 10, a narrower one
# up to 5.
B03_WINDOWS = {"A": 5, "B": 10}


def sign_changes(
    f: Callable[[float], float], lo: float, hi: float, steps: int
) -> list[tuple[float, bool]]:
    """Every zero of f in (lo, hi) as (x, rising): a sign change on a fine grid, then bisection."""
    xs = [lo + (hi - lo) * i / steps for i in range(steps + 1)]
    found = []
    for a, b in zip(xs, xs[1:], strict=False):
        if f(a) == 0 or f(b) == 0:
            raise base.CheckFailure("a grid point is a zero of the derivative")
        if f(a) * f(b) < 0:
            found.append((bisect(f, a, b), f(b) > 0))
    return found


@guarded
def check_b_q03() -> dict[str, Any]:
    """The relative minima of f on (lower, upper), where f'(x) = x/b - a sin(kx): the zeros of f'
    that go from negative to positive, and the local minima of the antiderivative."""
    item = base.load("bc-1-mcq-b-q03")
    b, a, k, lo, hi = base.inputs(
        item,
        "slope_divisor",
        "amplitude",
        "frequency",
        "lower",
        "upper",
        task=B03_TASK,
        bindings=B03_BINDINGS,
    )
    bf, af, kf, lof, hif = float(b), float(a), float(k), float(lo), float(hi)

    def fprime(x: float) -> float:
        return x / bf - af * math.sin(kf * x)

    def f(x: float) -> float:
        return x * x / (2 * bf) + (af / kf) * math.cos(kf * x)

    eps = 1e-6
    base.need(fprime(lof) == 0 and fprime(lof + eps) < 0, "f' is not 0 at the left end, then below")

    # Method 1: every zero of f' by a sign change and bisection; the minima are the ones from
    # negative to positive.
    zeros = sign_changes(fprime, lof + eps, hif, 19000)
    minima = [x for x, rising in zeros if rising]
    maxima = [x for x, rising in zeros if not rising]
    base.need(min(abs(x - hif) for x, _ in zeros) > 0.5, "a zero lies near the right end")
    base.need(
        min(y - x for (x, _), (y, _) in zip(zeros, zeros[1:], strict=False)) > 0.5,
        "two zeros of f' are close together",
    )

    # Method 2: f is x^2/(2b) + (a/k) cos(kx) (its derivative is f'), sampled every 0.001: a strict
    # local minimum of the samples is a relative minimum. No zero of f' is found or used.
    grid = [lof + (hif - lof) * i / 19000 for i in range(19001)]
    values = [f(x) for x in grid]
    by_samples = sum(
        1
        for i in range(1, len(values) - 1)
        if values[i] < values[i - 1] and values[i] < values[i + 1]
    )
    base.need(len(minima) == by_samples, f"{len(minima)} zeros up, {by_samples} samples down-up")
    count = len(minima)
    result = base.record(
        "numeric",
        str(count),
        ["sign-changes-of-the-derivative", "local-minima-of-the-antiderivative"],
        "0",
        active=True,
    )
    base.need(
        len(zeros) in (2 * count - 1, 2 * count)
        and count == len(maxima) + (1 if zeros[0][1] else 0),
        "the zeros do not alternate",
    )

    # The distractors reproduce their named errors: the relative maxima, and the minima in each of
    # the two windows (0, 5) and (0, 10).
    wanted = {
        "C": len(maxima),
        "A": sum(1 for x in minima if x < B03_WINDOWS["A"]),
        "B": sum(1 for x in minima if x < B03_WINDOWS["B"]),
    }
    for letter, value in wanted.items():
        base.need(option_text(item, letter) == str(value), f"option {letter} is not {value}")
    base.need(
        len({count, *wanted.values()}) == 4 and count > max(wanted.values()),
        "the key is not the largest of four different counts",
    )
    base.keyed(item, [letter for letter in "ABCD" if option_text(item, letter) == str(count)])

    # The premature-rounding check of a count: a root rounded to three places keeps its side of
    # every neighbour, f' read to three places has the same signs, and the count is unchanged.
    rounded_zeros = [round_half(x) for x, _ in zeros]
    base.need(rounded_zeros == sorted(rounded_zeros), "a rounded zero passes a neighbour")
    signs = [
        math.copysign(1.0, round_half(fprime(lof + eps + (hif - lof - eps) * i / 19000)))
        for i in range(19001)
        if round_half(fprime(lof + eps + (hif - lof - eps) * i / 19000)) != 0
    ]
    early = sum(1 for before, after in zip(signs, signs[1:], strict=False) if before < 0 < after)
    base.need(early == count, f"f' read to 3 places has {early} rises, not {count}")

    # The calculator path: the plot and the root step type the expression of f', and the root
    # step's interval holds exactly the first zero of f', a change from negative to positive.
    plot, root = path_steps(item, ["plot", "root"])
    expr = f"x/{base.num(b)}-{base.num(a)}*sin({base.num(k)}*x)"
    base.need(plot["expr"] == expr and root["expr"] == expr, f"calculator path {plot['expr']}")
    low, high = (float(v) for v in root["interval"])
    inside = [(x, up) for x, up in zeros if low < x < high]
    base.need(
        len(inside) == 1 and inside[0][1], "the root interval does not hold the first minimum"
    )
    base.need(abs(inside[0][0] - minima[0]) < 1e-12, "the root interval is not the first zero")
    base.need(compiled(expr)(low) < 0 < compiled(expr)(high), "the root interval does not bracket")
    return result


# -- b-q05: the total distance traveled along (t^2, 5 sin t) ---------------------------------------

B05_TASK = "What is the total distance traveled by the particle during this time interval?"
B05_BINDINGS = [
    base.bound(
        "stem",
        r"A particle moves in the \(xy\)-plane so that its position at time \(t\) is "
        r"\((x(t), y(t))\), where \(x(t) = t^<<x_power>>\) and \(y(t) = <<y_amplitude>>\sin t\).",
    ),
    base.bound("stem", r"Consider the time interval \(<<t_start>> \le t \le <<t_end>>\)."),
]


@guarded
def check_b_q05() -> dict[str, Any]:
    """Total distance for the position (t^p, c sin t) from t = s to t = e: the integral of the
    speed, by Gauss-Kronrod and by Romberg, with the velocity checked against differences of the
    position."""
    item = base.load("bc-1-mcq-b-q05")
    p, c, start, end = base.inputs(
        item, "x_power", "y_amplitude", "t_start", "t_end", task=B05_TASK, bindings=B05_BINDINGS
    )
    base.need(p == 2, "the velocity of the path is derived for x(t) = t^2")
    cf, sf, ef = float(c), float(start), float(end)

    def x(t: float) -> float:
        return t * t

    def y(t: float) -> float:
        return cf * math.sin(t)

    def vx(t: float) -> float:
        return 2 * t

    def vy(t: float) -> float:
        return cf * math.cos(t)

    for t in (0.3, 1.1, 2.4, 2.9):
        base.need(abs(derivative(x, t) - vx(t)) < 1e-9, "x'(t) is not the derivative of x(t)")
        base.need(abs(derivative(y, t) - vy(t)) < 1e-9, "y'(t) is not the derivative of y(t)")

    def speed(t: float) -> float:
        return math.hypot(vx(t), vy(t))

    by_quadrature = gauss_kronrod(speed, sf, ef)
    by_romberg = romberg(speed, sf, ef)
    result = base.numeric_record(
        by_quadrature, by_romberg, ["speed-gauss-kronrod", "speed-romberg"]
    )

    (step,) = path_steps(item, ["integral"])
    base.need(step["expr"] == f"sqrt((2*x)^2+({base.num(c)}*cos(x))^2)", step["expr"])
    base.need(step["from"] == base.num(start) and step["to"] == base.num(end), "path limits")
    typed = gauss_kronrod(compiled(step["expr"]), float(step["from"]), float(step["to"]))
    base.need(rounded_text(typed) == option_text(item, item["key"]), "the path gives another key")

    # The distractors reproduce their named errors: the displacement, the sum of the component
    # speeds and the integral of the square of the speed.
    named = {
        "A": math.hypot(x(ef) - x(sf), y(ef) - y(sf)),
        "C": gauss_kronrod(lambda t: abs(vx(t)) + abs(vy(t)), sf, ef),
        "D": gauss_kronrod(lambda t: vx(t) ** 2 + vy(t) ** 2, sf, ef),
    }
    named_options(item, named)
    key_matches(item, by_quadrature)

    # The velocity components read to three places first must not move the answer.
    early = gauss_kronrod(lambda t: math.hypot(round_half(vx(t)), round_half(vy(t))), sf, ef)
    premature(early, item)
    return result


# -- b-q07: the maximum of F(x) = k + the integral of 4 cos t - t/2 --------------------------------

B07_TASK = r"What is the maximum value of \(F\) on this interval?"
B07_BINDINGS = [
    base.bound(
        "stem",
        r"The function \(F\) is defined by \(F(x) = <<initial_value>> + \int_<<lower>>^x "
        r"\left(<<amplitude>>\cos t - \frac{t}{<<divisor>>}\right) dt\) on the closed interval "
        r"\(<<lower>> \le x \le <<upper>>\).",
    ),
    base.bound("path", "<<amplitude>>*cos(x)-x/<<divisor>>"),
]


@guarded
def check_b_q07() -> dict[str, Any]:
    """The maximum of F(x) = k + the integral from 0 to x of g(t) = a cos t - t/d on [0, u]:
    the candidates are the end points and the zeros of g that go from positive to negative."""
    item = base.load("bc-1-mcq-b-q07")
    k, a, d, lo, hi = base.inputs(
        item,
        "initial_value",
        "amplitude",
        "divisor",
        "lower",
        "upper",
        task=B07_TASK,
        bindings=B07_BINDINGS,
    )
    base.need(lo == 0, "the integral starts at 0, the left end of the interval")
    kf, af, df, lof, hif = float(k), float(a), float(d), float(lo), float(hi)

    def g(t: float) -> float:
        return af * math.cos(t) - t / df

    # Method 1: the zeros of g by a sign change and bisection; F from adaptive Gauss-Kronrod.
    zeros = sign_changes(g, lof + 1e-9, hif, 20000)
    base.need(len(zeros) == 3, f"g has {len(zeros)} zeros in the interval")
    base.need(min(abs(x - hif) for x, _ in zeros) > 0.5, "a zero lies near the right end")

    def by_integral(x: float) -> float:
        return kf + gauss_kronrod(g, lof, x)

    tops = [x for x, rising in zeros if not rising]
    candidates = {"left end": lof, "right end": hif, **{f"zero {i}": x for i, x in enumerate(tops)}}
    values = {name: by_integral(x) for name, x in candidates.items()}
    best = max(values, key=lambda name: values[name])
    base.need(
        best == "zero 0", f"the maximum is at the {best}, not at the first zero where g falls"
    )
    ranked = sorted(values.values())
    base.need(ranked[-1] - ranked[-2] > 0.5, "the maximum is too close to another candidate")
    first = tops[0]

    # Method 2: F from its antiderivative, F(x) = k + a sin x - x^2/(2d), searched over the whole
    # interval on its own: the largest of 200001 samples, refined by golden-section search around
    # it. It uses none of the zeros, candidates or values of method 1.
    def antiderivative(x: float) -> float:
        return kf + af * math.sin(x) - x * x / (2 * df)

    step = (hif - lof) / 200000
    samples = [antiderivative(lof + i * step) for i in range(200001)]
    top = max(range(len(samples)), key=lambda i: samples[i])
    base.need(0 < top < 200000, "the largest sample is at an end of the interval")
    peak = golden_minimum(
        lambda x: -antiderivative(x), lof + (top - 1) * step, lof + (top + 1) * step
    )
    base.need(abs(peak - first) < 1e-6, f"the search peaks at {peak}, not at the first zero")
    result = base.numeric_record(
        values[best],
        antiderivative(peak),
        ["zeros-of-the-integrand-gauss-kronrod", "antiderivative-grid-search"],
    )

    typed = base.calculator_path_value(
        item,
        [f"{base.num(a)}*cos(x)-x/{base.num(d)}"],
        f"{base.num(a)}*cos(x)-x/{base.num(d)}",
        base.num(lo),
    )
    base.need(
        rounded_text(typed + kf) == option_text(item, item["key"]),
        "the path plus the initial value gives another key",
    )

    # The distractors reproduce their named errors: the value at the right end, the value at the
    # last zero where g falls, and the integral of only the cosine term, plus the initial value.
    named = {
        "A": values["right end"],
        "B": values[f"zero {len(tops) - 1}"],
        "D": kf + af * math.sin(first),
    }
    named_options(item, named)
    key_matches(item, values[best])

    # The zero rounded to three places first must not move the answer.
    premature(by_integral(round_half(first)), item)
    return result


# -- b-q10: the absolute minimum of x^p - c x ln x + e on [l, r] -----------------------------------

B10_TASK = r"What is the absolute minimum value of \(f\) on this interval?"
B10_BINDINGS = [
    base.bound(
        "stem",
        r"Let \(f\) be the function defined by \(f(x) = x^<<power>> - <<log_coefficient>>x\ln x + "
        r"<<constant>>\).",
    ),
    base.bound("stem", r"Consider the closed interval \([<<left_end>>, <<right_end>>]\)."),
    base.bound("path", "x^<<power>>-<<log_coefficient>>*x*ln(x)+<<constant>>"),
]


def golden_minimum(f: Callable[[float], float], lo: float, hi: float) -> float:
    """The minimiser of a unimodal f on [lo, hi] by golden-section search (no derivative)."""
    ratio = (math.sqrt(5) - 1) / 2
    left, right = hi - ratio * (hi - lo), lo + ratio * (hi - lo)
    for _ in range(200):
        if f(left) < f(right):
            hi, right = right, left
            left = hi - ratio * (hi - lo)
        else:
            lo, left = left, right
            right = lo + ratio * (hi - lo)
    return (lo + hi) / 2


@guarded
def check_b_q10() -> dict[str, Any]:
    """The absolute minimum of f(x) = x^p - c x ln x + e on [l, r]: the least of the end-point
    values and the value at the interior zero of f'."""
    item = base.load("bc-1-mcq-b-q10")
    p, c, e, left, right = base.inputs(
        item,
        "power",
        "log_coefficient",
        "constant",
        "left_end",
        "right_end",
        task=B10_TASK,
        bindings=B10_BINDINGS,
    )
    pf, cf, ef, lf, rf = float(p), float(c), float(e), float(left), float(right)

    def f(x: float) -> float:
        return x**pf - cf * x * math.log(x) + ef

    def fprime(x: float) -> float:
        return pf * x ** (pf - 1) - cf * (math.log(x) + 1)

    # Method 1: the zero of f' by bisection (one sign change, from negative to positive), then the
    # least of the three candidate values.
    base.need(fprime(lf) < 0 < fprime(rf), "f' does not change from negative to positive")
    mid = bisect(fprime, lf, rf)
    candidates = {"left": f(lf), "right": f(rf), "critical": f(mid)}
    best = min(candidates, key=lambda name: candidates[name])
    base.need(best == "critical", f"the least candidate is the {best} end, not the critical point")

    # Method 2: golden-section search on f itself (it falls and then rises on the interval), with
    # no derivative.
    other = golden_minimum(f, lf, rf)
    base.need(abs(fprime(other)) < 1e-6, "the search did not reach the zero of f'")
    result = base.numeric_record(
        candidates["critical"], f(other), ["critical-point-bisection", "golden-section-search"]
    )

    expr = f"x^{base.num(p)}-{base.num(c)}*x*ln(x)+{base.num(e)}"
    extremum, evaluate = path_steps(item, ["extremum", "evaluate"])
    base.need(extremum["expr"] == expr and evaluate["expr"] == expr, "calculator path expression")
    base.need(extremum["interval"] == [base.num(left), base.num(right)], "path interval")
    base.need(evaluate["at"] == base.num(left), f"the path evaluates at {evaluate['at']}")
    found = golden_minimum(compiled(expr), *(float(v) for v in extremum["interval"]))
    typed = min(compiled(expr)(found), compiled(expr)(float(evaluate["at"])), f(rf))
    base.need(rounded_text(typed) == option_text(item, item["key"]), "the path gives another key")

    # The distractors reproduce their named errors: the x-coordinate of the minimum, the smaller
    # of the end-point values and the largest value on the interval.
    named = {
        "A": mid,
        "C": min(candidates["left"], candidates["right"]),
        "D": max(candidates.values()),
    }
    named_options(item, named)
    key_matches(item, candidates["critical"])

    # The critical point rounded to three places first must not move the answer.
    premature(f(round_half(mid)), item)
    return result


# -- b-q12: the derivative of an inverse function at a point ---------------------------------------

B12_TASK = r"What is the value of \(g'(c)\)?"
B12_BINDINGS = [
    base.bound(
        "stem",
        r"The function \(f\) is defined by "
        r"\(f(x) = <<linear_coefficient>>x + e^{x/<<exp_divisor>>}\) for all real numbers \(x\).",
    ),
    base.bound("stem", r"Let \(g\) be the inverse function of \(f\), and let \(c = <<target>>\)."),
    base.bound("path", "<<linear_coefficient>>*x+exp(x/<<exp_divisor>>)"),
]


@guarded
def check_b_q12() -> dict[str, Any]:
    """g'(c) for g the inverse of f(x) = a x + e^(x/b): 1 / f'(g(c)), and a difference quotient of
    the inverse itself."""
    item = base.load("bc-1-mcq-b-q12")
    a, b, c = base.inputs(
        item, "linear_coefficient", "exp_divisor", "target", task=B12_TASK, bindings=B12_BINDINGS
    )
    af, bf, cf = float(a), float(b), float(c)

    def f(x: float) -> float:
        return af * x + math.exp(x / bf)

    def fprime(x: float) -> float:
        return af + math.exp(x / bf) / bf

    base.need(af > 0, "f is increasing, so it has an inverse")

    def inverse(y: float) -> float:
        return bisect(lambda x: f(x) - y, -50.0, 50.0)

    # Method 1: the preimage by bisection and the reciprocal of f' there.
    preimage = inverse(cf)
    by_formula = 1 / fprime(preimage)
    # Method 2: Newton for the preimage, and the derivative of the inverse by central differences
    # of the inverse function itself (no use of f').
    second = newton(lambda x: f(x) - cf, lambda x: af + math.exp(x / bf) / bf, 1.0)
    base.need(abs(second - preimage) < 1e-12, "the two preimages differ")
    by_difference = derivative(inverse, cf, h=0.1)
    result = base.numeric_record(
        by_formula,
        by_difference,
        ["reciprocal-of-f-prime-at-the-preimage", "difference-of-the-inverse"],
    )

    root, deriv = path_steps(item, ["root", "derivative"])
    expr = f"{base.num(a)}*x+exp(x/{base.num(b)})"
    base.need(root["expr"] == f"{expr}-{base.num(c)}", f"calculator path {root['expr']}")
    base.need(deriv["expr"] == expr, f"calculator path {deriv['expr']}")
    low, high = (float(v) for v in root["interval"])
    typed_root = bisect(compiled(root["expr"]), low, high)
    base.need(abs(float(deriv["at"]) - typed_root) < 5e-7, "the typed point is not the root")
    typed = 1 / derivative(compiled(deriv["expr"]), float(deriv["at"]))
    base.need(rounded_text(typed) == option_text(item, item["key"]), "the path gives another key")

    # The distractors reproduce their named errors: f' at c instead of at g(c), f' without the
    # chain-rule factor 1/b of the exponential, and g(c) itself.
    named = {
        "A": 1 / fprime(cf),
        "B": 1 / (af + math.exp(preimage / bf)),
        "D": preimage,
    }
    named_options(item, named)
    key_matches(item, by_formula)

    # The preimage rounded to three places first must not move the answer.
    premature(1 / fprime(round_half(preimage)), item)
    return result


# -- b-q13: the actual error of a Taylor polynomial of sin(kx) -------------------------------------

B13_TASK = r"What is the actual error, \(\left|f(c) - P(c)\right|\)?"
B13_BINDINGS = [
    base.bound(
        "stem",
        r"Let \(P\) be the Taylor polynomial of degree \(n = <<degree>>\) for "
        r"\(f(x) = \sin(<<frequency>>x)\) about \(x = <<center>>\), and let \(c = <<point>>\).",
    ),
    base.bound("path", "abs(sin(<<frequency>>*x)-(<<frequency>>*x-4*x^3/3))"),
]


@guarded
def check_b_q13() -> dict[str, Any]:
    """The error of the third-degree Maclaurin polynomial of sin(kx) at x = c: the difference of
    the function and the polynomial, and the sum of the omitted terms of the series."""
    item = base.load("bc-1-mcq-b-q13")
    n, k, center, c = base.inputs(
        item, "degree", "frequency", "center", "point", task=B13_TASK, bindings=B13_BINDINGS
    )
    base.need(n == 3 and center == 0 and k == 2, "the polynomial is derived for degree 3, k = 2")
    kf, cf = float(k), float(c)
    cubic = Fraction(k**3, 6)  # the coefficient of x^3: k^3 / 3!

    def polynomial(x: float) -> float:
        return kf * x - float(cubic) * x**3

    # Method 1: the function minus the polynomial.
    direct = abs(math.sin(kf * cf) - polynomial(cf))
    # Method 2: the tail of the series of the sine, the terms of degree 5, 7, ... added up.
    tail = sum(
        (-1) ** j * (kf * cf) ** (2 * j + 1) / math.factorial(2 * j + 1) for j in range(2, 40)
    )
    result = base.numeric_record(
        direct, abs(tail), ["function-minus-polynomial", "sum-of-the-omitted-terms"]
    )
    base.need(relative_gap(direct, abs(tail)) < 1e-12, "the tail is not the error")

    (step,) = path_steps(item, ["evaluate"])
    base.need(
        step["expr"]
        == f"abs(sin({base.num(k)}*x)-({base.num(k)}*x-{cubic.numerator}*x^3/{cubic.denominator}))",
        f"calculator path {step['expr']}",
    )
    base.need(step["at"] == base.num(c), f"the path evaluates at {step['at']}")
    typed = compiled(step["expr"])(float(step["at"]))
    base.need(rounded_text(typed) == option_text(item, item["key"]), "the path gives another key")

    # The distractors reproduce their named errors: the polynomial of sin x with no 2x in it, the
    # Lagrange bound with the largest fourth derivative k^4, and the polynomial 2x alone.
    named = {
        "A": abs(math.sin(kf * cf) - (cf - cf**3 / 6)),
        "C": kf**4 * cf**4 / math.factorial(4),
        "D": abs(math.sin(kf * cf) - kf * cf),
    }
    named_options(item, named)
    key_matches(item, direct)

    # The function value and the polynomial value read to three places first: the difference
    # must not move the answer.
    premature(abs(round_half(math.sin(kf * cf)) - round_half(polynomial(cf))), item)
    return result


CHECKS: dict[str, Callable[[], dict[str, Any]]] = {
    "bc-1-mcq-b-q01": check_b_q01,
    "bc-1-mcq-b-q03": check_b_q03,
    "bc-1-mcq-b-q05": check_b_q05,
    "bc-1-mcq-b-q07": check_b_q07,
    "bc-1-mcq-b-q10": check_b_q10,
    "bc-1-mcq-b-q12": check_b_q12,
    "bc-1-mcq-b-q13": check_b_q13,
}
