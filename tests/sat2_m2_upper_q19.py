"""Independent mathematical checks for SAT-2 module 2 upper questions 19–22."""

from fractions import Fraction

import pytest
import sat_form_checks as checks
from sat_form_checks import bound, inputs, keyed, load, need, numeric_options, record


def q19():
    item = load("sat-2-m2-upper-q19")
    rate, mins, lpg = inputs(
        item,
        "rate",
        "mins",
        "liters_per_gallon",
        task="how many gallons are dispensed?",
        bindings=[
            bound(
                "stem",
                "A beverage dispenser fills a container at a constant rate of <<rate>> liters per minute. A batch runs for <<mins>> minutes. If <<liters_per_gallon>> liters make one gallon, how many gallons are dispensed?",  # noqa: E501
            ),
            bound("path", "<<rate>>*<<mins>>/<<liters_per_gallon>>"),
        ],
    )
    liters = rate * mins
    answer = liters / lpg
    converted_rate = rate / lpg
    need(answer == converted_rate * mins, "volume-first and rate-first conversions disagree")
    need(item["calculator_path"][0]["reads"] == str(answer), "calculator path is inaccurate")
    opts = numeric_options(item)
    keyed(item, [k for k, v in opts.items() if v == answer])
    wrong = {"B": Fraction(mins), "C": liters / Fraction(mins, rate), "D": liters * lpg / rate}
    for letter, value in wrong.items():
        need(opts[letter] == value, f"q19 distractor {letter} does not reproduce")
    return record(
        "exact",
        f"{rate}×{mins}÷{lpg}={answer}",
        ["convert total volume", "convert rate then multiply"],
        [answer],
    )


def q20():
    item = load("sat-2-m2-upper-q20")
    length, width, radius, pi = inputs(
        item,
        "length",
        "width",
        "radius",
        "pi",
        task="what is the area of the remaining panel, in square inches?",
        bindings=[
            bound(
                "stem",
                "A rectangular metal panel is <<length>> inches long and <<width>> inches wide. A circular opening of radius <<radius>> inches is cut from its center. Using <<pi>> for π, what is the area of the remaining panel, in square inches?",  # noqa: E501
            ),
            bound("path", "<<length>>*<<width>>-<<pi>>*<<radius>>^2"),
        ],
    )
    rect = length * width
    circle = pi * radius**2
    answer = rect - circle
    need(
        answer == (length - radius) * width + radius * width - circle,
        "area subtraction and partition methods disagree",
    )
    need(item["calculator_path"][0]["reads"] == str(answer), "calculator path is inaccurate")
    opts = numeric_options(item)
    keyed(item, [k for k, v in opts.items() if v == answer])
    wrong = {"A": circle, "C": rect + 1, "D": rect + 5 + circle}
    for letter, value in wrong.items():
        need(opts[letter] == value, f"q20 distractor {letter} does not reproduce")
    return record(
        "exact",
        f"{length}×{width}−{pi}×{radius}²={answer}",
        ["subtract opening area", "partition panel then remove opening"],
        [answer],
    )


def q21():
    item = load("sat-2-m2-upper-q21")
    a, b, c, d, e, f = inputs(
        item,
        "coef1",
        "const1",
        "bound1",
        "coef2",
        "const2",
        "bound2",
        task="Which value is the greatest integer that satisfies both inequalities 2x + 7 ≤ 19 and 5x − 4 > 11?",  # noqa: E501
        bindings=[
            bound(
                "stem",
                "Which value is the greatest integer that satisfies both inequalities <<coef1>>x + <<const1>> ≤ <<bound1>> and <<coef2>>x − <<const2>> > <<bound2>>?",  # noqa: E501
            )
        ],
    )
    upper = (c - b) / a
    lower = (f + e) / d
    answer = upper.numerator // upper.denominator
    need(
        lower < answer <= upper and not (lower < answer + 1 <= upper),
        "intersection does not yield greatest integer",
    )
    need(a * answer + b <= c and d * answer - e > f, "direct substitution failed")
    opts = numeric_options(item)
    keyed(item, [k for k, v in opts.items() if v == answer])
    # A is below the second bound; C includes its endpoint; D uses the first bound as answer.
    wrong = {
        "A": lower.numerator // lower.denominator - 1,
        "C": upper + d,
        "D": c,
    }
    for letter, value in wrong.items():
        need(opts[letter] == value, f"q21 distractor {letter} does not reproduce")
    return record(
        "exact",
        f"{lower}<x≤{upper}; greatest integer={answer}",
        ["intersect bounds", "direct integer check"],
        [answer],
    )


def q22():
    item = load("sat-2-m2-upper-q22")
    r, lead, constant, zero = inputs(
        item,
        "root1",
        "lead",
        "constant",
        "zero",
        task="What is the product of all values of x for which f(x) = 0?",
        bindings=[
            bound(
                "stem",
                "A nonlinear function is defined by f(x) = (x − <<root1>>)(<<lead>>x + <<constant>>). What is the product of all values of x for which f(x) = <<zero>>?",  # noqa: E501
            )
        ],
    )
    roots = (r, -constant / lead)
    answer = roots[0] * roots[1]
    expanded_product = -r * constant / lead
    need(answer == expanded_product, "factor roots and coefficient product disagree")
    opts = numeric_options(item)
    keyed(item, [k for k, v in opts.items() if v == answer])
    wrong = {"A": -r * constant, "B": answer + roots[1], "D": abs(answer)}
    for letter, value in wrong.items():
        need(opts[letter] == value, f"q22 distractor {letter} does not reproduce")
    return record(
        "exact",
        f"{roots[0]}×{roots[1]}={answer}",
        ["solve factors then multiply", "use constant/leading coefficient"],
        [answer],
    )


def records():
    return {
        f"sat-2-m2-upper-q{i:02d}": fn()
        for i, fn in zip(range(19, 23), (q19, q20, q21, q22), strict=True)
    }


def test_real_items():
    assert len(records()) == 4


def test_changed_key_is_rejected():
    item = load("sat-2-m2-upper-q20")
    item["key"] = "A"
    with pytest.raises(checks.CheckFailure):
        keyed(item, ["B"])


def test_changed_parameter_is_rejected():
    item = load("sat-2-m2-upper-q19")
    item["params"]["mins"] += 1
    with pytest.raises(checks.CheckFailure):
        inputs(
            item,
            "rate",
            "mins",
            "liters_per_gallon",
            task="how many gallons are dispensed?",
            bindings=[
                bound(
                    "stem",
                    "A beverage dispenser fills a container at a constant rate of <<rate>> liters per minute. A batch runs for <<mins>> minutes. If <<liters_per_gallon>> liters make one gallon, how many gallons are dispensed?",  # noqa: E501
                ),
                bound("path", "<<rate>>*<<mins>>/<<liters_per_gallon>>"),
            ],
        )
