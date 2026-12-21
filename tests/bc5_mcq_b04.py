"""Author-side checks for BC-5 MCQ B04–B06."""

from __future__ import annotations

import math
from copy import deepcopy
from fractions import Fraction
from typing import Any

import pytest
from apcy import bc_figures
from bc4_mcq_b01 import check_error_names
from bc_machine_bc1 import keyed, num, numeric_record, record
from bc_machine_bc1_n import compiled, key_matches, named_options, path_steps, premature
from bc_machine_forms import CheckFailure, _form_items, bound, inputs, load, need, spec_of
from bc_machine_lib import derivative, gauss_kronrod, round_half

Q04, Q05, Q06 = (f"bc-5-mcq-b-q{i:02}" for i in range(4, 7))
TASK04 = r"What is \(g'(2)\) to the nearest thousandth?"
TASK05 = "What is the absolute error of this approximation, rounded to three decimal places?"
TASK06 = (
    r"Which statement correctly identifies and justifies a relative maximum of \(f\) "
    "in the interior of the interval shown?"
)


def check_q04(item: dict[str, Any]) -> dict[str, Any]:
    coefficient, power, constant, point = inputs(
        item,
        "coefficient",
        "power",
        "constant",
        "input",
        task=TASK04,
        bindings=[
            bound("stem", r"Let \(g(x)=\ln(<<coefficient>>x^{<<power>>}+<<constant>>)\)."),
            bound("stem", r"What is \(g'(<<input>>)\) to the nearest thousandth?"),
            bound("path", "ln(<<coefficient>>*x^<<power>>+<<constant>>)"),
        ],
    )
    need(
        coefficient > 0 and power.denominator == 1 and power > 1 and constant > 0 and point > 0,
        "smooth logarithmic composite near the evaluation point",
    )
    inner = coefficient * point ** int(power) + constant
    slope = coefficient * power * point ** (int(power) - 1)
    value = float(slope / inner)
    key_matches(item, value)

    (step,) = path_steps(item, ["derivative"])
    need(
        step["expr"] == f"ln({num(coefficient)}*x^{num(power)}+{num(constant)})"
        and step["at"] == num(point),
        "calculator differentiates the bound function at the bound point",
    )
    replay = derivative(compiled(step["expr"]), float(step["at"]))
    need(step["reads"] == f"The derivative value is approximately {replay:.6f}.", "readout")
    key_matches(item, replay)
    named_options(
        item,
        {
            "B": float((slope + constant) / inner),
            "C": float(slope / (coefficient * point + constant)),
            "D": math.log(float(inner)),
        },
    )
    check_error_names(
        item,
        {
            "B": "retain-additive-constant-in-derivative",
            "C": "omit-square-in-denominator",
            "D": "evaluate-function-instead-of-derivative",
        },
    )
    premature(round_half(float(slope)) / round_half(float(inner)), item)
    premature(round_half(replay), item)
    need(item["key"] == item["slot"]["planned_key"] == "A", "frozen q04 key")
    need(item["slot"]["check"] == "numeric", "frozen q04 check")
    return numeric_record(value, replay, ["analytic-chain-rule", "richardson-central-difference"])


def check_q05(item: dict[str, Any]) -> dict[str, Any]:
    center, target = inputs(
        item,
        "center",
        "input",
        task=TASK05,
        bindings=[
            bound(
                "stem",
                r"Use the linearization of \(f(x)=e^x\) at \(x=<<center>>\) "
                r"to approximate \(e^{<<input>>}\). " + TASK05,
            ),
            bound("path", "exp(<<input>>)"),
        ],
    )
    need(0 <= center < target, "the tangent is evaluated to the right of its center")
    a, x = float(center), float(target)
    height, distance = math.exp(a), float(target - center)
    actual = math.exp(x)
    tangent = height * (1 + distance)
    value = abs(actual - tangent)
    key_matches(item, value)

    # The exact Taylor remainder is the integral of (x-t) f''(t).
    remainder = gauss_kronrod(lambda t: (x - t) * math.exp(t), a, x)
    (step,) = path_steps(item, ["evaluate"])
    need(step["expr"] == f"exp({num(target)})", "calculator evaluates the bound input")
    replay = compiled(step["expr"])(0)
    need(abs(actual - replay) <= 1e-12, "calculator exponential agrees with the reference")
    need(step["reads"] == f"The exponential value is approximately {replay:.6f}.", "readout")
    key_matches(item, abs(replay - tangent))
    named_options(
        item,
        {"B": abs(actual - height * (1 + 2 * distance)), "C": abs(actual - height), "D": actual},
    )
    check_error_names(
        item,
        {
            "B": "double-count-tangent-increment",
            "C": "use-constant-approximation",
            "D": "report-function-value",
        },
    )
    rounded_height = round_half(height)
    rounded_tangent = round_half(rounded_height + round_half(rounded_height * round_half(distance)))
    premature(abs(round_half(replay) - rounded_tangent), item)
    need(item["key"] == item["slot"]["planned_key"] == "A", "frozen q05 key")
    need(item["slot"]["check"] == "numeric", "frozen q05 check")
    return numeric_record(
        value, remainder, ["exponential-minus-tangent", "integral-taylor-remainder"]
    )


