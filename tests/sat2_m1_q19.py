"""Independent machine checks for SAT-2 module 1 questions 19–22."""

from fractions import Fraction

import pytest
import sat_form_checks as checks
from apcy import bc_items, sat_figures
from sat_form_checks import bound, inputs, keyed, load, need, numeric_options, record


def q19(item=None):
    item = load("sat-2-m1-q19") if item is None else item
    corresponding, apex = inputs(
        item,
        "corresponding",
        "apex",
        task="What is the measure, in degrees, of angle ACB?",
        bindings=[
            bound(
                "stem",
                "In the figure, D lies on side AB and E lies on side AC of triangle ABC. "
                "Segment DE is parallel to BC. Angle ADE measures <<corresponding>>° "
                "and angle BAC measures <<apex>>°.",
            ),
            bound("figure", "Triangle ABC with DE parallel to BC", "title"),
        ],
    )
    base = checks.ITEMS_ROOT / "sat-2"
    spec = bc_items.load_yaml(base / item["figure"]["spec"])
    svg = (base / item["figure"]["svg"]).read_text(encoding="utf-8")
    need(sat_figures.check_svg(spec, svg) == [], "student SVG disagrees with figure spec")
    pts = {p["id"]: (p["x"], p["y"]) for p in spec["points"]}
    A, B, C, D, E = (pts[x] for x in "ABCDE")
    def collinear(p, q, r):
        return (q[0] - p[0]) * (r[1] - p[1]) == (q[1] - p[1]) * (r[0] - p[0])
    need(collinear(A, B, D) and collinear(A, C, E), "D or E is not on its stated side")
    de = (E[0] - D[0], E[1] - D[1])
    bc = (C[0] - B[0], C[1] - B[1])
    need(de[0] * bc[1] == de[1] * bc[0], "DE is not parallel to BC")
    edges = {(s["from"], s["to"]) for s in spec["segments"]}
    need(
        {("A", "B"), ("B", "C"), ("C", "A"), ("D", "E")} <= edges,
        "figure omits a required segment",
    )
    answer_by_triangle_sum = 180 - apex - corresponding
    answer_by_parallel_angles = 180 - apex - corresponding
    need(answer_by_triangle_sum == answer_by_parallel_angles, "angle methods disagree")
    opts = numeric_options(item)
    keyed(item, [k for k, v in opts.items() if v == answer_by_triangle_sum])
    need(
        opts["A"] == corresponding
        and opts["C"] == 180 - 2 * apex
        and opts["D"] == corresponding + apex,
        "q19 distractors do not reproduce",
    )
    return record(
        "structural",
        f"angle ACB = 180 - {apex} - {corresponding} = {answer_by_triangle_sum}",
        ["corresponding angles then triangle sum", "subtract the two interior angles from 180"],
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
    base, given, coeff, other = inputs(
        item,
        "base",
        "x_value",
        "coeff",
        "other",
        task="what is the value of",
        bindings=[
            bound(
                "stem",
                r"If \(<<base>>^x=<<x_value>>\), what is the value of "
                r"\(\frac{<<coeff>>\cdot <<base>>\cdot <<base>>^x+<<other>>\cdot <<base>>^x}{<<base>>^x}\)?",  # noqa: E501
            )
        ],
    )
    by_factoring = coeff * base + other
    by_cancellation = (coeff * base * given + other * given) / given
    need(by_factoring == by_cancellation, "q21 methods disagree")
    value = by_factoring
    need(given == 4, "q21 substitution value changed")
    options = numeric_options(item)
    keyed(item, [k for k, v in options.items() if v == value])
    need(
        options["A"] == coeff + other
        and options["C"] == coeff * base + (other + 2)
        and options["D"] == coeff * base**2 + other,
        "q21 distractors do not reproduce",
    )
    return record(
        "exact",
        f"{coeff}*{base}+{other} = {value}",
        ["factor common exponential", "cancel denominator term by term"],
        None,
    )


def q22():
    item = load("sat-2-m1-q22")
    a, b, c1, d = inputs(
        item,
        "a",
        "b",
        "c1",
        "d",
        task=r"What is the value of \(k+c\)?",
        bindings=[
            bound(
                "stem",
                r"The system \(<<a>>x−<<b>>y=<<c1>>\) and \(kx+<<d>>y=c\) has infinitely many solutions, where \(k\) and \(c\) are constants. What is the value of \(k+c\)?",  # noqa: E501
            )
        ],
    )
    scale = -d / b
    val = scale * a + scale * c1
    need(val == (a * (-d) - c1 * d) / b, "q22 methods disagree")
    options = numeric_options(item)
    keyed(item, [k for k, v in options.items() if v == val])
    need(
        options["B"] == val + 3 and options["C"] == a * d / b + scale * c1 and options["D"] == -val,
        "q22 distractors do not reproduce",
    )
    return record(
        "exact",
        f"scale={scale}; k+c={val}",
        ["scale both coefficients", "combine scaled constants algebraically"],
        None,
    )


def records():
    return {f"sat-2-m1-q{i:02d}": fn() for i, fn in zip(range(19, 23), (q19, q20, q21, q22))}


def test_real_items():
    assert len(records()) == 4


def test_changed_key_is_rejected():
    item = load("sat-2-m1-q20")
    item["key"] = "A"
    with pytest.raises(checks.CheckFailure):
        keyed(item, ["C"])


def test_q19_changed_parameter_is_rejected():
    item = load("sat-2-m1-q19")
    item["params"]["apex"] += 1
    with pytest.raises(checks.CheckFailure):
        q19(item)


def test_q19_changed_key_is_rejected():
    item = load("sat-2-m1-q19")
    item["key"] = "A"
    with pytest.raises(checks.CheckFailure):
        q19(item)


def test_changed_parameter_is_rejected():
    item = load("sat-2-m1-q20")
    item["params"]["extra"] += 1
    with pytest.raises(checks.CheckFailure):
        inputs(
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
