"""Author-side machine records for Calculus BC form 2, Section I Part A, q01–q07."""

from __future__ import annotations

import math
from fractions import Fraction
from pathlib import Path
from typing import Any

import bc_machine_bc1 as pilot
import yaml
from apcy import bc_items
from apcy.bc_calc_expr import compile_expr
from bc_machine_bc1 import bound, keyed, need, num, poly_mul, record
from bc_machine_bc1_e import exact
from bc_machine_lib import (
    agreement_text,
    derivative,
    gauss_kronrod,
    relative_gap,
    tex_equation,
    tex_function,
    tex_inner,
)

ITEMS = Path("items/calculus-bc/bc-2")


def read(number: int, *names: str) -> tuple[dict[str, Any], list[Fraction]]:
    # The pilot validator still resolves figures through its module-level item directory.
    previous = pilot.ITEMS
    try:
        pilot.ITEMS = ITEMS
        item = pilot.load(f"bc-2-mcq-a-q{number:02}")
        task_template, bindings = STEM[number]
        task = bc_items.render_binding(task_template, bc_items.param_values(item))
        return item, pilot.inputs(item, *names, task=task, bindings=bindings)
    finally:
        pilot.ITEMS = previous


def check_q01() -> dict[str, Any]:
    item, (start, left, split, right, end) = read(
        1, "start", "left_turn", "split", "right_turn", "end"
    )
    cuts = [start, left, split, right, end]
    need(all(a < b for a, b in zip(cuts, cuts[1:])), "intervals must be ordered")
    signs = item["stem"][1]["rows"][0][1:]
    first, second = (index for index, sign in enumerate(signs) if sign == "Positive")
    need(second == first + 1, "positive intervals must be adjacent")
    answer = (cuts[first], cuts[second + 1])
    errors = {
        "extend-into-decrease": (answer[0], end),
        "stop-at-table-break": (answer[0], split),
        "reverse-derivative-sign": (start, cuts[signs.index("Negative") + 1]),
    }

    def interval_text(interval: tuple[Fraction, Fraction]) -> str:
        a, b = interval
        return f"({num(a)},{num(b)})"

    options = {letter: tex_inner(text).replace(" ", "") for letter, text in item["options"].items()}
    keyed(item, [letter for letter, text in options.items() if text == interval_text(answer)])
    for distractor in item["distractors"]:
        expected = interval_text(errors[distractor["error"]])
        need(options[distractor["option"]] == expected, f"option for {distractor['error']}")

    # The negative columns exclude any open interval overlapping them. Among
    # the remaining intervals from table endpoints, find the widest.
    intervals = list(zip(cuts, cuts[1:]))
    excluded = [pair for pair, sign in zip(intervals, signs, strict=True) if sign == "Negative"]
    allowed = [
        (a, b)
        for index, a in enumerate(cuts)
        for b in cuts[index + 1 :]
        if all(b <= lo or hi <= a for lo, hi in excluded)
    ]
    widest = max(allowed, key=lambda pair: pair[1] - pair[0])
    need(widest == answer, "positive run and negative-interval exclusion disagree")
    return record("exact", interval_text(answer), ["positive-run", "negative-exclusion"], "0")


def check_q02() -> dict[str, Any]:
    item, (target,) = read(2, "target")
    need(target > 0, "the target mass must be positive")
    ratios = (0.0, 0.18, 0.43, 0.8, 0.96)
    samples = [(float(target) * ratio, k) for ratio in ratios for k in (0.4, 1.3, 2.2)]
    values = [k * (float(target) - m) for m, k in samples]
    errors = {
        "reverse-target-difference": [-value for value in values],
        "use-current-mass": [k * m for m, k in samples],
        "use-target-mass": [k * float(target) for _, k in samples],
    }
    option_values = {}
    for letter, text in item["options"].items():
        left, right = tex_equation(text)
        need(left == r"\frac{dm}{dt}", f"{letter} must give the time derivative of mass")
        rate = tex_function(right, ("m", "k"))
        option_values[letter] = [rate(m, k) for m, k in samples]
    keyed(item, [letter for letter, readings in option_values.items() if readings == values])
    for distractor in item["distractors"]:
        need(
            option_values[distractor["option"]] == errors[distractor["error"]],
            f"option for {distractor['error']}",
        )

    # The missing mass decays exponentially. Differentiate the resulting mass
    # history independently and compare its initial slope for each sample.
    def initial_rate(m: float, k: float) -> float:
        missing = float(target) - m
        return derivative(lambda t: m - missing * math.expm1(-k * t), 0)

    gap = max(
        relative_gap(value, initial_rate(m, k))
        for (m, k), value in zip(samples, values, strict=True)
    )
    need(gap < 1e-8, f"the equation disagrees with the exponential mass model: {gap}")
    return record(
        "structural",
        rf"\frac{{dm}}{{dt}}=k({num(target)}-m)",
        ["positive-remaining-mass", "exponential-mass-history"],
        agreement_text(gap),
    )


