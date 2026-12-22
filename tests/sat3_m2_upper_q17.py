"""Exact checks for SAT-3 m2-upper q17–q22."""

from fractions import Fraction

import pytest
import sat_form_checks as checks
from apcy.versioned import numeric_entry_matches
from sat_form_checks import bound, entry_checks, inputs, keyed, load, need, numeric_options, record


def q17(item):
    a, b, c, d, e, f = inputs(
        item,
        "a",
        "b",
        "c",
        "d",
        "e",
        "f",
        task="What is \\(x+y\\)?",
        bindings=[
            bound(
                "stem",
                "The system \\(<<a>>x+<<b>>y=<<c>>\\) and \\(<<d>>x<<e>>y=<<f>>\\) has solution \\((x,y)\\). What is \\(x+y\\)?",  # noqa: E501
            )
        ],
    )
    det = a * e - b * d
    x = (c * e - b * f) / det
    y = (a * f - c * d) / det
    need(a * x + b * y == c and d * x + e * y == f, "computed coordinates fail system")
    total = x + y
    need(total == (c * (e - d) + f * (a - b)) / det, "elimination sum disagrees")
    need(entry_checks(item, [total]) == [total], "entry key mismatch")
    mistakes = {
        "subtracts-coordinates": y - x,
        "adds-coordinate-magnitudes": abs(x) + abs(y),
        "negates-the-sum": -(x + y),
    }
    for d0 in item["distractors"]:
        need(Fraction(d0["value"]) == mistakes[d0["error"]], f"{d0['error']} does not reproduce")
    return record(
        "exact",
        f"Cramer: ({x},{y}), sum={total}",
        ["solve by elimination", "solve by Cramer's rule"],
        [total],
    )


def q18(item):
    a, b, c = inputs(
        item,
        "a",
        "b",
        "c",
        task="What is \\(x\\)?",
        bindings=[
            bound(
                "stem",
                "A real number \\(x\\) satisfies \\((x^2-<<a>>)^2=<<b>>\\), and \\(x><<c>>\\). What is \\(x\\)?",  # noqa: E501
            )
        ],
    )
    need(b == 16, "nested equation must have square root 4")
    roots = {Fraction(x) for x in (-3, -1, 1, 3) if (x * x - a) ** 2 == b and x > c}
    need(roots == {Fraction(3)}, f"domain-filtered roots are {roots}")
    answer = Fraction(3)
    need(entry_checks(item, [answer]) == [answer], "entry key mismatch")
    wrong = {
        "selects-inner-positive-root": Fraction(1),
        "ignores-domain-restriction": Fraction(-3),
        "adds-square-root-to-constant": Fraction(9),
    }
    for d0 in item["distractors"]:
        need(Fraction(d0["value"]) == wrong[d0["error"]], f"{d0['error']} does not reproduce")
    return record(
        "exact",
        "solve both square branches, then apply domain",
        ["square-root branches", "factor (x²−9)(x²−1)"],
        [answer],
    )


