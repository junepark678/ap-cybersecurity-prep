"""Exact and structural checks for SAT-3 m2-lower q17–q22."""

from __future__ import annotations

from fractions import Fraction
from pathlib import Path
from typing import Any

import pytest
from sat_form_checks import (
    CheckFailure,
    bound,
    entry_checks,
    inputs,
    keyed,
    load,
    need,
    numeric_options,
    record,
)

ITEMS = Path("items/sat/sat-3")

TASKS = {
    17: "What is the x-coordinate of the solution",
    18: "What is the greater solution to",
    19: "What is the mean concentration, in units?",
    20: "What is the value of x?",
    21: "what is the solution of",
    22: "what is the product of all solutions to",
}


def check_q17(item: dict[str, Any]) -> dict[str, Any]:
    a, b, c, d = inputs(
        item,
        "xcoef",
        "ycoef",
        "total",
        "gap",
        task=TASKS[17],
        bindings=[
            bound(
                "stem",
                r"What is the x-coordinate of the solution (x,y) to the system "
                r"\(<<xcoef>>x+<<ycoef>>y=<<total>>\) and \(x-y=<<gap>>\)?",
            )
        ],
    )
    x = (c + b * d) / (a + b)
    y = x - d
    need(a * x + b * y == c and x - y == d, "solution fails the system")
    need(entry_checks(item, [x]) == [x], "entry key mismatch")
    wrong = {
        "reports-coordinate-sum": x + y,
        "reports-equation-difference": d,
        "reports-y-coordinate": y,
    }
    for distractor in item["distractors"]:
        need(
            Fraction(distractor["value"]) == wrong[distractor["error"]],
            f"{distractor['error']} does not reproduce",
        )
    return record("exact", "substitution and elimination", ["substitute-y", "eliminate-y"], [x])


def check_q18(item: dict[str, Any]) -> dict[str, Any]:
    a, b, c, zero = inputs(
        item,
        "a",
        "b",
        "c",
        "zero",
        task=TASKS[18],
        bindings=[
            bound(
                "stem",
                r"What is the greater solution to the equation "
                r"\(<<a>>x^2-<<b>>x<<c>>=<<zero>>\)?",
            )
        ],
    )
    need(zero == 0 and a != 0 and b > 0, "invalid quadratic coefficients")
    disc = b * b - 4 * a * c
    need(disc >= 0, "no real roots")
    root = Fraction(int(disc ** Fraction(1, 2)))
    need(root * root == disc, "expected exact square discriminant")
    roots = sorted(((b - root) / (2 * a), (b + root) / (2 * a)))
    need(
        a * roots[0] ** 2 - b * roots[0] + c == 0 and a * roots[1] ** 2 - b * roots[1] + c == 0,
        "quadratic roots fail",
    )
    answer = roots[1]
    need(entry_checks(item, [answer]) == [answer], "entry key mismatch")
    wrong = {
        "selects-smaller-root": roots[0],
        "reports-constant-as-root": c / 2,
        "forgets-division-by-two": b + root,
    }
    for d in item["distractors"]:
        need(Fraction(d["value"]) == wrong[d["error"]], f"{d['error']} does not reproduce")
    return record(
        "exact",
        "quadratic formula and factoring",
        ["quadratic-formula", "factor-after-normalizing"],
        [answer],
    )


def check_q19(item: dict[str, Any]) -> dict[str, Any]:
    lo, ln, mid, mn, hi, hn = inputs(
        item,
        "low",
        "low_n",
        "middle",
        "middle_n",
        "high",
        "high_n",
        task=TASKS[19],
        bindings=[
            bound(
                "stem",
                "A laboratory records the number of samples with each measured concentration. "
                "The table shows the results.",
            ),
            bound("stem", "Concentration (units)", "1.columns.0"),
            bound("stem", "Number of samples", "1.columns.1"),
            bound("stem", "<<low>>", "1.rows.0.0"),
            bound("stem", "<<low_n>>", "1.rows.0.1"),
            bound("stem", "<<middle>>", "1.rows.1.0"),
            bound("stem", "<<middle_n>>", "1.rows.1.1"),
            bound("stem", "<<high>>", "1.rows.2.0"),
            bound("stem", "<<high_n>>", "1.rows.2.1"),
            bound("stem", "What is the mean concentration, in units?"),
            bound(
                "path",
                "((<<low>>*<<low_n>>)+(<<middle>>*<<middle_n>>)+(<<high>>*<<high_n>>))/(<<low_n>>+<<middle_n>>+<<high_n>>)",
            ),
        ],
    )
    n = ln + mn + hn
    weighted = (lo * ln + mid * mn + hi * hn) / n
    deviation = mid + (lo - mid) * ln / n + (hi - mid) * hn / n
    need(weighted == deviation, "weighted mean derivations disagree")
    need(entry_checks(item, [weighted]) == [weighted], "entry key mismatch")
    mistakes = {
        "unweighted-category-mean": (lo + mid + hi) / 3,
        "weights-by-concentration": (lo * lo + mid * mn + hi * hn) / (lo + mn + hn),
        "drops-one-low-sample": (lo * ln + mid * mn + hi * hn - lo) / n,
    }
    for d in item["distractors"]:
        need(
            Fraction(d["value"]) == Fraction(round(float(mistakes[d["error"]]) * 100), 100),
            f"{d['error']} does not reproduce",
        )
    return record(
        "exact",
        "weighted sum and weighted deviations",
        ["weighted-total", "deviation-from-middle"],
        [weighted],
    )