def check_q06(item: dict[str, Any]) -> dict[str, Any]:
    first, middle, last, divisor, lower, upper = inputs(
        item,
        "left_zero",
        "middle_zero",
        "right_zero",
        "divisor",
        "lower",
        "upper",
        task=TASK06,
        bindings=[
            bound("stem", r"The graph shows \(y=f'(x)\) on \([<<lower>>,<<upper>>]\)."),
            bound("stem", TASK06),
            bound("figure", "y = f′(x)", "curves.fprime.label"),
            bound(
                "figure",
                "(x-(<<left_zero>>))*(x-(<<middle_zero>>))*(x-(<<right_zero>>))/<<divisor>>",
                "curves.fprime.expr",
            ),
        ],
    )
    roots = first, middle, last
    need(lower < first < middle < last < upper and divisor > 0, "three ordered simple zeros")

    def rate(x: Fraction) -> Fraction:
        return math.prod(x - zero for zero in roots) / divisor

    spec = spec_of(item)
    (curve,) = spec["curves"]
    need(list(map(Fraction, curve["domain"])) == [lower, upper], "graph shows the stated interval")
    need(
        [(p["curve"], Fraction(p["x"]), Fraction(p["y"]), p["mark"]) for p in spec["points"]]
        == [("fprime", x, rate(x), "filled") for x in (lower, *roots, upper)],
        "graph marks all zeros and the endpoints on the curve",
    )
    need(
        all((x / Fraction(spec["grid"]["step"])).denominator == 1 for x in roots),
        "the required readings lie on the grid",
    )
    root = _form_items(Q06)
    need(
        not bc_figures.check_files(root / item["figure"]["spec"], root / item["figure"]["svg"]),
        "figure read-back",
    )
    drawing = bc_figures.load_spec(root / item["figure"]["spec"])
    need(
        item["figure"]["alt"] == bc_figures.describe_alt(drawing)
        and item["figure"]["long_description"] == bc_figures.describe_long(drawing),
        "accessible descriptions match the graph",
    )

    # A polynomial with just these roots has constant sign between consecutive roots.
    edges = lower, *roots, upper
    signs = [rate((a + b) / 2) > 0 for a, b in zip(edges[:-1], edges[1:], strict=True)]
    need(signs == [False, True, False, True], "relative minimum, maximum, minimum")
    # The peak of the derivative lies in its strictly positive lobe between the first two roots.
    need(rate((first + middle) / 2) > 0 and rate(first) == rate(middle) == 0, "positive peak")
    options = {
        "A": rf"At \(x={num(first)}\), because \(f'\) changes from positive to negative.",
        "B": rf"At \(x={num(last)}\), because \(f'\) is negative immediately to its left.",
        "C": rf"At \(x={num(middle)}\), because \(f'\) changes from positive to negative.",
        "D": r"At the relative maximum of \(f'\), because \(f'\) changes from "
        "increasing to decreasing.",
    }
    need(item["options"] == options, "the four graph statements")
    check_error_names(
        item,
        {
            "A": "reverse-left-crossing",
            "B": "use-only-left-derivative-sign",
            "D": "confuse-function-maximum-with-derivative-maximum",
        },
    )
    keyed(item, ["C"])
    need(item["slot"]["planned_key"] == "C" and item["slot"]["check"] == "editorial", "frozen q06")
    return record("none")


CHECKS = {Q04: check_q04, Q05: check_q05, Q06: check_q06}


def mutation_checks() -> None:
    for item_id, parameter in ((Q04, "coefficient"), (Q05, "input"), (Q06, "lower")):
        original = load(item_id)
        changed_param = deepcopy(original)
        changed_param["params"][parameter] = 9
        variants = [
            ({**original, "key": "B"}, "keyed option"),
            (changed_param, "is not written"),
        ]
        for letter in original["options"]:
            changed = deepcopy(original)
            changed["options"][letter] = r"\(9.999\)"
            variants.append((changed, "option|graph statements"))
        if "calculator_path" in original:
            changed = deepcopy(original)
            changed["calculator_path"][0]["reads"] = "The calculator returns 0."
            variants.append((changed, "readout"))
        for changed, message in variants:
            with pytest.raises(CheckFailure, match=message):
                CHECKS[item_id](changed)

    # Coordinated edits pass the stem and path bindings but leave stale math or a stale graph.
    changed = load(Q04)
    changed["params"]["coefficient"] = 3
    changed["stem"][0]["text"] = changed["stem"][0]["text"].replace("2x", "3x")
    changed["calculator_path"][0]["expr"] = "ln(3*x^2+3)"
    with pytest.raises(CheckFailure, match="keyed option"):
        check_q04(changed)

    changed = load(Q05)
    changed["params"]["input"] = "0.25"
    changed["stem"][0]["text"] = changed["stem"][0]["text"].replace("0.2", "0.25")
    changed["calculator_path"][0]["expr"] = "exp(0.25)"
    with pytest.raises(CheckFailure, match="keyed option"):
        check_q05(changed)

    changed = load(Q06)
    changed["params"]["lower"] = "-2.6"
    changed["stem"][0]["text"] = changed["stem"][0]["text"].replace("-2.5", "-2.6")
    with pytest.raises(CheckFailure, match="graph shows the stated interval"):
        check_q06(changed)


def records() -> dict[str, dict[str, Any]]:
    rows = {item_id: checker(load(item_id)) for item_id, checker in CHECKS.items()}
    mutation_checks()
    return rows


def test_records_and_mutations() -> None:
    assert len(records()) == 3
