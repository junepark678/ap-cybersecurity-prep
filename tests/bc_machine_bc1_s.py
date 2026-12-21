"""Machine checks of batch S of bc-1 (#355): eight `structural` items and four `editorial` ones.

`python tests/bc_machine_bc1_s.py` prints the `machine` records the ledger holds; the test in
`tests/test_bc_machine_bc1_s.py` compares them with `reviews/calculus-bc/bc-1/checks.yaml`.

The conventions of `bc_machine_bc1.py` apply (decision D3 of #336): every number comes from the
record's `params` through `inputs()`, which runs the validator's `param_problems` and requires the
check's own `task` and `bindings` constants, so a changed number, role, unit or task word fails the
check itself.

The eight `structural` items (q01, q09, q15, q17, q22, q24, q25, q28) have an equation, an
expression or a setup for an answer. Each option is read from its own text, as the student sees it
(`bc_machine_lib.tex_function` and its relatives evaluate it; nothing is expanded or simplified),
and is substituted at many points (`sample_points`, `matching`). Two methods that share no code
find the keyed option, and every distractor is rebuilt from the named error and compared with its
option's text, so a distractor that is not the error it claims fails:

* q01: the derivative of the function (Richardson differences) against the integral of each option.
* q09, q17: the derivative of each option against the integrand, then accumulated integrals.
* q15: derivative of each vector option and the starting point, against the starting point plus
  the integral of the velocity.
* q22: the differential equation's residual and the starting value, against separation of
  variables with an integral.
* q24: the exact Maclaurin coefficients (rational arithmetic) against partial sums and an integral.
* q25: the horizontal slice (curves inverted by bisection) against the area by vertical slices.
* q28: the coefficients from the derivative pattern against the closed form's coefficients by a
  contour integral (and the series summed against the closed form).

The four `editorial` items (q12, q20, q26, b-q06) have statements for answers and no machine key. A
supporting check restates their facts (the one-sided limits of the figure, a differentiable
counterexample through the table, the numbers behind a comparison argument, a model with the given
derivative) and requires exactly the keyed statement to hold; the record is `none`.
"""

from __future__ import annotations

import cmath
import math
import re
import sys
from collections.abc import Callable
from fractions import Fraction
from typing import Any

import bc_machine_bc1 as base
import bc_machine_lib as lib
import yaml
from apcy import bc_calc_expr, bc_items
from bc_machine_bc1 import CheckFailure, bound, keyed, need, num, record, written

LETTERS = "ABCD"
POINTS = 21
LOOSE = 1e-6  # a derivative or an integral is compared to a relative 1e-6; options differ by O(1)

Answer = Callable[..., Any]


def whole(value: Fraction, what: str) -> int:
    need(value.denominator == 1, f"{what} is a whole number")
    return int(value)


def text_of(value: Fraction) -> str:
    """A fraction as the stem writes it: an integer, or \\frac{p}{q}."""
    if value.denominator == 1:
        return str(value.numerator)
    sign = "-" if value < 0 else ""
    return f"{sign}\\frac{{{abs(value.numerator)}}}{{{value.denominator}}}"


def safe(function: Answer) -> Answer:
    """An evaluator whose arithmetic failures are failures of the check."""

    def wrapped(*args: float) -> Any:
        try:
            return function(*args)
        except (ArithmeticError, ValueError, TypeError, KeyError) as error:
            raise CheckFailure(f"cannot evaluate an option: {error}") from error

    return wrapped


def option_function(
    item: dict[str, Any],
    letter: str,
    names: tuple[str, ...] = ("x",),
    lhs: str | None = None,
    constants: dict[str, float] | None = None,
) -> Answer:
    """An option's own text as a function of `names`. With `lhs`, the option is an equation whose
    left side must be exactly that text."""
    text = item["options"][letter]
    # An exact form is written exactly: 1/9 is no 0.1111111, which only a loose tolerance accepts.
    need(
        not re.search(r"\d\.\d", text),
        f"option {letter} writes a decimal in place of an exact form",
    )
    try:
        if lhs is not None:
            left, text = lib.tex_equation(text)
            need(left == lhs, f"option {letter} does not start with {lhs} =")
        return safe(lib.tex_function(text, names, {"C": 0.0} if constants is None else constants))
    except lib.TexError as error:
        raise CheckFailure(f"option {letter}: {error}") from error


def option_functions(item: dict[str, Any], *args: Any, **kwargs: Any) -> dict[str, Answer]:
    return {letter: option_function(item, letter, *args, **kwargs) for letter in LETTERS}


def slope(f: Answer) -> Answer:
    """f' by Richardson differences with a step of 0.001."""
    return lib.derivative_function(f, 1e-3)


def same(rel: float = LOOSE) -> Callable[[Answer, Answer, list[float]], bool]:
    return lambda f, g, points: lib.same_function(f, g, points, rel)


def errors_of(item: dict[str, Any], expected: dict[str, str]) -> None:
    """The record names exactly these errors for these options."""
    have = {d["option"]: d["error"] for d in item["distractors"]}
    need(have == expected, f"the distractors name {have}, the check rebuilds {expected}")


def rebuilt(
    options: dict[str, Answer],
    errors: dict[str, tuple[str, Answer]],
    points: list[float],
    rel: float = 1e-9,
) -> None:
    """Each distractor's option is the function its named error gives."""
    for letter, (name, function) in errors.items():
        need(
            lib.same_function(options[letter], function, points, rel),
            f"option {letter} is not what the error {name} gives",
        )


def structural(item: dict[str, Any], by_first: list[str], by_second: list[str], methods: list[str]):
    need(by_first == by_second, f"the two methods disagree: {by_first} and {by_second}")
    keyed(item, by_first)
    return record("structural", item["key"], methods, "0")


# -- q01: product rule ----------------------------------------------------------------------------

Q01_TASK = r"Which of the following is an expression for \(f'(x)\)?"
Q01_BINDINGS = [bound("stem", r"\(f(x) = (x^<<power>> - <<coefficient>>x)\cos x\)")]