def check_q03() -> dict[str, Any]:
    item, (coefficient, power, scale, at) = read(3, "coefficient", "power", "log_scale", "at")
    need(at > 0 and power.denominator == 1, "evaluate an integer power and log at a positive input")
    power_derivative = coefficient * power * at ** (int(power) - 1)
    log_derivative = scale / at
    estimated = derivative(
        lambda x: float(coefficient) * x ** int(power) - float(scale) * math.log(x),
        float(at),
    )
    return exact(
        item,
        power_derivative - log_derivative,
        estimated,
        ("power-and-log-derivative", "numerical-derivative"),
        {
            "drop-logarithmic-term": power_derivative,
            "lose-logarithm-sign": power_derivative + log_derivative,
            "retain-power-exponent": power_derivative * at - log_derivative,
        },
    )


def check_q04() -> dict[str, Any]:
    item, (lo, divisor, scale, offset, cos_scale, power) = read(
        4, "lo", "angle_divisor", "scale", "offset", "cos_scale", "power"
    )
    need(lo == 0 and divisor == 2 and power == 2, "cosine endpoints must be one and zero")
    need(cos_scale > 0, "the substitution must have a nonzero positive coefficient")
    begin, finish = offset + cos_scale, offset
    exponent = int(power)
    scaled_change = scale / cos_scale * (begin ** (exponent + 1) - finish ** (exponent + 1))
    estimated = gauss_kronrod(
        lambda x: (
            float(scale)
            * math.sin(x)
            * (float(offset) + float(cos_scale) * math.cos(x)) ** exponent
        ),
        float(lo),
        math.pi / float(divisor),
    )
    no_offset = scale * cos_scale**exponent / (power + 1)
    return exact(
        item,
        scaled_change / (power + 1),
        estimated,
        ("substitution-with-new-bounds", "gauss-kronrod"),
        {
            "drop-inner-constant": no_offset,
            "omit-cross-term": scale * offset**exponent + no_offset,
            "divide-by-old-exponent": scaled_change / power,
        },
    )


def check_q05() -> dict[str, Any]:
    item, (start, first, second, end, initial, step, *slopes) = read(
        5,
        "start",
        "first_stop",
        "second_stop",
        "end",
        "initial_value",
        "step",
        "slope_start",
        "slope_first_stop",
        "slope_second_stop",
        "slope_end",
    )
    widths = [first - start, second - first, end - second]
    need(step > 0 and all(width == step for width in widths), "table must match the Euler steps")
    answer = initial
    for slope in slopes[:-1]:
        answer += step * slope

    # With slopes independent of y, the total change is also a left rectangle sum.
    change = sum(width * slope for width, slope in zip(widths, slopes[:-1], strict=True))
    return exact(
        item,
        answer,
        float(initial + change),
        ("forward-euler-updates", "left-rectangle-sum"),
        {
            "omit-step-size": initial + sum(slopes[:-1]),
            "use-right-endpoint-slopes": initial + step * sum(slopes[1:]),
            "take-one-full-width-step": initial + (end - start) * slopes[0],
        },
    )


