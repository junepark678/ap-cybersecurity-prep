"""Author-side machine records for Calculus BC form 2, Section I Part A, q25–q29."""

from __future__ import annotations

import math
from collections.abc import Callable
from fractions import Fraction
from typing import Any

import bc_machine_lib as lib
import yaml
from apcy import bc_items
from apcy.bc_calc_expr import compile_expr
from bc_machine_bc1 import keyed
from bc_machine_bc1_e import exact
from bc_machine_bc1_s import errors_of, option_functions, rebuilt, safe, structural, whole
from bc_machine_forms import CheckFailure, bound, inputs, load, need, spec_of


def read(number: int, *names: str) -> tuple[dict[str, Any], list[Fraction]]:
    item = load(f"bc-2-mcq-a-q{number:02}")
    template, bindings = STEM[number]
    task = bc_items.render_binding(template, bc_items.param_values(item))
    return item, inputs(item, *names, task=task, bindings=bindings)


def rational_sqrt(square: Fraction) -> Fraction:
    need(square > 0, "the square must be positive")
    root = Fraction(math.isqrt(square.numerator), math.isqrt(square.denominator))
    need(root * root == square, f"{square} must have an exact rational square root")
    return root


def check_q25() -> dict[str, Any]:
    item, (scale, shift, rate, time) = read(25, "log_scale", "shift", "linear_rate", "time")
    argument = time + shift
    need(argument > 0, "the logarithm must be defined at the given time")
    horizontal = scale / argument
    answer = rational_sqrt(horizontal**2 + rate**2)

    # Speed is the limit of chord length over elapsed time. The sign gives a
    # differentiable signed chord length on both sides of zero elapsed time.
    def signed_chord(h: float) -> float:
        dx = float(scale) * math.log1p(h / float(argument))
        dy = float(rate) * h
        return math.copysign(math.hypot(dx, dy), h)

    return exact(
        item,
        answer,
        lib.derivative(signed_chord, 0, float(argument) / 100),
        ("velocity-component-norm", "displacement-chord-limit"),
        {
            "use-acceleration-magnitude": abs(horizontal / argument),
            "subtract-velocity-components": abs(rate - horizontal),
            "use-horizontal-component": abs(horizontal),
        },
    )


def check_q26() -> dict[str, Any]:
    item, (slope, offset, degree, center) = read(26, "slope", "offset", "degree", "center")
    n = whole(degree, "the degree")
    base = slope * center + offset
    need(n >= 2 and base > 0 and slope != 0, "Taylor expansion requires a positive argument")
    raw_derivative = (-1) ** (n - 1) * math.factorial(n - 1) * slope**n / base**n
    coefficient = raw_derivative / math.factorial(n)

    # Expand f' by multiplying its formal series by base + slope*(x-center).
    # The constant product is slope, and every subsequent coefficient vanishes.
    reciprocal_term = 1 / base
    for _ in range(n - 1):
        reciprocal_term *= -slope / base
    integrated_coefficient = slope * reciprocal_term / n
    need(coefficient == integrated_coefficient, "derivative and integrated series disagree")

    def term(c: Fraction) -> Callable[[float], float]:
        return lambda x: float(c) * (x - float(center)) ** n

    points = [float(center) + x for x in lib.sample_points(-1.5, 1.5, 21)]
    options = option_functions(item)
    errors = {
        "A": ("omit-inner-slope", term(coefficient / slope**n)),
        "B": ("omit-factorial", term(raw_derivative)),
        "D": ("carry-second-derivative-sign", term(-coefficient)),
    }
    errors_of(item, {letter: name for letter, (name, _) in errors.items()})
    rebuilt(options, errors, points)
    return structural(
        item,
        lib.matching(options, term(coefficient), points),
        lib.matching(options, term(integrated_coefficient), points),
        ["logarithm-derivative-at-center", "integrated-geometric-series"],
    )