def q19(item):
    v1, n1, v2, n2, v3, n3 = inputs(
        item,
        "v1",
        "n1",
        "v2",
        "n2",
        "v3",
        "n3",
        task="What is the mean absolute deviation from the mean lifetime, in hours?",
        bindings=[
            bound("figure", "Test unit lifetimes", "title"),
            bound("figure", "Lifetime (hours)", "x_label"),
            bound("figure", "Number of units", "y_label"),
            bound("figure", "<<v1>>, <<v2>>, <<v3>>", "categories"),
            bound("figure", "Units", "series.units.label"),
            bound("figure", "<<n1>>, <<n2>>, <<n3>>", "series.units.values"),
        ],
    )
    n = n1 + n2 + n3
    need((v1, n1, v2, n2, v3, n3) == (2, 2, 5, 3, 8, 1), "q19 source data differ")
    mean = (v1 * n1 + v2 * n2 + v3 * n3) / n
    mad = (n1 * abs(v1 - mean) + n2 * abs(v2 - mean) + n3 * abs(v3 - mean)) / n
    centered = v2 + ((v1 - v2) * n1 + (v3 - v2) * n3) / n
    alt = (n1 * abs(v1 - centered) + n2 * abs(v2 - centered) + n3 * abs(v3 - centered)) / n
    need(centered == mean and mad == alt, "weighted and centered calculations disagree")
    need(item["key"] == ["5/3"], "MAD exact key changed")
    expected_entries = {
        "5/3": True,
        "1.667": True,
        "1.666": True,
        "1.66": False,
        "1.6667": False,
        "10/6": True,
    }
    for entry, expected in expected_entries.items():
        need(
            numeric_entry_matches(entry, item["key"]) is expected,
            f"repository numeric grader disagrees for {entry}",
        )
    need(
        "5/3" in item["rationale"][0]["text"]
        and "1.666 (truncated)" in item["rationale"][0]["text"]
        and "1.667 (rounded)" in item["rationale"][0]["text"],
        "rationale omits exact MAD or accepted decimal entries",
    )
    wrong = {
        "reports-mean": mean,
        "unweighted-absolute-deviations": (abs(v1 - mean) + abs(v2 - mean) + abs(v3 - mean)) / 3,
        "uses-median-for-center": (n1 * abs(v1 - v2) + n3 * abs(v3 - v2)) / n,
    }
    for d0 in item["distractors"]:
        value = wrong[d0["error"]]
        need(
            Fraction(d0["value"]) == value.quantize(Fraction(1, 10000))
            if hasattr(value, "quantize")
            else (Fraction(d0["value"]) == Fraction(str(round(float(value), 4)))),
            f"{d0['error']} does not reproduce",
        )
    need(
        [step["reads"] for step in item["calculator_path"]] == ["4.5", "1.6666666667"],
        "q19 calculator readings differ",
    )
    return record(
        "exact",
        f"mean={mean}; weighted MAD={mad}",
        ["weighted absolute deviations", "centered-frequency deviations"],
        [mad],
    )


def q20(item):
    e, k = inputs(
        item,
        "e",
        "k",
        task="What is the measure, in degrees, of the interior angle at Q?",
        bindings=[
            bound(
                "stem",
                "In triangle \\(PQR\\), the interior angle at \\(Q\\) is <<k>> degrees greater than the interior angle at \\(P\\). The exterior angle at \\(R\\) measures \\(<<e>>\\) degrees. What is the measure, in degrees, of the interior angle at Q?",  # noqa: E501
            )
        ],
    )
    p = (e - k) / 2
    q = p + k
    r = 180 - e
    need(p + q == e and p + q + r == 180, "angle relations fail")
    need((p, q, r) == (Fraction(52), Fraction(80), Fraction(48)), "angle solution changed")
    opts = numeric_options(item)
    keyed(item, [letter for letter, value in opts.items() if value == q])
    wrong = {
        "adds-full-difference-after-halving": e / 2 + k,
        "subtracts-half-difference-from-exterior": e - k / 2,
        "reports-exterior-angle": e,
    }
    for d0 in item["distractors"]:
        need(opts[d0["option"]] == wrong[d0["error"]], f"{d0['error']} does not reproduce")
    return record(
        "exact",
        f"remote angles {p},{q}; linear pair gives R={r}",
        ["exterior angle theorem and difference", "triangle angle sum after linear pair"],
    )


def q21(item):
    a, b, c, d, e, f, g, h, j, k, m = inputs(
        item,
        "a",
        "b",
        "c",
        "d",
        "e",
        "f",
        "g",
        "h",
        "j",
        "k",
        "m",
        task="What is the value of \\(4x+9\\)?",
        bindings=[
            bound(
                "stem",
                "Solve the equation \\(<<a>>(<<b>>x-<<c>>)+<<d>>(x+<<e>>)=<<f>>(<<g>>x+<<h>>)+<<j>>\\). What is the value of \\(<<k>>x+<<m>>\\)?",  # noqa: E501
            )
        ],
    )
    coeff = a * b + d - f * g
    rhs = f * h + j + a * c - d * e
    x = rhs / coeff
    need(a * (b * x - c) + d * (x + e) == f * (g * x + h) + j, "solution fails original equation")
    answer = k * x + m
    need(answer == ((k * rhs) + m * coeff) / coeff, "direct expression computation disagrees")
    opts = numeric_options(item)
    keyed(item, [L for L, v in opts.items() if v == answer])
    wrong = {
        "constant-transfer-sign": k * Fraction(-1, 4) + m,
        "misreads-expression-constant": k * x + 2,
        "final-addition-error": k * x + 8,
    }
    for d0 in item["distractors"]:
        need(opts[d0["option"]] == wrong[d0["error"]], f"{d0['error']} does not reproduce")
    return record(
        "exact", f"x={x}; target={answer}", ["expand and solve", "substitute solution into target"]
    )


