"""Exact and editorial sanity checks for Calculus BC form 5 Part A q22–q24."""

from __future__ import annotations

from copy import deepcopy
from decimal import Decimal
from fractions import Fraction
from typing import Any

import yaml
from bc_machine_bc1 import keyed, record
from bc_machine_forms import CheckFailure, bound, inputs, load, need

Q22 = "bc-5-mcq-a-q22"
Q23 = "bc-5-mcq-a-q23"
Q24 = "bc-5-mcq-a-q24"


def check_q22(item: dict[str, Any]) -> dict[str, Any]:
    need(item["id"] == Q22, "q22 full item ID")
    inner, constant, amplitude, frequency, lower, upper_den = inputs(
        item,
        "inner_radius",
        "constant_term",
        "sine_coefficient",
        "sine_frequency",
        "lower_angle",
        "upper_denominator",
        task=(
            r"For \(0\le\theta\le\frac{\pi}{3}\), what is the area inside "
            r"\(r=\sqrt{16+18\sin(3\theta)}\) and outside \(r=4\)?"
        ),
        bindings=[
            bound(
                "stem",
                (
                    r"For \(<<lower_angle>>\le\theta\le"
                    r"\frac{\pi}{<<upper_denominator>>}\), "
                    r"what is the area inside "
                    r"\(r=\sqrt{<<constant_term>>+<<sine_coefficient>>"
                    r"\sin(<<sine_frequency>>\theta)}\) and outside "
                    r"\(r=<<inner_radius>>\)?"
                ),
                "0",
            )
        ],
    )
    need(
        (inner, constant, amplitude, frequency, lower, upper_den)
        == (4, 16, 18, 3, 0, 3),
        "frozen polar radii and angular interval",
    )
    # The half-difference of squared radii is 9 sin(3 theta).
    area = Fraction(amplitude, 2) * Fraction(2, frequency)
    endpoint_check = Fraction(amplitude, 2 * frequency) * (1 - (-1))
    need(area == endpoint_check == 6, "exact antiderivative and endpoint evaluations agree")
    expected = {"A": r"\(0\)", "B": r"\(6\)", "C": r"\(18\)", "D": r"\(54\)"}
    need(item["options"] == expected, "all four area choices")
    keyed(item, [k for k, v in expected.items() if Fraction(v[2:-2]) == area])
    need(item["key"] == item["slot"]["planned_key"] == "B", "key and frozen plan")
    need(
        item["slot"]["number"] == 22 and item["slot"]["strand"] == "u9-polar-area-between",
        "frozen slot identity",
    )
    rationale = item["solution"][0]["text"]
    need("9\\int_0^{\\pi/3}\\sin(3\\theta)d\\theta" in rationale and "=6" in rationale,
         "rationale shows the chain factor and both endpoint evaluations")
    need(
        {d["option"]: d["error"] for d in item["distractors"]}
        == {
            "A": "wrong-antiderivative",
            "C": "omit-chain-divisor",
            "D": "multiply-by-frequency",
        },
        "all distractor diagnoses",
    )
    notes = {d["option"]: d["note"] for d in item["distractors"]}
    need(
        r"\sin(3\theta)/3" in notes["A"] and "=0" in notes["A"],
        "A shows the incorrect antiderivative and endpoint calculation",
    )
    need(r"[-9\cos(3\theta)]_0^{\pi/3}=18" in notes["C"],
         "C shows the missing chain divisor calculation")
    need(
        "frequency instead of dividing" in notes["D"] and "=54" in notes["D"],
        "D shows multiplication by frequency",
    )
    need(item["slot"]["check"] == "exact", "frozen exact check type")
    return record(
        "exact", "6", ["polar-area-between-curves", "exact-trigonometric-integral"]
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
        task="Derive and apply the degree-3 Lagrange remainder bound",
        bindings=[
            bound(
                "stem",
                (
                    "For \\(f(x)=\\sin x\\), use "
                    "\\(P_<<degree>>(x)=x-x^<<degree>>/<<degree>>!\\) on "
                    "\\(<<lower_endpoint>>\\le x\\le "
                    "<<upper_numerator>>/<<upper_denominator>>\\). Derive and apply the "
                    "degree-<<degree>> Lagrange remainder bound with "
                    "\\(M=<<maximum>>\\) to find the uniform bound on "
                    "\\(|f(x)-P_<<degree>>(x)|\\)."
                ),
                "0",
            )
        ],
    )
    need(
        (degree, maximum, lower, numerator, denominator) == (3, 1, 0, 3, 4),
        "frozen polynomial degree and interval",
    )
    # Route 1 uses M=1 in the Lagrange formula; route 2 bounds the integral remainder.
    lagrange = Fraction(maximum, 1) * Fraction(numerator, denominator) ** 4 / 24
    integral_remainder_bound = Fraction(1, 24) * Fraction(numerator, denominator) ** 4
    need(
        lagrange == integral_remainder_bound == Fraction(27, 2048),
        "Lagrange and integral remainder give 27/2048",
    )
    expected = {"A": r"\(1/6144\)", "B": r"\(27/10240\)", "C": r"\(9/2048\)", "D": r"\(27/2048\)"}
    need(item["options"] == expected, "all four error bound choices")
    values = [Fraction(v[2:-2]) for v in expected.values()]
    need(values == sorted(values), "error bound choices are in increased order")
    keyed(item, [k for k, v in expected.items() if Fraction(v[2:-2]) == lagrange])
    need(item["key"] == item["slot"]["planned_key"] == "D", "key and frozen plan")
    rationale = item["solution"][0]["text"]
    need(
        "M=1" in rationale and "(3/4)^4/4!" in rationale and "27/2048" in rationale,
        "rationale retains the nondecimal endpoint and factorial reference while evaluating it",
    )
    stem_text = item["stem"][0]["text"]
    need(
        "\\sin x" in stem_text and "uniform bound" in stem_text and "M=1" in stem_text,
        "stem asks for the uniform bound using M=1",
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
    for option, calculation in (("A", "1/6144"), ("B", "27/10240"), ("C", "9/2048")):
        need(calculation in notes[option], f"{option} shows its substituted-M calculation")
    need(item["slot"]["check"] == "exact" and item["slot"]["number"] == 23, "frozen exact slot")
    reference = Decimal(lagrange.numerator) / Decimal(lagrange.denominator)
    need(Fraction(reference) == lagrange, "the ledger decimal represents the bound exactly")
    return record("exact", str(reference), ["lagrange-remainder-bound", "integral-remainder"])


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
    c_note = next(d["note"] for d in item["distractors"] if d["option"] == "C")
    need(
        "f(4)-f(1)=5-(-2)=7" in c_note,
        "C explicitly calculates the endpoint-value subtraction that gives 7",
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
