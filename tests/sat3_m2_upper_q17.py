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
                "Let \\(u=x^<<e>>-<<a>>\\). A real number \\(x\\) satisfies \\(u^2=<<b>>\\), "
                "\\(x><<c>>\\), and \\(x+u>0\\). What is \\(x\\)?",
            )
        ],
    )
    need((a, b, c, item["params"].get("e")) == (5, 16, 0, 2), "q18 parameters differ")
    roots = {
        Fraction(x): Fraction(x * x - a)
        for x in (-3, -1, 1, 3)
        if (x * x - a) ** 2 == b and x > c and x + (x * x - a) > 0
    }
    need(roots == {Fraction(3): Fraction(4)}, f"independently constrained roots are {roots}")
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
        "solve both square branches, then apply both independent constraints",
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
        task=(
            "One unit in the 2-hour group was later found to have been measured incorrectly. "
            "After correcting that unit's lifetime, the mean lifetime of all the units is 5 "
            "hours. What is the mean absolute deviation from the mean lifetime after the "
            "correction, in hours?"
        ),
        bindings=[
            bound(
                "stem",
                "One unit in the 2-hour group was later found to have been measured incorrectly. "
                "After correcting that unit's lifetime, the mean lifetime of all the units is "
                "5 hours. What is the mean absolute deviation from the "
                "mean lifetime after the correction, in hours?",
            ),
            bound("figure", "Test unit lifetimes", "title"),
            bound("figure", "Lifetime (hours)", "x_label"),
            bound("figure", "Number of units", "y_label"),
            bound("figure", "<<v1>>, <<v2>>, <<v3>>", "categories"),
            bound("figure", "Units", "series.units.label"),
            bound("figure", "<<n1>>, <<n2>>, <<n3>>", "series.units.values"),
        ],
    )
    n = n1 + n2 + n3
    target = Fraction(5)
    need((v1, n1, v2, n2, v3, n3) == (2, 2, 5, 3, 8, 1), "q19 source data differ")
    original_mean = (v1 * n1 + v2 * n2 + v3 * n3) / n
    corrected_lifetime = v1 + (target * n - (v1 * n1 + v2 * n2 + v3 * n3))
    corrected_counts = (n1 - 1, n2 + 1, n3)
    mean = (
        v1 * corrected_counts[0]
        + corrected_lifetime * corrected_counts[1]
        + v3 * corrected_counts[2]
    ) / n
    mad = (
        corrected_counts[0] * abs(v1 - mean)
        + corrected_counts[1] * abs(corrected_lifetime - mean)
        + corrected_counts[2] * abs(v3 - mean)
    ) / n
    centered = v2 + (
        (v1 - v2) * corrected_counts[0] + (v3 - v2) * corrected_counts[2]
    ) / n
    alt = (
        corrected_counts[0] * abs(v1 - centered)
        + corrected_counts[1] * abs(v2 - centered)
        + corrected_counts[2] * abs(v3 - centered)
    ) / n
    need(original_mean == Fraction(9, 2), "original weighted mean differs")
    need(corrected_lifetime == 5 and corrected_counts == (1, 4, 1), "correction inference differs")
    need(
        centered == mean == target and mad == alt == 1,
        "weighted and centered calculations disagree",
    )
    need(item["key"] == ["1"], "MAD exact key changed")
    expected_entries = {
        "1": True,
        "1.0": True,
        "1/1": True,
        "0.99": False,
        "1.01": False,
        "5": False,
    }
    for entry, expected in expected_entries.items():
        need(
            numeric_entry_matches(entry, item["key"]) is expected,
            f"entry acceptance differs for {entry}",
        )
    wrong = {
        "reports-mean": mean,
        "unweighted-absolute-deviations": (abs(v1 - mean) + abs(v2 - mean) + abs(v3 - mean)) / 3,
        "uses-original-frequency": (
            n1 * abs(v1 - mean) + n2 * abs(v2 - mean) + n3 * abs(v3 - mean)
        ) / n,
    }
    need({d["error"] for d in item["distractors"]} == set(wrong), "wrong-answer routes differ")
    for d0 in item["distractors"]:
        need(
            Fraction(d0["value"]) == Fraction(str(round(float(wrong[d0["error"]]), 3))),
            f"{d0['error']} does not reproduce",
        )
    need(
        [step["reads"] for step in item["calculator_path"]] == ["4.5", "5", "1"],
        "q19 calculator readings differ",
    )
    return record(
        "exact",
        f"original weighted mean={original_mean}; corrected lifetime={corrected_lifetime}; "
        f"corrected frequencies={corrected_counts}; weighted MAD={mad}",
        ["infer the replacement from the target total", "weighted absolute deviations"],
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
    p, a, m, b, t = inputs(
        item,
        "p",
        "a",
        "m",
        "b",
        "t",
        task=(
            "To the nearest hundredth, how much greater is the y-coordinate of the left "
            "intersection with the shifted line?"
        ),
        bindings=[
            bound(
                "stem",
                "The graphs of \\(y=(x-<<p>>)^2+<<a>>\\) and \\(y=−<<m>>x+<<b>>\\) "
                "intersect at two points. A third graph is the line shifted up <<t>> "
                "units, \\(y=−<<m>>x+<<b>>+<<t>>\\).",
            ),
            bound(
                "stem",
                "Use a graphing tool to find the left intersection for each line. To the "
                "nearest hundredth, how much greater is the y-coordinate of the left "
                "intersection with the shifted line?",
            ),
            bound("path", "(x-<<p>>)^2+<<a>>"),
            bound("path", "-<<m>>*x+<<b>>"),
            bound("path", "-<<m>>*x+<<b>>+<<t>>"),
        ],
    )
    need((p, a, m, b, t) == (1, 5, 5, 16, 2), "q22 parameters differ")
    # Equality yields x²+3x−10=0 and x²+3x−12=0.
    left0, right0 = Fraction(-5), Fraction(2)
    # Rational bounding verifies ordering and one-decimal rounding without relying on a solver.
    root57 = 57**0.5
    left1f, right1f = (-3 - root57) / 2, (-3 + root57) / 2
    y0 = -m * left0 + b
    y1 = -m * left1f + b + t
    right_y0, right_y1 = -m * right0 + b, -m * right1f + b + t
    increase = y1 - y0
    need(round(increase, 2) == 3.37 and y0 == 41, "left ordinate increase differs")
    need(round(abs(left1f - float(left0)), 2) == 0.27, "left x-change differs")
    need(round(right_y1 - right_y0, 2) == 0.63, "right y-change differs")
    opts = numeric_options(item)
    keyed(item, [letter for letter, value in opts.items() if value == Fraction(337, 100)])
    wrong = {
        "reports-left-x-change": abs(left1f - float(left0)),
        "compares-right-intersections": right_y1 - right_y0,
        "reports-line-translation": t,
    }
    for d0 in item["distractors"]:
        need(
            opts[d0["option"]] == Fraction(str(round(wrong[d0["error"]], 2))),
            f"{d0['error']} does not reproduce",
        )
    path = item["calculator_path"]
    need(
        len(path) == 3 and [s["expr"] for s in path] == ["(x-1)^2+5", "-5*x+16", "-5*x+16+2"],
        "q22 plots differ",
    )
    need(
        "(−5,41)" in path[1]["reads"]
        and "(−5.274917,44.374586)" in path[2]["reads"]
        and "(2.274917,6.625414)" in path[2]["reads"]
        and "3.374586" in path[2]["reads"]
        and "3.37" in path[2]["reads"],
        "q22 plot readings differ",
    )
    return record(
        "exact",
        f"Left y={y0}, shifted x={left1f:.9f}, y={y1:.9f}; "
        f"Change in y: L={increase:.9f}, R={right_y1 - right_y0:.9f}",
        ["solve both equality quadratics", "compare left graph intersections"],
        None,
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


@pytest.mark.parametrize("field", ["key", "params"])
def test_q19_mutations_fail(field):
    item = load("sat-3-m2-upper-q19")
    if field == "key":
        item["key"] = ["3/2"]
    else:
        item["params"]["n1"] += 1
    with pytest.raises(checks.CheckFailure):
        q19(item)