def check_q01() -> dict[str, Any]:
    item = base.load("bc-1-mcq-a-q01")
    power, coefficient = base.inputs(
        item, "power", "coefficient", task=Q01_TASK, bindings=Q01_BINDINGS
    )
    p, c = whole(power, "the power"), whole(coefficient, "the coefficient")
    need(p >= 3 and c > 0, "the power is at least 3 and the coefficient is positive")

    def f(x: float) -> float:
        return (x**p - c * x) * math.cos(x)

    options = option_functions(item)
    points = lib.sample_points(-3, 3, POINTS)
    need(lib.all_different(options, points), "two options are one answer")
    # Method 1: each option against the derivative of f.
    first = lib.matching(options, slope(f), points, same())
    # Method 2: the integral of each option from 0 against f(x) - f(0).
    accumulated = {k: lib.accumulation(v, 0.0) for k, v in options.items()}
    second = lib.matching(accumulated, lambda x: f(x) - f(0.0), points, same())

    # The named errors, from the two factors and their derivatives (power rule on the polynomial).
    def u(x: float) -> float:
        return x**p - c * x

    def du(x: float) -> float:
        return p * x ** (p - 1) - c

    need(lib.same_function(du, slope(u), points, LOOSE), "u' is not u's slope")
    errors = {
        "A": ("product-of-the-derivatives", lambda x: du(x) * -math.sin(x)),
        "B": ("sign-of-the-cosine-derivative", lambda x: du(x) * math.cos(x) + u(x) * math.sin(x)),
        "C": ("differentiated-only-the-trigonometric-factor", lambda x: u(x) * -math.sin(x)),
    }
    errors_of(item, {k: v[0] for k, v in errors.items()})
    rebuilt(options, errors, points)
    return structural(
        item,
        first,
        second,
        ["substitution-against-numeric-derivative", "substitution-against-integral-from-zero"],
    )


# -- q09: substitution, logarithmic antiderivative ------------------------------------------------

Q09_TASK = r"Which of the following is an antiderivative of \(f\)?"
Q09_BINDINGS = [
    bound("stem", r"\(f(x) = \frac{x}{<<constant>> - <<coefficient>>x^<<power>>}\)"),
]


def check_q09() -> dict[str, Any]:
    item = base.load("bc-1-mcq-a-q09")
    constant, coefficient, power = base.inputs(
        item, "constant", "coefficient", "power", task=Q09_TASK, bindings=Q09_BINDINGS
    )
    a, k, p = (float(v) for v in (constant, coefficient, power))
    need(power == 2 and a > 0 and k > 0, "the denominator is a - k x^2 with a, k > 0")
    root = math.sqrt(a / k)

    def f(x: float) -> float:
        return x / (a - k * x**p)

    options = option_functions(item)
    # The integrand breaks at +-root: three pieces, each connected, away from the breaks.
    gap = 0.1
    pieces = [(-2.0, -root - gap), (-root + gap, root - gap), (root + gap, 2.0)]
    each = [lib.sample_points(lo, hi, 9) for lo, hi in pieces]
    points = sorted(x for piece in each for x in piece)
    need(lib.all_different(options, points), "two options are one answer")
    # Method 1: the derivative of each option is the integrand.
    first = lib.matching(
        options, f, points, lambda o, g, pts: lib.same_function(slope(o), g, pts, LOOSE)
    )

    # Method 2: on each piece, the change in the option equals the integral of f between the points.
    def by_integral(option: Answer) -> bool:
        for (lo, hi), pts in zip(pieces, each, strict=True):
            start = (lo + hi) / 2
            if not lib.same_function(
                lambda x, o=option, s=start: o(x) - o(s), lib.accumulation(f, start), pts, LOOSE
            ):
                return False
        return True

    second = [letter for letter, option in options.items() if by_integral(option)]

    def log(x: float) -> float:
        return math.log(abs(a - k * x**p))

    errors = {
        "A": ("lost-the-minus-sign-of-the-coefficient", lambda x: log(x) / (k * p)),
        "C": (
            "dropped-the-square-inside-the-logarithm",
            lambda x: -math.log(abs(a - k * x)) / (k * p),
        ),
        "D": ("multiplied-by-the-inner-derivative", lambda x: -(k * p) * log(x)),
    }
    errors_of(item, {kk: v[0] for kk, v in errors.items()})
    rebuilt(options, errors, points)
    need(lib.same_function(options["B"], lambda x: -log(x) / (k * p), points), "the key's form")
    return structural(
        item,
        first,
        second,
        ["derivative-of-each-option-against-the-integrand", "accumulated-integral-on-each-piece"],
    )


# -- q12: continuity at a point of a graph (editorial) --------------------------------------------

Q12_TASK = "Which of the following statements is true?"
Q12_BINDINGS = [
    bound("stem", r"Consider \(f\) at \(x = <<point>>\)."),
    bound("figure", "x^<<power>>/<<left_divisor>>+<<shift>>", "curves.left.expr"),
    bound("figure", "y = f(x), x < <<point>>", "curves.left.label"),
    bound("figure", "x^<<power>>/<<right_divisor>>", "curves.right.expr"),
    bound("figure", "y = f(x), x ≥ <<point>>", "curves.right.label"),
]


def q12_statements(point: str) -> dict[str, str]:
    c = rf"\(x = {point}\)"
    f_c = rf"\(f({point})\)"
    return {
        "A": rf"The function \(f\) is not continuous at {c} because {f_c} is not defined.",
        "B": rf"The function \(f\) is not continuous at {c} because "
        rf"\(\lim_{{x \to {point}}} f(x)\) "
        rf"exists but does not equal {f_c}.",
        "C": rf"The function \(f\) is continuous at {c} because {f_c} equals "
        rf"\(\lim_{{x \to {point}^{{+}}}} f(x)\).",
        "D": rf"The function \(f\) is not continuous at {c} because "
        rf"\(\lim_{{x \to {point}}} f(x)\) does not exist.",
    }


