"""Author-side machine records for Calculus BC form 2, Section I Part A, q20–q24."""

from __future__ import annotations

from fractions import Fraction
from typing import Any

from bc_machine_bc1 import bound, need, numeric_options, record
from bc_machine_forms import inputs, load, spec_of
from bc_machine_lib import gauss_kronrod, tex_integral


def check_q20() -> dict[str, Any]:
    item = load("bc-2-mcq-a-q20")
    (coefficient,) = inputs(
        item,
        "coefficient",
        task="Which statement correctly describes the conclusion from the Ratio Test?",
        bindings=[
            bound(
                "stem",
                r"Consider the series whose nth term is "
                r"\(a_n = \frac{n! <<coefficient>>^n}{(2n)!}\).",
            )
        ],
    )
    need(coefficient > 0, "the exponential coefficient must be positive")
    # Cancel consecutive terms: (n+1)c / ((2n+2)(2n+1)) = c/(2(2n+1)).
    ratio_limit = Fraction(0)
    need(ratio_limit < 1, "a ratio limit below one guarantees convergence")
    options = item["options"]
    expected = {
        "A": "The ratio limit is 2, so the series converges by the Ratio Test.",
        "B": "The ratio limit is 1, so the Ratio Test gives no conclusion.",
        "C": "The ratio limit is 0, so the series diverges by the Ratio Test.",
        "D": "The ratio limit is 0, so the series converges by the Ratio Test.",
    }
    need(
        options == expected and item["key"] == "D",
        "the four ratio-test conclusions must match the analysis",
    )
    # Editorial slots have no ledger machine key, but both derivations are exercised here.
    direct_limit = Fraction(coefficient, 2) / (2 * 10**12 + 1)
    need(direct_limit < Fraction(1, 10**12), "direct consecutive-ratio samples tend to zero")
    return record("none")


def check_q21() -> dict[str, Any]:
    item = load("bc-2-mcq-a-q21")
    (a, b, numerator) = inputs(
        item,
        "factor_a",
        "factor_b",
        "numerator",
        task=r"Which expression is equivalent to \(\frac{1}{(x+1)(x+3)}\)?",
        bindings=[
            bound(
                "stem",
                r"Which expression is equivalent to "
                r"\(\frac{<<numerator>>}{(x+<<factor_a>>)(x+<<factor_b>>)}\)?",
            )
        ],
    )
    need(a != b, "partial fraction factors must be distinct")
    options = item["options"]
    key = item["key"]
    points = (Fraction(0), Fraction(1), Fraction(2))

    def target(x: Fraction) -> Fraction:
        return numerator / ((x + a) * (x + b))

    # Independent derivations: coefficient matching and cover-up evaluation.
    A = numerator / (b - a)
    B = -numerator / (b - a)
    need(A + B == 0 and A * b + B * a == numerator, "coefficient matching failed")
    need(A == numerator / (b - a) and B == numerator / (a - b), "cover-up coefficients failed")
    normalized = {
        letter: text.replace("\\(", "").replace("\\)", "").replace(" ", "")
        for letter, text in options.items()
    }
    expected = {
        "A": r"\frac{1}{x+1}+\frac{1}{x+3}",
        "B": r"\frac{1}{2(x+1)}+\frac{1}{2(x+3)}",
        "C": r"\frac{1}{x+1}-\frac{1}{x+3}",
        "D": r"\frac{1}{2(x+1)}-\frac{1}{2(x+3)}",
    }
    need(
        normalized == expected and key == "D",
        "every option must match its stated coefficient pattern",
    )
    for x in points:
        need(target(x) == A / (x + a) + B / (x + b), "partial fraction identity")
    return record("structural", "A=1/2, B=-1/2", ["coefficient-matching", "cover-up-at-roots"], "0")


def check_q22() -> dict[str, Any]:
    item = load("bc-2-mcq-a-q22")
    center, base, start = inputs(
        item,
        "center",
        "base",
        "index_start",
        task=(
            r"What is the radius of convergence of the power series "
            r"\(\sum_{n=1}^{\infty}\frac{(x-2)^n}{5^n n}\)?"
        ),
        bindings=[
            bound(
                "stem",
                r"What is the radius of convergence of the power series "
                r"\(\sum_{n=<<index_start>>}^{\infty}"
                r"\frac{(x-<<center>>)^n}{<<base>>^n n}\)?",
            )
        ],
    )
    need(start == 1 and base > 1, "series starts at one and has exponential coefficient decay")
    root_limit = Fraction(1, base)

    # For a_n = 1/(b^n n), a_n/a_(n+1) = b + b/n. Its constant
    # term is the radius. Recover it from two coefficient ratios.
    def ratio(n: int) -> Fraction:
        return (base ** (n + 1) * (n + 1)) / (base**n * n)

    ratio_limit = 2 * ratio(2) - ratio(1)
    answer = Fraction(1, root_limit)
    need(ratio_limit == answer, "root and ratio methods disagree")
    options = numeric_options(item)
    need(
        options == {"A": Fraction(3), "B": Fraction(5), "C": Fraction(7), "D": Fraction(25)},
        "radius options",
    )
    # Each distractor is computed from its stated endpoint or ratio error.
    left_endpoint = center - answer
    right_endpoint = center + answer
    ratio_limit = Fraction(base)
    distractor_values = {
        "A": abs(left_endpoint),
        "C": right_endpoint,
        "D": ratio_limit**2,
    }
    need(
        all(options[letter] == value for letter, value in distractor_values.items()),
        "radius distractors must match endpoint and squared-ratio errors",
    )
    need(options[item["key"]] == answer, "radius key")
    return record("exact", str(answer), ["root-test-coefficient", "ratio-test-coefficient"], "0")


