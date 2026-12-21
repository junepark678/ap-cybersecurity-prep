"""Author-side exact checks for the fifteen Form 1 Batch E items."""

from __future__ import annotations

import math
from collections.abc import Callable
from fractions import Fraction
from typing import Any

import bc_machine_bc1 as pilot
import yaml
from bc_machine_bc1 import bound, keyed, need, num, numeric_options, record
from bc_machine_lib import agreement_text, bisect, derivative, gauss_kronrod, relative_gap


def read(short: str, *names: str) -> tuple[dict[str, Any], list[Fraction]]:
    item = pilot.load(f"bc-1-mcq-{short}")
    task, bindings = STEM[short]
    return item, pilot.inputs(item, *names, task=task, bindings=bindings)


def exact(
    item: dict[str, Any],
    answer: Fraction,
    numeric: float,
    methods: tuple[str, str],
    errors: dict[str, Fraction],
) -> dict[str, Any]:
    options = numeric_options(item)
    keyed(item, [letter for letter, value in options.items() if value == answer])
    need(len(errors) == len(item["distractors"]), "each distractor needs a computation")
    for distractor in item["distractors"]:
        error = distractor["error"]
        need(
            error in errors and options[distractor["option"]] == errors[error],
            f"option for {error}",
        )
    gap = relative_gap(float(answer), numeric)
    need(gap < 1e-8, f"exact and numeric methods disagree: {answer}, {numeric}")
    return record("exact", num(answer), list(methods), agreement_text(gap))


def check_q02() -> dict[str, Any]:
    item, (center, square, rate, root, scale) = read(
        "a-q02", "center", "square", "rate", "root", "scale"
    )
    need(center == 0 and square == root**2 and root > 0, "the numerator must vanish at zero")
    # Rationalizing gives rate / (scale * (sqrt(square + rate*x) + root)).
    answer = rate / (2 * root * scale)
    numeric = derivative(lambda x: math.sqrt(float(square) + float(rate) * x), 0) / float(scale)
    return exact(
        item,
        answer,
        numeric,
        ("exact-conjugate", "numeric-square-root-derivative"),
        {
            "reverse-limit-quotient": 1 / answer,
            "omit-denominator-coefficient": rate / (2 * root),
            "omit-conjugate-factor": rate / scale,
        },
    )


def check_q03() -> dict[str, Any]:
    item, (lo, base, amplitude, rate) = read("a-q03", "lo", "base", "amplitude", "rate")
    need(lo == 0 and rate.denominator == 1, "the endpoint exponentials must be rational")
    upper = base ** int(rate)
    lower = Fraction(1)
    answer = amplitude * (upper - lower) / rate
    numeric = gauss_kronrod(
        lambda x: float(amplitude) * math.exp(float(rate) * x), float(lo), math.log(float(base))
    )
    return exact(
        item,
        answer,
        numeric,
        ("exponential-antiderivative", "gauss-kronrod"),
        {
            "drop-exponent-coefficient-at-bound": amplitude * (base - lower) / rate,
            "add-endpoint-values": amplitude * (upper + lower) / rate,
            "drop-chain-rule-divisor": amplitude * (upper - lower),
        },
    )


def check_q04() -> dict[str, Any]:
    item, (start, scale, ratio) = read("a-q04", "start", "scale", "ratio")
    need(start.denominator == 1 and 0 < ratio < 1, "convergent geometric series")
    first = scale * ratio ** int(start)
    answer = first / (1 - ratio)
    numeric = math.fsum(
        float(scale) * float(ratio) ** n for n in range(int(start), int(start) + 256)
    )
    return exact(
        item,
        answer,
        numeric,
        ("shifted-geometric-sum", "numeric-partial-sum"),
        {
            "first-term-only": first,
            "divide-by-ratio": first / ratio,
            "ignore-starting-index": scale / (1 - ratio),
        },
    )