def check_q12() -> dict[str, Any]:
    """The figure is two pieces and two marked points at x = c; read the value and the one-sided
    limits from the curves, then test the three conditions for continuity."""
    item = base.load("bc-1-mcq-a-q12")
    point, power, left_divisor, shift, right_divisor = base.inputs(
        item,
        "point",
        "power",
        "left_divisor",
        "shift",
        "right_divisor",
        task=Q12_TASK,
        bindings=Q12_BINDINGS,
    )
    c = float(point)
    spec = base.spec_of(item)
    curves = {curve["id"]: curve for curve in spec["curves"]}
    expressions = {
        "left": f"x^{num(power)}/{num(left_divisor)}+{num(shift)}",
        "right": f"x^{num(power)}/{num(right_divisor)}",
    }
    for name, text in expressions.items():
        need(curves[name]["expr"] == text, f"the {name} piece is not {text}")
    need(
        curves["left"]["domain"][1] == c and curves["right"]["domain"][0] == c,
        "the two pieces meet at x = c",
    )
    left, right = (bc_calc_expr.compile_expr(expressions[n]) for n in ("left", "right"))
    left_limit, right_limit = left(c), right(c)  # each piece is continuous where it stops
    marks = [(m["curve"], written(m["x"]), written(m["y"]), m["mark"]) for m in spec["points"]]
    # Every mark lies on its own curve, and the marks are exactly the two ends of each piece.
    compiled = {"left": left, "right": right}
    for curve_name, x_text, y_text, _ in marks:
        lo, hi = curves[curve_name]["domain"]
        need(
            lo <= float(x_text) <= hi
            and abs(float(y_text) - compiled[curve_name](float(x_text))) < 1e-9,
            f"the mark ({x_text}, {y_text}) is not on the curve {curve_name}",
        )
    ends = sorted((name, float(x)) for name in curves for x in curves[name]["domain"])
    need(
        sorted((m[0], float(m[1])) for m in marks) == ends,
        "the marks are the two ends of each piece",
    )
    at_c = [m for m in marks if m[1] == point]
    need(
        sorted((m[0], m[3]) for m in at_c) == [("left", "hollow"), ("right", "filled")],
        "x = c has a hollow end of the left piece and a filled start of the right piece",
    )
    hollow = next(m for m in at_c if m[3] == "hollow")
    filled = next(m for m in at_c if m[3] == "filled")
    need(abs(float(hollow[2]) - left_limit) < 1e-9, "the hollow mark is the left piece's end")
    need(abs(float(filled[2]) - right_limit) < 1e-9, "the filled mark is the right piece's start")
    value = float(filled[2])  # a filled point is a value of f; a hollow one is not
    limit_exists = abs(left_limit - right_limit) < 1e-9
    continuous = limit_exists and abs(value - left_limit) < 1e-9
    defined = True  # the filled point is a value of f at c
    truth = {
        "A": not defined,
        "B": limit_exists and abs(value - left_limit) > 1e-9,
        "C": continuous and abs(value - right_limit) < 1e-9,
        "D": not limit_exists,
    }
    statements = q12_statements(num(point))
    for letter, text in statements.items():
        need(" ".join(item["options"][letter].split()) == text, f"option {letter} is not {text!r}")
    need(not continuous and value == right_limit != left_limit, "the figure is a jump")
    # The misreadings the distractors name, applied to the same facts, give their statements.
    readings = {
        "A": ("open-point-read-as-no-value", hollow[0] == "left"),  # ignores the filled point
        "B": ("left-hand-value-read-as-the-limit", left_limit != value),
        "C": ("one-sided-limit-read-as-continuity", right_limit == value),
    }
    errors_of(item, {k: v[0] for k, v in readings.items()})
    need(all(flag for _, flag in readings.values()), "a misreading does not give its statement")
    keyed(item, [letter for letter, holds in truth.items() if holds])
    return record("none")


# -- q15: position vector from a velocity vector --------------------------------------------------

Q15_TASK = (
    r"Which of the following is the position vector \(\langle x(t), y(t) \rangle\) of the particle?"
)
Q15_BINDINGS = [
    bound(
        "stem",
        r"A particle moves in the \(xy\)-plane so that its velocity vector at time "
        r"\(t \ge <<time_start>>\) is \(\langle <<x_speed>>e^{<<rate>>t}, <<y_speed>>t "
        r"\rangle\).",
    ),
    bound(
        "stem",
        r"At time \(t = <<time_start>>\), the particle is at the point "
        r"\((<<x_start>>, <<y_start>>)\).",
    ),
]


def check_q15() -> dict[str, Any]:
    item = base.load("bc-1-mcq-a-q15")
    t0, vx, rate, vy, x0, y0 = (
        float(v)
        for v in base.inputs(
            item,
            "time_start",
            "x_speed",
            "rate",
            "y_speed",
            "x_start",
            "y_start",
            task=Q15_TASK,
            bindings=Q15_BINDINGS,
        )
    )
    need(t0 == 0 and rate != 0, "the motion starts at t = 0")

    def velocity(t: float) -> tuple[float, float]:
        return vx * math.exp(rate * t), vy * t

    options = option_functions(item, ("t",))
    points = lib.sample_points(0.0, 3.0, POINTS)
    need(lib.all_different(options, points), "two options are one answer")
    start = (x0, y0)
    # Method 1: the derivative of each option is the velocity, and the option starts at (x0, y0).
    first = [
        letter
        for letter, option in options.items()
        if lib.same_function(slope(option), velocity, points, LOOSE)
        and lib.same_value(option(t0), start)
    ]

    # Method 2: the starting point plus the integral of each component of the velocity.
    def integrated(t: float) -> tuple[float, float]:
        return (
            x0 + lib.gauss_kronrod(lambda s: velocity(s)[0], t0, t),
            y0 + lib.gauss_kronrod(lambda s: velocity(s)[1], t0, t),
        )

    second = lib.matching(options, integrated, points, same(1e-9))
    errors = {
        "A": (
            "exponential-integrated-without-the-chain-factor",
            lambda t: (vx * math.exp(rate * t) + (x0 - vx), vy / 2 * t**2 + y0),
        ),
        "B": (
            "starting-coordinate-added-as-the-constant",
            lambda t: (vx / rate * math.exp(rate * t) + x0, vy / 2 * t**2 + y0),
        ),
        "D": (
            "component-left-as-the-velocity",
            lambda t: (vx / rate * (math.exp(rate * t) - 1) + x0, vy * t + y0),
        ),
    }
    errors_of(item, {k: v[0] for k, v in errors.items()})
    rebuilt(options, errors, points)
    return structural(
        item,
        first,
        second,
        ["derivative-of-each-component-and-the-starting-point", "starting-point-plus-integral"],
    )


# -- q17: integration by parts --------------------------------------------------------------------

Q17_TASK = r"Which of the following is \(\int f(x)\,dx\)?"
Q17_BINDINGS = [bound("stem", r"\(f(x) = x \sin <<frequency>>x\)")]


