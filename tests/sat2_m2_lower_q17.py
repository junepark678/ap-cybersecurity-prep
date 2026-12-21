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
    length, perimeter, volume = inputs(
        item,
        "l",
        "p",
        "v",
        task="What is the total area, in square centimeters, of its six interior rectangular faces?",  # noqa: E501
        bindings=[
            bound(
                "stem",
                "A rectangular storage container has a rectangular base with a perimeter of <<p>> centimeters. Its length is <<l>> centimeters, and its interior volume is <<v>> cubic centimeters. What is the total area, in square centimeters, of its six interior rectangular faces?",  # noqa: E501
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
    r, s, vx, px, py, xq = inputs(
        item,
        "r",
        "s",
        "vx",
        "px",
        "py",
        "xq",
        task="What is the value of f at input 5?",
        bindings=[
            bound(
                "stem",
                "The function \\(f\\) is defined by \\(f(x)=a(x-<<r>>)(x-<<s>>)\\), where a is a constant. Its vertex has x-coordinate <<vx>>, and its graph passes through \\((<<px>>,<<py>>)\\). What is the value of f at input <<xq>>?",  # noqa: E501
            )
        ],
    )
    scale = py / ((px - r) * (px - s))
    mid = (r + s) / 2
    answer = scale * (xq - r) * (xq - s)
    need(
        vx == mid and scale > 0,
        "stated vertex does not match the root midpoint or the parabola does not open up",
    )
    opts = numeric_options(item)
    keyed(item, [k for k, v in opts.items() if v == answer])
    wrong = {
        "uses-vertex-as-input": scale * (vx - r) * (vx - s),
        "assumes-unit-scale": (xq - r) * (xq - s),
        "reports-given-output": py,
    }
    for d in item["distractors"]:
        need(opts[d["option"]] == wrong[d["error"]], f"q22 distractor {d['error']} not reproduced")
    return record(
        "exact",
        f"a={scale}; f({xq})={answer}",
        ["derive scale factor from the given point", "evaluate the factored function"],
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
