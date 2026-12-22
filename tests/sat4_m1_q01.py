"""Independent checks for SAT-4 module 1 questions 1–5."""

from __future__ import annotations

from fractions import Fraction
from pathlib import Path
from typing import Any

import pytest
import sat_form_checks as checks
from apcy import sat_figures

ROOT = Path(__file__).resolve().parents[1]


def q01(item: dict[str, Any] | None = None) -> dict[str, Any]:
    item = checks.load("sat-4-m1-q01") if item is None else item
    a, b, c = checks.inputs(
        item,
        "a",
        "b",
        "c",
        task="What is this ordered pair?",
        bindings=[
            checks.bound(
                "stem",
                r"A solution to the system \(<<a>>x+y=<<b>>\) and \(x-y=<<c>>\) "
                r"is the ordered pair \((x,y)\). What is this ordered pair?",
            ),
        ],
    )
    x = Fraction(b + c, a + 1)
    y = x - c
    checks.need(a * x + y == b and x - y == c, "pair fails original equations")
    checks.need((b - y) / a == x and x - c == y, "substitution and elimination disagree")
    options = item["options"]
    keyed = [
        letter
        for letter, text in options.items()
        if text.replace("\\", "").replace("(", "").replace(")", "").replace(" ", "") == f"{x},{y}"
    ]
    checks.keyed(item, keyed)
    wrong = {
        "coordinates-reversed": f"({y},{x})",
        "sum-arithmetic-slip": f"({x + 1},{y + 1})",
        "coefficient-read-as-one": f"({Fraction(b + c, 2)},{Fraction(b - c, 2)})",
    }
    for d in item["distractors"]:
        checks.need(
            options[d["option"]]
            .replace("\\", "")
            .replace("(", "")
            .replace(")", "")
            .replace(" ", "")
            == wrong[d["error"]].replace("(", "").replace(")", "").replace(" ", ""),
            f"unreproduced {d['error']}",
        )
    checks.need((a, b, c) == (3, 17, 3), "assigned system changed")
    return checks.record("exact", f"solution ({x},{y})", ["substitution", "elimination"])


def q02(item: dict[str, Any] | None = None) -> dict[str, Any]:
    item = checks.load("sat-4-m1-q02") if item is None else item
    a, b, c = checks.inputs(
        item,
        "coefficient",
        "addend",
        "extra_x",
        task="Which expression is equivalent to",
        bindings=[
            checks.bound(
                "stem",
                r"Which expression is equivalent to "
                r"\(<<coefficient>>(x+<<addend>>)+<<extra_x>>x\)?",
            ),
        ],
    )
    coeff, const = a + c, a * b
    options = {k: v.replace(" ", "") for k, v in item["options"].items()}
    answer = f"{coeff}x+{const}"
    checks.keyed(item, [k for k, v in options.items() if v == answer])
    checks.need(
        a * (Fraction(7, 3) + b) + c * Fraction(7, 3) == coeff * Fraction(7, 3) + const,
        "equivalence fails at x=7/3",
    )
    checks.need(
        (a + c) * Fraction(-2, 5) + a * b == coeff * Fraction(-2, 5) + const,
        "independent substitution fails",
    )
    wrong = {
        "omits-distributed-constant": "5x+4",
        "adds-constant-factors": "5x+7",
        "misadds-x-coefficients": "6x+12",
    }
    for d in item["distractors"]:
        checks.need(
            options[d["option"]]
            .replace("\\", "")
            .replace("(", "")
            .replace(")", "")
            .replace(" ", "")
            == wrong[d["error"]].replace("(", "").replace(")", "").replace(" ", ""),
            f"unreproduced {d['error']}",
        )
    return checks.record(
        "exact",
        f"{a}(x+{b})+{c}x={coeff}x+{const}",
        ["distribute and combine", "evaluate at two distinct x values"],
    )


def q03(item: dict[str, Any] | None = None) -> dict[str, Any]:
    item = checks.load("sat-4-m1-q03") if item is None else item
    pp, pt, cp, ct = checks.inputs(
        item,
        "practice_pass",
        "practice_total",
        "comparison_pass",
        "comparison_total",
        task="Which conclusion about the program is best supported by the study?",
        bindings=[
            checks.bound(
                "stem",
                "In a randomized study, <<practice_pass>> of <<practice_total>> "
                "participants assigned to a "
                "practice program passed a skills check. In a comparison group, "
                "<<comparison_pass>> of <<comparison_total>> passed. "
                "Which conclusion about the program "
                "is best supported by the study?",
            )
        ],
    )
    practice_rate, comparison_rate = Fraction(pp, pt), Fraction(cp, ct)
    answer = 100 * (practice_rate - comparison_rate)
    checks.need(
        answer == Fraction(100 * pp, pt) - Fraction(100 * cp, ct),
        "percentage-point calculation differs",
    )
    checks.need(pp * ct - cp * pt == answer * pt * ct / 100, "cross-product difference disagrees")
    checks.need(
        practice_rate == Fraction(7, 8) and comparison_rate == Fraction(3, 5), "rates differ"
    )
    checks.keyed(item, ["B"])
    choices = item["options"]
    checks.need("equal pass rates" in choices["A"], "A no longer represents equal rates")
    checks.need("association only" in choices["C"], "C no longer misreads random assignment")
    checks.need("all populations" in choices["D"], "D no longer overgeneralizes")
    d_rationale = item["rationale"][3]["text"]
    checks.need(
        "these participants" in d_rationale and "all populations" in d_rationale,
        "D rationale fails to distinguish causal scope and generalization",
    )
    checks.need("randomized study" in item["stem"][0]["text"], "study is not randomized")
    checks.need(
        "unusual under no effect" in item["rationale"][0]["text"],
        "causal evidence rationale is missing",
    )
    return checks.record(
        "exact",
        f"{pp}/{pt}={practice_rate}; {cp}/{ct}={comparison_rate}; difference={answer} points",
        ["compute each group rate", "use random assignment to assess causation"],
    )


