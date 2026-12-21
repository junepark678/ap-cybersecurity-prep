"""Author-side checks for Calculus BC form 5 Part B q01–q03."""

from __future__ import annotations

import math
from copy import deepcopy
from fractions import Fraction
from typing import Any

import yaml
from bc_machine_bc1 import keyed, numeric_options, numeric_record, record
from bc_machine_bc1_n import compiled
from bc_machine_forms import CheckFailure, bound, inputs, load, need
from bc_machine_lib import agreement_text, relative_gap

Q01, Q02, Q03 = (f"bc-5-mcq-b-q{i:02}" for i in range(1, 4))
TASK01 = r"What is \(\int_0^1 P(x)\,dx\), to the nearest thousandth?"
TASK02 = (
    r"At what time in \([0,2]\) does the instantaneous rate of change of \(Q\) equal its "
    r"average rate of change over \([0,2]\)?"
)
TASK03 = (
    r"At the first five positive integers, find the mean vertical distance "
    r"from the graph of \(f(x)=\frac{3x+\sin x}{\sqrt{7x^2+4}}\) "
    r"to its horizontal asymptote as \(x\to+\infty\), "
    r"to the nearest thousandth. Use radians."
)


def _check_q01(item: dict[str, Any]) -> dict[str, Any]:
    lower, upper = inputs(
        item,
        "lower",
        "upper",
        task=TASK01,
        bindings=[
            bound(
                "stem",
                r"Use the cubic Taylor polynomial \(P(x)\) for \(e^x\) centered at zero "
                r"on \([<<lower>>,<<upper>>]\).",
                "0",
            ),
            bound(
                "stem",
                r"What is \(\int_<<lower>>^<<upper>> P(x)\,dx\), to the nearest thousandth?",
                "0",
            ),
            bound("path", "1+x+x^2/2+x^3/6"),
        ],
    )
    need((lower, upper) == (0, 1), "frozen integral bounds")
    # Exact term-by-term integral and independent composite Simpson calculation.
    exact = sum(1 / ((k + 1) * math.factorial(k)) for k in range(4))
    n = 100
    h = (upper - lower) / n

    def polynomial(x: float) -> float:
        return sum(x**k / math.factorial(k) for k in range(4))

    simpson = (
        h
        / 3
        * (
            polynomial(lower)
            + polynomial(upper)
            + 4 * sum(polynomial(lower + i * h) for i in range(1, n, 2))
            + 2 * sum(polynomial(lower + i * h) for i in range(2, n, 2))
        )
    )
    need(abs(exact - simpson) < 1e-10, "antiderivative and Simpson integration agree")
    options = numeric_options(item)
    need(
        options
        == {
            "A": Fraction(1542, 1000),
            "B": Fraction(1667, 1000),
            "C": Fraction(1708, 1000),
            "D": Fraction(2667, 1000),
        },
        "omit quadratic term, omit cubic term, keyed integral, and upper-bound polynomial value",
    )
    keyed(item, [letter for letter, value in options.items() if abs(float(value) - exact) < 0.0005])
    need(item["key"] == item["slot"]["planned_key"] == "C", "frozen key")
    need(item["slot"]["check"] == "numeric", "numeric check type")
    (poly,) = [step for step in item["calculator_path"] if step["op"] == "evaluate"]
    polynomial_value = sum(Fraction(1, (k + 1) * math.factorial(k)) for k in range(4))
    need(poly["expr"] == "1+1/2+1/6+1/24", "integrated cubic Taylor polynomial")
    need(abs(float(polynomial_value) - 1.7083333333333333) < 1e-12, "cubic integral readout")
    need(
        {entry["option"]: entry["error"] for entry in item["distractors"]}
        == {
            "A": "omit-quadratic-term",
            "B": "omit-cubic-term",
            "D": "evaluate-polynomial-at-upper-bound",
        },
        "q01 distractors name their checked calculations",
    )
    return numeric_record(
        exact, simpson, ["antiderivative-endpoint-evaluation", "composite-simpson"]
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
    a, b, c, p = inputs(
        item,
        "numerator_coefficient",
        "denominator_coefficient",
        "constant",
        "power",
        task=TASK03,
        bindings=[
            bound(
                "stem",
                r"At the first five positive integers, find the mean vertical distance "
                r"from the graph of \(f(x)=\frac{<<numerator_coefficient>>x+\sin x}"
                r"{\sqrt{<<denominator_coefficient>>x^<<power>>+<<constant>>}}\) "
                r"to its horizontal asymptote as \(x\to+\infty\), "
                r"to the nearest thousandth. "
                r"Use radians.",
                "0",
            ),
            bound("path", "abs((3*x+sin(x))/sqrt(7*x^2+4)-3/sqrt(7))"),
        ],
    )
    need((a, b, c, p) == (3, 7, 4, 2), "frozen limit parameters")
    # Establish the asymptote by relative growth, then independently evaluate distances.
    analytic = a / math.sqrt(b)
    need(
        math.isclose(analytic, 3 / math.sqrt(7), rel_tol=0, abs_tol=1e-15),
        "relative-growth asymptote",
    )
    path = item["calculator_path"][0]
    need(
        path["expr"] == "abs((3*x+sin(x))/sqrt(7*x^2+4)-3/sqrt(7))",
        "table expression computes absolute vertical distance",
    )
    need(path["reads"].startswith("Start x=1 and Step=1."), "explicit table settings")
    fn = compiled(path["expr"])
    xs = tuple(range(1, 6))
    samples = [fn(float(x)) for x in xs]
    # Reciprocal form avoids overflow and uses hypot for the radical scale.
    independent = []
    for x in xs:
        u = 1.0 / x
        fx = (a + math.sin(x) * u) / math.hypot(math.sqrt(b), math.sqrt(c) * u)
        independent.append(abs(fx - analytic))
    need(
        all(
            math.isclose(v, w, rel_tol=1e-13, abs_tol=1e-15)
            for v, w in zip(samples, independent, strict=True)
        ),
        "compiled table agrees with reciprocal/hypot distances",
    )
    mean = math.fsum(independent) / 5
    displays = ("0.0243537", "0.0875093", "0.0171279", "0.0899887", "0.0844141")
    need(
        all(value in path["reads"] and value in item["solution"][0]["text"] for value in displays),
        "all five table readouts are present",
    )
    need(abs(mean - 0.060678751889479535) < 1e-15, "mean distance")
    options = numeric_options(item)
    need(
        options
        == {
            "A": Fraction(16, 1000),
            "B": Fraction(38, 1000),
            "C": Fraction(51, 1000),
            "D": Fraction(61, 1000),
        },
        "signed mean, zeroed excesses, extra zero datum, and correct mean distance",
    )
    keyed(item, [letter for letter, value in options.items() if abs(float(value) - mean) < 0.0005])
    need(item["key"] == item["slot"]["planned_key"] == "D", "frozen key")
    need(item["slot"]["check"] == "numeric", "numeric check type")
    need(
        {entry["option"]: entry["error"] for entry in item["distractors"]}
        == {
            "A": "absolute-after-averaging-signed-deviations",
            "B": "zero-out-excess-distances",
            "C": "include-asymptote-as-sixth-point",
        },
        "q03 distractors name their checked calculations",
    )
    # Each wrong procedure is checked against its independently computed result.
    signed_mean = abs(
        math.fsum((3 * x + math.sin(x)) / math.sqrt(7 * x * x + 4) - analytic for x in xs) / 5
    )
    deficits_only = (
        math.fsum(
            max(
                analytic - (a + math.sin(x) / x) / math.hypot(math.sqrt(b), math.sqrt(c) / x),
                0.0,
            )
            for x in xs
        )
        / 5
    )
    sixth_mean = mean * 5 / 6
    need(round(signed_mean, 3) == 0.016, "signed-deviation distractor")
    need(round(deficits_only, 3) == 0.038, "zeroed-excess distractor")
    need(round(sixth_mean, 3) == 0.051, "extra-zero distractor")
    gap = relative_gap(mean, math.fsum(samples) / 5)
    scaled = 1000 * mean
    fractional = scaled - math.floor(scaled)
    stable_margin = abs(fractional - 0.5)
    need(stable_margin > 0.17, "mean is more than 0.17 thousandth from the rounding boundary")
    need(
        round(mean, 3) == 0.061 and math.floor(scaled) / 1000 == 0.060,
        "mean rounds to D while truncation gives 0.060",
    )
    return record(
        "numeric",
        f"{mean:.15f}",
        [
            "dominant-coefficient-ratio",
            "relative-growth-asymptote",
            "mean-absolute-vertical-distance",
            "independent-reciprocal-hypot-table-check",
        ],
        agreement_text(gap),
        active=True,
        rounded="0.061",
        truncated="0.060",
        margin_ok=True,
    )


CHECKS = {Q01: _check_q01, Q02: _check_q02, Q03: _check_q03}


def mutation_checks() -> None:
    for item_id, check, field, value in (
        (Q01, _check_q01, "upper", 2),
        (Q02, _check_q02, "time_end", 3),
        (Q03, _check_q03, "numerator_coefficient", 4),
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
