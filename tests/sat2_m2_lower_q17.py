"""Independent mathematical checks for SAT-2 module 2 lower questions 17–22."""

from fractions import Fraction

import pytest
import sat_form_checks as checks
from sat_form_checks import bound, entry_checks, inputs, keyed, load, need, numeric_options, record


def q17(item=None):
    item = load("sat-2-m2-lower-q17") if item is None else item
    slope, x, y = inputs(
        item,
        "slope",
        "x_a",
        "y_a",
        task="Which equation defines the function?",
        bindings=[
            bound(
                "stem",
                r"A linear function \(f\) has slope \(<<slope>>\) and "
                r"satisfies \(f(<<x_a>>)=<<y_a>>\). Which equation defines the function?",
            )
        ],
    )
    intercept = y - slope * x
    need(intercept == -1, "point-slope rule gives an incorrect intercept")
    point_slope_intercept = y + slope * (0 - x)
    need(point_slope_intercept == intercept, "point-slope and substitution methods disagree")
    predicted_y = slope * x + intercept
    need(predicted_y == y, "computed line does not pass through the supplied point")
    options = item["options"]
    keyed(item, [k for k, text in options.items() if text == r"\(f(x)=3x-1\)"])
    need(options["B"] == r"\(f(x)=3x-1\)", "q17 keyed equation changed")
    expected_rules = {
        "A": (slope, Fraction(1)),
        "C": (y, y - y * x),
        "D": (x, y - x * x),
    }
    wrong = {
        "A": slope * x + 1,
        "C": y * x + (y - y * x),
        "D": x * x + (y - x * x),
    }
    for letter, (choice_slope, choice_intercept) in expected_rules.items():
        need(
            choice_slope != slope or choice_intercept != intercept,
            f"q17 distractor {letter} now matches the computed function",
        )
        need(
            choice_slope * x + choice_intercept == wrong[letter],
            f"q17 choice {letter} expression does not reproduce its supplied-point value",
        )
    need(wrong == {"A": 19, "C": 17, "D": 17}, "wrong-rule calculations changed unexpectedly")
    need(
        options["A"] == r"\(f(x)=3x+1\)",
        "q17 distractor A no longer represents the wrong intercept",
    )
    need(options["C"] == r"\(f(x)=17x-85\)", "q17 distractor C no longer treats output as slope")
    need(options["D"] == r"\(f(x)=6x-19\)", "q17 distractor D no longer treats input as slope")
    return record(
        "exact",
        f"f(x)={slope}x+({intercept})",
        [
            "substitute point into slope-intercept form",
            "derive and check the intercept from the point",
        ],
        [],
    )


def q18():
    item = load("sat-2-m2-lower-q18")
    p, b, c = inputs(
        item,
        "p",
        "b",
        "c",
        task="By how many units must it be shifted?",
        bindings=[
            bound(
                "stem",
                r"The graph of \(y=x^{<<p>>}+<<b>>x+<<c>>\) is shifted vertically upward "
                r"until it is tangent to the \(x\)-axis. By how many units must it be shifted?",
            )
        ],
    )
    need(p == 2, "q18 must remain quadratic")
    vertex_x = -b / 2
    minimum = vertex_x**2 + b * vertex_x + c
    answer = -minimum
    need(answer == 9 and answer > 0, "upward shift does not place the vertex on the x-axis")
    completed_square_minimum = c - b * b / 4
    completed_square_shift = -completed_square_minimum
    need(
        completed_square_minimum == minimum and completed_square_shift == answer,
        "vertex evaluation and completing-square methods disagree",
    )
    original_roots = [
        (-b + (b * b - 4 * c) ** Fraction(1, 2)) / 2,
        (-b - (b * b - 4 * c) ** Fraction(1, 2)) / 2,
    ]
    need(
        original_roots == [Fraction(-1), Fraction(-7)],
        "original zeros must remain distinct from shifted repeated zero",
    )
    shifted_vertex_y = minimum + answer
    need(shifted_vertex_y == 0 and answer == 9, "shifted minimum must be zero")
    actual = entry_checks(item, [answer])
    wrong = {"under-shifts": 8, "shifts-by-original-constant": c, "overshoots-vertex": 11}
    for d in item["distractors"]:
        need(
            Fraction(d["value"]) == wrong[d["error"]], f"q18 distractor {d['error']} not reproduced"
        )
    return record(
        "exact",
        f"vertex minimum={minimum}; upward shift={answer}",
        ["evaluate at the vertex and translate", "complete the square and negate the minimum"],
        actual,
    )