def check_q17() -> dict[str, Any]:
    item = base.load("bc-1-mcq-a-q17")
    (frequency,) = base.inputs(item, "frequency", task=Q17_TASK, bindings=Q17_BINDINGS)
    k = float(frequency)

    def f(x: float) -> float:
        return x * math.sin(k * x)

    options = option_functions(item)
    points = lib.sample_points(-3, 3, POINTS)
    need(lib.all_different(options, points), "two options are one answer")
    # The options as the student reads them: each ends in `+ C`, and nothing else depends on C.
    texts = {
        "A": rf"-\frac{{x}}{{{k:g}}}\cos {k:g}x + \frac{{1}}{{{k * k:g}}}\sin {k:g}x + C",
        "B": rf"-\frac{{x}}{{{k:g}}}\cos {k:g}x - \frac{{1}}{{{k * k:g}}}\sin {k:g}x + C",
        "C": rf"-x\cos {k:g}x + \frac{{1}}{{{k:g}}}\sin {k:g}x + C",
        "D": rf"-\frac{{x^2}}{{{2 * k:g}}}\cos {k:g}x + C",
    }
    for letter, text in texts.items():
        need(
            lib.tex_inner(" ".join(item["options"][letter].split())) == text,
            f"option {letter} is not {text!r}",
        )
    with_constant = option_functions(item, ("x", "C"), constants={})
    for letter, g in with_constant.items():
        need(
            all(abs(g(x, c) - g(x, 0.0) - c) < 1e-9 for x in points for c in (1.0, -2.5)),
            f"option {letter} is not its antiderivative plus the constant C",
        )
    first = lib.matching(
        options,
        f,
        points,
        lambda o, g, pts: lib.same_function(slope(o), g, pts, LOOSE),
    )
    second = [
        letter
        for letter, option in options.items()
        if lib.same_function(
            lambda x, o=option: o(x) - o(0.0), lib.accumulation(f, 0.0), points, LOOSE
        )
    ]
    errors = {
        "B": (
            "sign-error-in-the-second-integral",
            lambda x: -x / k * math.cos(k * x) - math.sin(k * x) / k**2,
        ),
        "C": (
            "omitted-the-chain-factor-in-v",
            lambda x: -x * math.cos(k * x) + math.sin(k * x) / k,
        ),
        "D": ("product-of-the-antiderivatives", lambda x: x**2 / 2 * (-math.cos(k * x) / k)),
    }
    errors_of(item, {kk: v[0] for kk, v in errors.items()})
    rebuilt(options, errors, points)
    return structural(
        item,
        first,
        second,
        ["derivative-of-each-option-against-the-integrand", "accumulated-integral-from-zero"],
    )


# -- q20: Mean Value Theorem from a table (editorial) ---------------------------------------------

Q20_TASK = "Which of the following statements must be true?"
Q20_BINDINGS = [
    bound(
        "stem",
        r"Let \(f\) be a function that is differentiable on the closed interval "
        r"\([<<x_0>>, <<x_3>>]\).",
        "0",
    ),
    bound("stem", r"\(x\)", "1.columns.0"),
    bound("stem", r"\(f(x)\)", "1.rows.0.0"),
    *[bound("stem", rf"\(<<x_{i}>>\)", f"1.columns.{i + 1}") for i in range(4)],
    *[bound("stem", rf"\(<<f_{i}>>\)", f"1.rows.0.{i + 1}") for i in range(4)],
]


def witness_derivative(
    xs: list[float], slopes: list[float]
) -> tuple[Callable[[float], float], list[float]]:
    """The continuous derivative that is constant on the middle interval, at the average rate
    there, and linear on each outer interval with the average rate of that interval as its mean:
    (f', its values at the nodes). The caller checks that it stays positive."""
    middle = slopes[1]
    nodes = [2 * slopes[0] - middle, middle, middle, 2 * slopes[2] - middle]

    def derivative(x: float) -> float:
        for i in range(3):
            if xs[i] <= x <= xs[i + 1]:
                t = (x - xs[i]) / (xs[i + 1] - xs[i])
                return nodes[i] + t * (nodes[i + 1] - nodes[i])
        raise CheckFailure("the witness is only defined on the table")

    return derivative, nodes


def check_q20() -> dict[str, Any]:
    """The table's average rates of change give what the Mean Value Theorem guarantees; one
    differentiable function through the four points then makes every other statement false."""
    item = base.load("bc-1-mcq-a-q20")
    names = [f"{v}_{i}" for v in "xf" for i in range(4)]
    values = base.inputs(item, *names, task=Q20_TASK, bindings=Q20_BINDINGS)
    xs, fs = values[:4], values[4:]
    table = item["stem"][1]
    need(
        [bc_items.plain_option(cell) for cell in table["columns"][1:]] == [num(v) for v in xs],
        "the table's x values",
    )
    need(
        [bc_items.plain_option(cell) for cell in table["rows"][0][1:]] == [num(v) for v in fs],
        "the table's f values",
    )
    need(xs == sorted(set(xs)) and len(set(fs)) == 4, "x increases and f takes four values")
    slopes = [(fs[i + 1] - fs[i]) / (xs[i + 1] - xs[i]) for i in range(3)]
    need(len(set(slopes)) == 3 and 0 not in slopes, "the three average rates differ and are not 0")
    # What the statements claim: (the open interval a < c < b, the value of f'(c)).
    ends = (xs[0], xs[3])
    claims = {
        "A": ((xs[0], xs[3]), Fraction(0)),
        "B": ((xs[1], xs[2]), slopes[1]),
        "C": ((xs[1], xs[2]), 1 / slopes[1]),
        "D": ((xs[0], xs[3]), fs[3] - fs[0]),
    }

    def statement(interval: tuple[Fraction, Fraction], value: Fraction) -> str:
        return (
            rf"There is a value \(c\) in the open interval \(({num(interval[0])}, "
            rf"{num(interval[1])})\) for which \(f'(c) = {text_of(value)}\)."
        )

    for letter, (interval, value) in claims.items():
        need(
            " ".join(item["options"][letter].split()) == statement(interval, value),
            f"option {letter} is not the statement checked here",
        )

    # Method 1: the Mean Value Theorem. A statement is guaranteed when its value is the average
    # rate of change between two tabulated x-values inside its interval.
    def guaranteed(interval: tuple[Fraction, Fraction], value: Fraction) -> bool:
        return any(
            interval[0] <= xs[i] < xs[j] <= interval[1]
            and (fs[j] - fs[i]) / (xs[j] - xs[i]) == value
            for i in range(4)
            for j in range(i + 1, 4)
        )

    by_theorem = [letter for letter, claim in claims.items() if guaranteed(*claim)]

    # Method 2: a differentiable function through the table whose derivative is the continuous,
    # piecewise linear witness; it must keep f' away from the value of every other statement.
    nodes = [float(x) for x in xs]
    derivative, corners = witness_derivative(nodes, [float(s) for s in slopes])
    need(
        min(corners) > 0 and max(corners) < float(fs[3] - fs[0]),
        "the witness derivative is positive and below the change from the first to the last value",
    )
    value = float(fs[0])
    for i in range(3):  # f from its integral, node by node; no use of the average rates
        value += lib.gauss_kronrod(derivative, nodes[i], nodes[i + 1])
        need(abs(value - float(fs[i + 1])) < 1e-9, "the witness passes through the table")

    def avoided(interval: tuple[Fraction, Fraction], value: Fraction) -> bool:
        lo, hi = float(interval[0]), float(interval[1])
        gaps = [derivative(lo + (hi - lo) * (i + 0.5) / 2000) - float(value) for i in range(2000)]
        return all(g > 1e-6 for g in gaps) or all(g < -1e-6 for g in gaps)

    by_counterexample = [letter for letter, claim in claims.items() if not avoided(*claim)]
    need(
        by_theorem == by_counterexample,
        f"the theorem keeps {by_theorem}, the counterexample leaves {by_counterexample}",
    )
    # The named errors: the value each wrong statement takes, from the table.
    need(fs[0] != fs[3] and claims["A"][1] == 0, "A uses Rolle's Theorem with unequal end values")
    need(
        claims["C"][1] == 1 / slopes[1] != slopes[1],
        "C uses the reciprocal of the average rate on its interval",
    )
    need(
        claims["D"][1] == fs[3] - fs[0] and ends == claims["D"][0], "D does not divide by the width"
    )
    errors_of(
        item,
        {
            "A": "rolles-theorem-without-equal-endpoint-values",
            "C": "reciprocal-of-the-average-rate",
            "D": "change-in-f-not-divided-by-the-width",
        },
    )
    keyed(item, by_theorem)
    return record("none")


