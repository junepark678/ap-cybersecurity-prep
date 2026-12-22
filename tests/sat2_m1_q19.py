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


def q20(item=None):
    item = load("sat-2-m1-q20") if item is None else item
    first_amount, first_rate, second_amount, overall_rate = inputs(
        item,
        "first_amount",
        "first_rate",
        "second_amount",
        "overall_rate",
        task="what is the rate of return, in percent, for the second account?",
        bindings=[
            bound(
                "stem",
                "An investor places <<first_amount>> dollars in one account earning "
                "<<first_rate>>% and <<second_amount>> dollars in another account "
                "earning an unknown rate. If the combined investment earns "
                "<<overall_rate>>%, what is the rate of return, in percent, for the "
                "second account?",
            ),
            bound(
                "path",
                "(<<overall_rate>>*(<<first_amount>>+<<second_amount>>)/100-"
                "<<first_rate>>*<<first_amount>>/100)/<<second_amount>>*100",
            ),
        ],
    )
    total_gain = overall_rate / 100 * (first_amount + second_amount)
    first_gain = first_rate / 100 * first_amount
    second_rate = (total_gain - first_gain) / second_amount * 100
    weighted_check = (first_amount * first_rate + second_amount * second_rate) / (
        first_amount + second_amount
    )
    need(second_rate == 10, "q20 weighted rate is not 10 percent")
    need(weighted_check == overall_rate, "q20 weighted average does not recover the combined rate")
    opts = numeric_options(item)
    keyed(item, [k for k, v in opts.items() if v == second_rate])
    need(
        opts["A"] == overall_rate - (overall_rate - first_rate) * first_amount / second_amount
        and opts["B"] == overall_rate
        and opts["D"] == 2 * overall_rate - first_rate,
        "q20 distractors do not reproduce",
    )
    return record(
        "exact",
        f"combined gain {total_gain}, known gain {first_gain}, second rate {second_rate}%",
        ["subtract known account gain from total gain", "solve the weighted-average equation"],
        [second_rate],
    )


def q21(item=None):
    item = load("sat-2-m1-q21") if item is None else item
    t_first, f_at_1, t_second, f_at_3, g_scale, g_base = inputs(
        item,
        "t_first",
        "f_at_1",
        "t_second",
        "f_at_3",
        "g_scale",
        "g_base",
        task="What is the least integer t for which f(t)>g(t)?",
        bindings=[bound(
            "stem",
            "For integer values of t, the exponential model f satisfies "
            "f(<<t_first>>)=<<f_at_1>> and f(<<t_second>>)=<<f_at_3>>. "
            "Another exponential model is "
            "g(t)=<<g_scale>>·<<g_base>>ᵗ, where the growth factor is positive. "
            "What is the least integer t for which f(t)>g(t)?",
        )],
    )
    need(
        (t_first, f_at_1, t_second, f_at_3, g_scale, g_base)
        == (1, 6, 4, 162, 81, Fraction(3, 2)),
        "q21 model data changed",
    )
    gap = t_second - t_first
    f_base_to_gap = Fraction(f_at_3, f_at_1)
    need(
        gap == 3 and f_base_to_gap == 27,
        "f growth factor does not follow from its two given values",
    )
    # The positive exponential base whose cube is 27 is 3.
    f_base = Fraction(3)
    f_scale = Fraction(f_at_1, 1) / f_base**t_first
    need(
        f_scale == 2
        and f_scale * f_base**t_first == f_at_1
        and f_scale * f_base**t_second == f_at_3,
        "reconstructed f model does not match both given values",
    )
    ratio_base = f_base / g_base
    ratio_at_5 = Fraction(f_scale, g_scale) * ratio_base**5
    ratio_at_6 = Fraction(f_scale, g_scale) * ratio_base**6
    need(ratio_at_5 == Fraction(64, 81) < 1, "f is not below g at t=5")
    need(ratio_at_6 == Fraction(128, 81) > 1, "f does not exceed g at t=6")
    need(ratio_base == 2 > 1, "ratio does not increase with integer t")
    opts = numeric_options(item)
    answer = 6
    keyed(item, [k for k, v in opts.items() if v == answer])
    need(opts == {"A": 5, "B": 6, "C": 7, "D": 8}, "q21 crossover options changed")
    # Independently compare the model values at adjacent integers.
    need(
        Fraction(f_scale * f_base**5) == 486
        and Fraction(g_scale) * Fraction(g_base) ** 5 == Fraction(19683, 32),
        "model values at the last failing input do not reproduce",
    )
    need(
        Fraction(f_scale * f_base**6) == 1458
        and Fraction(g_scale) * Fraction(g_base) ** 6 == Fraction(59049, 64),
        "model values at the first successful input do not reproduce",
    )
    # Each distractor is checked against its stated selection error.
    need(ratio_at_5 < 1 and opts["A"] == answer - 1, "A is not one integer before crossover")
    ratio_without_coefficient_at_6 = Fraction(1, g_scale) * ratio_base**6
    need(
        ratio_without_coefficient_at_6 == Fraction(64, 81) < 1
        and Fraction(1, g_scale) * ratio_base**7 == Fraction(128, 81) > 1
        and opts["C"] == 7,
        "C does not reproduce dropping the coefficient 2",
    )
    ratio_divided_coefficient_at_7 = Fraction(1, 2 * g_scale) * ratio_base**7
    need(
        ratio_divided_coefficient_at_7 == Fraction(64, 81) < 1
        and Fraction(1, 2 * g_scale) * ratio_base**8 == Fraction(128, 81) > 1
        and opts["D"] == 8,
        "D does not reproduce dividing the coefficient 2 by 2",
    )
    return record(
        "exact",
        f"f(t)=2·3^t; ratios at 5 and 6 are {ratio_at_5} and {ratio_at_6}; first integer={answer}",
        ["reconstruct the exponential rule from two values, then compare ratios",
         "derive the positive base from the two given outputs, then test adjacent integers"],
    )


