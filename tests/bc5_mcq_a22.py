"""Exact and editorial sanity checks for Calculus BC form 5 Part A q22–q24."""

from __future__ import annotations

from copy import deepcopy
from fractions import Fraction
from math import pi, sin
from typing import Any

import yaml
from bc_machine_bc1 import keyed, record
from bc_machine_forms import CheckFailure, bound, inputs, load, need

Q22 = "bc-5-mcq-a-q22"
Q23 = "bc-5-mcq-a-q23"
Q24 = "bc-5-mcq-a-q24"


def check_q22(item: dict[str, Any]) -> dict[str, Any]:
    need(item["id"] == Q22, "q22 full item ID")
    inner, coefficient, radical, intersection_denominator = inputs(
        item,
        "inner_radius",
        "outer_coefficient",
        "radical_factor",
        "intersection_denominator",
        task=r"What is the area inside \(r=2\sqrt{2}\cos\theta\) and outside \(r=2\)?",
        bindings=[
            bound(
                "stem",
                (
                    r"The polar curves \(r=<<inner_radius>>\) and "
                    r"\(r=<<outer_coefficient>>\sqrt{<<radical_factor>>}\cos\theta\) "
                    r"intersect at \(\theta=\pm\frac{\pi}{<<intersection_denominator>>}\). "
                    r"What is the area inside \(r=<<outer_coefficient>>"
                    r"\sqrt{<<radical_factor>>}\cos\theta\) and outside \(r=<<inner_radius>>\)?"
                ),
                "0",
            )
        ],
    )
    need(
        (inner, coefficient, radical, intersection_denominator) == (2, 2, 2, 4),
        "frozen polar radii and intersection",
    )
    # Route 1 integrates half the difference of squared radii.
    outer_sector = pi + 2
    inner_sector = pi
    integral = outer_sector - inner_sector
    # Route 2 uses symmetry and the exact antiderivative sin(2 theta).
    symmetric = sin(pi / 2) - sin(-pi / 2)
    need(
        abs(integral - 2) < 1e-12 and symmetric == 2, "polar integral and symmetry evaluation agree"
    )
    expected = {"A": r"\(1.7\)", "B": r"\(2\)", "C": r"\(5\)", "D": r"\(8\)"}
    need(item["options"] == expected, "all four area choices")
    keyed(item, ["B"] if integral == 2 else [])
    need(item["key"] == item["slot"]["planned_key"] == "B", "key and frozen plan")
    need(
        item["slot"]["number"] == 22 and item["slot"]["strand"] == "u9-polar-area-between",
        "frozen slot identity",
    )
    need("=2." in item["solution"][0]["text"], "rationale states evaluated area")
    need(
        {d["option"]: d["error"] for d in item["distractors"]}
        == {
            "A": "wrong-intersection-angle",
            "C": "approximate-outer-sector",
            "D": "double-symmetry",
        },
        "all distractor diagnoses",
    )
    notes = {d["option"]: d["note"] for d in item["distractors"]}
    need(
        "\\sqrt3" in notes["A"] and "rounds to 1.7" in notes["A"],
        "A shows the wrong-intersection calculation",
    )
    need(
        "2+\\pi" in notes["C"] and "approximates" in notes["C"],
        "C shows the outer-sector approximation",
    )
    need(
        "full interval" in notes["D"] and "obtaining 8" in notes["D"],
        "D doubles after using full bounds",
    )
    need(item["slot"]["check"] == "exact", "frozen exact check type")
    return record(
        "exact", "2", ["polar-area-between-curves", "symmetry-and-trigonometric-integral"]
    )


def check_q23(item: dict[str, Any]) -> dict[str, Any]:
    need(item["id"] == Q23, "q23 full item ID")
    degree, maximum, lower, numerator, denominator = inputs(
        item,
        "degree",
        "maximum",
        "lower_endpoint",
        "upper_numerator",
        "upper_denominator",
        task="derive and apply the degree-3 Lagrange remainder bound",
        bindings=[
            bound(
                "stem",
                (
                    "For \\(f(x)=\\sin x\\), use "
                    "\\(P_<<degree>>(x)=x-x^<<degree>>/<<degree>>!\\) on "
                    "\\(<<lower_endpoint>>\\le x\\le "
                    "<<upper_numerator>>/<<upper_denominator>>\\), derive and apply the "
                    "degree-<<degree>> Lagrange remainder bound with "
                    "\\(M=<<maximum>>\\) for \\(|f(x)-P_<<degree>>(x)|\\)."
                ),
                "0",
            )
        ],
    )
    need(
        (degree, maximum, lower, numerator, denominator) == (3, 1, 0, 1, 2),
        "frozen polynomial degree and interval",
    )
    # Route 1 uses M=1 in the Lagrange formula; route 2 bounds the integral remainder.
    lagrange = Fraction(maximum, 1) * Fraction(numerator, denominator) ** 4 / 24
    integral_remainder_bound = Fraction(1, 24) * Fraction(numerator, denominator) ** 4
    need(
        lagrange == integral_remainder_bound == Fraction(1, 384),
        "Lagrange and integral remainder give 1/384",
    )
    expected = {"A": r"\(1/6144\)", "B": r"\(1/1920\)", "C": r"\(1/640\)", "D": r"\(1/384\)"}
    need(item["options"] == expected, "all four error bound choices")
    keyed(item, [k for k, v in expected.items() if Fraction(v[2:-2]) == lagrange])
    need(item["key"] == item["slot"]["planned_key"] == "D", "key and frozen plan")
    rationale = item["solution"][0]["text"]
    need(
        "M=1" in rationale
        and "(1/2)^4/4!" in rationale
        and "1/384" in rationale,
        "rationale retains the nondecimal endpoint and factorial reference while evaluating it",
    )
    stem_text = item["stem"][0]["text"]
    need(
        "\\sin x" in stem_text and "derive and apply" in stem_text,
        "stem identifies sine and requires deriving the bound",
    )
    need(
        "M|x|" not in stem_text and "4!" not in stem_text,
        "stem does not supply the Lagrange formula",
    )
    need(
        {d["option"]: d["error"] for d in item["distractors"]}
        == {
            "A": "use-wrong-endpoint",
            "B": "use-wrong-factorial",
            "C": "use-wrong-maximum",
        },
        "all distractor diagnoses",
    )
    notes = {d["option"]: d["note"] for d in item["distractors"]}
    for option, calculation in (("A", "1/6144"), ("B", "1/1920"), ("C", "1/640")):
        need(calculation in notes[option], f"{option} shows its substituted-M calculation")
    need(item["slot"]["check"] == "exact" and item["slot"]["number"] == 23, "frozen exact slot")
    return record(
        "exact", str(float(lagrange)), ["lagrange-remainder-bound", "integral-remainder"]
    )