# -- q22: separable differential equation (applied) -----------------------------------------------

Q22_TASK = r"Which of the following is an expression for \(P(t)\)?"
Q22_BINDINGS = [
    bound(
        "stem",
        r"The population \(P\), in thousands of cells per milliliter, \(t\) weeks after the "
        r"count begins changes with the seasons according to \(\frac{dP}{dt} = P\cos "
        r"<<rate>>t\), with \(P(<<time_start>>) = <<start_value>>\).",
    ),
]


def check_q22() -> dict[str, Any]:
    item = base.load("bc-1-mcq-a-q22")
    rate, t0, start = (
        float(v)
        for v in base.inputs(
            item, "rate", "time_start", "start_value", task=Q22_TASK, bindings=Q22_BINDINGS
        )
    )
    need(t0 == 0 and start > 0 and rate > 0, "P(0) is positive")
    options = option_functions(item, ("t",), lhs="P(t)")
    points = lib.sample_points(0.05, 6.0, POINTS)
    need(lib.all_different(options, points), "two options are one answer")

    # Method 1: the option solves dP/dt = P cos(rate t), and P(0) is the start value.
    first = [
        letter
        for letter, option in options.items()
        if lib.same_function(
            slope(option),
            lambda t, o=option: o(t) * math.cos(rate * t),
            points,
            LOOSE,
        )
        and lib.close(option(t0), start)
    ]

    # Method 2: separation of variables, P = P(0) exp(integral of cos(rate s) ds from 0 to t).
    def separated(t: float) -> float:
        return start * math.exp(lib.gauss_kronrod(lambda s: math.cos(rate * s), t0, t))

    second = lib.matching(options, separated, points, same(1e-9))
    errors = {
        "B": ("left-out-the-chain-factor", lambda t: start * math.exp(math.sin(rate * t))),
        "C": (
            "constant-added-instead-of-multiplied",
            lambda t: math.exp(math.sin(rate * t) / rate) + (start - 1),
        ),
        "D": ("integrated-without-separating", lambda t: math.sin(rate * t) / rate + start),
    }
    errors_of(item, {k: v[0] for k, v in errors.items()})
    rebuilt(options, errors, points)
    need(
        all(lib.close(options[k](t0), start) for k in LETTERS),
        "every option has the start value, so only the equation separates them",
    )
    return structural(
        item,
        first,
        second,
        ["differential-equation-residual-and-start-value", "separation-of-variables-integral"],
    )


# -- q24: Maclaurin series by termwise integration ------------------------------------------------

Q24_TASK = r"Which of the following is the Maclaurin series for \(g\)?"
Q24_BINDINGS = [
    bound("stem", r"\(g(x) = \int_<<lower>>^x e^{-<<coefficient>>t^<<power>>}\,dt\)"),
]


def check_q24() -> dict[str, Any]:
    item = base.load("bc-1-mcq-a-q24")
    lower, coefficient, power = base.inputs(
        item, "lower", "coefficient", "power", task=Q24_TASK, bindings=Q24_BINDINGS
    )
    c, p = whole(coefficient, "the coefficient"), whole(power, "the power")
    need(lower == 0 and c > 0 and p >= 2, "g(x) integrates e^(-c t^p) from 0")
    series = {}
    for letter in LETTERS:
        try:
            first_n, term = lib.tex_series(item["options"][letter])
        except lib.TexError as error:
            raise CheckFailure(f"option {letter}: {error}") from error
        need(first_n == 0, f"option {letter} starts at n = 0")
        series[letter] = safe(term)

    # Method 1: exact Maclaurin coefficients. e^u = sum u^n / n! with u = -c t^p has coefficients
    # a_n = (-c)^n / n! of t^(p n); integrating from 0 divides by the new exponent p n + 1.
    a = Fraction(1)
    expected = []
    for n in range(13):
        if n:
            a = a * -c / n
        expected.append((a / (p * n + 1), p * n + 1))

    def coefficients_match(term: Answer) -> bool:
        for n, (coefficient_n, exponent) in enumerate(expected):
            at_one, at_two = term(n, 1.0), term(n, 2.0)
            if not lib.close(at_one, float(coefficient_n), 1e-9):
                return False
            if not lib.close(at_two, float(coefficient_n) * 2**exponent, 1e-9):
                return False
        return True

    first = [letter for letter, term in series.items() if coefficients_match(term)]

    # Method 2: partial sums against the integral of the integrand, at points inside |x| < 1.2.
    points = lib.sample_points(-1.2, 1.2, POINTS)

    def integral(x: float) -> float:
        return lib.gauss_kronrod(lambda t: math.exp(-c * t**p), 0.0, x)

    def summed(term: Answer) -> Answer:
        return lambda x: lib.series_sum(term, x, 0, 70)

    second = [
        letter
        for letter, term in series.items()
        if lib.same_function(summed(term), integral, points, 1e-8)
    ]
    need(
        len({tuple(round(summed(t)(x), 9) for x in points[::5]) for t in series.values()}) == 4,
        "two options are one answer",
    )

    def direct(coefficient_of: Callable[[int], float], exponent_of: Callable[[int], int]) -> Answer:
        return lambda n, x: coefficient_of(n) * x ** exponent_of(n)

    # The distractors, rebuilt from the named errors and summed.
    integrand_sum = lib.same_function(
        summed(series["A"]), lambda x: math.exp(-c * x**p), points, 1e-8
    )
    raised = lambda x: lib.series_sum(  # noqa: E731
        direct(lambda n: float((-c) ** n) / math.factorial(n), lambda n: p * n + 1), x, 0, 70
    )
    factorial = lambda x: lib.series_sum(  # noqa: E731
        direct(lambda n: float((-c) ** n) / math.factorial(p * n + 1), lambda n: p * n + 1),
        x,
        0,
        70,
    )
    need(integrand_sum, "A is the series of the integrand")
    need(lib.same_function(summed(series["B"]), raised, points, 1e-9), "B raises the exponent only")
    need(
        lib.same_function(summed(series["D"]), factorial, points, 1e-9),
        "D divides by the factorial of the new exponent",
    )
    errors_of(
        item,
        {
            "A": "series-of-the-integrand",
            "B": "raised-the-exponent-without-dividing",
            "D": "factorial-of-the-new-exponent",
        },
    )
    return structural(
        item,
        first,
        second,
        ["exact-coefficients-of-the-integrated-series", "partial-sums-against-the-integral"],
    )


