"""Author-side machine records for Calculus BC form 2, Section I Part A, q08–q15."""

from __future__ import annotations

import math
from fractions import Fraction
from typing import Any

import yaml
from apcy import bc_items
from bc_machine_bc1 import keyed, num, record, written
from bc_machine_bc1_e import exact
from bc_machine_forms import bound, inputs, load, need, spec_of
from bc_machine_lib import gauss_kronrod, relative_gap, tex_inner, tex_series


def read(number: int, *names: str) -> tuple[dict[str, Any], list[Fraction]]:
    item = load(f"bc-2-mcq-a-q{number:02}")
    task, bindings = STEM[number]
    task = bc_items.render_binding(task, bc_items.param_values(item))
    return item, inputs(item, *names, task=task, bindings=bindings)


def check_text_options(item: dict[str, Any], answer: str, errors: dict[str, str]) -> None:
    options = {letter: " ".join(text.split()) for letter, text in item["options"].items()}
    keyed(item, [letter for letter, text in options.items() if text == answer])
    need(len(errors) == len(item["distractors"]), "each distractor needs an expected option")
    for distractor in item["distractors"]:
        error = distractor["error"]
        need(
            error in errors and options[distractor["option"]] == errors[error],
            f"option for {error}",
        )


def check_q08() -> dict[str, Any]:
    item, (start, numerator, scale) = read(8, "start", "numerator", "exponent_scale")
    need(start >= 1 and start.denominator == 1, "start at a positive integer")
    need(numerator > 0 and scale > 0, "positive numerator and exponent coefficient")

    # The power antiderivative at infinity is finite exactly when 1 - scale*p < 0.
    # At equality the integral grows logarithmically. The nth-term test excludes p <= 0.
    cutoff = 1 / scale

    # The positive decreasing cases condense to a geometric series. Block sizes grow by
    # a factor of two, and the power denominator grows by 2**(scale*p).
    condensed_cutoff = Fraction(math.log2(2)) / scale
    need(cutoff == condensed_cutoff, "integral and condensation thresholds disagree")

    threshold = (
        str(cutoff.numerator)
        if cutoff.denominator == 1
        else rf"\frac{{{cutoff.numerator}}}{{{cutoff.denominator}}}"
    )
    answer = rf"({threshold},\infty)"
    options = {letter: "".join(tex_inner(text).split()) for letter, text in item["options"].items()}
    keyed(item, [letter for letter, text in options.items() if text == answer])
    errors = {
        "allow-zero-exponent": r"[0,\infty)",
        "confuse-term-and-series-limits": r"(0,\infty)",
        "include-harmonic-boundary": rf"[{threshold},\infty)",
    }
    for distractor in item["distractors"]:
        error = distractor["error"]
        need(errors.get(error) == options[distractor["option"]], f"option for {error}")
    return record("exact", answer, ["integral-threshold", "dyadic-condensation"], "0")


def check_q09() -> dict[str, Any]:
    item, (lo, scale, offset, decay) = read(9, "lower", "scale", "offset", "decay")
    need(scale > 0 and decay > 0, "the integrand is positive and decays")
    need(offset - decay * lo == 0, "the exponential at the lower bound must equal one")
    area = scale / decay

    # Integrate the original density on the unit interval using x = lo + t/(1-t).
    def transformed(t: float) -> float:
        remaining = 1 - t
        x = float(lo) + t / remaining
        return float(scale) * math.exp(float(offset) - float(decay) * x) / remaining**2

    numeric = gauss_kronrod(transformed, 0, 1)
    need(relative_gap(float(area), numeric) < 1e-8, "antiderivative and quadrature disagree")
    check_text_options(
        item,
        rf"It converges to \({num(area)}\) because the integrals over finite intervals "
        rf"approach \({num(area)}\).",
        {
            "unbounded-means-divergent": "It diverges because the upper limit of integration "
            "is infinite.",
            "limit-is-integral": r"It converges to \(0\) because the integrand approaches \(0\).",
            "omit-chain-factor": (
                rf"It converges to \({num(scale)}\) because the antiderivative is "
                rf"\(-{num(scale)}e^{{{num(offset)}-{num(decay)}x}}\)."
            ),
        },
    )
    return record("none")