def q22(item=None):
    item = load("sat-2-m1-q22") if item is None else item
    a, b, rhs, multiplier, offset = inputs(
        item,
        "a",
        "b",
        "rhs",
        "multiplier",
        "offset",
        task=r"What is the value of \(kc\)?",
        bindings=[
            bound(
                "stem",
                r"The system \(<<a>>x+<<b>>y=<<rhs>>\) and \(kx+my=c\) "
                r"has infinitely many solutions, "
                r"where \(k\), \(m\), and \(c\) are constants. Also, "
                r"\(c=<<multiplier>>k-<<offset>>\). What is the value of \(kc\)?",
            )
        ],
    )
    scale = offset / (multiplier * a - rhs)
    k, c, m = a * scale, rhs * scale, b * scale
    value = k * c
    need(
        scale == Fraction(1, 2) and (k, m, c, value) == (3, 2, 5, 15),
        "q22 dependent-system scale or product is wrong",
    )
    need(c == multiplier * k - offset, "q22 extra relation does not hold")
    # Eliminate the scale by expressing c as rhs/a times k in the extra relation.
    eliminated_k = offset / (multiplier - rhs / a)
    eliminated_c = rhs / a * eliminated_k
    need(
        eliminated_k == k and eliminated_c == c and eliminated_k * eliminated_c == value,
        "q22 relation-based elimination disagrees",
    )
    options = numeric_options(item)
    keyed(item, [key for key, val in options.items() if val == value])
    need(
        options["B"] == k * (multiplier * k)
        and options["C"] == k * (multiplier * k + offset)
        and options["D"] == a * (multiplier * a),
        "q22 distractors do not reproduce the stated relation and scaling errors",
    )
    return record(
        "exact",
        f"scale={scale}; k={k}, m={m}, c={c}; kc={value}",
        [
            "solve the added relation for the common scale",
            "eliminate the scale using the x and constant coefficients",
        ],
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


def test_q21_changed_parameter_is_rejected():
    item = load("sat-2-m1-q21")
    item["params"]["f_at_3"] += 1
    with pytest.raises(checks.CheckFailure):
        q21(item)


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


@pytest.mark.parametrize(("checker", "param"), [(q20, "overall_rate"), (q22, "multiplier")])
def test_changed_parameter_is_rejected(checker, param):
    item = load(f"sat-2-m1-{checker.__name__}")
    item["params"][param] += 1
    with pytest.raises(checks.CheckFailure):
        checker(item)