def check_q06() -> dict[str, Any]:
    item, (left, at, right, *cells) = read(
        "a-q06", "x_a", "at", "x_c", "f_a", "f_b", "f_c", "d_a", "d_b", "d_c"
    )
    xs = [left, at, right]
    fs, ds = cells[:3], cells[3:]
    inner = fs[1]
    outer = xs.index(inner)
    predecessor = fs.index(at)
    answer = ds[outer] * ds[1]

    # Construct the smooth interpolant through the tabulated values and slopes.
    # The derivative of the composition at the input is independent of the interpolant chosen.
    def f(x: float) -> float:
        index = int(x >= float(at))
        width = float(xs[index + 1] - xs[index])
        t = (x - float(xs[index])) / width
        return (
            (1 + 2 * t) * (1 - t) ** 2 * float(fs[index])
            + t * (1 - t) ** 2 * width * float(ds[index])
            + t * t * (3 - 2 * t) * float(fs[index + 1])
            + t * t * (t - 1) * width * float(ds[index + 1])
        )

    h = 1e-6
    slopes = [(f(f(float(at) + step)) - f(f(float(at) - step))) / (2 * step) for step in (h, h / 2)]
    numeric = 2 * slopes[1] - slopes[0]
    return exact(
        item,
        answer,
        numeric,
        ("table-chain-rule", "numeric-hermite-composition"),
        {
            "look-up-input-in-wrong-direction": ds[predecessor] * ds[1],
            "reuse-inner-derivative": ds[1] ** 2,
            "use-inner-function-value": ds[outer] * inner,
        },
    )


def check_q08() -> dict[str, Any]:
    item, (p, q, r, s, at) = read("a-q08", "x_trig", "x_linear", "y_trig", "y_linear", "at")
    need(at == 0, "the exact cosine value is one")
    dx, dy = p + q, r + s
    need(dx != 0 and dy != 0, "both velocity components must be nonzero")
    h = 1e-4

    # The curve is odd, so centered secants use the same ratio as a secant from the origin.
    def secant(step: float) -> float:
        return (float(r) * math.sin(step) + float(s) * step) / (
            float(p) * math.sin(step) + float(q) * step
        )

    numeric = (4 * secant(h / 2) - secant(h)) / 3
    return exact(
        item,
        dy / dx,
        numeric,
        ("parametric-velocity-ratio", "numeric-parametric-secant"),
        {
            "reverse-velocity-ratio": dx / dy,
            "negate-vertical-sine-derivative": (-r + s) / dx,
            "drop-vertical-linear-term": r / dx,
        },
    )


def check_q11() -> dict[str, Any]:
    item, (at, rate, constant, scale, power) = read(
        "a-q11", "at", "rate", "constant", "scale", "power"
    )
    need(at == 0 and constant == 1 and power == 2, "both cancellations must leave a quadratic")
    answer = rate**2 / (scale * power)
    # At a nonzero sample, compare against the numerator with the exponential linearized.
    sample = Fraction(1, 10)
    linear_numerator = (1 + rate * sample) - constant - rate * sample

    # Average the two sides of the limit to cancel the odd error term, then extrapolate in h².
    def centered(h: float) -> float:
        t = float(rate) * h
        return (math.expm1(t) + math.expm1(-t)) / (2 * float(scale) * h**2)

    numeric = (4 * centered(0.0005) - centered(0.001)) / 3
    return exact(
        item,
        answer,
        numeric,
        ("twice-lhopital", "numeric-centered-limit"),
        {
            "truncate-exponential-at-linear-term": linear_numerator
            / (scale * sample ** int(power)),
            "reverse-final-quotient": 1 / answer,
            "drop-denominator-coefficient": rate**2 / power,
        },
    )


