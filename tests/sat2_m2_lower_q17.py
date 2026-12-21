"""Independent mathematical checks for SAT-2 module 2 lower questions 17–22."""

from fractions import Fraction

import pytest
import sat_form_checks as checks
from sat_form_checks import bound, entry_checks, inputs, keyed, load, need, numeric_options, record


def q17():
    item = load("sat-2-m2-lower-q17")
    xa, ya, xb, yb, xq = inputs(
        item,
        "x_a",
        "y_a",
        "x_b",
        "y_b",
        "x_q",
        task="What is the value of f at input 8?",
        bindings=[
            bound(
                "stem",
                "A linear function (f) satisfies (f(<<x_a>>) = <<y_a>>) and (f(<<x_b>>) = <<y_b>>). What is the value of f at input <<x_q>>?",  # noqa: E501
            )
        ],
    )
    slope = (yb - ya) / (xb - xa)
    answer = ya + slope * (xq - xa)
    intercept_form = slope * xq + (ya - slope * xa)
    need(answer == intercept_form, "point-slope and slope-intercept methods disagree")
    opts = numeric_options(item)
    keyed(item, [k for k, v in opts.items() if v == answer])
    wrong = {"A": yb + (xq - xb), "C": yb + (xq - xb) * ya, "D": yb + 2 * slope * (xq - xb)}
    for letter, value in wrong.items():
        need(opts[letter] == value, f"q17 distractor {letter} does not reproduce its stated error")
    return record(
        "exact",
        f"slope={slope}; f({xq})={answer}",
        ["point-slope evaluation", "slope-intercept evaluation"],
        [answer],
    )


def q18():
    item = load("sat-2-m2-lower-q18")
    p, b, c, h = inputs(
        item,
        "p",
        "b",
        "c",
        "h",
        task="What is the value of k?",
        bindings=[
            bound(
                "stem",
                "The expression \\(x^{<<p>>}+<<b>>x+<<c>>\\) can be written as \\((x+<<h>>)^{<<p>>}+k\\). What is the value of k?",  # noqa: E501
            )
        ],
    )
    half = b / 2
    k = c - half * half
    expanded_constant = h * h + k
    need(h == half and expanded_constant == c, "complete-square expansion does not match")
    need(
        (Fraction(c) - Fraction(b * b, 4)) == k,
        "constant-term and completing-square methods disagree",
    )
    actual = entry_checks(item, [k])
    wrong = {
        "fails-to-compensate": h * h - c,
        "reports-square-adjustment": -h * h,
        "adds-square-adjustment": c + h * h,
    }
    for d in item["distractors"]:
        need(
            Fraction(d["value"]) == wrong[d["error"]], f"q18 distractor {d['error']} not reproduced"
        )
    return record(
        "exact", f"k={k}", ["expand and compare constants", "complete-square identity"], actual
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
    a, b, c, d, e, f = inputs(
        item,
        "a",
        "b",
        "c",
        "d",
        "e",
        "f",
        task="What is the greatest possible value of x + y?",
        bindings=[
            bound(
                "stem",
                "Nonnegative integers x and y satisfy <<a>>x + <<b>>y ≤ <<c>> and "
                "<<d>>x + <<e>>y ≤ <<f>>. What is the greatest possible value of x + y?",
            )
        ],
    )
    feasible = [
        (x, y)
        for x in range(c // a + 1)
        for y in range(min(c // b, f // e) + 1)
        if a * x + b * y <= c and d * x + e * y <= f
    ]
    answer = max(x + y for x, y in feasible)
    witnesses = [(x, y) for x, y in feasible if x + y == answer]
    need(answer == 7, "q21 extremal value is not 7")
    need((4, 3) in witnesses, "claimed optimal value is not attained by the stated pair")
    need(a + d == b + e and c + f == 35, "combined-constraint upper-bound check failed")
    need(
        5 * answer <= c + f and 5 * (answer + 1) > c + f,
        "combined bound does not prove the integer maximum",
    )
    opts = numeric_options(item)
    keyed(item, [k for k, v in opts.items() if v == answer])
    wrong = {
        "divides-by-wrong-coefficient-sum": Fraction(4),
        "axis-only": Fraction(6),
        "divides-by-wrong-coefficient": Fraction(5),
    }
    for d in item["distractors"]:
        need(opts[d["option"]] == wrong[d["error"]], f"q21 distractor {d['error']} not reproduced")
    return record(
        "exact",
        f"maximum x+y={answer}, attained at (4, 3)",
        ["combine both inequalities for the upper bound", "verify a feasible maximizing pair"],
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
    item["params"]["x_q"] += 1
    with pytest.raises(checks.CheckFailure):
        inputs(
            item,
            "x_a",
            "y_a",
            "x_b",
            "y_b",
            "x_q",
            task="What is the value of f at input 8?",
            bindings=[
                bound(
                    "stem",
                    "A linear function (f) satisfies (f(<<x_a>>) = <<y_a>>) and (f(<<x_b>>) = <<y_b>>). What is the value of f at input <<x_q>>?",  # noqa: E501
                )
            ],
        )
