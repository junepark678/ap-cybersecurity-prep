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
        task="what is the estimated minimum number of residents in the population who support the proposal?",  # noqa: E501
        bindings=[
            checks.bound(
                "stem",
                "A random sample of <<sample_size>> residents from a population of <<population>> residents found that <<yes_count>> supported a proposal. A margin of error of <<margin>> percentage points applies to the sample proportion.",  # noqa: E501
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
        0 <= lower <= 1 and result == alternate == 972, "lower-bound count calculations disagree"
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
    a, b, c = checks.inputs(
        item,
        "quad_coefficient",
        "quad_constant",
        "line_constant",
        task="What is the y-coordinate of the leftmost intersection, to the nearest tenth?",
        bindings=[
            checks.bound(
                "stem",
                r"The graphs of \(y=x^{2}-<<quad_coefficient>>x-<<quad_constant>>\) and \(y=x+<<line_constant>>\) intersect at two points. What is the y-coordinate of the leftmost intersection, to the nearest tenth?",  # noqa: E501
            )
        ],
    )
    checks.need(item["slot"]["calculator_use"] == "graph", "calculator policy changed")
    checks.need(
        item["calculator_path"]
        == [
            {"op": "plot", "expr": "x^2-5*x-4", "reads": "Plot the quadratic function."},
            {
                "op": "plot",
                "expr": "x+2",
                "reads": "Plot the line; identify the leftmost crossing and read its y-coordinate.",
            },
        ],
        "calculator evidence does not show both graph inputs and requested read",
    )
    disc = (a + 1) ** 2 + 4 * (b + c)
    import math

    root = (a + 1 - math.sqrt(float(disc))) / 2
    y = root + c
    checks.need(disc == 60 and 1.1 <= y < 1.15, "intersection or rounding is incorrect")
    y_quad = root**2 - a * root - b
    checks.need(abs(y - y_quad) < 1e-12, "line and quadratic give different ordinates")
    rounded = Fraction(11, 10)
    options = checks.numeric_options(item)
    checks.keyed(item, [letter for letter, value in options.items() if value == rounded])
    wrong = {
        "reports-leftmost-abscissa": Fraction(-9, 10),
        "reports-rightmost-abscissa": Fraction(69, 10),
        "uses-right-intersection-ordinate": Fraction(89, 10),
    }
    for distractor in item["distractors"]:
        checks.need(
            options[distractor["option"]] == wrong[distractor["error"]],
            f"unreproduced {distractor['error']}",
        )
    return checks.record(
        "exact",
        f"left root={root}; ordinate={y}, rounded={rounded}",
        ["quadratic formula and line", "substitute into quadratic and line"],
    )


def q22(item: dict[str, Any] | None = None) -> dict[str, Any]:
    item = checks.load("sat-4-m1-q22") if item is None else item
    scale, shift, slope, offset, target = checks.inputs(
        item,
        "scale",
        "shift",
        "slope",
        "offset",
        "target",
        task=r"What is \(f(9)\)?",
        bindings=[
            checks.bound(
                "stem",
                r"A linear function \(f\) satisfies \(f(<<scale>>x+<<shift>>)=<<slope>>x+<<offset>>\) for every real \(x\). What is \(f(<<target>>)\)?",  # noqa: E501
            )
        ],
    )
    function_slope = slope / scale
    intercept = offset - function_slope * shift
    value = function_slope * target + intercept
    x = (target - shift) / scale
    via_input = slope * x + offset
    checks.need(value == via_input == 20, "linear rule methods disagree")
    options = checks.numeric_options(item)
    checks.keyed(item, [letter for letter, answer in options.items() if answer == value])
    wrong = {
        "uses-unit-slope": target - 2,
        "copies-offset-as-intercept": target + 3,
        "miscomputes-intercept": 2 * target - 1,
    }
    for distractor in item["distractors"]:
        checks.need(
            options[distractor["option"]] == wrong[distractor["error"]],
            f"unreproduced {distractor['error']}",
        )
    return checks.record(
        "exact",
        f"f(t)={function_slope}t+{intercept}; f({target})={value}",
        ["rewrite with a new input", "solve the original input and evaluate"],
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
    ("function", "parameter"), [(q20, "population"), (q21, "quad_constant"), (q22, "target")]
)
def test_changed_param_fails(function: Any, parameter: str) -> None:
    item = checks.load(function.__name__.replace("q", "sat-4-m1-q"))
    item["params"][parameter] += 1
    with pytest.raises(checks.CheckFailure):
        function(item)
