"""Independent mathematical checks for SAT-2 module 2 lower questions 17–22."""

from fractions import Fraction

import pytest
import sat_form_checks as checks
from sat_form_checks import bound, entry_checks, inputs, keyed, load, need, numeric_options, record


def q17():
    item = load("sat-2-m2-lower-q17")
    slope, x, y = inputs(
        item,
        "slope",
        "x_a",
        "y_a",
        task="Which equation defines the function?",
        bindings=[
            bound(
                "stem",
                r"A linear function \(f\) has slope \(<<slope>>\) and satisfies \(f(<<x_a>>)=<<y_a>>\). Which equation defines the function?",
            )
        ],
    )
    intercept = y - slope * x
    need(intercept == -1, "point-slope rule gives an incorrect intercept")
    options = item["options"]
    keyed(item, [k for k, text in options.items() if text == r"\(f(x)=3x-1\)"])
    wrong = {
        "A": slope * x + 1,
        "C": y * x - y * x,
        "D": x * x - (x * x - y),
    }
    need(wrong == {"A": 19, "C": 0, "D": 17}, "wrong-rule calculations changed unexpectedly")
    need(options["A"] == r"\(f(x)=3x+1\)", "q17 distractor A no longer represents the wrong intercept")
    need(options["C"] == r"\(f(x)=17x-85\)", "q17 distractor C no longer treats output as slope")
    need(options["D"] == r"\(f(x)=6x-19\)", "q17 distractor D no longer treats input as slope")
    return record("exact", f"f(x)={slope}x+({intercept})", ["substitute point into slope-intercept form"], [])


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
                r"The graph of \(y=x^{<<p>>}+<<b>>x+<<c>>\) is shifted vertically upward until it is tangent to the \(x\)-axis. By how many units must it be shifted?",
            )
        ],
    )
    need(p == 2, "q18 must remain quadratic")
    vertex_x = -b / 2
    minimum = vertex_x**2 + b * vertex_x + c
    answer = -minimum
    need(answer == 9 and answer > 0, "upward shift does not place the vertex on the x-axis")
    actual = entry_checks(item, [answer])
    wrong = {"under-shifts": 8, "shifts-by-original-constant": c, "overshoots-vertex": 11}
    for d in item["distractors"]:
        need(Fraction(d["value"]) == wrong[d["error"]], f"q18 distractor {d['error']} not reproduced")
    return record("exact", f"vertex minimum={minimum}; upward shift={answer}", ["vertex value and vertical translation"], actual)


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
        [answer],
    )


def q20():
    item = load("sat-2-m2-lower-q20")
    length, w, h = inputs(
        item,
        "l",
        "w",
        "h",
        task="What is the total area, in square centimeters, of its six interior rectangular faces?",  # noqa: E501
        bindings=[
            bound(
                "stem",
                "A rectangular storage container has interior dimensions of <<l>> centimeters by <<w>> centimeters by <<h>> centimeters. What is the total area, in square centimeters, of its six interior rectangular faces?",  # noqa: E501
            ),
            bound("path", "2*(<<l>>*<<w>>+<<l>>*<<h>>+<<w>>*<<h>>)"),
        ],
    )
    faces = (length * w, length * h, w * h)
    answer = 2 * sum(faces)
    pair_sum = length * w + length * h + w * h
    need(answer == 2 * pair_sum, "paired faces and surface-area formula disagree")
    need(item["calculator_path"][0]["reads"] == str(answer), "calculator path is inaccurate")
    opts = numeric_options(item)
    keyed(item, [k for k, v in opts.items() if v == answer])
    wrong = {
        "omits-one-face-pair": 2 * (length * w + w * h),
        "miscomputes-face-product": 2 * (length * w + length * h + 69),
        "miscomputes-other-face-product": 2 * (length * w + 48 + w * h),
    }
    for d in item["distractors"]:
        need(opts[d["option"]] == wrong[d["error"]], f"q20 distractor {d['error']} not reproduced")
    return record(
        "exact",
        f"2({length * w}+{length * h}+{w * h})={answer}",
        ["sum three face pairs", "add each opposite pair separately"],
        [answer],
    )


def q21():
    item = load("sat-2-m2-lower-q21")
    m, a, n, c = inputs(
        item,
        "m",
        "a",
        "n",
        "c",
        task=r"Which value is the smallest integer \(k\) for which the system \(4x-2 < y < 4x+3k-20\) has at least one solution \((x,y)\)?",  # noqa: E501
        bindings=[
            bound(
                "stem",
                "Which value is the smallest integer \\(k\\) for which the system \\(<<m>>x-<<a>> < y < <<m>>x+<<n>>k-<<c>>\\) has at least one solution \\((x,y)\\)?",  # noqa: E501
            )
        ],
    )
    threshold = (c - a) / n
    answer = threshold.numerator // threshold.denominator + 1
    need(
        n * answer > c - a and n * (answer - 1) <= c - a,
        "strict-boundary threshold does not yield the least integer",
    )
    need((m * 0 - a) < (m * 0 + n * answer - c), "at k answer no y interval exists")
    opts = numeric_options(item)
    keyed(item, [k for k, v in opts.items() if v == answer])
    wrong = {
        "divides-by-wrong-value": Fraction(4),
        "drops-constant-term": Fraction(5),
        "includes-strict-boundary": threshold,
    }
    for d in item["distractors"]:
        need(opts[d["option"]] == wrong[d["error"]], f"q21 distractor {d['error']} not reproduced")
    return record(
        "exact",
        f"{n}k>{c - a}, so least integer k={answer}",
        ["interval nonemptiness", "strict inequality threshold"],
        [Fraction(answer)],
    )


def q22():
    item = load("sat-2-m2-lower-q22")
    r, s, px, py = inputs(
        item,
        "r",
        "s",
        "px",
        "py",
        task="What is the minimum value of f?",
        bindings=[
            bound(
                "stem",
                "The function \\(f\\) is defined by \\(f(x)=a(x-<<r>>)(x-<<s>>)\\), where a is a constant. The graph passes through \\((<<px>>,<<py>>)\\). What is the minimum value of f?",  # noqa: E501
            )
        ],
    )
    scale = py / ((px - r) * (px - s))
    mid = (r + s) / 2
    answer = scale * (mid - r) * (mid - s)
    vertex_form_value = -scale * (s - r) ** 2 / 4
    need(
        scale > 0 and answer == vertex_form_value,
        "vertex and midpoint evaluations disagree or do not give a minimum",
    )
    opts = numeric_options(item)
    keyed(item, [k for k, v in opts.items() if v == answer])
    wrong = {
        "reports-root-value": Fraction(0),
        "reports-root-separation": s - r,
        "reports-given-output": py,
    }
    for d in item["distractors"]:
        need(opts[d["option"]] == wrong[d["error"]], f"q22 distractor {d['error']} not reproduced")
    return record(
        "exact",
        f"a={scale}; vertex value={answer}",
        ["evaluate at midpoint root", "vertex-form minimum"],
        [answer],
    )


def records():
    return {
        f"sat-2-m2-lower-q{i:02d}": fn()
        for i, fn in zip(range(17, 23), (q17, q18, q19, q20, q21, q22), strict=True)
    }


def test_real_items():
    assert len(records()) == 6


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
                    r"A linear function \(f\) has slope \(<<slope>>\) and satisfies \(f(<<x_a>>)=<<y_a>>\). Which equation defines the function?",
                )
            ],
        )