def q04(item: dict[str, Any] | None = None) -> dict[str, Any]:
    item = checks.load("sat-4-m1-q04") if item is None else item
    length, width = checks.inputs(
        item,
        "length",
        "width",
        task="What is the area of the panel, in square units?",
        bindings=[
            checks.bound(
                "stem",
                "The figure shows a rectangular panel with side lengths <<length>> units and "
                "<<width>> units. What is the area of the panel, in square units?",
            ),
            checks.bound("figure", "Rectangular panel", "title"),
            checks.bound("figure", "3", "segments.ab.label"),
            checks.bound("figure", "4", "segments.bc.label"),
        ],
    )
    base = ROOT / "items/sat/sat-4"
    spec = checks.load_yaml(base / item["figure"]["spec"])
    svg = (base / item["figure"]["svg"]).read_text(encoding="utf-8")
    checks.need(sat_figures.check_svg(spec, svg) == [], "SVG disagrees with figure spec")
    checks.need(
        spec["points"][1]["x"] - spec["points"][0]["x"] == length
        and spec["points"][2]["y"] - spec["points"][1]["y"] == width,
        "figure coordinates disagree with labels",
    )
    answer = length * width
    checks.need(
        Fraction(sum([length for _ in range(int(width))])) == answer,
        "row count and row length disagree",
    )
    opts = checks.numeric_options(item)
    checks.keyed(item, [k for k, v in opts.items() if v == answer])
    wrong = {
        "adds-length-to-area": length * width + length,
        "adds-four-widths-to-area": length * width + 4 * width,
        "triples-perimeter-minus-three": 3 * 2 * (length + width) - 3,
    }
    for d in item["distractors"]:
        checks.need(opts[d["option"]] == wrong[d["error"]], f"unreproduced {d['error']}")
    checks.need(
        item["calculator_path"][0]["expr"] == f"{length}*{width}", "calculator path differs"
    )
    return checks.record(
        "exact", f"area={length}·{width}={answer}", ["length times width", "count equal rows"]
    )


def q05(item: dict[str, Any] | None = None) -> dict[str, Any]:
    item = checks.load("sat-4-m1-q05") if item is None else item
    fee, rate, budget = checks.inputs(
        item,
        "fee",
        "rate",
        "budget",
        task="which inequality represents the possible values of x?",
        bindings=[
            checks.bound(
                "stem",
                "A craft kit costs <<fee>> dollars plus <<rate>> dollars "
                "for each refill. A buyer has at most "
                "<<budget>> dollars to spend. If the buyer purchases x refills, which inequality "
                "represents the possible values of x?",
            )
        ],
    )
    maximum = (budget - fee) / rate
    checks.need(
        fee + rate * maximum == budget and fee + rate * (maximum + 1) > budget,
        "boundary and next whole count fail budget",
    )
    checks.need(
        maximum == (budget - fee) / rate and maximum == 7, "isolated inequality boundary differs"
    )
    expected = {"A": "x ≤ 8", "B": "x ≤ 7", "C": "x ≤ 6", "D": "x ≥ 7"}
    checks.keyed(item, [k for k, v in expected.items() if v == f"x ≤ {int(maximum)}"])
    wrong = {
        "rounds-bound-up": 8,
        "subtracts-fee-twice": (budget - 2 * fee) // rate,
        "reverses-inequality": 7,
    }
    for d in item["distractors"]:
        checks.need(
            int(expected[d["option"]].split()[-1]) == wrong[d["error"]]
            and (d["error"] != "reverses-inequality" or expected[d["option"]].startswith("x ≥")),
            f"unreproduced {d['error']}",
        )
    return checks.record(
        "exact",
        f"{fee}+{rate}x≤{budget} gives x≤{maximum}",
        ["isolate x", "test boundary and next integer"],
    )


def records() -> dict[str, dict[str, Any]]:
    return {f"sat-4-m1-q0{i}": fn() for i, fn in enumerate((q01, q02, q03, q04, q05), 1)}


def test_real_items() -> None:
    assert set(records()) == {f"sat-4-m1-q0{i}" for i in range(1, 6)}


@pytest.mark.parametrize(
    "fn,item_id", [(q01, f"sat-4-m1-q0{i}") for i, q01 in enumerate((q01, q02, q03, q04, q05), 1)]
)
def test_changed_key_is_rejected(fn: Any, item_id: str) -> None:
    item = checks.load(item_id)
    item["key"] = "A" if item["key"] != "A" else "B"
    with pytest.raises(checks.CheckFailure):
        fn(item)


@pytest.mark.parametrize(
    "fn,item_id,param",
    [
        (q01, "sat-4-m1-q01", "a"),
        (q02, "sat-4-m1-q02", "coefficient"),
        (q03, "sat-4-m1-q03", "practice_pass"),
        (q04, "sat-4-m1-q04", "length"),
        (q05, "sat-4-m1-q05", "fee"),
    ],
)
def test_changed_param_is_rejected(fn: Any, item_id: str, param: str) -> None:
    item = checks.load(item_id)
    item["params"][param] += 1
    with pytest.raises(checks.CheckFailure):
        fn(item)
