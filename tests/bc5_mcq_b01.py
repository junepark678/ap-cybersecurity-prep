"""Author-side checks for Calculus BC form 5 Part B q01–q03."""

from __future__ import annotations

import math
from copy import deepcopy
from fractions import Fraction
from typing import Any

import yaml
from bc_machine_bc1 import keyed, numeric_options, numeric_record
from bc_machine_bc1_n import compiled
from bc_machine_forms import CheckFailure, bound, inputs, load, need

Q01, Q02, Q03 = (f"bc-5-mcq-b-q{i:02}" for i in range(1, 4))
TASK01 = r"What is \(\int_0^{0.82} P(x)\,dx\), to the nearest thousandth?"
TASK02 = (
    r"At what time in \([0,2]\) does the instantaneous rate of change of \(Q\) equal its "
    r"average rate of change over \([0,2]\)?"
)
TASK03 = "the arithmetic mean"


def _check_q01(item: dict[str, Any]) -> dict[str, Any]:
    center, lower, upper = inputs(
        item,
        "center",
        "lower",
        "upper",
        task=TASK01,
        bindings=[
            bound(
                "stem",
                r"Let \(P(x)\) be the quadratic Taylor polynomial for \(e^{x+x\cdot x}\) "
                r"centered at \(x=<<center>>\). What is \(\int_<<lower>>^{<<upper>>} P(x)\,dx\), "
                "to the nearest thousandth?",
                "0",
            ),
            bound("path", "1+x+3*x^2/2"),
        ],
    )
    need((center, lower, upper) == (0, 0, Fraction(41, 50)), "frozen center and integral bounds")
    exact = upper + upper**2 / 2 + upper**3 / 2
    n = 100
    h = (upper - lower) / n

    def polynomial(x: float) -> float:
        return 1 + x + 1.5 * x**2

    simpson = h / 3 * (
        polynomial(lower)
        + polynomial(upper)
        + 4 * sum(polynomial(lower + i * h) for i in range(1, n, 2))
        + 2 * sum(polynomial(lower + i * h) for i in range(2, n, 2))
    )
    need(abs(exact - simpson) < 1e-10, "antiderivative and Simpson integration agree")
    options = numeric_options(item)
    expected_options = {
        "A": upper + upper**3 / 2,
        "B": upper + upper**2 / 2,
        "C": exact,
        "D": 1 + upper + 3 * upper**2 / 2,
    }
    need(
        {letter: round(float(value), 3) for letter, value in options.items()}
        == {letter: round(float(value), 3) for letter, value in expected_options.items()},
        "omit linear term, omit quadratic term, keyed integral, and upper-bound polynomial value",
    )
    keyed(
        item,
        [
            letter
            for letter, value in options.items()
            if round(float(value), 3) == round(float(exact), 3)
        ],
    )
    need(item["key"] == item["slot"]["planned_key"] == "C", "frozen key")
    need(item["slot"]["check"] == "numeric", "numeric check type")
    integ, poly = item["calculator_path"]
    need(
        integ["op"] == "integral" and integ["expr"] == "1+x+3*x^2/2"
        and integ["from"] == "0" and integ["to"] == "0.82"
        and integ["reads"] == "The definite integral is approximately 1.432.",
        "calculator integral of the composed quadratic",
    )
    need(
        poly["op"] == "evaluate" and poly["expr"] == "0.82+0.82^2/2+0.82^3/2"
        and poly["reads"] == "The sum is 1.432.",
        "decimal-friendly term-by-term evaluation",
    )
    need(
        {entry["option"]: entry["error"] for entry in item["distractors"]}
        == {
            "A": "omit-linear-term",
            "B": "omit-quadratic-term",
            "D": "evaluate-polynomial-at-upper-bound",
        },
        "q01 distractors name their checked calculations",
    )
    return numeric_record(
        float(exact), float(simpson), ["composed-series-antiderivative", "composite-simpson"]
    )


