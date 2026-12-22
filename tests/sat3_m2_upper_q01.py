"""Independent mathematical checks for SAT-3 m2-upper q01–q05."""

from __future__ import annotations

from fractions import Fraction
from math import isqrt
from pathlib import Path
from typing import Any

import pytest
from apcy import sat_figures
from apcy.yamlio import load_yaml
from sat_form_checks import CheckFailure, bound, inputs, keyed, load, need, numeric_options, record

ITEMS = Path("items/sat/sat-3")


def check_q01(i: dict[str, Any]) -> dict[str, Any]:
    m, b = inputs(
        i,
        "m",
        "b",
        task=r"What is the positive \(x\)-coordinate of an intersection?",
        bindings=[
            bound(
                "stem",
                r"The graphs of \(y=x^2\) and \(y=<<m>>x+<<b>>\) intersect at two points. "
                r"What is the positive \(x\)-coordinate of an intersection?",
            )
        ],
    )
    need((m, b) == (2, 3), "nonlinear system parameters differ")
    # Solve x²=mx+b by factoring and by the quadratic formula.
    disc = m * m + 4 * b
    root_disc = isqrt(int(disc))
    roots = (Fraction(m - root_disc, 2), Fraction(m + root_disc, 2))
    need(disc == root_disc * root_disc and roots == (-1, 3), "intersection inputs differ")
    need((roots[0] + roots[1] == m) and roots[0] * roots[1] == -b, "factored roots differ")
    outputs = (roots[0] ** 2, m * roots[1] + b)
    need(outputs == (1, 9), "intersection outputs differ")
    opts = numeric_options(i)
    need(
        opts == {"A": Fraction(-1), "B": Fraction(3), "C": Fraction(5), "D": Fraction(9)},
        "options differ",
    )
    keyed(i, [k for k, v in opts.items() if v == roots[1]])
    need(
        (roots[0], roots[1] + b - 1, outputs[1]) == (opts["A"], opts["C"], opts["D"]),
        "wrong answers differ",
    )
    need(
        ("x^2", "2*x+3") == tuple(x["expr"] for x in i["calculator_path"][:2]),
        "calculator plots differ",
    )
    return record(
        "exact", "quadratic-line intersection", ["factored system", "quadratic formula"], [roots[1]]
    )


def check_q02(i: dict[str, Any]) -> dict[str, Any]:
    y, a, b, total = inputs(
        i,
        "y",
        "a",
        "b",
        "total",
        task=r"What is \(x\)?",
        bindings=[
            bound(
                "stem",
                r"A value \(x\) and the known value \(y=<<y>>\) satisfy "
                r"\(<<a>>x+<<b>>y=<<total>>\). What is \(x\)?",
            )
        ],
    )
    remainder = Fraction(total - b * y, a)
    x = remainder
    need((y, a, b, total, x) == (2, 5, 3, 51, 9), "substitution result differs")
    need(a * x + b * y == total and (total - b * y) == 45, "equation check differs")
    opts = numeric_options(i)
    need(
        opts == {"A": Fraction(-9), "B": Fraction(2), "C": Fraction(5), "D": Fraction(9)},
        "options differ",
    )
    keyed(i, [k for k, v in opts.items() if v == x])
    need(
        (Fraction((b * y - total) / a), Fraction(y), Fraction(a), x)
        == (opts["A"], opts["B"], opts["C"], opts["D"]),
        "wrong answers differ",
    )
    return record(
        "exact", "substitution and isolation", ["substitution", "equation verification"], [x]
    )


def check_q03(i: dict[str, Any]) -> dict[str, Any]:
    hyp, num, den = inputs(
        i,
        "hyp",
        "num",
        "den",
        task="what is the length, in units, of the side opposite angle \\(A\\)?",
        bindings=[
            bound(
                "stem",
                r"In the figure, triangle \(ABC\) is right at \(C\), and its hypotenuse is "
                r"<<hyp>> units. If \(\sin A=<<num>>/<<den>>\), what is the length, "
                r"in units, of the side opposite angle \(A\)?",
            ),
            bound("figure", "Right triangle ABC", "title"),
            bound("figure", "<<hyp>>", "segments.ab.label"),
        ],
    )
    spec = load_yaml(ITEMS / i["figure"]["spec"])
    svg = (ITEMS / i["figure"]["svg"]).read_text(encoding="utf-8")
    need(sat_figures.check_svg(spec, svg) == [], "SVG differs from figure specification")
    pts = {p["id"]: (Fraction(p["x"]), Fraction(p["y"])) for p in spec["points"]}
    ab2 = sum((pts["B"][j] - pts["A"][j]) ** 2 for j in (0, 1))
    ac2 = sum((pts["C"][j] - pts["A"][j]) ** 2 for j in (0, 1))
    bc2 = sum((pts["B"][j] - pts["C"][j]) ** 2 for j in (0, 1))
    need((ab2, ac2, bc2) == (100, 36, 64) and ac2 + bc2 == ab2, "graphic is not 6-8-10")
    opposite = Fraction(hyp * num, den)
    need((hyp, num, den, opposite) == (10, 4, 5, 8), "sine calculation differs")
    need(
        Fraction(2) == hyp / den and Fraction(14) == hyp + num and Fraction(5) == den,
        "wrong answers differ",
    )
    opts = numeric_options(i)
    need(
        opts == {"A": Fraction(2), "B": Fraction(5), "C": Fraction(8), "D": Fraction(14)},
        "options differ",
    )
    keyed(i, [k for k, v in opts.items() if v == opposite])
    return record(
        "exact",
        "sine ratio and source triangle",
        ["ratio scaling", "Pythagorean sides"],
        [opposite],
    )