def check_q13() -> dict[str, Any]:
    item, (offset, a, b, power, frequency, lo, hi) = read(
        "a-q13", "offset", "a", "b", "power", "frequency", "lo", "hi"
    )
    need(power == 2 and frequency > 0 and (frequency * (hi - lo)).denominator == 1, "full periods")

    def func(x: float) -> float:
        angle = float(frequency) * math.pi * x
        return float(offset) + float(a) * math.cos(angle) ** 2 + float(b) * math.sin(angle) ** 2

    numeric = gauss_kronrod(func, float(lo), float(hi)) / float(hi - lo)
    return exact(
        item,
        offset + (a + b) / 2,
        numeric,
        ("double-angle-averages", "gauss-kronrod"),
        {
            "assume-both-squares-cancel": offset,
            "assume-sine-square-cancels": offset + a / 2,
            "assume-cosine-square-cancels": offset + b / 2,
        },
    )


def check_q14() -> dict[str, Any]:
    item, (shift,) = read("a-q14", "shift")
    edge = shift - 2
    positive = rf"({num(edge)},\infty)"
    expected = {
        "select-negative-second-derivative": rf"(-\infty,{num(edge)})",
        "test-first-derivative": rf"({num(shift - 1)},\infty)",
        "test-original-function": rf"({num(shift)},\infty)",
    }
    options = item["options"]
    keyed(item, [letter for letter, value in options.items() if value == rf"\({positive}\)"])
    for distractor in item["distractors"]:
        need(
            options[distractor["option"]] == rf"\({expected[distractor['error']]}\)",
            "concavity distractor differs from its computed interval",
        )

    def second(x: float) -> float:
        return derivative(lambda u: derivative(lambda v: (v - float(shift)) * math.exp(v), u), x)

    left, right = float(shift) - 3, float(shift)
    need(second(left) < 0 < second(right), "the numerical concavity change must be up")
    gap = relative_gap(float(edge), bisect(second, left, right))
    need(gap < 1e-8, "numerical concavity boundary disagrees with the exact boundary")
    return record(
        "exact",
        positive.replace(r"\infty", "∞"),
        ["second-derivative-sign", "numeric-second-derivative-root"],
        agreement_text(gap),
    )


def check_q16() -> dict[str, Any]:
    item, (at, base, step, scale) = read("a-q16", "at", "base", "step", "scale")
    need(at == 0 and base > 0, "the difference quotient must be based at h=0")
    numeric = derivative(lambda h: math.log(float(base) + float(step) * h), 0) / float(scale)
    return exact(
        item,
        step / (scale * base),
        numeric,
        ("scaled-log-derivative", "numeric-log-differences"),
        {
            "drop-inner-increment-scale": 1 / (scale * base),
            "ignore-increment-ratio": 1 / base,
            "drop-logarithm-derivative-factor": step / scale,
        },
    )


def check_q19() -> dict[str, Any]:
    item, (power, a, b, level, x, y) = read("a-q19", "power", "a", "b", "level", "x", "y")
    need(
        power == 2 and x * x + a * y * y + b * x == level and y > 0 and a > 0,
        "positive branch through point",
    )
    denominator = power * a * y
    answer = -(power * x + b) / denominator
    numeric = derivative(
        lambda u: math.sqrt((float(level) - u * u - float(b) * u) / float(a)), float(x)
    )
    return exact(
        item,
        answer,
        numeric,
        ("implicit-differentiation", "numeric-explicit-branch"),
        {
            "drop-power-rule-multiplier": -(x + b) / denominator,
            "omit-linear-term-derivative": -power * x / denominator,
            "wrong-sign-when-isolating": -answer,
        },
    )