def _check_q02(item: dict[str, Any]) -> dict[str, Any]:
    start, end = inputs(
        item,
        "time_start",
        "time_end",
        task=TASK02,
        bindings=[
            bound(
                "stem",
                r"At a greenhouse monitoring desk, a sensor reports \(Q(t)=e^{t/2}\) milligrams "
                r"of a nutrient in a test tray \(t\) hours after monitoring begins.",
                "0",
            ),
            bound(
                "stem",
                r"At what time in \([<<time_start>>,<<time_end>>]\) does the instantaneous rate "
                r"of change of \(Q\) equal its average rate of change over "
                r"\([<<time_start>>,<<time_end>>]\)? Give the time to the nearest "
                "thousandth of an hour.",
                "0",
            ),
            bound("path", "exp(x/2)"),
        ],
    )
    need((start, end) == (0, 2), "frozen time interval")
    average = (math.exp(end / 2) - math.exp(start / 2)) / (end - start)
    analytic = 2 * math.log(2 * average)
    path = next(step for step in item["calculator_path"] if step["op"] == "root")
    f = compiled(path["expr"])
    lo, hi = map(float, path["interval"])
    need(f(lo) * f(hi) < 0, "calculator root is bracketed")
    for _ in range(80):
        mid = (lo + hi) / 2
        if f(lo) * f(mid) <= 0:
            hi = mid
        else:
            lo = mid
    root = (lo + hi) / 2
    need(abs(root - analytic) < 1e-12, "derivative equation and calculator root agree")
    options = numeric_options(item)
    need(
        options
        == {
            "A": Fraction(1, 2),
            "B": Fraction(1083, 1000),
            "C": Fraction(1386, 1000),
            "D": Fraction(2),
        },
        "coefficient-as-time, keyed root, wrong derivative target, and interval endpoint",
    )
    keyed(
        item, [letter for letter, value in options.items() if abs(float(value) - analytic) < 0.0005]
    )
    need(item["key"] == item["slot"]["planned_key"] == "B", "frozen key")
    need(item["slot"]["check"] == "numeric", "numeric check type")
    need(path["reads"] == "The unique root is approximately 1.083.", "calculator readout")
    need(
        {entry["option"]: entry["error"] for entry in item["distractors"]}
        == {
            "A": "confuse-derivative-coefficient-with-time",
            "C": "equate-derivative-to-one",
            "D": "choose-interval-endpoint",
        },
        "q02 distractors name their checked calculations",
    )
    return numeric_record(
        analytic, root, ["solve-exponential-rate-equation", "bisection-of-calculator-equation"]
    )


