"""Independent machine checks for SAT-2 module 1 questions 19–22."""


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
    weighted_check = (
        first_amount * first_rate + second_amount * second_rate
    ) / (first_amount + second_amount)
    need(second_rate == 10, "q20 weighted rate is not 10 percent")
    need(
        weighted_check == overall_rate, "q20 weighted average does not recover the combined rate"
    )
    opts = numeric_options(item)
    keyed(item, [k for k, v in opts.items() if v == second_rate])
    need(
        opts["A"] == overall_rate
        - (overall_rate - first_rate) * first_amount / second_amount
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


def q21():
    item = load("sat-2-m1-q21")
    input0, output0, input1, output1, target = inputs(
        item, "input0", "output0", "input1", "output1", "target",
        task="what is",
        bindings=[bound(
            "stem",
            r"An exponential function has the form \(f(t)=a\cdot r^t\), where \(a\) and \(r\) "
            r"are positive constants. If \(f(<<input0>>)=<<output0>>\) and "
            r"\(f(<<input1>>)=<<output1>>\), what is \(f(<<target>>)\)?",
        )],
    )
    need(input0 == 0 and input1 == 2 and target == 4, "q21 input values changed")
    scale = output0
    squared_growth = output1 / output0
    growth = squared_growth**0.5
    value = scale * growth**target
    by_interval_growth = output1 * squared_growth ** ((target - input1) / (input1 - input0))
    need(
        squared_growth == 9 and value == by_interval_growth == 405,
        "q21 exponential methods disagree",
    )
    options = numeric_options(item)
    keyed(item, [k for k, v in options.items() if v == value])
    need(
        options["A"] == output1
        and options["C"] == output1 * growth**3
        and options["D"] == output1 * growth**4,
        "q21 distractors do not reproduce",
    )
    return record(
        "exact", f"a={scale}; r^2={squared_growth}, r={growth}; f({target})={value}",
        [
            "derive a and r from the two outputs, then evaluate",
            "extend the output multiplier over equal input intervals",
        ],
        None,
    )


def q22(item=None):
    item = load("sat-2-m1-q22") if item is None else item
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
    c_alt = ycoef * (rhs / b)
    k_alt = c_alt / (rhs / a)
    need(val == k_alt * c_alt, "q22 intercept method disagrees")
    options = numeric_options(item)
    keyed(item, [k for k, v in options.items() if v == val])
    wrong_c = rhs - b
    need(
        options["B"] == k * wrong_c and options["C"] == a * b and options["D"] == a * rhs,
        "q22 distractors do not reproduce",
    )
    return record(
        "exact",
        f"scale={scale}; k={k}, c={c}; kc={val}",
        [
            "compare y-coefficients then multiply constants",
            "substitute both original intercepts into the second equation",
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


@pytest.mark.parametrize(("checker", "param"), [(q20, "overall_rate"), (q22, "a")])
def test_changed_parameter_is_rejected(checker, param):
    item = load(f"sat-2-m1-{checker.__name__}")
    item["params"][param] += 1
    with pytest.raises(checks.CheckFailure):
        checker(item)
