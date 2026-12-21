"""Author-side machine records for Calculus BC form 3, Section I Part A, q09–q16."""

from __future__ import annotations

import math
from fractions import Fraction
from typing import Any

import yaml
from apcy import bc_calc_expr, bc_items
from bc_machine_bc1 import keyed, num, numeric_options, record, written
from bc_machine_forms import bound, inputs, load, need, spec_of
from bc_machine_lib import agreement_text, derivative, relative_gap, tex_inner


def read(number: int, *names: str) -> tuple[dict[str, Any], list[Fraction]]:
    item = load(f"bc-3-mcq-a-q{number:02}")
    template, bindings = STEM[number]
    task = bc_items.render_binding(template, bc_items.param_values(item))
    return item, inputs(item, *names, task=task, bindings=[*bindings, bound("stem", template, "0")])


def checked_record(
    item: dict[str, Any],
    answer: Fraction | str,
    errors: dict[str, Fraction] | dict[str, str],
    methods: tuple[str, str],
    gap: float = 0.0,
) -> dict[str, Any]:
    need(gap <= 1e-9, f"{methods} disagree by {gap}")
    if isinstance(answer, Fraction):
        options = numeric_options(item)
        reference = num(answer)
    else:
        options = {
            letter: "".join(tex_inner(text).split()) for letter, text in item["options"].items()
        }
        reference = "".join(answer.split())

    keyed(item, [letter for letter, option in options.items() if option == answer])
    need(item["key"] == item["slot"]["planned_key"], "the key must match the planned slot")
    recorded_errors = {
        distractor["error"]: options[distractor["option"]] for distractor in item["distractors"]
    }
    need(len(recorded_errors) == len(item["distractors"]) == 3, "three distinct errors are needed")
    need(recorded_errors == errors, f"distractors differ from the calculated errors: {errors}")
    return record(item["slot"]["check"], reference, list(methods), agreement_text(gap))


def check_q09() -> dict[str, Any]:
    item, (x, y, left_x, left_y, right_x, right_y) = read(
        9, "touch_x", "touch_y", "line_left_x", "line_left_y", "line_right_x", "line_right_y"
    )
    spec = spec_of(item)
    curve, line = spec["curves"]
    need(curve["id"] == "f" and line["id"] == "tangent", "the displayed curve and tangent")
    need(line["style"] == "dashed" and written(spec["grid"]["step"]) == 1, "line style and grid")
    need(
        [written(edge) for edge in curve["domain"]] == [left_x, right_x],
        "the displayed curve endpoints",
    )
    need(left_x < x < right_x and right_y > left_y, "a rising line through the tangent point")
    slope = (right_y - left_y) / (right_x - left_x)
    intercept = y - slope * x
    need(left_y == slope * left_x + intercept, "the line passes through the tangent point")

    curve_expr = bc_calc_expr.parse(curve["expr"])

    def f(t: float) -> float:
        return bc_calc_expr.evaluate(curve_expr, t)

    need(f(float(x)) == float(y), "the curve passes through the tangent point")
    points = {(p["curve"], written(p["x"]), written(p["y"]), p["mark"]) for p in spec["points"]}
    f_left = written(f(float(left_x)))
    f_right = written(f(float(right_x)))
    need(
        points
        == {
            ("f", left_x, f_left, "filled"),
            ("f", x, y, "filled"),
            ("f", right_x, f_right, "filled"),
            ("tangent", right_x, right_y, "filled"),
        },
        "the marked points match the curve endpoints, the tangency and the line sample",
    )

    return checked_record(
        item,
        slope,
        {
            "use-tangent-intercept": intercept,
            "reverse-rise-and-run": 1 / slope,
            "use-curve-secant": (y - f_left) / (x - left_x),
        },
        ("tangent-rise-over-run", "curve-difference-quotient"),
        relative_gap(float(slope), derivative(f, float(x))),
    )


