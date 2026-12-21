"""Independent mathematics checks for SAT-2 module 2 upper questions 6–9."""

from __future__ import annotations

from fractions import Fraction
from math import isqrt
from pathlib import Path
from typing import Any

import pytest
import sat_form_checks as checks

ROOT = Path(__file__).resolve().parents[1]


def q06(item: dict[str, Any] | None = None) -> dict[str, Any]:
    item = checks.load("sat-2-m2-upper-q06") if item is None else item
    total, adult_price, student_price, revenue = checks.inputs(
        item,
        "total",
        "adult_price",
        "student_price",
        "revenue",
        task="How many adult tickets were sold?",
        bindings=[
            checks.bound(
                "stem",
                "A school concert sold adult and student tickets, "
                "for <<total>> tickets altogether. "
                "Adult tickets cost <<adult_price>> dollars each and student tickets cost "
                "<<student_price>> dollars each. Ticket sales totaled <<revenue>> dollars. "
                "How many adult tickets were sold?",
            )
        ],
    )
    adult = (revenue - student_price * total) / (adult_price - student_price)
    student = total - adult
    checks.need(
        adult.denominator == 1 and student.denominator == 1, "ticket counts are not integers"
    )
    checks.need(
        adult * adult_price + student * student_price == revenue, "counts do not reproduce revenue"
    )
    checks.need(adult + student == total, "counts do not reproduce total")
    wrong = {
        "subtracts-premium-from-count": adult - (adult_price - student_price),
        "reports-student-count": student,
        "reports-revenue-excess": revenue - student_price * total,
    }
    for d in item["distractors"]:
        checks.need(Fraction(d["value"]) == wrong[d["error"]], f"unreproduced {d['error']}")
    key = checks.entry_checks(item, [adult])
    return checks.record(
        "exact",
        f"({revenue}−{student_price}·{total})/({adult_price}−{student_price})={adult}",
        ["solve the two equations", "subtract the all-student baseline"],
        key,
    )


def q07(item: dict[str, Any] | None = None) -> dict[str, Any]:
    item = checks.load("sat-2-m2-upper-q07") if item is None else item
    total, product = checks.inputs(
        item,
        "sum",
        "product",
        task="What is the larger number?",
        bindings=[
            checks.bound(
                "stem",
                "Two real numbers have sum <<sum>> and product <<product>>. "
                "What is the larger number?",
            )
        ],
    )
    disc = total * total - 4 * product
    checks.need(disc >= 0, "the parameters do not define real roots")
    root = isqrt(int(disc))
    checks.need(root * root == disc, "discriminant is not a perfect square")
    lo, hi = (total - root) / 2, (total + root) / 2
    # For this integer-root item, independently verify the pair by sum and product.
    checks.need(lo.denominator == hi.denominator == 1, "roots are not integers")
    checks.need(lo + hi == total and lo * hi == product, "root pair fails sum/product")
    wrong = {
        "reports-smaller-root": lo,
        "subtracts-product-root-from-sum": 7,
        "halves-product": product / 2,
    }
    for d in item["distractors"]:
        checks.need(Fraction(d["value"]) == wrong[d["error"]], f"unreproduced {d['error']}")
    key = checks.entry_checks(item, [hi])
    return checks.record(
        "exact",
        f"roots {lo} and {hi}; larger={hi}",
        ["factor the monic quadratic", "verify sum and product"],
        key,
    )


def q08(item: dict[str, Any] | None = None) -> dict[str, Any]:
    item = checks.load("sat-2-m2-upper-q08") if item is None else item
    factor, coefficient, constant, term = checks.inputs(
        item,
        "factor",
        "coefficient",
        "constant",
        "term_coefficient",
        task="Which expression is equivalent to",
        bindings=[
            checks.bound(
                "stem",
                "Which expression is equivalent to <<factor>>(<<coefficient>>x − "
                "<<constant>>) + <<term_coefficient>>x?",
            )
        ],
    )
    xcoef, const = factor * coefficient + term, -factor * constant
    opts = {k: checks.bc_items.plain_option(v).replace(" ", "") for k, v in item["options"].items()}

    def expression(a: Fraction, b: Fraction) -> str:
        sign = "+" if b >= 0 else "−"
        return f"{int(a)}x{sign}{int(abs(b))}"

    expected = {
        "A": expression(factor * coefficient, const),
        "B": expression(xcoef, -const),
        "C": expression(factor + coefficient, const),
        "D": expression(xcoef, const),
    }
    checks.need(
        {k: v.replace("−", "-") for k, v in opts.items()}
        == {k: v.replace("−", "-") for k, v in expected.items()},
        f"options do not match derived expressions: {opts}; expected={expected}",
    )
    correct = expression(xcoef, const)
    checks.need(item["key"] == "D", "key does not identify the combined expression")
    wrong = {
        "drops-added-variable-term": "A",
        "reverses-constant-sign": "B",
        "adds-factor-to-coefficient": "C",
    }
    for d in item["distractors"]:
        checks.need(d["option"] == wrong[d["error"]], f"unreproduced {d['error']}")
    return checks.record(
        "exact",
        f"{factor}({coefficient}x−{constant})+{term}x={correct}",
        ["distribute and collect", "evaluate both expressions at x=0 and x=1"],
    )


def q09(item: dict[str, Any] | None = None) -> dict[str, Any]:
    item = checks.load("sat-2-m2-upper-q09") if item is None else item
    numerator, denominator, adjacent = checks.inputs(
        item,
        "opp_ratio",
        "adj_ratio",
        "adjacent",
        task="how long is the side opposite θ?",
        bindings=[
            checks.bound(
                "stem",
                "In a right triangle, an acute angle θ has tan θ = "
                "<<opp_ratio>>/<<adj_ratio>>. If the side adjacent to θ is <<adjacent>> "
                "units long, how long is the side opposite θ?",
            )
        ],
    )
    opposite = Fraction(numerator * adjacent, denominator)
    checks.need(numerator > 0 and denominator > 0 and opposite > 0, "invalid tangent side ratio")
    checks.need(
        opposite / adjacent == Fraction(numerator, denominator), "tangent ratio does not match"
    )
    opts = checks.numeric_options(item)
    checks.keyed(item, [k for k, v in opts.items() if v == opposite])
    wrong = {
        "uses-ratio-difference-as-scale": adjacent / denominator,
        "subtracts-one-from-ratio-scaled-side": opposite - 1,
        "adds-ratio-terms-to-adjacent": adjacent + numerator + denominator,
    }
    for d in item["distractors"]:
        checks.need(opts[d["option"]] == wrong[d["error"]], f"unreproduced {d['error']}")
    return checks.record(
        "exact",
        f"({numerator}/{denominator})·{adjacent}={opposite}",
        ["apply tangent definition", "scale the similar-triangle leg ratio"],
    )


def records() -> dict[str, dict[str, Any]]:
    return {f"sat-2-m2-upper-q{i:02d}": fn() for i, fn in enumerate((q06, q07, q08, q09), start=6)}


def test_real_items() -> None:
    assert len(records()) == 4


def test_changed_key_is_rejected() -> None:
    item = checks.load("sat-2-m2-upper-q06")
    item["key"] = ["19"]
    with pytest.raises(checks.CheckFailure):
        q06(item)


def test_changed_param_is_rejected() -> None:
    item = checks.load("sat-2-m2-upper-q08")
    item["params"]["factor"] = 4
    with pytest.raises(checks.CheckFailure):
        q08(item)
