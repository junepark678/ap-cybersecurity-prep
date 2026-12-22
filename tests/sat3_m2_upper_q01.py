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


def check_q01(item: dict[str, Any]) -> dict[str, Any]:
    m, b, n, c = inputs(
        item,
        "m",
        "b",
        "n",
        "c",
        task="What is the \\(y\\)-coordinate of that point?",
        bindings=[
            bound(
                "stem",
                r"The graphs of \(y=<<m>>x+<<b>>\) and \(y=<<n>>x+<<c>>\) intersect at one point. "
                r"What is the \(y\)-coordinate of that point?",
            )
        ],
    )
    need(m != n, "the lines must have a unique intersection")
    x = (c - b) / (m - n)
    y = m * x + b
    need(y == n * x + c, "line evaluations disagree at intersection")
    need(x == 2 and y == 5, "frozen intersection changed")
    options = numeric_options(item)
    keyed(item, [k for k, value in options.items() if value == y])
    wrong = {
        "subtracts-intercepts": Fraction(1),
        "adds-intercepts": b + c + (m + n),
        "doubles-y-and-adds-x": 2 * y + x,
    }
    for d in item["distractors"]:
        need(
            options[d["option"]] == wrong[d["error"]], f"{d['error']} does not reproduce its option"
        )
    path = item["calculator_path"]
    need(
        [p["expr"] for p in path[:2]] == ["2*x+1", "-x+7"],
        "calculator plots disagree with bound lines",
    )
    need(
        path[2]["expr"] == "(7-1)/(2-(-1))" and path[3]["expr"] == "2*2+1",
        "calculator evaluations disagree",
    )
    return record(
        "exact",
        "equate line outputs and verify both plotted lines at their intersection",
        ["solve equal y-values", "substitute intersection into each line"],
    )


def check_q02(item: dict[str, Any]) -> dict[str, Any]:
    y, a, b, total = inputs(
        item,
        "y",
        "a",
        "b",
        "total",
        task="What is \\(x\\)?",
        bindings=[
            bound(
                "stem",
                r"A value \(x\) and the known value \(y=<<y>>\) "
                r"satisfy \(<<a>>x+<<b>>y=<<total>>\). "
                r"What is \(x\)?",
            )
        ],
    )
    answer = (total - b * y) / a
    need(a * answer + b * y == total and answer == 8, "solved value fails the equation")
    need((total - b * y) % a == 0, "answer must be integral")
    options = numeric_options(item)
    keyed(item, [k for k, value in options.items() if value == answer])
    wrong = {
        "reverses-subtraction": (b * y - total) / a,
        "divides-by-total": (total - b * y) / (a * 4),
        "uses-y-as-x": a,
    }
    for d in item["distractors"]:
        need(options[d["option"]] == wrong[d["error"]], f"{d['error']} does not reproduce")
    return record(
        "exact",
        "substitute and isolate x, then check the original equation",
        ["isolate x", "substitute candidate into equation"],
    )


def check_q03(item: dict[str, Any]) -> dict[str, Any]:
    hyp, num, den = inputs(
        item,
        "hyp",
        "num",
        "den",
        task="what is the length, in units, of the side opposite angle \\(A\\)?",
        bindings=[
            bound(
                "stem",
                r"In the figure, triangle \(ABC\) is right at \(C\), "
                r"and its hypotenuse is <<hyp>> units. "
                r"If \(\sin A=<<num>>/<<den>>\), what is the length, in units, "
                r"of the side opposite angle \(A\)?",
            ),
            bound("figure", "Right triangle ABC", "title"),
            bound("figure", "<<hyp>>", "segments.ab.label"),
        ],
    )
    spec = load_yaml(ITEMS / item["figure"]["spec"])
    svg = (ITEMS / item["figure"]["svg"]).read_text(encoding="utf-8")
    need(sat_figures.check_svg(spec, svg) == [], "triangle SVG disagrees with its spec")
    need(
        spec["points"]
        == [
            {"id": "A", "x": 0, "y": 0, "label": "A"},
            {"id": "B", "x": 8, "y": 6, "label": "B"},
            {"id": "C", "x": 8, "y": 0, "label": "C"},
        ],
        "diagram coordinates changed",
    )
    need(
        spec["segments"][0]["label"] == str(hyp)
        and spec["angles"][0]["at"] == "C"
        and spec["angles"][0]["right"] is True,
        "diagram does not show the stated hypotenuse and right angle",
    )
    answer = hyp * num / den
    need(answer == 8 and answer**2 + 6**2 == hyp**2, "sine and displayed triangle disagree")
    options = numeric_options(item)
    keyed(item, [k for k, value in options.items() if value == answer])
    wrong = {
        "uses-only-denominator": hyp / den,
        "reports-denominator": den,
        "adds-numerator-to-hypotenuse": hyp + num,
    }
    for d in item["distractors"]:
        need(options[d["option"]] == wrong[d["error"]], f"{d['error']} does not reproduce")
    return record(
        "structural",
        "sine ratio and 6-8-10 diagram verified against SVG",
        ["scale the sine ratio", "read side coordinates and verify Pythagorean theorem"],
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


def test_changed_key_fails() -> None:
    item = load("sat-3-m2-upper-q01")
    item["key"] = "A"
    with pytest.raises(CheckFailure):
        check_q01(item)


def test_changed_param_fails() -> None:
    item = load("sat-3-m2-upper-q02")
    item["params"]["total"] = 50
    with pytest.raises(CheckFailure):
        check_q02(item)