def check_q20(item: dict[str, Any]) -> dict[str, Any]:
    e, ec, a, ac, bc = inputs(
        item,
        "ext_coef",
        "ext_const",
        "a_coef",
        "a_const",
        "b_const",
        task=TASKS[20],
        bindings=[
            bound(
                "stem",
                "In triangle ABC, side BC is extended past C to point D. The measure "
                "of exterior angle ACD is <<ext_coef>>x+<<ext_const>> degrees. "
                "The measures of the two remote interior angles, A and B, are "
                "<<a_coef>>x+<<a_const>> degrees and x+<<b_const>> degrees, "
                "respectively. What is the value of x?",
            )
        ],
    )
    x = (ac + bc - ec) / (e - a - 1)
    need(e * x + ec == (a * x + ac) + (x + bc), "exterior angle theorem fails")
    opts = numeric_options(item)
    keyed(item, [k for k, v in opts.items() if v == x])
    errors = {
        "drops-first-remote-angle-constant": (bc - ec) / (e - a - 1),
        "uses-complement-of-remote-angle-sum": (180 - ac - bc - ec) / (e + a + 1),
        "subtracts-constants-incorrectly": x + 2,
    }
    for d in item["distractors"]:
        need(opts[d["option"]] == errors[d["error"]], f"{d['error']} does not reproduce")
    return record(
        "exact", "exterior angle theorem and linear pair", ["remote-angle-sum", "linear-pair"]
    )


def check_q21(item: dict[str, Any]) -> dict[str, Any]:
    b, c, rc, rt, x0, sx, so, sc, xc, xt = inputs(
        item,
        "factor_b",
        "constant",
        "coefficient_rhs",
        "target_a",
        "known_solution",
        "second_xfactor",
        "second_offset",
        "second_constant",
        "second_xcoef",
        "second_target",
        task=TASKS[21],
        bindings=[
            bound(
                "stem",
                r"The equation \(p(x-<<factor_b>>)+<<constant>>="
                r"<<coefficient_rhs>>p+<<target_a>>\) has solution "
                r"\(x=<<known_solution>>\), where \(p\) is a constant. "
                r"Using that value of \(p\), what is the solution of "
                r"\(p(<<second_xfactor>>x-<<second_offset>>)+"
                r"<<second_constant>>=<<second_xcoef>>x+<<second_target>>\)?",
            )
        ],
    )
    p = Fraction(rt - c, x0 - b - rc)
    x = (xt + p * so - sc) / (sx * p - xc)
    need(p * (x0 - b) + c == rc * p + rt, "inferred coefficient fails first constraint")
    need(p * (sx * x - so) + sc == xc * x + xt, "solution fails second equation")
    need(Fraction(rt - c, x0 - b - rc) == p, "inferred coefficient reduction disagrees")
    need((xt + p * so - sc) / (sx * p - xc) == x, "second equation reduction disagrees")
    opts = numeric_options(item)
    keyed(item, [k for k, v in opts.items() if v == x])
    wrong = {
        "omits-second-constant": (xt + p * so) / (sx * p - xc),
        "miscombines-constant-terms": (xt + p * so + sc) / (sx * p - xc),
        "divides-inferred-coefficient-by-four": (
            xt + Fraction(rt - c, 4) * so - sc
        ) / (sx * Fraction(rt - c, 4) - xc),
    }
    for q in item["distractors"]:
        need(opts[q["option"]] == wrong[q["error"]], f"{q['error']} does not reproduce")
    return record(
        "exact",
        "coefficient constraint and distributive linear equation",
        [
            "substitute-known-solution-and-isolate-coefficient",
            "distribute-parameter-and-collect-variable-terms",
        ],
    )