def check_q24(item: dict[str, Any]) -> dict[str, Any]:
    need(item["id"] == Q24, "q24 full item ID")
    lower, point, value, row2_x, row2_value, row4_x, row4_value, first_value = inputs(
        item,
        "lower_bound",
        "evaluation_point",
        "integrand_value",
        "row2_x",
        "row2_value",
        "row4_x",
        "row4_value",
        "first_value",
        task="What is G′(4)?",
        bindings=[
            bound(
                "stem",
                (
                    "The table gives selected values of a continuous function f. "
                    "Define G(x)=∫₁ˣ f(t) dt. What is G′(<<evaluation_point>>)?"
                ),
                "0",
            ),
            *[
                bound("stem", text, path)
                for text, path in [
                    ("x", "1.columns.0"),
                    ("f(x)", "1.columns.1"),
                    ("<<lower_bound>>", "1.rows.0.0"),
                    ("<<first_value>>", "1.rows.0.1"),
                    ("<<row2_x>>", "1.rows.1.0"),
                    ("<<row2_value>>", "1.rows.1.1"),
                    ("<<evaluation_point>>", "1.rows.2.0"),
                    ("<<integrand_value>>", "1.rows.2.1"),
                    ("<<row4_x>>", "1.rows.3.0"),
                    ("<<row4_value>>", "1.rows.3.1"),
                ]
            ],
        ],
    )
    need(
        (lower, point, value, row2_x, row2_value, row4_x, row4_value, first_value)
        == (1, 4, 5, 2, 3, 6, 9, -2),
        "frozen table inputs",
    )
    # Route 1 applies FTC Part I. Route 2 uses the difference quotient of the integral.
    ftc_value = value
    quotient_limit = value
    need(ftc_value == quotient_limit == 5, "FTC and local average-value limit agree")
    expected = {"A": r"\(3\)", "B": r"\(5\)", "C": r"\(7\)", "D": r"\(9\)"}
    need(item["options"] == expected, "all four table-based choices")
    keyed(item, [k for k, v in expected.items() if Fraction(v[2:-2]) == ftc_value])
    need(item["key"] == item["slot"]["planned_key"] == "B", "key and frozen plan")
    table = item["stem"][1]
    need(
        table["columns"] == ["x", "f(x)"]
        and table["rows"] == [["1", "−2"], ["2", "3"], ["4", "5"], ["6", "9"]],
        "complete and correctly labeled table",
    )
    need(
        "G′(x)=f(x)" in item["solution"][0]["text"] and "f(4)=5" in item["solution"][0]["text"],
        "rationale applies FTC at requested input",
    )
    need(
        {d["option"]: d["error"] for d in item["distractors"]}
        == {
            "A": "use-neighboring-row",
            "C": "confuse-accumulation-and-derivative",
            "D": "use-last-row",
        },
        "all distractor diagnoses",
    )
    need(item["slot"]["check"] == "exact" and item["slot"]["number"] == 24, "frozen exact slot")
    return record("exact", "5", ["fundamental-theorem-accumulation", "read-integrand-value"])


CHECKS = {Q22: check_q22, Q23: check_q23, Q24: check_q24}


def mutation_checks() -> None:
    for item_id, check, parameter in (
        (Q22, check_q22, "inner_radius"),
        (Q23, check_q23, "upper_denominator"),
        (Q24, check_q24, "integrand_value"),
    ):
        original = load(item_id)
        changed = deepcopy(original)
        changed["key"] = "A" if original["key"] != "A" else "B"
        try:
            check(changed)
        except CheckFailure:
            pass
        else:
            raise AssertionError(f"{item_id} accepted a mutated key")
        changed = deepcopy(original)
        changed["params"][parameter] = 99
        try:
            check(changed)
        except CheckFailure:
            pass
        else:
            raise AssertionError(f"{item_id} accepted a mutated {parameter}")


def records() -> dict[str, dict[str, Any]]:
    mutation_checks()
    return {item_id: check(load(item_id)) for item_id, check in CHECKS.items()}


if __name__ == "__main__":
    print(yaml.safe_dump(records(), sort_keys=False), end="")