def check_q10() -> dict[str, Any]:
    item, (base, target, value, slope) = read(10, "base", "target", "value", "slope")
    change = target - base
    intercept = value - slope * base
    return exact(
        item,
        value + slope * change,
        float(slope * target + intercept),
        ("tangent-increment", "tangent-intercept"),
        {
            "reverse-input-change": value - slope * change,
            "use-x-increment-only": value + change,
            "use-full-unit-increment": value + slope,
        },
    )


def check_q11() -> dict[str, Any]:
    item, (a, b, c, d) = read(
        11, "leading_numerator", "constant_numerator", "leading_denominator", "constant_denominator"
    )
    need(c > 0 and d > 0, "no denominator zero and both end limits exist")
    right, left = a / c, b / d
    need(right < left, "the positive-infinity limit is the smaller asymptote")

    def quotient(x: float) -> float:
        growth = math.exp(x)
        return (float(a) * growth + float(b)) / (float(c) * growth + float(d))

    numeric_right, numeric_left = quotient(32), quotient(-32)
    need(relative_gap(float(left), numeric_left) < 1e-8, "left-end limits disagree")
    return exact(
        item,
        right,
        min(numeric_right, numeric_left),
        ("quotient-end-limits", "evaluate-exponential-tails"),
        {
            "evaluate-at-origin": (a + b) / (c + d),
            "omit-leading-denominator": a,
            "choose-higher-asymptote": left,
        },
    )


def check_q12() -> dict[str, Any]:
    item, (start, scale, offset) = read(12, "start", "scale", "offset")
    need(start >= 1 and start.denominator == 1, "start at a positive integer")
    need(scale > 0 and offset > 0, "positive increasing terms")

    # The ratio of leading coefficients is scale/1.
    term_limit = scale
    # Cross-multiplication gives offset*(n-start) >= 0 for each n >= start.
    # Thus all partial sums grow at least as fast as a sum of this positive lower bound.
    lower_bound = scale * start / (start + offset)
    need(0 < lower_bound < term_limit, "nth-term and positive lower-bound tests disagree")
    first, term = tex_series(item["stem"][1]["tex"])
    tail = max(first, math.ceil(offset * 10**9))
    need(first == start, "the TeX series starts at the bound input")
    need(relative_gap(float(term_limit), term(tail, 0)) < 1e-8, "numerical term limit disagrees")
    need(term(first + 1, 0) > term(first, 0) > 0, "the positive terms must increase")
    check_text_options(
        item,
        r"The series diverges because its terms do not approach \(0\).",
        {
            # Dividing the consecutive-term ratio by n**2 also gives a limit of one.
            "ratio-test-claim": (
                r"The series converges because the ratio of consecutive terms approaches \(1\)."
            ),
            "nonzero-limit-means-convergent": (
                rf"The series converges because its terms approach \({num(term_limit)}\)."
            ),
            "positive-terms-diverge": "The series diverges because its terms are positive.",
        },
    )
    return record("none")


def check_q13() -> dict[str, Any]:
    item, (lo, hi, linear, power) = read(13, "lo", "hi", "linear", "power")
    need(0 < lo < hi and power == 3, "cubic derivative must increase throughout the interval")
    secant = (hi**power - linear * hi - (lo**power - linear * lo)) / (hi - lo)
    square = (secant + linear) / power
    need(square > 0, "the secant slope must give a positive square")
    answer = Fraction(math.isqrt(square.numerator), math.isqrt(square.denominator))
    need(answer**2 == square and lo < answer < hi, "exact interior root")
    factored = math.sqrt(float((hi**2 + hi * lo + lo**2) / power))
    return exact(
        item,
        answer,
        factored,
        ("secant-and-derivative", "factored-cubic-difference"),
        {
            "use-interval-midpoint": (lo + hi) / 2,
            "use-interval-width": hi - lo,
            "use-right-endpoint": hi,
        },
    )