# -- q25: area between curves with horizontal slices ----------------------------------------------

Q25_TASK = r"Which of the following integrals gives the area of \(R\)?"
Q25_BINDINGS = [
    bound(
        "stem",
        r"Let \(R\) be the region in the first quadrant bounded by the graphs of "
        r"\(y = \sqrt{x}\) and \(y = \frac{x}{<<divisor>>}\), as shown.",
    ),
    bound("figure", "sqrt(x)", "curves.upper.expr"),
    bound("figure", "y = √x", "curves.upper.label"),
    bound("figure", "x/<<divisor>>", "curves.lower.expr"),
    bound("figure", "y = x/<<divisor>>", "curves.lower.label"),
    bound("figure", "<<region_from>>", "region.from"),
    bound("figure", "<<region_to>>", "region.to"),
]


def check_q25() -> dict[str, Any]:
    item = base.load("bc-1-mcq-a-q25")
    divisor, region_from, region_to = base.inputs(
        item, "divisor", "region_from", "region_to", task=Q25_TASK, bindings=Q25_BINDINGS
    )
    spec = base.spec_of(item)
    curves = {c["id"]: c for c in spec["curves"]}
    need(curves["upper"]["expr"] == "sqrt(x)", "the upper curve")
    need(curves["lower"]["expr"] == f"x/{num(divisor)}", "the lower curve")
    need(
        spec["region"]["upper"] == "upper"
        and spec["region"]["lower"] == "lower"
        and written(spec["region"]["from"]) == region_from
        and written(spec["region"]["to"]) == region_to,
        "the shaded region is between the curves from the first bound to the second",
    )
    upper = bc_calc_expr.compile_expr(curves["upper"]["expr"])
    lower = bc_calc_expr.compile_expr(curves["lower"]["expr"])
    x_lo, x_hi = float(region_from), float(region_to)
    # The curves meet at both ends of the region; those heights are the limits in y.
    need(
        abs(upper(x_lo) - lower(x_lo)) < 1e-9 and abs(upper(x_hi) - lower(x_hi)) < 1e-9,
        "the curves meet at both ends of the region",
    )
    y_lo, y_hi = upper(x_lo), upper(x_hi)
    need(y_lo < y_hi, "the region rises from its first meeting point to its second")
    # The marked points are the two intersections, each on both curves.
    marked = sorted((float(written(m["x"])), float(written(m["y"]))) for m in spec["points"])
    need(
        marked == [(x_lo, y_lo), (x_hi, y_hi)]
        and all(abs(y - lower(x)) < 1e-9 and abs(y - upper(x)) < 1e-9 for x, y in marked),
        "the marks are the two intersections of the curves",
    )

    # Invert each curve at a height by bisection: the x on that curve at height y.
    def across(curve: Answer, y: float) -> float:
        return lib.bisect(lambda x: curve(x) - y, x_lo, x_hi + 1.0)

    def right(y: float) -> float:
        return max(across(upper, y), across(lower, y))

    def left(y: float) -> float:
        return min(across(upper, y), across(lower, y))

    def slice_width(y: float) -> float:
        return right(y) - left(y)

    integrals = {}
    for letter in LETTERS:
        try:
            integrals[letter] = lib.tex_integral(item["options"][letter], "y")
        except lib.TexError as error:
            raise CheckFailure(f"option {letter}: {error}") from error
    points = lib.sample_points(y_lo, y_hi, POINTS)
    options = {letter: safe(parts[2]) for letter, parts in integrals.items()}
    need(lib.all_different(options, points), "two options are one answer")
    # Method 1: the limits and the integrand of each option, at many heights.
    first = [
        letter
        for letter, (low, high, g) in integrals.items()
        if abs(low - y_lo) < 1e-9
        and abs(high - y_hi) < 1e-9
        and lib.same_function(safe(g), slice_width, points, 1e-8)
    ]
    # Method 2: the value of each option against the area by vertical slices.
    area = lib.gauss_kronrod(lambda x: upper(x) - lower(x), x_lo, x_hi)
    second = [
        letter
        for letter, (low, high, g) in integrals.items()
        if lib.close(lib.gauss_kronrod(safe(g), low, high), area, 1e-8)
    ]
    errors = {
        "B": ("left-boundary-omitted", right),
        "C": ("boundaries-not-solved-for-x", lambda y: upper(y) - lower(y)),
        "D": ("solved-the-root-for-x-incorrectly", lambda y: right(y) - upper(y)),
    }
    errors_of(item, {k: v[0] for k, v in errors.items()})
    for letter, (_, function) in errors.items():
        low, high, _g = integrals[letter]
        need(abs(low - y_lo) < 1e-9 and abs(high - y_hi) < 1e-9, f"option {letter} has the limits")
        need(
            lib.same_function(options[letter], function, points, 1e-8),
            f"option {letter} is not what its error gives",
        )
    return structural(
        item,
        first,
        second,
        ["limits-and-integrand-of-the-horizontal-slice", "value-against-vertical-slices"],
    )