def check_q21() -> dict[str, Any]:
    item, (lo, scale, shift, power) = read("a-q21", "lo", "scale", "shift", "power")
    need(lo + shift > 0 and power.denominator == 1 and power > 1, "convergent shifted power")
    base = lo + shift
    magnitude = int(power)
    upper_reciprocal = Fraction(0)  # The reciprocal of x + shift tends to zero.
    upper_value = -scale * upper_reciprocal ** (magnitude - 1) / (power - 1)
    answer = upper_value + scale / ((power - 1) * base ** (magnitude - 1))

    # x = lo + t/(1-t) maps the half-line to a finite integration interval.
    def transformed(t: float) -> float:
        return float(scale) * (1 - t) ** (magnitude - 2) / (float(base) * (1 - t) + t) ** magnitude

    numeric = gauss_kronrod(transformed, 0, 1)
    return exact(
        item,
        answer,
        numeric,
        ("improper-power-antiderivative", "compactified-gauss-kronrod"),
        {
            "evaluate-at-infinity-only": upper_value,
            "keep-original-power": scale / ((power - 1) * base**magnitude),
            "divide-by-original-power": scale / (power * base ** (magnitude - 1)),
        },
    )


def check_q27() -> dict[str, Any]:
    item, (lo, hi, offset, axis, peak_x, peak_y, crossing, trough_x, trough_y) = read(
        "a-q27",
        "lo",
        "hi",
        "offset",
        "axis",
        "peak_x",
        "peak_y",
        "crossing",
        "trough_x",
        "trough_y",
    )
    spec = pilot.spec_of(item)
    (curve,) = spec["curves"]
    vertices = [(lo, axis), (peak_x, peak_y), (crossing, axis), (trough_x, trough_y), (hi, axis)]
    xs, ys = zip(*vertices, strict=True)
    need(
        list(xs) == sorted(set(xs)) and (xs[0], xs[-1]) == (lo, hi),
        "ordered vertices span the integral",
    )
    need(tuple(curve["domain"]) == (lo, hi), "the curve domain spans the integral")
    need(axis == 0 and peak_y > axis > trough_y, "signed triangular lobes")
    marks = [(Fraction(p["x"]), Fraction(p["y"])) for p in spec["points"]]
    need(
        marks == vertices
        and all(p["mark"] == "filled" and p["curve"] == curve["id"] for p in spec["points"]),
        "the marked vertices must be exact and filled",
    )

    signed = ((xs[2] - lo) * ys[1] + (hi - xs[2]) * ys[3]) / 2
    constant = offset * (hi - lo)
    numeric = 0.0
    for (x0, y0), (x1, y1) in zip(vertices, vertices[1:], strict=False):
        a, b = float(x0), float(x1)
        # Midpoint quadrature on each shifted linear segment.
        midpoint = (a + b) / 2
        height = float(y0) + (midpoint - a) * float(y1 - y0) / (b - a)
        numeric -= (b - a) * (height + float(offset))
    return exact(
        item,
        -signed - constant,
        numeric,
        ("oriented-signed-triangles", "numeric-midpoints-on-shifted-graph"),
        {
            "reverse-only-constant-integral": signed - constant,
            "add-constant-once": -signed - offset,
            "omit-constant-integral": -signed,
        },
    )


def check_q29() -> dict[str, Any]:
    item, (a, b, divisor) = read("a-q29", "a", "b", "divisor")
    need(divisor == 4 and a + b != 0 and a * b != 0, "the tangent uses equal sine and cosine")
    # Each product of two angular factors at pi/4 has magnitude 1/2.
    dx = ((a - b) - (a + b)) / 2
    dy = ((a - b) + (a + b)) / 2
    x_at_angle, y_at_angle = (a + b) / 2, (a + b) / 2
    angle = math.pi / float(divisor)

    def radial(t: float) -> float:
        return float(a) * math.sin(t) + float(b) * math.cos(t)

    x_slope = derivative(lambda t: radial(t) * math.cos(t), angle)
    y_slope = derivative(lambda t: radial(t) * math.sin(t), angle)
    return exact(
        item,
        dy / dx,
        y_slope / x_slope,
        ("exact-polar-product-rule", "numeric-cartesian-velocity"),
        {
            "invert-parametric-slope": dx / dy,
            "use-radial-line-slope": y_at_angle / x_at_angle,
            "take-absolute-slope": abs(dy / dx),
        },
    )