def check_q10() -> dict[str, Any]:
    item, (linear, constant, first, second) = read(
        10, "linear", "constant", "first_shift", "second_shift"
    )
    need(first < second, "distinct roots ordered by their shifts")
    # The other term vanishes at -first. Then compare the system
    # A+B=linear, second*A+first*B=constant by solving for B first.
    answer = (constant - linear * first) / (second - first)
    other = (linear * second - constant) / (second - first)
    need(linear - other == answer, "substitution and coefficient matching disagree")
    return checked_record(
        item,
        answer,
        {
            "swap-partial-fraction-coefficients": other,
            "copy-numerator-constant": constant,
            "use-positive-pole-location": (linear * first + constant) / (second - first),
        },
        ("substitute-at-pole", "match-polynomial-coefficients"),
    )


def check_q11() -> dict[str, Any]:
    item, (x_const, y_const, power) = read(11, "x_constant", "y_constant", "y_power")
    need(x_const == y_const == 1 and power > 1 and power % 2 == 0, "positive separated factors")
    new_power = power + 1
    left = rf"y+\frac{{y^{{{num(new_power)}}}}}{{{num(new_power)}}}"
    answer = left + r"=x+\sin(x)+C"
    wrong_left = rf"y+\frac{{y^{{{num(power)}}}}}{{{num(power)}}}"

    # Differentiate the integrated sides and compare their implicit slope with the DE.
    def lhs(y: float) -> float:
        return float(y_const) * y + y ** float(new_power) / float(new_power)

    def rhs(x: float) -> float:
        return float(x_const) * x + math.sin(x)

    gap = max(
        relative_gap(
            (float(x_const) + math.cos(x)) / (float(y_const) + y ** float(power)),
            derivative(rhs, x) / derivative(lhs, y),
        )
        for x, y in [(0.4, -0.5), (1.2, 0.9), (2, 1.3)]
    )
    return checked_record(
        item,
        answer,
        {
            "negate-cosine-antiderivative": left + r"=x-\sin(x)+C",
            "leave-cosine-unintegrated": left + r"=x+\cos(x)+C",
            "keep-original-power": wrong_left + r"=x+\sin(x)+C",
        },
        ("separate-and-integrate", "implicit-differentiation"),
        gap,
    )


def check_q12() -> dict[str, Any]:
    item, (base,) = read(12, "base")
    at = num(base)
    prefix = r"\lim_{h\to0}"

    def quotient(other: str, denominator: str) -> str:
        return prefix + rf"\frac{{f({at}+h)-f({other})}}{{{denominator}}}"

    answer = quotient(at, "h")
    errors = {
        "symmetric-difference": quotient(f"{at}-h", "h"),
        "square-denominator": quotient(at, "h^{2}"),
        "wrong-input-change": quotient(at, at),
    }
    # For f(base+s*h), the coefficient of f'(base)*h is s. A
    # quotient recovers the derivative for all f exactly when the
    # surviving linear term is divided by one copy of h.
    need(base != 0, "the constant denominator should be defined")
    first_order = {
        answer: (1, Fraction(1), 1),
        errors["symmetric-difference"]: (1 - (-1), Fraction(1), 1),
        errors["square-denominator"]: (1, Fraction(1), 2),
        errors["wrong-input-change"]: (1, base, 0),
    }
    matching = [
        option
        for option, (coefficient, denominator, power) in first_order.items()
        if power == 1 and coefficient / denominator == 1
    ]
    need(matching == [answer], "difference quotient and first-order expansion disagree")
    return checked_record(item, answer, errors, ("derivative-definition", "first-order-expansion"))


def check_q13() -> dict[str, Any]:
    item, (left, right, low, high, target) = read(13, "left", "right", "low", "high", "target")
    need(left < right and low < target < high, "continuity and strict bracketing for IVT")
    straight_crossing = left + (right - left) * (target - low) / (high - low)
    linear_cutoff = Fraction(math.ceil(straight_crossing))
    intervals = {
        "assume-linear-interpolation": (left, linear_cutoff),
        "confuse-target-and-input": (target, right),
        "use-endpoint-output-as-cutoff": (abs(low), right),
    }
    # Subtract the target to get a sign change. For any interior crossing c,
    # the broken line through (left,low), (c,target), (right,high) has that sole crossing.
    need((low - target) * (high - target) < 0, "the shifted function changes sign")
    for start, finish in intervals.values():
        need(left <= start < finish <= right, "distractor interval inside the domain")
        crossing = (left + start) / 2 if left < start else (finish + right) / 2
        need(left < crossing < right and not start < crossing < finish, "a counterexample exists")
        need((target - low) / (crossing - left) > 0, "the first segment is strictly increasing")
        need((high - target) / (right - crossing) > 0, "the second segment is strictly increasing")

    def interval(start: Fraction, finish: Fraction) -> str:
        return f"({num(start)},{num(finish)})"

    return checked_record(
        item,
        interval(left, right),
        {error: interval(*bounds) for error, bounds in intervals.items()},
        ("ivt-between-endpoint-values", "shift-to-zero-and-test-subintervals"),
    )


