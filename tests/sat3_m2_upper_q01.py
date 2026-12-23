"""Independent mathematical checks for SAT-3 m2-upper q01–q05."""

from __future__ import annotations

from fractions import Fraction
from pathlib import Path
from typing import Any

import pytest
from apcy import sat_figures
from apcy.yamlio import load_yaml
from sat_form_checks import CheckFailure, bound, inputs, keyed, load, need, numeric_options, record

ITEMS = Path("items/sat/sat-3")


def check_q01(i: dict[str, Any]) -> dict[str, Any]:
    h, k = inputs(
        i,
        "h",
        "k",
        task=r"What is the sum of their \(x\)-coordinates?",
        bindings=[
            bound(
                "stem",
                r"The graphs of \(y=|x-<<h>>|\) and \(y=<<k>>\) intersect at two points. "
                r"What is the sum of their \(x\)-coordinates?",
            )
        ],
    )
    roots = (h - k, h + k)
    need(
        (h, k, roots) == (5, 2, (3, 7)) and 0 < roots[0] < roots[1],
        "positive intersections differ",
    )
    total = sum(roots)
    need(total == 2 * h == 10 and all(abs(x - h) == k for x in roots), "intersection sum differs")
    opts = numeric_options(i)
    need(
        opts == {"A": Fraction(7), "B": Fraction(10), "C": Fraction(11), "D": Fraction(12)},
        "options differ",
    )
    keyed(i, [letter for letter, value in opts.items() if value == total])
    need(
        (Fraction(roots[1]), Fraction(roots[1] + 2 * k), Fraction(total + k))
        == (opts["A"], opts["C"], opts["D"]),
        "wrong answers differ",
    )
    need(
        [step["expr"] for step in i["calculator_path"]]
        == ["abs(x-5)", "2", "5-2", "5+2", "3+7"],
        "calculator path differs",
    )
    need(
        [step["reads"] for step in i["calculator_path"]][2:4]
        == [
            "the plots intersect at x = 3 on the left, since |3 − 5| = 2",
            "the plots intersect at x = 7 on the right, since |7 − 5| = 2",
        ],
        "intersection reads differ",
    )
    return record(
        "exact",
        "two absolute-value intersections",
        ["solve |x-h|=k", "use symmetry about x=h"],
    )


def check_q02(i: dict[str, Any]) -> dict[str, Any]:
    need(i.get("accepted_forms", []) == [], "choice item must have no accepted forms")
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
    need(
        "5x + 6 = 51" in i["rationale"][0]["text"]
        and "5x = 45" in i["rationale"][0]["text"]
        and "5(9) + 3(2) = 45 + 6 = 51" in i["rationale"][0]["text"],
        "reference arithmetic differs",
    )
    return record(
        "exact", "substitution and isolation", ["substitution", "equation verification"], [x]
    )


def check_q03(i: dict[str, Any]) -> dict[str, Any]:
    need(i.get("accepted_forms", []) == [], "choice item must have no accepted forms")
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
    need(
        (ab2, ac2, bc2) == (400, 144, 256) and ac2 + bc2 == ab2,
        "graphic is not a scaled 3-4-5 triangle",
    )
    opposite = Fraction(hyp * num, den)
    need((hyp, num, den, opposite) == (20, 4, 5, 16), "sine calculation differs")
    need(
        Fraction(4) == hyp / den and Fraction(24) == hyp + num and Fraction(5) == den,
        "wrong answers differ",
    )
    opts = numeric_options(i)
    need(
        opts == {"A": Fraction(4), "B": Fraction(5), "C": Fraction(16), "D": Fraction(24)},
        "options differ",
    )
    keyed(i, [k for k, v in opts.items() if v == opposite])
    need(
        "s/20 = 4/5" in i["rationale"][0]["text"]
        and "20(4/5) = 16" in i["rationale"][0]["text"],
        "reference arithmetic differs",
    )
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
    exact_diff, exact_a, exact_b = (Fraction(str(value)) for value in (diff, a, b))
    margin_squared = exact_a**2 + exact_b**2
    margin = Fraction(89, 10)
    need(
        (exact_diff, exact_a, exact_b, margin_squared, margin**2)
        == (Fraction(20), Fraction(39, 10), Fraction(8), Fraction(7921, 100), Fraction(7921, 100)),
        "combined margin is not exactly 8.9",
    )
    answer = exact_diff - margin
    need(
        answer == Fraction(111, 10) and exact_diff - margin < exact_diff < exact_diff + margin,
        "lower endpoint is inconsistent",
    )
    options = numeric_options(item)
    need(
        options
        == {
            "A": Fraction(111, 10),
            "B": Fraction(12),
            "C": Fraction(161, 10),
            "D": Fraction(20),
        },
        "options differ",
    )
    keyed(item, [k for k, value in options.items() if value == answer])
    wrong = {
        "subtracts-larger-margin": exact_diff - max(exact_a, exact_b),
        "subtracts-smaller-margin": exact_diff - min(exact_a, exact_b),
        "reports-estimate": exact_diff,
    }
    for d in item["distractors"]:
        need(options[d["option"]] == wrong[d["error"]], f"{d['error']} does not reproduce")
    path = item["calculator_path"]
    need(
        path
        == [
            {"op": "evaluate", "expr": "sqrt(3.9^2+8^2)", "reads": "8.9"},
            {"op": "evaluate", "expr": "20-sqrt(3.9^2+8^2)", "reads": "11.1"},
        ],
        "calculator path disagrees with exact arithmetic",
    )
    return record(
        "exact",
        "combined margin sqrt(3.9^2+8^2)=8.9; lower endpoint 20-8.9=11.1",
        ["evaluate the square root of summed squares", "subtract combined margin from estimate"],
    )