def check_b_q02() -> dict[str, Any]:
    names = [f"{quantity}_{column}" for quantity in ("t", "r") for column in "abcd"]
    item, values = read("b-q02", *names)
    xs, rates = values[:4], values[4:]
    need(xs == sorted(set(xs)), "recorded times must increase")
    widths = [b - a for a, b in zip(xs, xs[1:], strict=False)]
    pairs = list(zip(rates, rates[1:], strict=False))
    areas = [w * (left + right) / 2 for w, (left, right) in zip(widths, pairs, strict=True)]
    numeric = math.fsum(
        gauss_kronrod(lambda t: float(left) + t * float(right - left), 0, 1) * float(w)
        for w, (left, right) in zip(widths, pairs, strict=True)
    )
    return exact(
        item,
        sum(areas),
        numeric,
        ("unequal-width-trapezoids", "numeric-piecewise-linear-flow"),
        {
            "omit-last-subinterval": sum(areas[:-1]),
            "use-right-endpoints": sum(
                w * right for w, (_, right) in zip(widths, pairs, strict=True)
            ),
            "assume-equal-widths": (xs[-1] - xs[0])
            / len(widths)
            * sum((left + right) / 2 for left, right in pairs),
        },
    )


def check_b_q08() -> dict[str, Any]:
    item, (rate, one, capacity, initial) = read("b-q08", "rate", "one", "capacity", "initial")
    peak_level = one * capacity / 2
    need(rate > 0 and capacity > 0 and 0 < initial < peak_level, "the peak must be reached")

    # Locate the peak by a numerical derivative of the growth function, independently of its roots.
    def growth(area: float) -> float:
        return float(rate) * area * (float(one) - area / float(capacity))

    numeric = bisect(
        lambda a: derivative(growth, a), float(initial), float(one * capacity)
    ) - float(initial)
    return exact(
        item,
        peak_level - initial,
        numeric,
        ("growth-quadratic-vertex", "numeric-growth-rate-stationary-point"),
        {
            "report-starting-area": initial,
            "use-total-growth-to-capacity": one * capacity - initial,
            "report-maximum-growth-rate": rate * peak_level * (one - peak_level / capacity),
        },
    )


CHECKS: dict[str, Callable[[], dict[str, Any]]] = {
    f"bc-1-mcq-{short}": check
    for short, check in (
        ("a-q02", check_q02),
        ("a-q03", check_q03),
        ("a-q04", check_q04),
        ("a-q06", check_q06),
        ("a-q08", check_q08),
        ("a-q11", check_q11),
        ("a-q13", check_q13),
        ("a-q14", check_q14),
        ("a-q16", check_q16),
        ("a-q19", check_q19),
        ("a-q21", check_q21),
        ("a-q27", check_q27),
        ("a-q29", check_q29),
        ("b-q02", check_b_q02),
        ("b-q08", check_b_q08),
    )
}


def records() -> dict[str, dict[str, Any]]:
    return {name: check() for name, check in CHECKS.items()}