def check_q14() -> dict[str, Any]:
    item, (initial, capacity, goal, benches) = read(
        14, "initial", "capacity", "goal", "bench_space"
    )
    need(0 < initial < capacity < goal < benches, "initial population and the three thresholds")
    # Normalize time by the positive intrinsic growth rate. The positive
    # equilibrium solves 1-P/K=0, with positive growth below it.
    equilibrium = 1 / (1 / capacity)
    need(initial * (1 - initial / capacity) > 0, "the population increases toward equilibrium")
    late_population = float(capacity) / (1 + float(capacity / initial - 1) * math.exp(-40))
    return checked_record(
        item,
        equilibrium,
        {
            "confuse-capacity-with-initial-value": initial,
            "confuse-capacity-with-production-goal": goal,
            "confuse-capacity-with-bench-space": benches,
        },
        ("logistic-equilibrium", "logistic-solution-limit"),
        relative_gap(float(equilibrium), late_population),
    )


def check_q15() -> dict[str, Any]:
    item, (scale, center, degree) = read(15, "scale", "center", "degree")
    need(center == 0 and scale > 0 and degree == 3, "a cubic Maclaurin polynomial")
    powers = [scale**n for n in range(int(degree) + 1)]
    series = [power / math.factorial(n) for n, power in enumerate(powers)]

    # Derivative recurrence f^(n)(0) = scale*f^(n-1)(0), starting at exp(0)=1.
    at_center = Fraction(1)
    derivatives = [at_center]
    for n in range(1, int(degree) + 1):
        at_center *= scale
        derivatives.append(at_center / math.factorial(n))
    need(series == derivatives, "series substitution and derivatives disagree")

    def polynomial(coefficients: list[Fraction]) -> str:
        terms = []
        for exponent, coefficient in enumerate(coefficients):
            if coefficient == 0:
                continue
            if coefficient.denominator == 1:
                term = str(coefficient.numerator)
            else:
                term = rf"\frac{{{coefficient.numerator}}}{{{coefficient.denominator}}}"
            if exponent:
                variable = "x" if exponent == 1 else f"x^{exponent}"
                term = variable if coefficient == 1 else term + variable
            terms.append(term)
        return "+".join(terms)

    return checked_record(
        item,
        polynomial(series),
        {
            "use-degree-in-place-of-factorial": polynomial([*series[:-1], powers[-1] / degree]),
            "omit-taylor-factorials": polynomial(powers),
            "omit-constant-term": polynomial([Fraction(0), *series[1:]]),
        },
        ("substitute-into-exponential-series", "derivatives-at-center"),
    )


def check_q16() -> dict[str, Any]:
    item, (start, mid, end, first, middle, last) = read(
        16, "day_start", "day_mid", "day_end", "depth_start", "depth_mid", "depth_end"
    )
    need(start < mid < end, "measurement days must strictly increase")
    left_span, right_span = mid - start, end - mid
    answer = (last - first) / (end - start)
    left_rate, right_rate = (middle - first) / left_span, (last - middle) / right_span
    weighted = (left_span * left_rate + right_span * right_rate) / (left_span + right_span)
    need(answer == weighted, "endpoint quotient and weighted rates disagree")
    return checked_record(
        item,
        answer,
        {
            "use-first-depth-increase": middle - first,
            "use-total-depth-increase": last - first,
            "report-final-depth": last,
        },
        ("average-rate-quotient", "weighted-subinterval-rates"),
    )


CHECKS = {
    "bc-3-mcq-a-q09": check_q09,
    "bc-3-mcq-a-q10": check_q10,
    "bc-3-mcq-a-q11": check_q11,
    "bc-3-mcq-a-q12": check_q12,
    "bc-3-mcq-a-q13": check_q13,
    "bc-3-mcq-a-q14": check_q14,
    "bc-3-mcq-a-q15": check_q15,
    "bc-3-mcq-a-q16": check_q16,
}


