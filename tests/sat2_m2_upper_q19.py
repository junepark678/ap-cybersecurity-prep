"""Independent mathematical checks for SAT-2 module 2 upper questions 19–22."""

from fractions import Fraction
from math import isqrt

import pytest
import sat_form_checks as checks
from sat_form_checks import bound, inputs, keyed, load, need, numeric_options, record


def q19():
    item = load("sat-2-m2-upper-q19")
    rate1, rate2, total_mins, excess, drained, denominator, lpg = inputs(
        item,
        "rate1",
        "rate2",
        "total_mins",
        "second_more_liters",
        "drained",
        "drain_denominator",
        "liters_per_gallon",
        task="how many gallons remain?",
        bindings=[
            bound(
                "stem",
                "Two pumps fill an empty tank sequentially for <<total_mins>> minutes. "
                "Their rates are <<rate1>> and <<rate2>> L/min. The second delivers "
                "<<second_more_liters>> L more than the first. Then drain "
                "<<drained>>/<<drain_denominator>> of the liquid. At "
                "<<liters_per_gallon>> L/gal, how many gallons remain?",
            ),
            bound(
                "path",
                "(<<rate1>>*((<<rate2>>*<<total_mins>>-<<second_more_liters>>)/"
                "(<<rate1>>+<<rate2>>))+<<rate2>>*((<<rate1>>*<<total_mins>>+"
                "<<second_more_liters>>)/(<<rate1>>+<<rate2>>)))*(1-<<drained>>/"
                "<<drain_denominator>>)/<<liters_per_gallon>>",
            ),
        ],
    )
    second_mins = Fraction(rate1 * total_mins + excess, rate1 + rate2)
    first_mins = total_mins - second_mins
    need(first_mins == 6 and second_mins == 4, "schedule inference changed")
    first_fill, second_fill = rate1 * first_mins, rate2 * second_mins
    need(second_fill - first_fill == excess, "weighted delivery relation is not satisfied")
    delivered = first_fill + second_fill
    remaining = delivered * (1 - Fraction(drained, denominator))
    answer = remaining / lpg
    alternate = (first_fill / lpg + second_fill / lpg) * (1 - Fraction(drained, denominator))
    need(answer == alternate, "convert-first and drain-first methods disagree")
    need(Fraction(item["calculator_path"][0]["reads"]) == answer, "calculator result is inaccurate")
    opts = numeric_options(item)
    keyed(item, [k for k, v in opts.items() if v == answer])
    wrong = {
        "B": Fraction((rate1 + rate2) * total_mins / 2, lpg) * (
            1 - Fraction(drained, denominator)
        ),
        "C": Fraction(
            (rate1 * second_mins + rate2 * first_mins)
            * (1 - Fraction(drained, denominator)),
            lpg,
        ),
        "D": Fraction(delivered, lpg),
    }
    for letter, value in wrong.items():
        need(opts[letter] == value, f"q19 distractor {letter} does not reproduce")
    need(answer < opts["B"] < opts["C"] < opts["D"], "q19 options are not strictly ascending")
    return record(
        "exact",
        f"x+y={total_mins}; {rate1}x and {rate2}y differ by {excess}; "
        f"x={first_mins}, y={second_mins}; {delivered} L × "
        f"(1−{drained}/{denominator}) ÷ {lpg}={answer}",
        ["solve the time and weighted-volume relations",
         "apply drain and conversion in either order"],
        [answer],
    )


