"""Independent machine checks for SAT-2 module 1 questions 19–22."""

from fractions import Fraction

import pytest
import sat_form_checks as checks
from apcy import bc_items, sat_figures
from sat_form_checks import bound, inputs, keyed, load, need, numeric_options, record


def q19(item=None):
    item = load("sat-2-m1-q19") if item is None else item
    exterior, increment = inputs(
        item,
        "exterior",
        "increment",
        task="What is the measure, in degrees, of angle ACB?",
        bindings=[
            bound(
                "stem",
                "In the figure, D lies on side AB and E lies on side AC of triangle ABC. "
                "Segment DE is parallel to BC. Angle BDE measures <<exterior>>°. "
                "Angle BAC is <<increment>>° more than half the measure of angle ACB.",
            ),
            bound("figure", "Triangle ABC with DE parallel to BC", "title"),
        ],
    )
    base = checks.ITEMS_ROOT / "sat-2"
    spec = bc_items.load_yaml(base / item["figure"]["spec"])
    svg = (base / item["figure"]["svg"]).read_text(encoding="utf-8")
    need(sat_figures.check_svg(spec, svg) == [], "student SVG disagrees with figure spec")
    pts = {
        p["id"]: (Fraction(str(p["x"])), Fraction(str(p["y"])))
        for p in spec["points"]
    }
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
    ade = 180 - exterior
    abc = ade
    # x + (x/2 + increment) + angle ABC = 180.
    answer = Fraction(2 * (180 - abc - increment), 3)
    apex = answer / 2 + increment
    need(
        (exterior, increment, ade, abc, answer, apex) == (112, 7, 68, 68, 70, 42),
        "q19 angle relations do not yield the designed values",
    )
    opts = numeric_options(item)
    keyed(item, [k for k, v in opts.items() if v == answer])
    need(
        opts == {"A": abc, "B": answer, "C": 180 - increment - abc, "D": exterior},
        "q19 distractors do not reproduce their stated errors",
    )
    return record(
        "structural",
        f"ADE={ade}; ABC={abc}; x+(x/2+{increment})+{abc}=180; x={answer}",
        [
            "supplementary and corresponding angles",
            "substitute the apex relation in the triangle sum",
        ],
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
    from_gains = (total_gain - first_gain) / second_amount * 100
    # Solve the weighted-average equation directly, independently of dollar gains.
    second_rate = (
        overall_rate * (first_amount + second_amount) - first_rate * first_amount
    ) / second_amount
    weighted_check = (first_amount * first_rate + second_amount * second_rate) / (
        first_amount + second_amount
    )
    need(second_rate == from_gains == 10, "q20 weighted rate methods disagree or miss 10 percent")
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
            "For integer values of t, the exponential model f has a positive "
            "growth factor and satisfies "
            "f(<<t_first>>)=<<f_at_1>> and f(<<t_second>>)=<<f_at_3>>. "
            "Another exponential model is "
            "g(t)=<<g_scale>>·<<g_base>>ᵗ. "
            "What is the least integer t for which f(t)>g(t)?",
        )],
    )
    need(
        (t_first, f_at_1, t_second, f_at_3, g_scale, g_base)
        == (0, 9, 2, 81, 64, Fraction(3, 2)),
        "q21 model data changed",
    )
    gap = t_second - t_first
    f_base_to_gap = Fraction(f_at_3, f_at_1)
    need(
        gap == 2 and f_base_to_gap == 9,
        "f growth factor does not follow from its two given values",
    )
    f_base = Fraction(3)
    f_scale = Fraction(f_at_1, 1) / f_base**t_first
    need(
        f_scale == 9
        and f_scale * f_base**t_first == f_at_1
        and f_scale * f_base**t_second == f_at_3,
        "reconstructed f model does not match both given values",
    )
    ratio_base = f_base / g_base
    ratio_at_2 = Fraction(f_scale, g_scale) * ratio_base**2
    ratio_at_3 = Fraction(f_scale, g_scale) * ratio_base**3
    need(ratio_at_2 == Fraction(9, 16) < 1, "f is not below g at t=2")
    need(ratio_at_3 == Fraction(9, 8) > 1, "f does not exceed g at t=3")
    need(ratio_base == 2 > 1, "ratio does not increase with integer t")
    opts = numeric_options(item)
    answer = 3
    keyed(item, [k for k, v in opts.items() if v == answer])
    need(opts == {"A": 2, "B": 3, "C": 7, "D": 11}, "q21 crossover options changed")
    need(
        f_scale * f_base**2 == 81
        and Fraction(g_scale) * Fraction(g_base) ** 2 == 144
        and f_scale * f_base**3 == 243
        and Fraction(g_scale) * Fraction(g_base) ** 3 == 216,
        "model values at the adjacent comparison inputs do not reproduce",
    )
    need(ratio_at_2 < 1 and opts["A"] == answer - 1, "A is not one integer before crossover")
    # Omitting f(0)=9 leaves the mistaken ratio 2^t/64.
    need(
        Fraction(2**6, g_scale) == 1
        and Fraction(2**7, g_scale) > 1
        and opts["C"] == 7,
        "C does not reproduce omitting the initial value from the ratio",
    )
    # Misreading g's factor 1.5 as a 150% increase gives its mistaken base 2.5.
    mistaken_ratio_10 = Fraction(f_scale, g_scale) * (f_base / Fraction(5, 2)) ** 10
    mistaken_ratio_11 = Fraction(f_scale, g_scale) * (f_base / Fraction(5, 2)) ** 11
    need(
        mistaken_ratio_10 < 1 and mistaken_ratio_11 > 1 and opts["D"] == 11,
        "D does not reproduce the factor-versus-percent error",
    )
    return record(
        "exact",
        f"f(t)=9·3^t; ratios at 2 and 3 are {ratio_at_2} and {ratio_at_3}; first integer={answer}",
        ["derive the exponential rule and compare ratios",
         "recover the positive base and test adjacent integers"],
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
    item["params"]["increment"] += 1
    with pytest.raises(checks.CheckFailure):
        q19(item)


def test_q19_changed_key_is_rejected():
    item = load("sat-2-m1-q19")
    item["key"] = "A"
    with pytest.raises(checks.CheckFailure):
        q19(item)


def test_q20_changed_key_is_rejected():
    item = load("sat-2-m1-q20")
    item["key"] = "A"
    with pytest.raises(checks.CheckFailure):
        q20(item)


def test_q22_changed_key_is_rejected():
    item = load("sat-2-m1-q22")
    item["key"] = "A" if item["key"] != "A" else "B"
    with pytest.raises(checks.CheckFailure):
        q22(item)


@pytest.mark.parametrize(("checker", "param"), [(q20, "overall_rate"), (q22, "multiplier")])
def test_changed_parameter_is_rejected(checker, param):
    item = load(f"sat-2-m1-{checker.__name__}")
    item["params"][param] += 1
    with pytest.raises(checks.CheckFailure):
        checker(item)