def check_q27() -> dict[str, Any]:
    item, (amp, freq) = read(27, "amplitude", "frequency")
    amplitude, frequency = float(amp), float(freq)
    need(amplitude > 0 and frequency > 0, "the sine has positive amplitude and frequency")

    def inner(x: float) -> float:
        return amplitude * math.sin(frequency * x)

    def inner_slope(x: float) -> float:
        return amplitude * frequency * math.cos(frequency * x)

    def by_chain_rule(x: float) -> float:
        return inner_slope(x) / (1 + inner(x) ** 2)

    points = lib.sample_points(-math.pi / frequency, math.pi / frequency, 21)
    options = option_functions(item)
    errors = {
        "A": ("drop-inner-angle-factor", lambda x: by_chain_rule(x) / frequency),
        "B": (
            "square-only-the-sine",
            lambda x: inner_slope(x) / (1 + amplitude * math.sin(frequency * x) ** 2),
        ),
        "D": (
            "square-cosine-in-the-denominator",
            lambda x: inner_slope(x) / (1 + (amplitude * math.cos(frequency * x)) ** 2),
        ),
    }
    errors_of(item, {letter: name for letter, (name, _) in errors.items()})
    rebuilt(options, errors, points)

    # Integrate each candidate derivative from zero and compare to the original
    # arctangent, whose value at zero is zero.
    first = lib.matching(options, by_chain_rule, points)
    keyed(item, first)
    antiderivatives = {letter: lib.accumulation(fn, 0.0) for letter, fn in options.items()}
    return structural(
        item,
        first,
        lib.matching(antiderivatives, lambda x: math.atan(inner(x)), points),
        ["arctangent-chain-rule", "recover-arctangent-by-quadrature"],
    )


def check_q28() -> dict[str, Any]:
    item, (base, scale, frequency, start, end) = read(
        28, "offset", "amplitude", "frequency", "theta_start", "theta_span_pi"
    )
    need(0 < base < scale and frequency == 2, "two smaller petals require this sign pattern")
    need(start == 0 and end == 2, "plot the entire curve over one angular revolution")

    # r vanishes at alpha on the first pass. Rotate the pole crossings to the
    # interval containing the negative radius at the downward-pointing angle.
    alpha = math.acos(float(-base / scale)) / float(frequency)
    upper_tip = 3 * math.pi / 2
    upper_arc = (math.pi + alpha, 2 * math.pi - alpha)
    left_arc = (math.pi - alpha, math.pi + alpha)

    def sector(theta: float) -> float:
        return (float(base) + float(scale) * math.cos(float(frequency) * theta)) ** 2 / 2

    integrals = {}
    for letter, text in item["options"].items():
        need(r"\theta" in text and "x" not in text, f"option {letter} must integrate in theta")
        try:
            lo, hi, fn = lib.tex_integral(text.replace(r"\theta", "x"), "x")
        except (lib.TexError, ArithmeticError) as error:
            raise CheckFailure(f"option {letter}: {error}") from error
        integrals[letter] = (lo, hi, safe(fn))

    def matches_setup(
        letter: str, bounds: tuple[float, float], integrand: Callable[[float], float]
    ) -> bool:
        lo, hi, option = integrals[letter]
        return (
            lib.close(lo, bounds[0])
            and lib.close(hi, bounds[1])
            and lib.same_function(option, integrand, lib.sample_points(lo, hi, 21))
        )

    errors = {
        "B": ("omit-polar-area-factor", upper_arc, lambda theta: 2 * sector(theta)),
        "C": ("trace-the-left-petal", left_arc, sector),
        "D": ("stop-at-tip", (upper_arc[0], upper_tip), sector),
    }
    errors_of(item, {letter: error for letter, (error, _, _) in errors.items()})
    for letter, (_, bounds, integrand) in errors.items():
        need(matches_setup(letter, bounds, integrand), f"option {letter} disagrees with its error")
    first = [letter for letter in integrals if matches_setup(letter, upper_arc, sector)]
    keyed(item, first)

    # Find the upper petal on the plot by Cartesian position and sign of r.
    # Its polygonal area depends on neither the derived crossings nor the sector formula.
    radius = compile_expr(spec_of(item)["polar"]["expr"])
    vertices = [(0.0, 0.0)]
    steps = 24_576
    for index in range(steps + 1):
        theta = float(start) + (float(end) * math.pi - float(start)) * index / steps
        r = radius(theta)
        y = r * math.sin(theta)
        if r < 0 < y:
            vertices.append((r * math.cos(theta), y))
    vertices.append((0.0, 0.0))
    area = abs(math.fsum(x * v - y * u for (x, y), (u, v) in zip(vertices, vertices[1:]))) / 2
    need(area > 0, "the negative-radius upper petal must enclose area")
    return structural(
        item,
        first,
        [
            letter
            for letter, (lo, hi, fn) in integrals.items()
            if lib.close(lib.gauss_kronrod(fn, lo, hi), area, 1e-6)
        ],
        ["pole-crossings-and-polar-sectors", "polygonal-area-of-the-plotted-petal"],
    )