def _check_q03(item: dict[str, Any]) -> dict[str, Any]:
    quadratic, cosine, constant, first, last = 2, 12, 5, 0, 4
    need(item["task"] == TASK03, "frozen q03 task")
    need(
        item["params"]
        == {
            "quadratic_coefficient": 2,
            "cosine_coefficient": 12,
            "denominator_constant": 5,
            "first_x": 0,
            "one_x": 1,
            "two_x": 2,
            "three_x": 3,
            "last_x": 4,
        },
        "frozen q03 parameters",
    )
    stem_text = item["stem"][0]["text"]
    need(
        stem_text
        == (
            r"For \(f(x)=(2x^2+12\cos x)/(x^2+5)\), identify its horizontal asymptote as "
            r"x approaches positive infinity. What is the arithmetic mean of the vertical "
            r"distances from the graph to this asymptote at the five x-values "
            r"\(0,1,2,3,4\)? Give your answer to the "
            r"nearest thousandth. Use radians."
        ),
        "q03 prints a complete arithmetic-mean question with five inputs and "
        "positive-infinity direction",
    )
    need(
        "identify its horizontal asymptote as x approaches positive infinity. What is the "
        "arithmetic mean" in stem_text
        and "at the five x-values \\(0,1,2,3,4\\)?" in stem_text,
        "q03 scopes positive infinity to identifying the asymptote and finite inputs to the mean",
    )
    need(
        item["bindings"][:2]
        == [
            {
                "in": "stem",
                "at": "0",
                "text": (
                    r"For \(f(x)=(<<quadratic_coefficient>>x^2+"
                    r"<<cosine_coefficient>>\cos x)/(x^2+<<denominator_constant>>)\)"
                ),
            },
            {
                "in": "stem",
                "at": "0",
                "text": (
                    r"the five x-values \(<<first_x>>,<<one_x>>,<<two_x>>,"
                    r"<<three_x>>,<<last_x>>\)"
                ),
            },
        ],
        "q03 binds its formula and five x-values to the marked stem text",
    )
    asymptote = quadratic
    # Leading-term ratio gives the limit in the explicitly stated +infinity direction.
    need(
        all(
            math.isclose(
                (quadratic * x * x + cosine * math.cos(x)) / (x * x + constant),
                asymptote,
                rel_tol=0,
                abs_tol=1e-8,
            )
            for x in (1e5, 1e6)
        ),
        "positive-infinity values approach the leading-coefficient ratio",
    )
    path = item["calculator_path"][0]
    expr = "abs((2*x^2+12*cos(x))/(x^2+5)-2)"
    need(path["op"] == "table" and path["expr"] == expr, "calculator table expression")
    fn = compiled(path["expr"])
    xs = tuple(range(first, last + 1))
    samples = [fn(float(x)) for x in xs]
    displays = tuple(format(value, ".6g") for value in samples)
    expected_displays = ("0.4", "0.586062", "1.66597", "1.56285", "0.849701")
    need(
        displays == expected_displays,
        "independently computed six-significant-digit table displays",
    )
    need(
        "1.0129166" in path["reads"] and "1.012917488565360" in path["reads"]
        and "Start x=0, Step=1" in path["reads"]
        and "1.0129166" in item["solution"][0]["text"]
        and "1.012917488565360" in item["solution"][0]["text"]
        and all(
            value in path["reads"] and value in item["solution"][0]["text"]
            for value in displays
        ),
        "all table settings and five readouts are documented",
    )
    need(
        all(
            abs(v - float(d)) <= 0.5 * 10 ** (math.floor(math.log10(v)) - 5)
            for v, d in zip(samples, displays, strict=True)
        ),
        "displayed table values match the expression in radians",
    )
    mean = math.fsum(samples) / len(samples)
    displayed_mean = math.fsum(float(value) for value in displays) / len(displays)
    need(abs(mean - 1.012917488565360) < 1e-14, "full-precision mean absolute vertical distance")
    need(abs(displayed_mean - 1.0129166) < 1e-14, "mean of displayed table values")
    need(
        round(displayed_mean, 3) == round(mean, 3) == 1.013,
        "display rounding preserves keyed answer",
    )
    options = numeric_options(item)
    need(
        options
        == {
            "A": Fraction(80, 1000),
            "B": Fraction(844, 1000),
            "C": Fraction(863, 1000),
            "D": Fraction(1013, 1000),
        },
        "positive-only, inserted-zero, wrong-limit, and keyed mean options",
    )
    keyed(item, [letter for letter, value in options.items() if abs(float(value) - mean) < 0.0005])
    need(item["key"] == item["slot"]["planned_key"] == "D", "frozen key")
    need(item["slot"]["check"] == "numeric", "numeric check type")
    signed_mean = abs(
        math.fsum(
            (2 * x * x + 12 * math.cos(x)) / (x * x + 5) - asymptote for x in xs
        )
        / 5
    )
    positive_only = math.fsum(
        max((2 * x * x + 12 * math.cos(x)) / (x * x + 5) - asymptote, 0.0)
        for x in xs
    ) / 5
    sixth_mean = mean * 5 / 6
    need(round(positive_only, 3) == 0.080, "positive-only distractor")
    need(
        abs(signed_mean - 0.8529174885653601) < 1e-12, "independent signed-offset mean diagnostic"
    )
    need(round(signed_mean, 3) == 0.853, "signed mean diagnostic")
    wrong_limit_mean = math.fsum(
        abs((2 * x * x + 12 * math.cos(x)) / (x * x + 5) - 1.75) for x in xs
    ) / 5
    need(round(wrong_limit_mean, 3) == 0.863, "wrong-asymptote distractor")
    need(round(sixth_mean, 3) == 0.844, "inserted-zero distractor arithmetic")
    need(
        {entry["option"]: entry["error"] for entry in item["distractors"]}
        == {
            "A": "average-only-above-asymptote",
            "C": "use-wrong-asymptote",
            "B": "insert-asymptote-observation",
        },
        "q03 distractors name their checked calculations",
    )
    scaled = 1000 * mean
    need(abs((scaled - math.floor(scaled)) - 0.5) > 0.17, "stable rounding margin")
    need(round(mean, 3) == 1.013 and math.floor(scaled) / 1000 == 1.012, "rounding and truncation")
    # Cancel the quadratic terms before evaluating to check the calculator path
    # independently of the expression compiler and the table readouts.
    reduced = math.fsum(
        abs((cosine * math.cos(x) - quadratic * constant) / (x * x + constant))
        for x in xs
    ) / len(xs)
    return numeric_record(mean, reduced, ["calculator-table-mean", "cancel-leading-term"])


CHECKS = {Q01: _check_q01, Q02: _check_q02, Q03: _check_q03}


def mutation_checks() -> None:
    for item_id, check, field, value in (
        (Q01, _check_q01, "upper", 3),
        (Q02, _check_q02, "time_end", 3),
        (Q03, _check_q03, "cosine_coefficient", 13),
    ):
        original = load(item_id)
        bad_key = deepcopy(original)
        bad_key["key"] = next(letter for letter in "ABCD" if letter != original["key"])
        for candidate, label in ((bad_key, "key"),):
            try:
                check(candidate)
            except CheckFailure:
                pass
            else:
                raise AssertionError(f"{item_id} accepted mutated {label}")
        bad_param = deepcopy(original)
        bad_param["params"][field] = value
        try:
            check(bad_param)
        except CheckFailure:
            pass
        else:
            raise AssertionError(f"{item_id} accepted unpropagated {field}")


def records() -> dict[str, dict[str, Any]]:
    mutation_checks()
    return {item_id: check(load(item_id)) for item_id, check in CHECKS.items()}


if __name__ == "__main__":
    print(yaml.safe_dump(records(), sort_keys=False), end="")
