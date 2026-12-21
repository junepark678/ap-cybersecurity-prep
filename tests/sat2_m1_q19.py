"""Independent machine checks for SAT-2 module 1 questions 19–22."""

from fractions import Fraction

import pytest
import sat_form_checks as checks
from apcy import bc_items
from sat_form_checks import bound, inputs, keyed, load, need, numeric_options, record


def q19():
    item = load("sat-2-m1-q19")
    a, b, hyp = inputs(
        item,
        "a",
        "b",
        "hyp",
        task="In the figure",
        bindings=[
            bound("figure", "Right triangle ABC with side lengths shown", "title"),
            bound("figure", "<<hyp>>", "segments.ab.label"),
            bound("figure", "<<b>>", "segments.bc.label"),
            bound("figure", "<<a>>", "segments.ac.label"),
        ],
    )
    spec = bc_items.load_yaml(checks.ITEMS_ROOT / "sat-2" / item["figure"]["spec"])
    pts = {p["id"]: (p["x"], p["y"]) for p in spec["points"]}
    A, B, C = (pts[x] for x in "ABC")
    dx, dy = B[0] - A[0], B[1] - A[1]
    need(
        (dx * dx + dy * dy) == hyp * hyp and abs(C[0] - A[0]) == a and abs(B[1] - C[1]) == b,
        "figure coordinates disagree with labels",
    )
    by_ratio = b / hyp
    by_area = abs(dx * (C[1] - A[1]) - dy * (C[0] - A[0])) / (hyp * a)
    need(by_ratio == by_area, "sine methods disagree")
    opts = {
        k: (
            Fraction(int(v.split("\\frac{")[1].split("}")[0]), int(v.split("}{")[1].split("}")[0]))
            if "\\frac{" in v
            else Fraction(v.strip(r"\(\)"))
        )
        for k, v in item["options"].items()
    }
    keyed(item, [k for k, v in opts.items() if v == by_ratio])
    need(
        opts["A"] == a / hyp and opts["C"] == 1 and opts["D"] == hyp / b,
        "q19 distractors do not reproduce",
    )
    return record(
        "exact",
        f"opposite/hypotenuse = {by_ratio}",
        ["side ratio", "triangle area identity"],
        [by_ratio],
    )


def q20():
    item = load("sat-2-m1-q20")
    boxes, bolts, extra = inputs(
        item,
        "boxes",
        "bolts",
        "extra",
        task="How many bolts are in each box afterward?",
        bindings=[
            bound(
                "stem",
                "A workshop packs <<boxes>> identical boxes with a total of <<bolts>> bolts, distributing them equally. Each box is then given <<extra>> additional bolts. How many bolts are in each box afterward?",  # noqa: E501
            ),
            bound("path", "<<bolts>>/<<boxes>>"),
            bound("path", "<<bolts>>/<<boxes>>+<<extra>>"),
        ],
    )
    share = bolts / boxes
    value = share + extra
    need(
        Fraction(bolts // boxes) + extra == value and (bolts + boxes * extra) / boxes == value,
        "q20 methods disagree",
    )
    opts = numeric_options(item)
    keyed(item, [k for k, v in opts.items() if v == value])
    need(
        opts["A"] == share - extra and opts["B"] == share and opts["D"] == share + 2 * extra,
        "q20 distractors do not reproduce",
    )
    return record(
        "exact",
        f"{bolts}/{boxes} + {extra} = {value}",
        ["divide then add", "distribute total over boxes"],
        [value],
    )


def q21():
    item = load("sat-2-m1-q21")
    base, given, power, coefficient = inputs(
        item,
        "base",
        "given",
        "power",
        "coefficient",
        task="what is the value of",
        bindings=[
            bound(
                "stem",
                r"If \(<<base>>^x=<<given>>\), what is the value of "
                r"\(\frac{<<base>>^{<<power>>x}+<<coefficient>>\cdot<<base>>^x}{<<base>>^x}\)?",
            )
        ],
    )
    by_exponent_law = given ** (power - 1) + coefficient
    by_termwise_cancellation = (given**power + coefficient * given) / given
    need(by_exponent_law == by_termwise_cancellation, "q21 methods disagree")
    value = by_exponent_law
    need(base == 3 and power == 2, "q21 exponential parameters changed")
    options = numeric_options(item)
    keyed(item, [k for k, v in options.items() if v == value])
    need(
        options["A"] == coefficient
        and options["C"] == power * base + coefficient
        and options["D"] == given**power + coefficient * given,
        "q21 distractors do not reproduce",
    )
    return record(
        "exact",
        f"{given}^{power - 1}+{coefficient} = {value}",
        ["apply quotient exponent law then substitute", "substitute into both terms and divide"],
        None,
    )


def q22():
    item = load("sat-2-m1-q22")
    a, b, rhs, ycoef = inputs(
        item,
        "a",
        "b",
        "rhs",
        "ycoef",
        task=r"What is the value of \(kc\)?",
        bindings=[
            bound(
                "stem",
                r"The system \(<<a>>x+<<b>>y=<<rhs>>\) and "
                r"\(kx+<<ycoef>>y=c\) has infinitely many solutions, where "
                r"\(k\) and \(c\) are constants. What is the value of \(kc\)?",
            )
        ],
    )
    scale = ycoef / b
    k, c = scale * a, scale * rhs
    val = k * c
    need(val == (a * ycoef / b) * (rhs * ycoef / b), "q22 methods disagree")
    options = numeric_options(item)
    keyed(item, [k for k, v in options.items() if v == val])
    wrong_c = rhs - b
    need(
        options["B"] == k * wrong_c
        and options["C"] == a * b
        and options["D"] == a * a + c,
        "q22 distractors do not reproduce",
    )
    return record(
        "exact",
        f"scale={scale}; k={k}, c={c}; kc={val}",
        [
            "compare y-coefficients then multiply constants",
            "scale x-coefficient and constant independently",
        ],
        None,
    )


def records():
    return {f"sat-2-m1-q{i:02d}": fn() for i, fn in zip(range(19, 23), (q19, q20, q21, q22))}


def test_real_items():
    assert len(records()) == 4


def test_changed_key_is_rejected():
    item = load("sat-2-m1-q21")
    item["key"] = "A"
    with pytest.raises(checks.CheckFailure):
        keyed(item, ["B"])


def test_changed_parameter_is_rejected():
    item = load("sat-2-m1-q22")
    item["params"]["a"] += 1
    with pytest.raises(checks.CheckFailure):
        inputs(
            item,
            "a",
            "b",
            "rhs",
            "ycoef",
            task=r"What is the value of \(kc\)?",
            bindings=[
                bound(
                    "stem",
                    r"The system \(<<a>>x+<<b>>y=<<rhs>>\) and "
                    r"\(kx+<<ycoef>>y=c\) has infinitely many solutions, where "
                    r"\(k\) and \(c\) are constants. What is the value of \(kc\)?",
                ),
            ],
        )