# -- q26: choosing a comparison test (editorial) --------------------------------------------------

Q26_TASK = "Which of the following gives a valid argument about the series?"
Q26_BINDINGS = [
    bound("stem", r"\(\sum_{n=<<start>>}^{\infty} \frac{n}{n^<<power>> - <<shift>>}\)"),
]


def check_q26() -> dict[str, Any]:
    """Each option is an argument: a test, a comparison series, an inequality or a limit, and a
    conclusion. It is valid when what it states is true and the test can reach the conclusion."""
    item = base.load("bc-1-mcq-a-q26")
    start, power, shift = base.inputs(
        item, "start", "power", "shift", task=Q26_TASK, bindings=Q26_BINDINGS
    )
    s, p, h = whole(start, "the start"), whole(power, "the power"), whole(shift, "the shift")
    need(p == 3 and h > 0 and s >= 2, "the term is n / (n^3 - h) from n = 2 on")
    q = p - 1  # the series behaves like 1/n^q

    def term(n: float) -> float:
        return n / (n**p - h)

    def series(e: int) -> str:
        return (
            rf"\(\sum_{{n={s}}}^{{\infty}} \frac{{1}}{{n^{e}}}\)"
            if e > 1
            else (rf"\(\sum_{{n={s}}}^{{\infty}} \frac{{1}}{{n}}\)")
        )

    def power_text(e: int) -> str:
        return rf"\frac{{1}}{{n^{e}}}" if e > 1 else r"\frac{1}{n}"

    def ratio(e: int) -> str:
        bottom = f"1/n^{e}" if e > 1 else "1/n"
        return rf"\lim_{{n \to \infty}} \frac{{n/(n^{p} - {h})}}{{{bottom}}}"

    a_n = rf"\frac{{n}}{{n^{p} - {h}}}"
    texts = {
        "A": rf"The series diverges by the Direct Comparison Test with {series(1)}, because "
        rf"\({a_n} < {power_text(1)}\) for \(n \ge {s}\) and the series {series(1)} diverges.",
        "B": rf"The series converges by the Direct Comparison Test with {series(q)}, because "
        rf"\({a_n} < {power_text(q)}\) for \(n \ge {s}\) and the series {series(q)} converges.",
        "C": rf"The series converges by the Limit Comparison Test with {series(q)}, because "
        rf"\({ratio(q)} = 1\) and the series {series(q)} converges.",
        "D": rf"The series diverges by the Limit Comparison Test with {series(1)}, because "
        rf"\({ratio(1)} = 0\) and the series {series(1)} diverges.",
    }
    for letter, text in texts.items():
        need(" ".join(item["options"][letter].split()) == text, f"option {letter} is not {text!r}")

    # The arguments as data: (test, exponent of the comparison series, what the comparison series
    # is said to do, the inequality or limit it claims, the conclusion it draws). The premises are
    # tested numerically, each on its own; the rule that decides what they prove is the theorem.
    arguments = {
        "A": ("direct", 1, "diverges", "less", "diverges"),
        "B": ("direct", q, "converges", "less", "converges"),
        "C": ("limit", q, "converges", 1.0, "converges"),
        "D": ("limit", 1, "diverges", 0.0, "diverges"),
    }
    big = [10**k for k in range(1, 8)]

    def premises_hold(test: str, e: int, said: str, claim: Any, conclusion: str) -> bool:
        """What the option states is true: the comparison series does what it says, and the
        inequality or the limit is as written."""
        if said != ("converges" if e > 1 else "diverges"):
            return False
        if test == "direct":
            return all(term(n) < n**-e for n in [*range(s, 2000), *big])
        return abs(term(10**7) / (10**7) ** -e - claim) <= 1e-5

    def test_reaches(test: str, e: int, said: str, claim: Any, conclusion: str) -> bool:
        """The test can draw that conclusion from such premises."""
        if test == "direct":  # smaller than a convergent series; larger than a divergent one
            return conclusion == said == "converges"
        return claim > 0 and conclusion == said  # a finite positive limit

    verdict = [
        letter
        for letter, argument in arguments.items()
        if premises_hold(*argument) and test_reaches(*argument)
    ]
    # Each distractor fails in the way its error names, and not by some other premise.
    expected = {
        "A": ("smaller-than-a-divergent-series", True, False),
        "B": ("inequality-in-the-wrong-direction", False, True),
        "D": ("zero-limit-with-a-divergent-series", True, False),
    }
    errors_of(item, {letter: name for letter, (name, _, _) in expected.items()})
    for letter, (name, true_premises, reaches) in expected.items():
        need(
            (premises_hold(*arguments[letter]), test_reaches(*arguments[letter]))
            == (true_premises, reaches),
            f"option {letter} does not fail as the error {name} says",
        )
    # The inequality of B fails at every n from the start: the terms are larger than 1/n^q.
    need(all(term(n) > n**-q for n in range(s, 2000)), "the terms are larger than 1/n^q")
    keyed(item, verdict)
    return record("none")


# -- q28: Taylor series from a pattern of derivatives ---------------------------------------------

Q28_TASK = r"Which of the following is the Taylor series for \(f\) about \(x = 2\)?"
Q28_BINDINGS = [
    bound(
        "stem",
        r"A function \(f\) has derivatives of all orders at \(x = <<center>>\). For every "
        r"integer \(n \ge <<start>>\), \(f^{(n)}(<<center>>) = "
        r"\frac{(-1)^n (n+<<shift>>)!}{<<base>>^n}\).",
    ),
    bound("stem", r"\(x = <<center>>\)"),
]