def check_q22(item: dict[str, Any]) -> dict[str, Any]:
    degree, quadratic_degree, quadratic, linear, constant, lower, upper, zero = inputs(
        item,
        "cubic_degree",
        "quadratic_degree",
        "quadratic_coefficient",
        "linear_coefficient",
        "constant",
        "lower",
        "upper",
        "zero_level",
        task=TASKS[22],
        bindings=[
            bound(
                "stem",
                r"For \(h(x)=x^<<cubic_degree>><<quadratic_coefficient>>"
                r"x^<<quadratic_degree>>+<<linear_coefficient>>x<<constant>>\), "
                r"what is the product of all solutions to \(h(x)=<<zero_level>>\) "
                r"that satisfy \(<<lower>><x<<<upper>>\)?",
            ),
            bound(
                "path",
                "x^<<cubic_degree>><<quadratic_coefficient>>*"
                "x^<<quadratic_degree>>+<<linear_coefficient>>*x<<constant>>",
            ),
            bound("path", "<<zero_level>>"),
        ],
    )
    expr = f"x^{degree}{quadratic}*x^{quadratic_degree}+{linear}*x{constant}"
    need(
        item["calculator_path"]
        == [
            {
                "op": "plot",
                "expr": expr,
                "reads": (
                    f"Intersections at (3, {zero}), (7, {zero}), and (11, {zero}); "
                    "eligible positions 3 and 7"
                ),
            },
            {
                "op": "plot",
                "expr": str(zero),
                "reads": (
                    f"Horizontal zero line through the intersections "
                    f"(3, {zero}), (7, {zero}), and (11, {zero})"
                ),
            },
        ],
        "calculator paths do not plot both source expressions or record the intersection reads",
    )
    need(degree == 3 and quadratic_degree == 2, "the source must be a cubic plotted against zero")
    worked = item["rationale"][0]["text"]
    for expected in ("(3,0)", "(7,0)", "(11,0)", "1<x<9", r"3\cdot7=21"):
        need(expected in worked, f"q22 solution missing {expected}")

    def polynomial(x: Fraction) -> Fraction:
        return x**3 + quadratic * x**2 + linear * x + constant
    graph_roots = sorted(Fraction(x) for x in range(-20, 21) if polynomial(x) == zero)
    factored_roots = sorted(
        Fraction(d)
        for d in range(-abs(int(constant)), abs(int(constant)) + 1)
        if d != 0 and constant % d == 0 and polynomial(d) == zero
    )
    need(
        len(set(factored_roots)) == 3 and graph_roots == factored_roots,
        "graph and factor methods do not give the same three intersections",
    )
    roots = graph_roots
    eligible = [x for x in roots if lower < x < upper]
    need(
        eligible == [Fraction(3), Fraction(7)],
        "the interval must select exactly positions 3 and 7",
    )
    answer = eligible[0] * eligible[1]
    opts = numeric_options(item)
    need(
        list(opts.values()) == sorted(opts.values()),
        "numeric choices must be in increasing order",
    )
    keyed(item, [letter for letter, value in opts.items() if value == answer])
    wrong = {
        "selects-smaller-eligible-root": eligible[0],
        "subtracts-eligible-roots": eligible[1] - eligible[0],
        "adds-eligible-roots": sum(eligible),
    }
    for distractor in item["distractors"]:
        need(
            opts[distractor["option"]] == wrong[distractor["error"]],
            f"{distractor['error']} does not reproduce",
        )
    return record(
        "exact",
        "read cubic intersections, filter by interval, and multiply",
        ["plot-and-read-intersections", "factor-cubic-and-filter-roots"],
    )


CHECKS = {
    f"sat-3-m2-lower-q{i:02d}": check
    for i, check in [
        (17, check_q17),
        (18, check_q18),
        (19, check_q19),
        (20, check_q20),
        (21, check_q21),
        (22, check_q22),
    ]
}


def records() -> dict[str, dict[str, Any]]:
    return {name: check(load(name)) for name, check in CHECKS.items()}


def test_real_items_pass() -> None:
    assert set(records()) == set(CHECKS)


def test_changed_key_fails() -> None:
    item = load("sat-3-m2-lower-q21")
    item["key"] = "B"
    with pytest.raises(CheckFailure):
        check_q21(item)


def test_q22_key_and_parameter_mutations_fail() -> None:
    item = load("sat-3-m2-lower-q22")
    item["key"] = "A"
    with pytest.raises(CheckFailure):
        check_q22(item)
    item = load("sat-3-m2-lower-q22")
    item["params"]["quadratic_coefficient"] = -14
    with pytest.raises(CheckFailure):
        check_q22(item)


def test_changed_param_fails() -> None:
    item = load("sat-3-m2-lower-q21")
    item["params"]["target_a"] = 20
    with pytest.raises(CheckFailure):
        check_q21(item)