def check_q14() -> dict[str, Any]:
    item, (at, left_x, left_y, left_limit, right_limit, right_x, right_y) = read(
        14, "approach", "left_x", "left_y", "left_limit", "right_limit", "right_x", "right_y"
    )
    need(left_x < at < right_x and left_limit != right_limit, "branches must show a jump")
    spec = spec_of(item)
    marks = {
        (point["curve"], written(point["x"]), written(point["y"]), point.get("mark"))
        for point in spec["points"]
    }
    need(len(spec["points"]) == 2, "one mark per branch is required")
    need(
        marks == {("left", at, left_limit, "hollow"), ("right", at, right_limit, "filled")},
        "branch endpoints must have the expected coordinates and fill",
    )
    left_height = next(y for branch, _, y, _ in marks if branch == "left")
    right_height = next(y for branch, _, y, _ in marks if branch == "right")

    curves = {
        curve["id"]: [tuple(map(written, vertex)) for vertex in curve["data"]]
        for curve in spec["curves"]
    }
    expected_curves = {
        "left": [(left_x, left_y), (at, left_limit)],
        "right": [(at, right_limit), (right_x, right_y)],
    }
    need(curves == expected_curves, "each branch must be a single segment at the approach input")
    (x0, y0), (x1, y1) = curves["left"]
    slope = (y1 - y0) / (x1 - x0)
    left_limit_value = slope * at + (y0 - slope * x0)
    (right_x0, right_y0), (right_x1, right_y1) = curves["right"]
    right_slope = (right_y1 - right_y0) / (right_x1 - right_x0)
    right_limit_value = right_slope * (at - right_x0) + right_y0
    answer = left_limit_value - right_limit_value
    need(
        math.isclose(float(answer), float(left_height - right_height)),
        "one-sided branch limits disagree with marked endpoints",
    )
    return exact(
        item,
        answer,
        float(answer),
        ("subtract-one-sided-limits", "use-branch-endpoints"),
        {
            "add-limit-heights": left_height + right_height,
            "use-filled-value-twice": Fraction(0),
            "read-far-endpoint": left_y,
        },
    )


def check_q15() -> dict[str, Any]:
    item, (start, base, shift, increment) = read(15, "start", "sign_base", "shift", "increment")
    need(start >= 1 and start.denominator == 1, "start at a positive integer")
    need(base == -1 and shift.denominator == 1, "successive terms must alternate")
    need(increment > 0, "positive radical increment")

    # The rationalized denominator n + sqrt(n*(n+increment)) increases without bound.
    # The decreasing magnitudes tend to zero, so only the unsigned series remains to test.
    # The ratio to 1/n tends to increment/(1 + sqrt(1)).
    comparison_limit = increment / 2

    # Direct comparison uses n+increment <= n*(1+increment/start).
    direct_bound = float(increment) / (1 + math.sqrt(1 + float(increment / start)))
    need(
        0 < direct_bound < float(comparison_limit),
        "limit and direct comparisons must both imply absolute divergence",
    )
    first, term = tex_series(item["stem"][1]["tex"])
    need(first == start, "the TeX series starts at the bound input")
    for n in (first, 2 * first, 10 * first):
        current, following = term(n, 0), term(n + 1, 0)
        need(current * following < 0, "the signs must alternate")
        need(abs(following) < abs(current), "the magnitudes must decrease")
        need(n * abs(current) >= direct_bound - 1e-12, "the direct comparison must hold")
    check_text_options(
        item,
        "It converges conditionally because only the signed series converges.",
        {
            "decreasing-means-absolutely-convergent": (
                "It converges absolutely because the magnitudes decrease to zero."
            ),
            "ignore-alternation": "It diverges because the series of absolute values diverges.",
            "ratio-one-means-divergent": (
                r"It diverges because the ratio of successive magnitudes approaches \(1\)."
            ),
        },
    )
    return record("none")


CHECKS = {
    f"bc-2-mcq-a-q{number:02}": check
    for number, check in enumerate(
        (check_q08, check_q09, check_q10, check_q11, check_q12, check_q13, check_q14, check_q15), 8
    )
}


def records() -> dict[str, dict[str, Any]]:
    return {item_id: check() for item_id, check in CHECKS.items()}