def check_q06() -> dict[str, Any]:
    item, (left, right, at, center, lower, upper, divisor, power, scale, transform_offset) = read(
        6,
        "left",
        "right",
        "at",
        "center",
        "lower_scale",
        "upper_scale",
        "period_divisor",
        "power",
        "transform_scale",
        "transform_offset",
    )
    need(left == -right and left < at == 0 < right, "the approach input must lie between the edges")
    need(at == 0, "the approach input is zero")
    need(divisor == 2 * right and power == 2, "the squared sine must go from zero to one")
    need(lower > 0 and upper > 0, "the curves must give lower and upper bounds")
    need(
        r"g(x)\le 2f(x)-1\le h(x)" in item["stem"][0]["text"],
        "the graphed bounds must squeeze 2f(x)-1",
    )
    need(scale == 2 and transform_offset == 1, "the affine transform must be 2f(x)-1")

    spec = yaml.safe_load((ITEMS / item["figure"]["spec"]).read_text(encoding="utf-8"))
    curves = {curve["id"]: curve for curve in spec["curves"]}
    need(set(curves) == {"g", "h"}, "exactly two bounding curves are required")
    for curve in curves.values():
        need(list(map(pilot.written, curve["domain"])) == [left, right], "plotted bound extents")
    g, h = (compile_expr(curves[name]["expr"]) for name in ("g", "h"))
    for edge in (left, right):
        need(g(float(edge)) == float(center - lower), "lower curve edge")
        need(h(float(edge)) == float(center + upper), "upper curve edge")
    for distance in (float(right) / 10**exponent for exponent in range(1, 7)):
        for x in (float(at) - distance, float(at) + distance):
            need(g(x) <= float(center) <= h(x), "bounds on each side of the approach input")
    squeezed_limit = (g(float(at)) + h(float(at))) / 2
    need(relative_gap(g(float(at)), h(float(at))) < 1e-8, "bounds meet at the approach input")
    answer = (center + transform_offset) / scale
    numeric = (squeezed_limit + transform_offset) / scale
    return exact(
        item,
        answer,
        numeric,
        ("squeeze-transformed-expression", "invert-affine-transformation"),
        {
            "report-approach-input": at,
            "omit-inversion": center,
            "apply-transformation-forward": scale * center - transform_offset,
        },
    )


def check_q07() -> dict[str, Any]:
    item, (quadratic, power, linear, constant, rate, at) = read(
        7, "quadratic", "power", "linear_magnitude", "constant", "rate", "at"
    )
    need(power == 2 and at == 0, "the polynomial is quadratic and the evaluation is at zero")
    exponential_only = rate**2 * constant
    polynomial_only = 2 * quadratic
    mixed = -2 * rate * linear
    series = poly_mul([constant, -linear, quadratic], [Fraction(1), rate, rate**2 / 2])
    return exact(
        item,
        polynomial_only + mixed + exponential_only,
        float(2 * series[2]),
        ("second-product-derivative", "multiply-taylor-coefficients"),
        {
            "freeze-polynomial-factor": exponential_only,
            "omit-mixed-terms": polynomial_only + exponential_only,
            "lose-linear-term-sign": polynomial_only - mixed + exponential_only,
        },
    )


CHECKS = {
    f"bc-2-mcq-a-q{number:02}": check
    for number, check in enumerate(
        (check_q01, check_q02, check_q03, check_q04, check_q05, check_q06, check_q07), 1
    )
}


def records() -> dict[str, dict[str, Any]]:
    return {item: check() for item, check in CHECKS.items()}


Q03_TASK = r"What is the value of \(f'(<<at>>)\)?"
Q05_TASK = (
    r"Starting at \(x=<<start>>\) with \(y=<<initial_value>>\), use Euler's method "
    r"with step size \(<<step>>\) to approximate \(y(<<end>>)\)."
)
Q06_TASK = r"What is the value of \(\lim_{x\to <<at>>} f(x)\)?"
Q07_TASK = r"What is the value of \(f''(<<at>>)\)?"