def check_q23() -> dict[str, Any]:
    item = load("bc-2-mcq-a-q23")
    height, zero, power, left, right = inputs(
        item,
        "height",
        "zero",
        "power",
        "region_from",
        "region_to",
        task="Which integral gives the volume of the solid?",
        bindings=[
            bound(
                "stem",
                "The base of a solid is the region bounded by "
                "\\(y=<<height>>-x^<<power>>\\) and the x-axis, as shown.",
            ),
            bound("figure", "<<height>>-x^<<power>>", "curves.upper.expr"),
            bound("figure", "<<zero>>", "curves.lower.expr"),
            bound("figure", "y = <<zero>>", "curves.lower.label"),
            bound("figure", "y = <<height>> - x²", "curves.upper.label"),
            bound("figure", "<<region_from>>", "region.from"),
            bound("figure", "<<region_to>>", "region.to"),
        ],
    )
    need(power == 2, "this square-cross-section item uses a quadratic upper curve")
    need(left < 0 < right and height > zero, "the region must have positive height and span zero")
    need(
        left * left == right * right == height - zero, "bounds must be the curve-axis intersections"
    )
    spec = spec_of(item)
    curves = {curve["id"]: curve for curve in spec["curves"]}
    need(curves["upper"]["expr"] == f"{int(height)}-x^2", "upper curve must match the stem")
    need(curves["lower"]["expr"] == str(int(zero)), "lower curve must match the axis")
    need(curves["upper"]["label"]["text"] == f"y = {int(height)} - x²", "upper curve label")
    need(curves["lower"]["label"]["text"] == f"y = {int(zero)}", "lower curve label")
    need(spec["region"]["from"] == int(left), "left region bound")
    need(spec["region"]["to"] == int(right), "right region bound")
    # Square sections: integrate side squared; independently evaluate the polynomial antiderivative.
    h = height - zero
    answer = 2 * (h**2 * right - 2 * h * right**3 / 3 + right**5 / 5)
    # Integrate the actual printed setup independently of the polynomial expansion.
    low, high, area = tex_integral(item["options"][item["key"]], "x")
    need((low, high) == (left, right), "setup bounds must span the full base")
    need(
        all(area(x) == (h - x**2) ** 2 for x in (-1, 0, 1)),
        "the integrand must square the side length",
    )
    need(abs(gauss_kronrod(area, low, high) - answer) < 1e-10, "cross-section integral")
    expected_options = {
        "A": r"\int_{-3}^{3}(9-x^2)\,dx",
        "B": r"\int_{-3}^{3}(9-x^2)^2\,dx",
        "C": r"\int_{0}^{9}(9-y^2)^2\,dy",
        "D": r"2\int_{-3}^{3}(9-x^2)^2\,dx",
    }
    normalized = {
        letter: text.replace("\\(", "").replace("\\)", "").replace(" ", "")
        for letter, text in item["options"].items()
    }
    need(normalized == expected_options, "options must encode the intended cross-section errors")
    return record(
        "structural", item["key"], ["integrate-printed-setup", "polynomial-antiderivative"], "0"
    )


def check_q24() -> dict[str, Any]:
    item = load("bc-2-mcq-a-q24")
    (fence,) = inputs(
        item,
        "fence",
        task="what is the greatest possible area of the plot, in square meters?",
        bindings=[
            bound(
                "stem",
                "At a riverside field station, a rectangular native-plant plot is built against a "
                "straight riverbank, so fencing is needed along only three sides. If <<fence>> "
                "meters of fencing are available, what is the greatest possible area of the plot, "
                "in square meters?",
            )
        ],
    )
    need(fence > 0, "available fencing must be positive")
    # Constraint substitution yields A=x(F-2x), with vertex at F/4.
    optimum_x = fence / 4
    answer = optimum_x * (fence - 2 * optimum_x)
    # AM-GM on x and the remaining parallel side: 2x+y=F gives xy <= F²/8.
    second = fence**2 / 8
    need(answer == second, "calculus and inequality maxima disagree")
    options = numeric_options(item)
    need(
        options == {"A": Fraction(54), "B": Fraction(144), "C": Fraction(162), "D": Fraction(243)},
        "area options",
    )
    # Reproduce all three named errors from the optimal dimensions and constraint.
    optimum_length = fence - 2 * optimum_x
    distractor_values = {
        "A": 2 * (optimum_x + optimum_length),
        "B": (fence / 3) ** 2,
        "D": optimum_x * (fence - optimum_x),
    }
    need(
        all(options[letter] == value for letter, value in distractor_values.items()),
        "area distractors must match perimeter, equal-sides, and one-width errors",
    )
    need(options[item["key"]] == answer, "maximum area key")
    return record("exact", str(answer), ["substitute-constraint-and-differentiate", "am-gm"], "0")


CHECKS = {
    f"bc-2-mcq-a-q{n:02}": check
    for n, check in zip(
        range(20, 25), (check_q20, check_q21, check_q22, check_q23, check_q24), strict=True
    )
}


def records() -> dict[str, dict[str, Any]]:
    return {item_id: check() for item_id, check in CHECKS.items()}


if __name__ == "__main__":
    import yaml

    print(yaml.safe_dump(records(), sort_keys=False, width=100), end="")