def check_q04(item: dict[str, Any]) -> dict[str, Any]:
    diff, a, b = inputs(
        item,
        "diff",
        "moe_a",
        "moe_b",
        task="What is the lower endpoint?",
        bindings=[
            bound(
                "stem",
                "A study estimates a difference of <<diff>> percentage points between two groups. "
                "The margins of error are <<moe_a>> and <<moe_b>> percentage points.",
            ),
            bound("path", "sqrt(<<moe_a>>^2+<<moe_b>>^2)"),
            bound("path", "<<diff>>-sqrt(<<moe_a>>^2+<<moe_b>>^2)"),
        ],
    )
    margin = isqrt(int(a * a + b * b))
    need(margin * margin == a * a + b * b and margin == 13, "combined margin is not exact")
    answer = diff - margin
    need(
        answer == 17 and (diff - margin) < diff < (diff + margin), "lower endpoint is inconsistent"
    )
    options = numeric_options(item)
    keyed(item, [k for k, value in options.items() if value == answer])
    wrong = {
        "subtracts-larger-margin": diff - max(a, b),
        "subtracts-smaller-margin": diff - min(a, b),
        "reports-estimate": diff,
    }
    for d in item["distractors"]:
        need(options[d["option"]] == wrong[d["error"]], f"{d['error']} does not reproduce")
    path = item["calculator_path"]
    need(
        path[0]["expr"] == f"sqrt({int(a)}^2+{int(b)}^2)"
        and path[1]["expr"] == f"{int(diff)}-sqrt({int(a)}^2+{int(b)}^2)",
        "calculator path disagrees with parameters",
    )
    return record(
        "exact",
        "Pythagorean combination of margins, then subtract from estimate",
        ["square root of sum of squares", "5-12-13 right triangle"],
    )


def check_q05(item: dict[str, Any]) -> dict[str, Any]:
    n, power = inputs(
        item,
        "n",
        "power",
        task="Which expression is equivalent?",
        bindings=[
            bound(
                "stem",
                r"A designer uses the expression \((x+<<n>>)^<<power>>-(x-<<n>>)^<<power>>\) "
                r"for the difference between two squared measurements. "
                r"Which expression is equivalent?",
            )
        ],
    )
    need(power == 2, "the expression must be squared")
    coefficient = 4 * n
    need(coefficient == 20, "frozen expression changed")
    # Expansion: (x+n)^2-(x-n)^2; difference of squares gives the same result.
    options = item["options"]
    keyed(
        item,
        [
            letter
            for letter, value in options.items()
            if value.replace(" ", "") == f"{coefficient}x"
        ],
    )
    wrong = {"misses-doubled-cross-term": 2 * n, "reverses-subtraction-order": -coefficient}
    for d in item["distractors"]:
        text = options[d["option"]].replace(" ", "")
        if d["error"] == "adds-subtracted-terms":
            need(text == f"2x^2+{2 * n * n}", "adds-subtracted-terms does not reproduce")
        else:
            need(text == f"{wrong[d['error']]}x", f"{d['error']} does not reproduce")
    return record(
        "exact",
        "expand both squares and use difference of squares",
        ["binomial expansion", "(u-v)(u+v) factorization"],
    )


CHECKS = {
    "sat-3-m2-upper-q01": check_q01,
    "sat-3-m2-upper-q02": check_q02,
    "sat-3-m2-upper-q03": check_q03,
    "sat-3-m2-upper-q04": check_q04,
    "sat-3-m2-upper-q05": check_q05,
}


def records() -> dict[str, dict[str, Any]]:
    return {item_id: check(load(item_id)) for item_id, check in CHECKS.items()}


def test_real_items_pass() -> None:
    assert set(records()) == set(CHECKS)


@pytest.mark.parametrize("item_id", sorted(CHECKS))
def test_changed_key_fails(item_id: str) -> None:
    item = load(item_id)
    item["key"] = "A" if item["key"] != "A" else "B"
    with pytest.raises(CheckFailure):
        CHECKS[item_id](item)


@pytest.mark.parametrize("item_id", sorted(CHECKS))
def test_changed_param_fails(item_id: str) -> None:
    item = load(item_id)
    item["params"][next(iter(item["params"]))] += 1
    with pytest.raises(CheckFailure):
        CHECKS[item_id](item)