def check_q05(item: dict[str, Any]) -> dict[str, Any]:
    a, b, c, d = inputs(
        item,
        "a",
        "b",
        "c",
        "d",
        task="Which expression is equivalent?",
        bindings=[
            bound(
                "stem",
                r"A designer uses the expression \((x+<<a>>)(x+<<b>>)-(x+<<c>>)(x+<<d>>)\). "
                r"Which expression is equivalent?",
            )
        ],
    )
    need((a, b, c, d) == (2, 7, 3, 5), "expression parameters differ")
    # Expand both products and subtract coefficients.
    first_x, first_const = a + b, a * b
    second_x, second_const = c + d, c * d
    expanded_x = first_x - second_x
    expanded_const = first_const - second_const
    need(
        (first_x, first_const, second_x, second_const) == (9, 14, 8, 15),
        "product expansion differs",
    )
    need((expanded_x, expanded_const) == (1, -1), "expanded expression is not x-1")
    # Independently collect the x and constant contributions using the parameters.
    grouped_x = b + a - d - c
    grouped_const = a * b - c * d
    need((grouped_x, grouped_const) == (1, -1), "grouped coefficient method differs")
    opts = item["options"]
    need(opts == {"A": "x-1", "B": "x+1", "C": "-x+1", "D": "9x-1"}, "options differ")
    answer = f"x{int(expanded_const):+d}".replace("+", "")
    keyed(item, [letter for letter, value in opts.items() if value == answer])
    # B reverses only the constant difference; C reverses both coefficient differences;
    # D keeps the first product's x coefficient instead of subtracting the second.
    wrong = {
        "reverses-constant-difference": f"x+{abs(expanded_const)}",
        "reverses-subtraction-order": f"-x+{abs(int(expanded_const))}",
        "fails-to-subtract-x-coefficients": f"{first_x}x{expanded_const}",
    }
    for distractor in item["distractors"]:
        need(
            opts[distractor["option"]] == wrong[distractor["error"]],
            f"{distractor['error']} does not reproduce",
        )
    need(
        {d["error"]: d["note"] for d in item["distractors"]}
        == {
            "reverses-constant-difference": (
                r"Reversing the constant difference while keeping the correctly computed x "
                r"coefficient gives \(x+1\), since \(14-15\) is incorrectly treated as "
                r"\(15-14\)."
            ),
            "reverses-subtraction-order": (
                r"Reversing the subtraction order gives "
                r"\((x+3)(x+5)-(x+2)(x+7)=1-x=-x+1\)."
            ),
            "fails-to-subtract-x-coefficients": (
                r"Keeping the first product’s x coefficient, rather than subtracting the "
                r"second product’s x coefficient, gives \(9x-1\)."
            ),
        },
        "distractor notes differ",
    )
    return record(
        "exact",
        "difference of expanded products and coefficient grouping",
        ["expand and subtract corresponding terms", "group x coefficients and constants"],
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


def test_q05_changed_distractor_fails() -> None:
    item = load("sat-3-m2-upper-q05")
    item["options"]["B"] = "x+2"
    with pytest.raises(CheckFailure):
        check_q05(item)