STEM = {
    1: (
        r"What is the largest open interval on which \(f\) is increasing?",
        [
            bound(
                "stem",
                r"The table gives the sign of \(f'\) on open subintervals of the domain of a "
                r"function \(f\) that is differentiable throughout the interval covered by "
                r"the table.",
                "0",
            ),
            bound("stem", "Interval", "1.columns.0"),
            bound("stem", r"\((<<start>>,<<left_turn>>)\)", "1.columns.1"),
            bound("stem", r"\((<<left_turn>>,<<split>>)\)", "1.columns.2"),
            bound("stem", r"\((<<split>>,<<right_turn>>)\)", "1.columns.3"),
            bound("stem", r"\((<<right_turn>>,<<end>>)\)", "1.columns.4"),
            bound("stem", r"Sign of \(f'(x)\)", "1.rows.0.0"),
            bound("stem", "Negative", "1.rows.0.1"),
            bound("stem", "Positive", "1.rows.0.2"),
            bound("stem", "Positive", "1.rows.0.3"),
            bound("stem", "Negative", "1.rows.0.4"),
        ],
    ),
    2: (
        r"Which differential equation models \(m\) before the target is reached?",
        [
            bound(
                "stem",
                "At a pottery glazing bench, dry glaze powder is added to a mixing bowl toward "
                "a target mass of <<target>> grams.",
                "0",
            ),
            bound(
                "stem",
                "Before the target is reached, the rate at which the mass increases is "
                "proportional to the mass of powder still needed to reach the target.",
                "0",
            ),
            bound(
                "stem",
                r"Let \(m\) be the mass of powder in the bowl, in grams, at time \(t\), and let "
                r"\(k\) be the positive constant of proportionality.",
                "1",
            ),
        ],
    ),
    3: (
        Q03_TASK,
        [
            bound(
                "stem",
                r"Let \(f(x)=<<coefficient>>x^{<<power>>}-<<log_scale>>\ln x\) for positive \(x\).",
                "0",
            ),
            bound("stem", Q03_TASK, "0"),
        ],
    ),
    4: (
        "Evaluate the definite integral.",
        [
            bound(
                "stem",
                r"\[\int_{<<lo>>}^{\frac{\pi}{<<angle_divisor>>}}<<scale>>\sin "
                r"x\,(<<offset>>+<<cos_scale>>\cos x)^{<<power>>}\,dx\]",
                "1",
            ),
        ],
    ),
    5: (
        Q05_TASK,
        [
            bound(
                "stem",
                r"The table gives values of \(F(x)\) for the differential equation "
                r"\(\frac{dy}{dx}=F(x)\).",
                "0",
            ),
            bound("stem", Q05_TASK, "0"),
            bound("stem", r"\(x\)", "1.columns.0"),
            bound("stem", r"\(<<start>>\)", "1.columns.1"),
            bound("stem", r"\(<<first_stop>>\)", "1.columns.2"),
            bound("stem", r"\(<<second_stop>>\)", "1.columns.3"),
            bound("stem", r"\(<<end>>\)", "1.columns.4"),
            bound("stem", r"\(F(x)\)", "1.rows.0.0"),
            bound("stem", r"\(<<slope_start>>\)", "1.rows.0.1"),
            bound("stem", r"\(<<slope_first_stop>>\)", "1.rows.0.2"),
            bound("stem", r"\(<<slope_second_stop>>\)", "1.rows.0.3"),
            bound("stem", r"\(<<slope_end>>\)", "1.rows.0.4"),
        ],
    ),
    6: (
        Q06_TASK,
        [
            bound("stem", r"The graphs of \(g\) and \(h\) are shown.", "0"),
            bound(
                "stem",
                r"A function \(f\) satisfies \(g(x)\le "
                r"<<transform_scale>>f(x)-<<transform_offset>>\le h(x)\) "
                r"for every \(x\) "
                r"in \((<<left>>,<<right>>)\) other than \(<<at>>\).",
                "0",
            ),
            bound("stem", Q06_TASK, "0"),
            bound(
                "figure",
                "<<center>>-<<lower_scale>>*sin(pi*x/<<period_divisor>>)^<<power>>",
                "curves.g.expr",
            ),
            bound("figure", "y = g(x)", "curves.g.label"),
            bound(
                "figure",
                "<<center>>+<<upper_scale>>*sin(pi*x/<<period_divisor>>)^<<power>>",
                "curves.h.expr",
            ),
            bound("figure", "y = h(x)", "curves.h.label"),
        ],
    ),
    7: (
        Q07_TASK,
        [
            bound(
                "stem",
                r"Let \(f(x)=(<<quadratic>>x^{<<power>>}-<<linear_magnitude>>x+<<constant>>)"
                r"e^{<<rate>>x}\).",
                "0",
            ),
            bound("stem", Q07_TASK, "0"),
        ],
    ),
}


if __name__ == "__main__":
    print(yaml.safe_dump(records(), sort_keys=False, width=100), end="")