# The check pins each task and binding template independently of the item record.
STEM = {
    "a-q02": (
        "Evaluate the limit.",
        [
            bound(
                "stem",
                "Evaluate the limit. \\(\\lim_{x\\to <<"
                "center>>}\\frac{\\sqrt{<<square>>+<<rate>>x}-<<root>>}{<<scale>>x}\\).",
                "0",
            ),
        ],
    ),
    "a-q03": (
        "Evaluate the integral.",
        [
            bound(
                "stem",
                "Evaluate the integral. \\(\\int_{<<lo>>}^{\\ln"
                " <<base>>}<<amplitude>>e^{<<rate>>x}\\,dx\\).",
                "0",
            ),
        ],
    ),
    "a-q04": (
        "Find the sum of the series.",
        [
            bound(
                "stem",
                "Find the sum of the series. \\(\\sum_"
                "{n=<<start>>}^{\\infty}<<scale>>(<<ratio>>)^n\\).",
                "0",
            ),
        ],
    ),
    "a-q06": (
        "Find the indicated derivative.",
        [
            bound(
                "stem",
                "The table gives values of the differentiable function \\(f\\) and its"
                " derivative. Let \\(g(x)=f(f(x))\\). Find the indicated derivative."
                " \\(g'(<<at>>)\\)",
                "0",
            ),
            bound("stem", "\\(x\\)", "1.columns.0"),
            bound("stem", "\\(<<x_a>>\\)", "1.columns.1"),
            bound("stem", "\\(<<at>>\\)", "1.columns.2"),
            bound("stem", "\\(<<x_c>>\\)", "1.columns.3"),
            bound("stem", "\\(f(x)\\)", "1.rows.0.0"),
            bound("stem", "\\(<<f_a>>\\)", "1.rows.0.1"),
            bound("stem", "\\(<<f_b>>\\)", "1.rows.0.2"),
            bound("stem", "\\(<<f_c>>\\)", "1.rows.0.3"),
            bound("stem", "\\(f'(x)\\)", "1.rows.1.0"),
            bound("stem", "\\(<<d_a>>\\)", "1.rows.1.1"),
            bound("stem", "\\(<<d_b>>\\)", "1.rows.1.2"),
            bound("stem", "\\(<<d_c>>\\)", "1.rows.1.3"),
        ],
    ),
    "a-q08": (
        "Find the tangent slope at the indicated parameter.",
        [
            bound(
                "stem",
                "A curve is given by \\(x=<<x_trig>>\\sin t+<<x_linear>>t\\) and"
                " \\(y=<<y_trig>>\\sin t+<<y_linear>>t\\). Find the tangent slope at the"
                " indicated parameter. \\(t=<<at>>\\)",
                "0",
            ),
        ],
    ),
    "a-q11": (
        "Evaluate the limit.",
        [
            bound(
                "stem",
                "Evaluate the limit. \\(\\lim_{x\\to <<"
                "at>>}\\frac{e^{<<rate>>x}-<<constant>>-<<rate>>x}{<<scale>>x^{<<power>>}}\\).",
                "0",
            ),
        ],
    ),
    "a-q13": (
        "Find the average value on the given interval.",
        [
            bound(
                "stem",
                "Find the average value on the given interval."
                " \\(f(x)=<<offset>>+<<a>>\\cos^{<<power>>}(<<frequency>>\\pi"
                " x)+<<b>>\\sin^{<<power>>}(<<frequency>>\\pi x)\\) on \\([<<lo>>,<<hi>>]\\).",
                "0",
            ),
        ],
    ),
    "a-q14": (
        "concave up?",
        [
            bound(
                "stem",
                "What are all values of \\(x\\) for which the graph of "
                "\\(f(x)=(x-<<shift>>)e^x\\) is concave up?",
                "0",
            ),
        ],
    ),
    "a-q16": (
        "What is the value of the limit?",
        [
            bound(
                "stem",
                "The limit \\(\\lim_{h\\to <<at>>}\\frac{\\ln(<<base>>+<<step>>h)-\\ln"
                " <<base>>}{<<scale>>h}\\) is a constant multiple of a derivative. What is"
                " the value of the limit?",
                "0",
            ),
        ],
    ),
    "a-q19": (
        "Find the slope at that point.",
        [
            bound(
                "stem",
                "The curve \\(x^{<<power>>}+<<a>>y^{<<power>>}+<<b>>x=<<level>>\\) passes"
                " through \\((<<x>>,<<y>>)\\). Find the slope at that point.",
                "0",
            ),
        ],
    ),
    "a-q21": (
        "Evaluate the integral.",
        [
            bound(
                "stem",
                "Evaluate the integral. \\(\\int_{<<lo"
                ">>}^{\\infty}\\frac{<<scale>>}{(x+<<shift>>)^{<<power>>}}\\,dx\\).",
                "0",
            ),
        ],
    ),
    "a-q27": (
        "Evaluate the integral.",
        [
            bound(
                "stem",
                "The graph of \\(f\\) consists of the line segments shown. Evaluate the"
                " integral. \\(\\int_{<<hi>>}^{<<lo>>}(f(x)+<<offset>>)\\,dx\\).",
                "0",
            ),
            bound("figure", "y = f(x)", "curves.f.label"),
            bound("figure", "<<lo>>", "curves.f.data.0.0"),
            bound("figure", "<<axis>>", "curves.f.data.0.1"),
            bound("figure", "<<peak_x>>", "curves.f.data.1.0"),
            bound("figure", "<<peak_y>>", "curves.f.data.1.1"),
            bound("figure", "<<crossing>>", "curves.f.data.2.0"),
            bound("figure", "<<axis>>", "curves.f.data.2.1"),
            bound("figure", "<<trough_x>>", "curves.f.data.3.0"),
            bound("figure", "<<trough_y>>", "curves.f.data.3.1"),
            bound("figure", "<<hi>>", "curves.f.data.4.0"),
            bound("figure", "<<axis>>", "curves.f.data.4.1"),
        ],
    ),
    "a-q29": (
        "Find the tangent slope at the indicated angle.",
        [
            bound(
                "stem",
                "A polar curve is given by \\(r=<<a>>\\sin\\theta+<<b>>\\cos\\theta\\). Find the"
                " tangent slope at the indicated angle. \\(\\theta=\\frac{\\pi}{<<divisor>>}\\)",
                "0",
            ),
        ],
    ),
    "b-q02": (
        "Use a trapezoidal sum.",
        [
            bound(
                "stem",
                "At a papermaking rinse station, a nozzle sends water across a pulp screen.",
                "0",
            ),
            bound(
                "stem",
                "The table gives the flow rate \\(R(t)\\), in liters per minute, at selected"
                " times \\(t\\) in minutes.",
                "0",
            ),
            bound(
                "stem",
                "Using the subintervals defined by consecutive times in the table,"
                " estimate the total volume of water sent across the screen during the"
                " recorded interval. Use a trapezoidal sum. Give the estimate in liters.",
                "0",
            ),
            bound("stem", "\\(t\\)", "1.columns.0"),
            bound("stem", "\\(<<t_a>>\\)", "1.columns.1"),
            bound("stem", "\\(<<t_b>>\\)", "1.columns.2"),
            bound("stem", "\\(<<t_c>>\\)", "1.columns.3"),
            bound("stem", "\\(<<t_d>>\\)", "1.columns.4"),
            bound("stem", "\\(R(t)\\)", "1.rows.0.0"),
            bound("stem", "\\(<<r_a>>\\)", "1.rows.0.1"),
            bound("stem", "\\(<<r_b>>\\)", "1.rows.0.2"),
            bound("stem", "\\(<<r_c>>\\)", "1.rows.0.3"),
            bound("stem", "\\(<<r_d>>\\)", "1.rows.0.4"),
        ],
    ),
    "b-q08": (
        "By how many square millimeters has the area increased from the start of"
        " observation when the colony's area is growing fastest?",
        [
            bound(
                "stem",
                "Its area \\(A\\), in square millimeters, follows"
                " \\(\\frac{dA}{dt}=<<rate>>A\\left(<<one>>-\\frac{A}{<<capacity>>}\\right)\\),"
                " where \\(t\\) is measured in days.",
                "0",
            ),
            bound(
                "stem",
                "The area at the start of observation is <<initial>> square millimeters.",
                "0",
            ),
        ],
    ),
}


if __name__ == "__main__":
    print(yaml.safe_dump(records(), sort_keys=False, allow_unicode=True), end="")