def q19():
    item = load("sat-2-m2-lower-q19")
    mass, price, discount = inputs(
        item,
        "mass",
        "price",
        "discount",
        task="What is the discounted price, in dollars?",
        bindings=[
            bound(
                "stem",
                "A market sells <<mass>> kilograms of dried fruit at a price of <<price>> dollars per kilogram. A customer receives a discount of <<discount>>% off the total price. What is the discounted price, in dollars?",  # noqa: E501
            ),
            bound("path", "<<mass>>*<<price>>"),
            bound("path", "(<<mass>>*<<price>>)*(1-<<discount>>/100)"),
        ],
    )
    total = mass * price
    answer = total * (100 - discount) / 100
    by_discount = total - total * discount / 100
    need(answer == by_discount, "retained-price and subtract-discount methods disagree")
    need(
        [c["reads"] for c in item["calculator_path"]] == [str(total), str(answer)],
        "calculator path is inaccurate",
    )
    opts = numeric_options(item)
    keyed(item, [k for k, v in opts.items() if v == answer])
    wrong = {
        "miscomputes-discount": total - 2,
        "omits-discount": total,
        "adds-discount": total + total * discount / 100,
    }
    for d in item["distractors"]:
        need(opts[d["option"]] == wrong[d["error"]], f"q19 distractor {d['error']} not reproduced")
    return record(
        "exact",
        f"{mass}×{price}×(1−{discount}/100)={answer}",
        ["retained percentage", "subtract computed discount"],
        [],
    )


def q20():
    item = load("sat-2-m2-lower-q20")
    length, perimeter, volume = inputs(
        item,
        "l",
        "p",
        "v",
        task="What is the total area, in square centimeters, of its six interior rectangular faces?",  # noqa: E501
        bindings=[
            bound(
                "stem",
                "A rectangular storage container has an interior rectangular base with a perimeter of <<p>> centimeters. Its interior length is <<l>> centimeters, and its interior volume is <<v>> cubic centimeters. What is the total area, in square centimeters, of its six interior rectangular faces?",  # noqa: E501
            ),
            bound("path", "<<p>>/2-<<l>>"),
            bound("path", "<<v>>/(<<l>>*6)"),
            bound("path", "2*(<<l>>*6+<<l>>*15+6*15)"),
        ],
    )
    w = perimeter / 2 - length
    h = volume / (length * w)
    need(w > 0 and h > 0, "inferred dimensions must be positive")
    need(length + w == perimeter / 2, "base perimeter does not reproduce inferred width")
    need(length * w * h == volume, "inferred height does not reproduce volume")
    faces = (length * w, length * h, w * h)
    answer = 2 * sum(faces)
    pair_sum = length * w + length * h + w * h
    need(answer == 2 * pair_sum, "paired faces and surface-area formula disagree")
    need(
        [step["reads"] for step in item["calculator_path"]] == [str(w), str(h), str(answer)],
        "calculator path is inaccurate",
    )
    opts = numeric_options(item)
    keyed(item, [k for k, v in opts.items() if v == answer])
    perimeter_width_height = volume / (length * perimeter)
    wrong = {
        "treats-perimeter-as-width": 2
        * (
            length * perimeter
            + length * perimeter_width_height
            + perimeter * perimeter_width_height
        ),
        "divides-volume-by-length-only": 2
        * (length * w + length * (volume / length) + w * (volume / length)),
        "omits-one-face-pair": 2 * (length * w + length * h),
    }
    for d in item["distractors"]:
        need(opts[d["option"]] == wrong[d["error"]], f"q20 distractor {d['error']} not reproduced")
    return record(
        "exact",
        f"w={perimeter}/2-{length}={w}; h={volume}/({length}×{w})={h}; "
        f"2({length * w}+{length * h}+{w * h})={answer}",
        ["infer width from base perimeter", "infer height from volume", "sum three face pairs"],
        [],
    )


def q21():
    item = load("sat-2-m2-lower-q21")
    x_min, lower_slope, lower_intercept = inputs(
        item,
        "x_min",
        "lower_slope",
        "lower_intercept",
        task=r"Which value is the smallest integer \(k\) for which there is a real pair "
        r"\((x,y)\) satisfying \(x \ge 2\), \(y > 3x+8\), and \(y \le k-x\)?",
        bindings=[
            bound(
                "stem",
                r"Which value is the smallest integer \(k\) for which there is a real pair "
                r"\((x,y)\) satisfying \(x \ge <<x_min>>\), "
                r"\(y > <<lower_slope>>x+<<lower_intercept>>\), and \(y \le k-x\)?",
            )
        ],
    )
    gap_slope = lower_slope + 1
    threshold = gap_slope * x_min + lower_intercept
    answer = threshold.numerator // threshold.denominator + 1
    need(gap_slope > 0, "the strict gap must increase as x increases")
    need(
        answer - 1 <= threshold < answer,
        "strict threshold does not yield the least integer",
    )
    need(
        lower_slope * x_min + lower_intercept < answer - x_min,
        "the y interval is empty at the least integer",
    )
    opts = numeric_options(item)
    keyed(item, [letter for letter, value in opts.items() if value == answer])
    wrong = {
        "ignores-x-lower-bound": lower_intercept + 1,
        "reverses-x-term": (lower_slope - 1) * x_min + lower_intercept + 1,
        "includes-strict-boundary": threshold,
    }
    for distractor in item["distractors"]:
        need(
            opts[distractor["option"]] == wrong[distractor["error"]],
            f"q21 distractor {distractor['error']} not reproduced",
        )
    need(
        opts == {"A": Fraction(9), "B": Fraction(13), "C": Fraction(16), "D": Fraction(17)},
        "q21 option values changed unexpectedly",
    )
    return record(
        "exact",
        f"k>{gap_slope}x+{lower_intercept}; x≥{x_min} gives "
        f"k>{threshold}, so least integer k={answer}",
        [
            "combine strict and inclusive y-bounds",
            "use the x-domain endpoint",
            "retain strictness at the integer threshold",
        ],
        [],
    )


