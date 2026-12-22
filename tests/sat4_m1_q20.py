"""Independent mathematical checks for SAT-4 module 1 questions 20–22."""

from __future__ import annotations

from fractions import Fraction
from pathlib import Path
from typing import Any

import pytest
import sat_form_checks as checks

ROOT = Path(__file__).resolve().parents[1]


def q20(item: dict[str, Any] | None = None) -> dict[str, Any]:
    item = checks.load("sat-4-m1-q20") if item is None else item
    sample, population, yes, margin = checks.inputs(
        item,
        "sample_size",
        "population",
        "yes_count",
        "margin",
        task="what is the estimated minimum number of library members who support the proposal?",  # noqa: E501
        bindings=[
            checks.bound(
                "stem",
                "A random sample of <<sample_size>> library members from a membership of <<population>> found that <<yes_count>> supported a proposal. A margin of error of <<margin>> percentage points applies to the sample proportion.",  # noqa: E501
            ),
            checks.bound("path", "<<yes_count>>/<<sample_size>>"),
            checks.bound("path", "<<yes_count>>/<<sample_size>>-<<margin>>/100"),
            checks.bound("path", "(<<yes_count>>/<<sample_size>>-<<margin>>/100)*<<population>>"),
            checks.bound(
                "path",
                "<<yes_count>>/<<sample_size>>*<<population>>-(<<margin>>/100)*<<population>>",
            ),
        ],
    )
    p = yes / sample
    lower = p - margin / 100
    result = lower * population
    alternate = yes * population / sample - margin * population / 100
    checks.need(
        0 <= lower <= 1 and result == alternate == 1160, "lower-bound count calculations disagree"
    )
    options = checks.numeric_options(item)
    checks.keyed(item, [letter for letter, value in options.items() if value == result])
    wrong = {
        "relative-percent-margin": p * (1 - margin / 100) * population,
        "omits-margin": p * population,
        "uses-upper-endpoint": (p + margin / 100) * population,
    }
    for distractor in item["distractors"]:
        checks.need(
            options[distractor["option"]] == wrong[distractor["error"]],
            f"unreproduced {distractor['error']}",
        )
    return checks.record(
        "exact",
        f"p={p}, lower={lower}, count={result}",
        ["lower proportion bound", "count minus population margin"],
    )


def q21(item: dict[str, Any] | None = None) -> dict[str, Any]:
    item = checks.load("sat-4-m1-q21") if item is None else item
    a, b, zero, power = checks.inputs(
        item,
        "quad_coefficient",
        "quad_constant",
        "zero",
        "power",
        task=r"What is the smaller solution of \(x^{2}-3x-2=0\), to the nearest tenth?",
        bindings=[
            checks.bound(
                "stem",
                (
                    r"What is the smaller solution of "
                    r"\(x^{<<power>>}-<<quad_coefficient>>x-<<quad_constant>>=<<zero>>\), "
                    "to the nearest tenth?"
                ),
            ),
            checks.bound("path", "x^2-3*x-2"),
        ],
    )
    checks.need(item["slot"]["calculator_use"] == "graph", "calculator policy changed")
    checks.need(
        item["calculator_path"]
        == [
            {
                "op": "plot",
                "expr": "x^2-3*x-2",
                "reads": (
                    "Plot the quadratic expression; locate both zeros and identify the "
                    "smaller one to the nearest tenth."
                ),
            }
        ],
        "graph evidence mismatch",
    )
    checks.need(zero == 0 and power == 2 and a > 0, "equation form changed")
    import math

    disc = a * a + 4 * b
    smaller = (a - math.sqrt(disc)) / 2
    larger = (a + math.sqrt(disc)) / 2
    checks.need(round(smaller, 1) == -0.6 and round(larger, 1) == 3.6, "quadratic roots incorrect")
    options = checks.numeric_options(item)
    checks.keyed(item, [letter for letter, value in options.items() if value == Fraction(-6, 10)])
    wrong = {
        "omits-linear-term-in-numerator": Fraction(str(round(-math.sqrt(disc) / 2, 1))),
        "subtracts-positive-constant-in-discriminant": Fraction(
            str(round((a - math.sqrt(a * a - 4 * b)) / 2, 1))
        ),
        "selects-larger-root": Fraction(str(round(larger, 1))),
    }
    for distractor in item["distractors"]:
        checks.need(
            options[distractor["option"]] == wrong[distractor["error"]],
            f"unreproduced {distractor['error']}",
        )
    return checks.record(
        "exact",
        f"roots={smaller}, {larger}",
        ["quadratic formula", "graph the expression and select smaller zero"],
    )


def q22(item: dict[str, Any] | None = None) -> dict[str, Any]:
    item = checks.load("sat-4-m1-q22") if item is None else item
    x1, y1, x2, y2, low, high = checks.inputs(
        item,
        "x1",
        "y1",
        "x2",
        "y2",
        "low",
        "high",
        task=r"What is the value of \(f(11)-f(1)\)?",
        bindings=[
            checks.bound(
                "stem",
                r"A linear function \(f\) satisfies \(f(<<x1>>)=<<y1>>\) and \(f(<<x2>>)=<<y2>>\). "
                r"What is the value of \(f(<<high>>)-f(<<low>>)\)?",
            )
        ],
    )
    slope = (y2 - y1) / (x2 - x1)
    intercept = y1 - slope * x1
    answer = slope * (high - low)
    via_values = (slope * high + intercept) - (slope * low + intercept)
    checks.need(
        (x1, y1, x2, y2, low, high) == (-3, 8, 5, 20, 1, 11),
        "anchors or requested interval changed",
    )
    checks.need(
        answer == via_values == 15 and high - low != x2 - x1,
        "rate and linear-rule methods disagree or intervals match",
    )
    options = checks.numeric_options(item)
    checks.keyed(item, [letter for letter, value in options.items() if value == answer])
    wrong = {
        "substitutes-known-lower-input": slope * (high - x2),
        "uses-anchor-output-change": y2 - y1,
        "miscounts-requested-interval": slope * (high - low - 1),
    }
    for distractor in item["distractors"]:
        checks.need(
            options[distractor["option"]] == wrong[distractor["error"]],
            f"unreproduced {distractor['error']}",
        )
    return checks.record(
        "exact",
        f"slope={slope}; output change over {high-low} inputs is {answer}",
        ["rate of change times interval length", "find the linear rule and subtract outputs"],
    )

def records() -> dict[str, dict[str, Any]]:
    return {"sat-4-m1-q20": q20(), "sat-4-m1-q21": q21(), "sat-4-m1-q22": q22()}


def test_real_items_pass() -> None:
    assert set(records()) == {f"sat-4-m1-q{n}" for n in (20, 21, 22)}


@pytest.mark.parametrize("function", [q20, q21, q22])
def test_changed_key_fails(function: Any) -> None:
    item = checks.load(function.__name__.replace("q", "sat-4-m1-q"))
    item["key"] = "D" if item["key"] != "D" else "A"
    with pytest.raises(checks.CheckFailure):
        function(item)


@pytest.mark.parametrize(
    ("function", "parameter"), [(q20, "population"), (q21, "quad_constant"), (q22, "x1")]
)
def test_changed_param_fails(function: Any, parameter: str) -> None:
    item = checks.load(function.__name__.replace("q", "sat-4-m1-q"))
    item["params"][parameter] += 1
    with pytest.raises(checks.CheckFailure):
        function(item)