def q20():
    item = load("sat-2-m2-upper-q20")
    perimeter, difference, vertical, horizontal, pi = inputs(
        item,
        "perimeter",
        "width_difference",
        "vertical_clearance",
        "horizontal_clearance",
        "pi",
        task="Find remaining area in square inches.",
        bindings=[
            bound(
                "stem",
                "Rectangular panel perimeter is <<perimeter>> inches; width exceeds height by "
                "<<width_difference>> inches. Centered circular cutout is "
                "<<vertical_clearance>> "
                "inches from each vertical side and <<horizontal_clearance>> inch from each "
                "horizontal side. Use π=<<pi>>. Find remaining area in square inches.",
            ),
            bound(
                "path",
                "((<<perimeter>>+2*<<width_difference>>)/4)*((<<perimeter>>-2*<<width_difference>>)/4)-<<pi>>*((((<<perimeter>>+2*<<width_difference>>)/4)-2*<<vertical_clearance>>)/2)^2",
            ),
        ],
    )
    height = (perimeter - 2 * difference) / 4
    width = height + difference
    vertical_diameter = width - 2 * vertical
    horizontal_diameter = height - 2 * horizontal
    need(height == 12 and width == 14, "perimeter and width-height relation do not infer 12 by 14")
    need(
        vertical_diameter == horizontal_diameter == 10,
        "clearances do not independently imply diameter 10",
    )
    radius = vertical_diameter / 2
    panel_area = width * height
    opening_area = pi * radius**2
    answer = panel_area - opening_area
    need(
        answer == width * height - pi * (horizontal_diameter / 2) ** 2,
        "clearance-derived radii disagree",
    )
    need(Fraction(item["calculator_path"][0]["reads"]) == answer, "calculator result is inaccurate")
    opts = numeric_options(item)
    keyed(item, [k for k, v in opts.items() if v == answer])
    wrong = {
        "A": (width - horizontal) * height - pi * radius**2,
        "C": panel_area - pi * ((height - 2 * vertical) / 2) ** 2,
        "D": panel_area - 2 * pi * radius,
    }
    for letter, value in wrong.items():
        need(opts[letter] == value, f"q20 distractor {letter} does not reproduce")
    return record(
        "exact",
        f"h={height}, w={width}; d_v={vertical_diameter}; d_h={horizontal_diameter}; "
        f"remaining area={answer}",
        [
            "infer dimensions and radius from the vertical clearance",
            "check the radius independently with the horizontal clearance",
        ],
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
        task="Which value is the number of integers x that satisfy both −2x + 3 ≤ 8 and −3x − 2 > −17?",  # noqa: E501
        bindings=[
            bound(
                "stem",
                "Which value is the number of integers x that satisfy both <<coef1>>x + <<const1>> ≤ <<bound1>> and <<coef2>>x − <<const2>> > <<bound2>>?",  # noqa: E501
            )
        ],
    )
    first = (c - b) / a
    second = (f + e) / d
    lower, upper = (first, second) if a < 0 else (second, first)
    integers = [
        x
        for x in range(
            lower.numerator // lower.denominator - 1, upper.numerator // upper.denominator + 2
        )
        if lower <= x < upper
    ]
    answer = Fraction(len(integers))
    need(integers == [-2, -1, 0, 1, 2, 3, 4], "inequality intersection has changed")
    need(
        all(a * x + b <= c and d * x - e > f for x in integers), "count includes an invalid integer"
    )
    opts = numeric_options(item)
    keyed(item, [k for k, v in opts.items() if v == answer])
    wrong = {
        "A": Fraction(len(integers) - 1),
        "C": Fraction(len(integers) + 1),
        "D": Fraction(
            upper.numerator // upper.denominator
            - lower.numerator // lower.denominator
            + 1
        ),
    }
    for letter, value in wrong.items():
        need(opts[letter] == value, f"q21 distractor {letter} does not reproduce")
    d_rationale = item["rationale"][3]["text"]
    need(
        "Rounds the lower bound −2.5 down to −3" in d_rationale,
        "q21 D rationale omits lower-bound rounding",
    )
    need(
        "excluded upper endpoint 5" in d_rationale,
        "q21 D rationale omits the strict endpoint error",
    )
    return record(
        "exact",
        f"{lower}≤x<{upper}; integers={integers}; count={answer}",
        ["solve both bounds then count", "test the inclusive and strict endpoints"],
        [answer],
    )