Q08_TASK = r"For which values of \(p\) does the following series converge?"
Q09_TASK = "Which statement correctly describes the following improper integral?"
Q10_GIVEN = (
    r"The table gives the value and derivative of a differentiable function \(f\) "
    r"at \(x=<<base>>\)."
)
Q10_TASK = r"Use the tangent line at \(x=<<base>>\) to estimate \(f(<<target>>)\)."
Q11_TASK = r"What is the smaller of the two y-coordinates of the horizontal asymptotes of \(f\)?"
Q12_TASK = "Which statement about the following series is true?"
Q13_TASK = (
    r"What is the value of \(c\) guaranteed by the Mean Value Theorem for \(f\) on this interval?"
)
Q14_TASK = (
    r"What is the left limit at \(x=<<approach>>\) minus the right limit at "
    r"\(x=<<approach>>\)?"
)
Q15_TASK = "Which statement correctly classifies the following series?"

STEM = {
    8: (
        Q08_TASK,
        [
            bound("stem", Q08_TASK, "0"),
            bound(
                "stem",
                r"\[\sum_{n=<<start>>}^{\infty}\frac{<<numerator>>}{n^{<<exponent_scale>>p}}\]",
                "1",
            ),
        ],
    ),
    9: (
        Q09_TASK,
        [
            bound("stem", Q09_TASK, "0"),
            bound(
                "stem", r"\[\int_{<<lower>>}^{\infty}<<scale>>e^{<<offset>>-<<decay>>x}\,dx\]", "1"
            ),
        ],
    ),
    10: (
        Q10_TASK,
        [
            bound("stem", Q10_GIVEN, "0"),
            bound("stem", Q10_TASK, "0"),
            bound("stem", "Quantity", "1.columns.0"),
            bound("stem", "Value", "1.columns.1"),
            bound("stem", "x", "1.rows.0.0"),
            bound("stem", r"\(<<base>>\)", "1.rows.0.1"),
            bound("stem", r"\(f(x)\)", "1.rows.1.0"),
            bound("stem", r"\(<<value>>\)", "1.rows.1.1"),
            bound("stem", r"\(f'(x)\)", "1.rows.2.0"),
            bound("stem", r"\(<<slope>>\)", "1.rows.2.1"),
        ],
    ),
    11: (
        Q11_TASK,
        [
            bound(
                "stem",
                r"Let \(f(x)=\frac{<<leading_numerator>>e^x+<<constant_numerator>>}"
                r"{<<leading_denominator>>e^x+<<constant_denominator>>}\).",
                "0",
            ),
            bound("stem", Q11_TASK, "0"),
        ],
    ),
    12: (
        Q12_TASK,
        [
            bound("stem", Q12_TASK, "0"),
            bound("stem", r"\[\sum_{n=<<start>>}^{\infty}\frac{<<scale>>n}{n+<<offset>>}\]", "1"),
        ],
    ),
    13: (
        Q13_TASK,
        [
            bound("stem", r"Let \(f(x)=x^{<<power>>}-<<linear>>x\) on \([<<lo>>,<<hi>>]\).", "0"),
            bound("stem", Q13_TASK, "0"),
        ],
    ),
    14: (
        Q14_TASK,
        [
            bound("stem", r"The graph of \(f\) is shown.", "0"),
            bound("stem", Q14_TASK, "0"),
            bound("figure", "<<left_x>>", "curves.left.data.0.0"),
            bound("figure", "<<left_y>>", "curves.left.data.0.1"),
            bound("figure", "<<approach>>", "curves.left.data.1.0"),
            bound("figure", "<<left_limit>>", "curves.left.data.1.1"),
            bound("figure", "<<approach>>", "curves.right.data.0.0"),
            bound("figure", "<<right_limit>>", "curves.right.data.0.1"),
            bound("figure", "<<right_x>>", "curves.right.data.1.0"),
            bound("figure", "<<right_y>>", "curves.right.data.1.1"),
            bound("figure", "left branch", "curves.left.label"),
            bound("figure", "right branch", "curves.right.label"),
        ],
    ),
    15: (
        Q15_TASK,
        [
            bound("stem", Q15_TASK, "0"),
            bound(
                "stem",
                r"\[\sum_{n=<<start>>}^{\infty}(<<sign_base>>)^{n-<<shift>>}"
                r"\frac{\sqrt{n+<<increment>>}-\sqrt{n}}{\sqrt{n}}\]",
                "1",
            ),
        ],
    ),
}


if __name__ == "__main__":
    print(yaml.safe_dump(records(), sort_keys=False, width=100), end="")