def q22():
    item = load("sat-2-m2-lower-q22")
    vx, vy, px, py, level = inputs(
        item,
        "vx",
        "vy",
        "px",
        "py",
        "level",
        task="the distance, to the nearest tenth, between the two points",
        bindings=[
            bound(
                "stem",
                r"A quadratic function has vertex \((<<vx>>,<<vy>>)\) and passes through "
                r"\((<<px>>,<<py>>)\). What is the distance, to the nearest tenth, between "
                r"the two points where its graph intersects the line \(y=<<level>>\)?",
            )
        ],
    )
    scale = (py - vy) / (px - vx) ** 2
    squared_offset = (level - vy) / scale
    distance = 2 * squared_offset**Fraction(1, 2)
    need(scale == 1, "point and vertex do not determine the expected scale")
    need(squared_offset == 7, "level equation gives the wrong squared offset")
    need(
        Fraction(105, 20) ** 2 <= squared_offset * 4 < Fraction(107, 20) ** 2,
        "distance is not 2√7 rounded to the nearest tenth",
    )
    # Independent calculation from the two roots of (x−vx)^2=(level−vy)/scale.
    left = vx - squared_offset**Fraction(1, 2)
    right = vx + squared_offset**Fraction(1, 2)
    need(right - left == distance, "intersection coordinates give a different distance")
    opts = numeric_options(item)
    answer = Fraction(53, 10)
    keyed(item, [k for k, v in opts.items() if v == answer])
    wrong = {
        "confuses-vertical-change-with-distance": abs(level - py),
        "doubles-vertex-coordinate": 2 * vx,
        "doubles-vertical-rise": 2 * (level - vy),
    }
    for d in item["distractors"]:
        need(opts[d["option"]] == wrong[d["error"]], f"q22 distractor {d['error']} not reproduced")
    return record(
        "exact",
        f"a=({py}-{vy})/({px}-{vx})²={scale}; (x-{vx})²=({level}-{vy})/{scale}=7; "
        f"distance=2√7≈{answer}",
        [
            "derive scale from vertex and point",
            "solve level equation for symmetric intersections",
            "subtract intersection coordinates",
        ],
        None,
    )


def records():
    return {
        f"sat-2-m2-lower-q{i:02d}": fn()
        for i, fn in zip(range(17, 23), (q17, q18, q19, q20, q21, q22), strict=True)
    }


def test_real_items():
    assert len(records()) == 6


def test_choice_records_have_no_entry_accepted_forms_and_spr_keeps_them():
    checked = records()
    for question in (17, 19, 20, 21):
        assert checked[f"sat-2-m2-lower-q{question:02}"]["accepted_forms"] == []
    assert checked["sat-2-m2-lower-q18"]["accepted_forms"]


def test_q17_rejects_changed_distractor_rule():
    item = load("sat-2-m2-lower-q17")
    item["options"]["C"] = r"\(f(x)=17x-84\)"
    with pytest.raises(checks.CheckFailure):
        q17(item)


def test_changed_key_is_rejected():
    item = load("sat-2-m2-lower-q17")
    item["key"] = "A"
    with pytest.raises(checks.CheckFailure):
        keyed(item, ["B"])


def test_changed_parameter_is_rejected():
    item = load("sat-2-m2-lower-q17")
    item["params"]["slope"] += 1
    with pytest.raises(checks.CheckFailure):
        inputs(
            item,
            "slope",
            "x_a",
            "y_a",
            task="Which equation defines the function?",
            bindings=[
                bound(
                    "stem",
                    r"A linear function \(f\) has slope \(<<slope>>\) and "
                    r"satisfies \(f(<<x_a>>)=<<y_a>>\). Which equation defines the function?",
                )
            ],
        )