def q22():
    item = load("sat-2-m2-upper-q22")
    power, constant, input_x, function_value, zero = inputs(
        item,
        "power",
        "constant",
        "input",
        "function_value",
        "zero",
        task="the sum of all values of x for which f(x)=0?",
        bindings=[
            bound(
                "stem",
                "A function is defined by f(x)=(x+s)^<<power>>+(x+s)−<<constant>>, "
                "where s is positive. If f(<<input>>)=<<function_value>>, what is the sum "
                "of all values of x for "
                "which f(x)=<<zero>>?",
            )
        ],
    )
    need(power == 2, "function is not quadratic")
    determined = function_value + constant  # (input + s)^2 + (input + s)
    discr = 1 + 4 * determined
    root_discr = isqrt(discr.numerator)
    need(Fraction(root_discr**2) == discr, "shift constraint has no exact square-root solution")
    candidates = [Fraction(-1 + root_discr, 2), Fraction(-1 - root_discr, 2)]
    shifts = [u - input_x for u in candidates if u * u + u == determined and u - input_x > 0]
    shift = shifts[0] if shifts else Fraction(0)
    need(
        shifts == [Fraction(4)],
        "function value and positive-shift condition do not determine shift uniquely",
    )
    discriminant = 1 + 4 * constant
    root_discriminant = Fraction(isqrt(discriminant.numerator), isqrt(discriminant.denominator))
    need(root_discriminant**2 == discriminant, "discriminant is not a rational square")
    u_roots = [(-1 + root_discriminant) / 2, (-1 - root_discriminant) / 2]
    roots = [u - shift for u in u_roots]
    answer = roots[0] + roots[1]
    need(
        roots == [1, -10] and answer == Fraction(-9) and answer == -(9),
        "translated roots and expanded sum disagree",
    )
    opts = numeric_options(item)
    keyed(item, [k for k, v in opts.items() if v == answer])
    wrong = {"A": u_roots[0] * u_roots[1], "B": function_value, "D": shift}
    for letter, value in wrong.items():
        need(opts[letter] == value, f"q22 distractor {letter} does not reproduce")
    return record(
        "exact",
        f"f({input_x}) gives u²+u={determined}; positive shift={shift}; "
        f"x roots {roots}, sum {answer}",
        [
            "infer positive shift then translate both roots",
            "expand then use the negative linear-to-leading ratio",
        ],
        [answer],
    )


def records():
    return {
        f"sat-2-m2-upper-q{i:02}": fn()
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
    item["params"]["second_more_liters"] += 1
    with pytest.raises(checks.CheckFailure):
        inputs(
            item,
            "rate1",
            "rate2",
            "total_mins",
            "second_more_liters",
            "drained",
            "drain_denominator",
            "liters_per_gallon",
            task="how many gallons remain?",
            bindings=[
                bound(
                    "stem",
                    "Two pumps fill an empty tank sequentially for <<total_mins>> minutes. "
                    "Their rates are <<rate1>> and <<rate2>> L/min. The second delivers "
                    "<<second_more_liters>> L more than the first. Then drain "
                    "<<drained>>/<<drain_denominator>> of the liquid. At "
                    "<<liters_per_gallon>> L/gal, how many gallons remain?",
                ),
                bound(
                    "path",
                    "(<<rate1>>*((<<rate2>>*<<total_mins>>-<<second_more_liters>>)/(<<rate1>>+<<rate2>>))+<<rate2>>*((<<rate1>>*<<total_mins>>+<<second_more_liters>>)/(<<rate1>>+<<rate2>>)))*(1-<<drained>>/<<drain_denominator>>)/<<liters_per_gallon>>",
                ),
            ],
        )


@pytest.mark.parametrize(
    ("item_id", "parameter"),
    [
        ("sat-2-m2-upper-q20", "vertical_clearance"),
        ("sat-2-m2-upper-q21", "coef1"),
        ("sat-2-m2-upper-q22", "function_value"),
    ],
)
def test_changed_item_parameter_is_rejected(item_id, parameter):
    item = load(item_id)
    item["params"][parameter] += 1
    with pytest.raises(checks.CheckFailure):
        keyed(item, ["impossible-key"])