def q22(item):
    p, a, m, b = inputs(
        item,
        "p",
        "a",
        "m",
        "b",
        task="What is the y-coordinate of the intersection with the smaller x-coordinate?",
        bindings=[
            bound(
                "stem",
                "The graphs of \\(y=(x-<<p>>)(x-<<p>>)+<<a>>\\) and \\(y=−<<m>>x+<<b>>\\) intersect at multiple points. Use a graphing tool to identify the intersections. What is the y-coordinate of the intersection with the smaller x-coordinate?",  # noqa: E501
            ),
            bound("path", "(x-<<p>>)^2+<<a>>"),
            bound("path", "-<<m>>*x+<<b>>"),
        ],
    )
    # Equality polynomial and direct graph evaluations at both intersections.
    need((p, a, m, b) == (1, 5, 5, 16), "q22 function parameters differ")
    roots = (Fraction(-5), Fraction(2))
    need(
        (roots[0] - p) ** 2 + a == -m * roots[0] + b
        and (roots[1] - p) ** 2 + a == -m * roots[1] + b,
        "intersection coordinates fail functions",
    )
    need(
        (p * p + a - b) == -10 and (-2 * p + m) == 3 and roots[0] + roots[1] == -3,
        "quadratic coefficients disagree",
    )
    answer = -m * roots[0] + b
    need(answer == 41 and -m * roots[1] + b == 6, "intersection ordinates differ")
    opts = numeric_options(item)
    keyed(item, [L for L, v in opts.items() if v == answer])
    wrong = {
        "reports-left-x-coordinate": roots[0],
        "uses-parabola-vertex": a,
        "reports-right-intersection-y": -m * roots[1] + b,
    }
    for d0 in item["distractors"]:
        need(opts[d0["option"]] == wrong[d0["error"]], f"{d0['error']} does not reproduce")
    path = item["calculator_path"]
    need(
        [step["expr"] for step in path] == ["(x-1)^2+5", "-5*x+16"]
        and "x=[−7,3]" in path[1]["reads"]
        and "y=[0,45]" in path[1]["reads"]
        and "(−5,41) and (2,6)" in path[1]["reads"],
        "graphing path or readings differ",
    )
    return record(
        "exact",
        "equal-function roots −5 and 2; substitute at left intersection",
        [
            "factor equality quadratic and substitute",
            "read intersections on both plotted functions",
        ],
    )


def records():
    return {
        f"sat-3-m2-upper-q{i:02}": fn(load(f"sat-3-m2-upper-q{i:02}"))
        for i, fn in zip(range(17, 23), (q17, q18, q19, q20, q21, q22), strict=True)
    }


def test_real_items_pass():
    assert len(records()) == 6


def test_changed_key_fails():
    item = load("sat-3-m2-upper-q17")
    item["key"] = ["5"]
    with pytest.raises(checks.CheckFailure):
        q17(item)


def test_changed_param_fails():
    item = load("sat-3-m2-upper-q17")
    item["params"]["a"] += 1
    with pytest.raises(checks.CheckFailure):
        q17(item)


@pytest.mark.parametrize(
    ("item_id", "fn"), [("sat-3-m2-upper-q20", q20), ("sat-3-m2-upper-q22", q22)]
)
def test_changed_assigned_keys_fail(item_id, fn):
    item = load(item_id)
    item["key"] = "D" if item_id.endswith("q20") else "A"
    with pytest.raises(checks.CheckFailure):
        fn(item)


@pytest.mark.parametrize(
    ("item_id", "fn", "param"),
    [("sat-3-m2-upper-q20", q20, "e"), ("sat-3-m2-upper-q22", q22, "b")],
)
def test_changed_assigned_params_fail(item_id, fn, param):
    item = load(item_id)
    item["params"][param] += 1
    with pytest.raises(checks.CheckFailure):
        fn(item)