def check_q29() -> dict[str, Any]:
    item, (a, b, c, level, power) = read(29, "x_square", "xy_scale", "y_square", "level", "power")
    need(power == 2 and min(a, b, c, level) > 0 and b**2 < 4 * a * c, "ellipse with a cross term")
    y_over_x = b / (2 * c)  # A vertical tangent requires the y partial to vanish.
    x = rational_sqrt(level / (a - b * y_over_x + c * y_over_x**2))
    y = y_over_x * x
    need(2 * a * x - b * y != 0, "the x partial must be nonzero at the vertical tangent")

    x_over_y = b / (2 * a)  # A horizontal tangent instead makes the x partial vanish.
    horizontal_x = x_over_y * rational_sqrt(level / (a * x_over_y**2 - b * x_over_y + c))
    intercept = rational_sqrt(level / a)

    # Complete the square in x, then parameterize in the resulting orthogonal
    # coordinates. The x coordinate has the form p*cos(t) + q*sin(t).
    y_amplitude = math.sqrt(float(level / (c - b**2 / (4 * a))))
    p = math.sqrt(float(level / a))
    q = float(x_over_y) * y_amplitude
    at = math.atan2(q, p)
    need(abs(y_amplitude * math.cos(at)) > 1e-8, "the rightmost point has nonzero y velocity")
    return exact(
        item,
        x,
        p * math.cos(at) + q * math.sin(at),
        ("implicit-partials", "ellipse-parameterization"),
        {
            "find-the-horizontal-tangent": horizontal_x,
            "report-the-vertical-coordinate": y,
            "assume-the-tangent-is-at-the-intercept": intercept,
        },
    )


CHECKS = {
    f"bc-2-mcq-a-q{number:02}": check
    for number, check in enumerate((check_q25, check_q26, check_q27, check_q28, check_q29), 25)
}


def records() -> dict[str, dict[str, Any]]:
    return {item_id: check() for item_id, check in CHECKS.items()}


Q25_TASK = r"What is its speed at \(t=<<time>>\)?"
Q26_TASK = (
    r"Which expression is the term of degree \(<<degree>>\) in the Taylor series for \(f\) "
    r"about \(x=<<center>>\)?"
)
Q27_TASK = r"What is \(f'(x)\)?"
Q28_TASK = (
    "Which integral gives the area of the petal whose interior lies entirely above the polar axis?"
)
Q29_TASK = r"What is the positive \(x\)-coordinate at which the curve has a vertical tangent line?"

STEM = {
    25: (
        Q25_TASK,
        [
            bound(
                "stem",
                r"A particle has position vector \(r(t)=\langle <<log_scale>>\ln(t+<<shift>>),"
                r"\,<<linear_rate>>t\rangle\).",
                "0",
            ),
            bound("stem", Q25_TASK, "0"),
        ],
    ),
    26: (
        Q26_TASK,
        [
            bound("stem", r"Let \(f(x)=\ln(<<slope>>x+<<offset>>)\).", "0"),
            bound("stem", Q26_TASK, "0"),
        ],
    ),
    27: (
        Q27_TASK,
        [
            bound("stem", r"Let \(f(x)=\arctan(<<amplitude>>\sin(<<frequency>>x))\).", "0"),
            bound("stem", Q27_TASK, "0"),
        ],
    ),
    28: (
        Q28_TASK,
        [
            bound(
                "stem",
                r"The graph of \(r=<<offset>>+<<amplitude>>\cos(<<frequency>>\theta)\) for "
                r"\(<<theta_start>>\le\theta\le <<theta_span_pi>>\pi\) is shown.",
                "0",
            ),
            bound("figure", "<<offset>>+<<amplitude>>*cos(<<frequency>>*x)", "polar.expr"),
            bound("figure", "<<theta_start>>", "polar.theta.0"),
            bound("figure", "<<theta_span_pi>>*pi", "polar.theta.1"),
            bound("figure", "r = <<offset>> + <<amplitude>> cos(<<frequency>>θ)", "polar.label"),
        ],
    ),
    29: (
        Q29_TASK,
        [
            bound(
                "stem",
                r"Consider the curve \(<<x_square>>x^<<power>>-<<xy_scale>>xy+"
                r"<<y_square>>y^<<power>>=<<level>>\).",
                "0",
            ),
            bound("stem", Q29_TASK, "0"),
        ],
    ),
}


if __name__ == "__main__":
    print(yaml.safe_dump(records(), sort_keys=False, width=100), end="")