def check_q28() -> dict[str, Any]:
    item = base.load("bc-1-mcq-a-q28")
    center, start, shift, b = (
        float(v)
        for v in base.inputs(
            item, "center", "start", "shift", "base", task=Q28_TASK, bindings=Q28_BINDINGS
        )
    )
    need(start == 0 and shift == 1 and b > 0, "f^(n)(a) = (-1)^n (n+1)! / b^n for n >= 0")
    series = {}
    for letter in LETTERS:
        try:
            first_n, term = lib.tex_series(item["options"][letter])
        except lib.TexError as error:
            raise CheckFailure(f"option {letter}: {error}") from error
        need(first_n == 0, f"option {letter} starts at n = 0")
        series[letter] = safe(term)

    # Method 1: the coefficient of (x - a)^n is f^(n)(a) / n!; each option's coefficient at the
    # points x = a + 1 and x = a + 2 gives the coefficient and the center it is written about.
    def given(n: int) -> float:
        return (-1) ** n * math.factorial(n + 1) / b**n

    def centered(term: Answer, n: int) -> bool:
        want = given(n) / math.factorial(n)
        at1, at2 = term(n, center + 1), term(n, center + 2)
        return lib.close(at1, want, 1e-9) and lib.close(at2, want * 2**n, 1e-9)

    first = [letter for letter, term in series.items() if all(centered(term, n) for n in range(14))]

    # Method 2: a closed form with that pattern, f(x) = b^2 / (x - a + b)^2, whose Taylor
    # coefficients are found from its values on a circle (the Cauchy integral); the option's
    # partial sums must equal the closed form inside the radius of convergence b.
    def closed(x: float) -> float:
        return b**2 / (x - center + b) ** 2

    samples = 256
    for n in range(10):
        total = sum(
            b**2
            / (cmath.exp(2j * math.pi * j / samples) + b) ** 2
            * cmath.exp(-2j * math.pi * j * n / samples)
            for j in range(samples)
        )
        coefficient = (total / samples).real
        need(
            lib.close(coefficient, given(n) / math.factorial(n), 1e-9),
            f"the closed form has another coefficient at n = {n}",
        )
    points = lib.sample_points(center - 1.5, center + 1.5, POINTS)
    second = [
        letter
        for letter, term in series.items()
        if lib.same_function(lambda x, t=term: lib.series_sum(t, x, 0, 90), closed, points, 1e-8)
    ]
    # The distractors, rebuilt from the named errors.
    errors = {
        "A": (
            "coefficients-not-divided-by-n-factorial",
            lambda n, x: given(n) * (x - center) ** n,
        ),
        "B": (
            "powers-of-x-instead-of-x-minus-the-center",
            lambda n, x: given(n) / math.factorial(n) * x**n,
        ),
        "C": (
            "alternating-sign-dropped",
            lambda n, x: abs(given(n)) / math.factorial(n) * (x - center) ** n,
        ),
    }
    errors_of(item, {k: v[0] for k, v in errors.items()})
    for letter, (name, function) in errors.items():
        for n in range(8):
            for x in (center + 0.7, center - 1.3):
                need(
                    lib.close(series[letter](n, x), function(n, x), 1e-9),
                    f"option {letter} is not what {name} gives",
                )
    return structural(
        item,
        first,
        second,
        ["coefficients-from-the-derivative-pattern", "contour-integral-coefficients-and-sums"],
    )


# -- b-q06: the derivative of a rate, with units (editorial) ---------------------------------------

B06_TASK = "Which of the following is the best interpretation of this value?"
B06_BINDINGS = [
    bound(
        "stem",
        r"Let \(R(t)\) be the rate, in thousands of gallons per hour, at which water drains "
        r"\(t\) hours after the gate is opened.",
    ),
    bound("stem", r"It is known that \(R'(<<time>>) = -<<change>>\)."),
]


def check_b_q06() -> dict[str, Any]:
    """R is a rate, so R' is the rate of change of that rate. A model with R'(3) = -2.4 and a value
    of R(3) that the problem does not give shows that A and B are not forced; the sign makes C
    false."""
    item = base.load("bc-1-mcq-b-q06")
    time, change = base.inputs(item, "time", "change", task=B06_TASK, bindings=B06_BINDINGS)
    t0, k = float(time), float(change)
    texts = {
        "A": f"At {num(time)} hours after the gate is opened, water is draining at a rate of "
        f"{num(change)} thousand gallons per hour.",
        "B": f"During the first {num(time)} hours after the gate is opened, {num(change)} "
        "thousand gallons of water drain from the reservoir.",
        "C": f"At {num(time)} hours after the gate is opened, the rate at which water drains is "
        f"increasing at {num(change)} thousand gallons per hour per hour.",
        "D": f"At {num(time)} hours after the gate is opened, the rate at which water drains is "
        f"decreasing at {num(change)} thousand gallons per hour per hour.",
    }
    for letter, text in texts.items():
        need(" ".join(item["options"][letter].split()) == text, f"option {letter} is not {text!r}")

    # A model: R(t) = 10 - k (t - t0) - 0.1 (t - t0)^2 positive on [0, 2 t0]
    def model(t: float) -> float:
        return 10 - k * (t - t0) - 0.1 * (t - t0) ** 2

    slope = lib.derivative(model, t0)
    need(lib.close(slope, -k, 1e-9), "the model has the given derivative at t0")
    need(all(model(t) > 0 for t in (0.0, t0, 2 * t0)), "the model is a drainage rate (positive)")
    holds = {
        "A": lib.close(model(t0), k, 1e-9),  # claims R(t0) = k
        "B": lib.close(
            lib.gauss_kronrod(model, 0.0, t0), k, 1e-9
        ),  # claims the first t0 hours drain k
        "C": slope > 0 and lib.close(abs(slope), k, 1e-9),  # claims R'(t0) = +k
        "D": slope < 0 and lib.close(abs(slope), k, 1e-9),  # R decreasing at k per hour per hour
    }
    errors_of(
        item,
        {
            "A": "rate-of-change-read-as-the-rate",
            "B": "derivative-read-as-an-accumulated-amount",
            "C": "sign-of-the-derivative-ignored",
        },
    )
    keyed(item, [letter for letter, truth in holds.items() if truth])
    return record("none")


CHECKS = {
    "bc-1-mcq-a-q01": check_q01,
    "bc-1-mcq-a-q09": check_q09,
    "bc-1-mcq-a-q12": check_q12,
    "bc-1-mcq-a-q15": check_q15,
    "bc-1-mcq-a-q17": check_q17,
    "bc-1-mcq-a-q20": check_q20,
    "bc-1-mcq-a-q22": check_q22,
    "bc-1-mcq-a-q24": check_q24,
    "bc-1-mcq-a-q25": check_q25,
    "bc-1-mcq-a-q26": check_q26,
    "bc-1-mcq-a-q28": check_q28,
    "bc-1-mcq-b-q06": check_b_q06,
}


def records() -> dict[str, dict[str, Any]]:
    """Run every check; the result is the `machine` record of each batch item."""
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