def records() -> dict[str, dict[str, Any]]:
    return {item_id: check() for item_id, check in CHECKS.items()}


# Pin each binding to the input role used by the corresponding computation.
STEM = {
    9: (
        r"Estimate \(f'(<<touch_x>>)\).",
        [
            bound(
                "stem",
                r"The graph of \(f\) and its tangent line at \(x=<<touch_x>>\) are shown.",
                "0",
            ),
            bound(
                "figure",
                "<<touch_y>>+<<linear>>*(x-<<touch_x>>)+<<quadratic>>*(x-<<touch_x>>)^<<power>>",
                "curves.f.expr",
            ),
            bound("figure", "y = f(x)", "curves.f.label"),
            bound("figure", "<<line_left_x>>", "curves.tangent.data.0.0"),
            bound("figure", "<<line_left_y>>", "curves.tangent.data.0.1"),
            bound("figure", "<<line_right_x>>", "curves.tangent.data.1.0"),
            bound("figure", "<<line_right_y>>", "curves.tangent.data.1.1"),
            bound("figure", "tangent line", "curves.tangent.label"),
        ],
    ),
    10: (
        r"What is the value of \(A\)?",
        [
            bound(
                "stem",
                r"The partial fraction decomposition of \(\frac{<<linear>>x+<<constant>>}"
                r"{(x+<<first_shift>>)(x+<<second_shift>>)}\) is "
                r"\(\frac{A}{x+<<first_shift>>}+\frac{B}{x+<<second_shift>>}\).",
                "0",
            ),
        ],
    ),
    11: (
        r"Which equation is an implicit general solution of "
        r"\(\frac{dy}{dx}=\frac{<<x_constant>>+\cos(x)}{<<y_constant>>+y^{<<y_power>>}}\)?",
        [],
    ),
    12: (
        r"Which limit expression always equals \(f'(<<base>>)\)?",
        [bound("stem", r"Assume \(f\) is differentiable at \(x=<<base>>\).", "0")],
    ),
    13: (
        r"Which interval is guaranteed by the Intermediate Value Theorem to contain a value "
        r"of \(x\) for which \(g(x)=<<target>>\)?",
        [
            bound(
                "stem",
                r"A continuous function \(g\) on \([<<left>>,<<right>>]\) satisfies "
                r"\(g(<<left>>)=<<low>>\) and \(g(<<right>>)=<<high>>\).",
                "0",
            ),
        ],
    ),
    14: (
        "According to the model, what number of ferns will the population approach over time?",
        [
            bound(
                "stem",
                r"At a greenhouse nursery, a population of rare ferns grows logistically "
                r"from an initial population of \(<<initial>>\) plants.",
                "0",
            ),
            bound("stem", r"The model has a carrying capacity of \(<<capacity>>\) plants.", "0"),
            bound(
                "stem",
                r"The nursery aims to raise \(<<goal>>\) plants and has bench space "
                r"for \(<<bench_space>>\) plants.",
                "0",
            ),
        ],
    ),
    15: (
        r"What is the degree-\(<<degree>>\) Taylor polynomial for \(f(x)=e^{<<scale>>x}\) "
        r"centered at \(x=<<center>>\)?",
        [],
    ),
    16: (
        "What is the average rate of change in depth, in centimeters per day, "
        "from day <<day_start>> to day <<day_end>>?",
        [
            bound("stem", "A river gauge records the water depth at a footbridge.", "0"),
            bound("stem", "Day", "1.columns.0"),
            bound("stem", "<<day_start>>", "1.columns.1"),
            bound("stem", "<<day_mid>>", "1.columns.2"),
            bound("stem", "<<day_end>>", "1.columns.3"),
            bound("stem", "Depth (cm)", "1.rows.0.0"),
            bound("stem", "<<depth_start>>", "1.rows.0.1"),
            bound("stem", "<<depth_mid>>", "1.rows.0.2"),
            bound("stem", "<<depth_end>>", "1.rows.0.3"),
        ],
    ),
}


if __name__ == "__main__":
    print(yaml.safe_dump(records(), sort_keys=False, width=100), end="")
