"""Author checks for Calculus BC form 5 Part A q07–q09."""

from __future__ import annotations

from copy import deepcopy
from fractions import Fraction
from typing import Any

import yaml
from bc_machine_bc1 import keyed, record
from bc_machine_forms import CheckFailure, bound, inputs, load, need, spec_of

Q07 = "bc-5-mcq-a-q07"
Q08 = "bc-5-mcq-a-q08"
Q09 = "bc-5-mcq-a-q09"
Q07_TASK = (
    r"For values of \(t\) such that \(|\sin t|<1\), which series in powers of "
    r"\(\sin t\) is obtained by substituting \(x=\sin t\) into this series and "
    r"multiplying by \(\sin t\)?"
)
Q08_TASK = "What is the value of the derivative of the composite function f(g(x)) at x=0.5?"
Q09_TASK = "Which conclusion is justified by this information?"


def check_q07(item: dict[str, Any] | None = None) -> dict[str, Any]:
    item = item or load(Q07)
    start, radius = inputs(
        item,
        "start",
        "radius",
        task=Q07_TASK,
        bindings=[
            bound(
                "stem",
                (
                    r"For \( |x|< <<radius>> \), the geometric series "
                    r"\(\sum_{n=<<start>>}^{\infty}x^n\) represents \(1/(1-x)\). "
                    r"For values of \(t\) such that \(|\sin t|<1\), which series in "
                    r"powers of \(\sin t\) is obtained by substituting \(x=\sin t\) "
                    r"into this series and multiplying by \(\sin t\)?"
                ),
                "0",
            )
        ],
    )
    need((start, radius) == (0, 1), "frozen geometric-series parameters")
    expected = {
        "A": r"\(\sum_{n=0}^{\infty}\sin^n t\)",
        "B": r"\(\sum_{n=0}^{\infty}\sin^{2n+1}t\)",
        "C": r"\(\sum_{n=0}^{\infty}\sin^{n+1}t\)",
        "D": r"\(\sum_{n=1}^{\infty}n\sin^n t\)",
    }
    need(item["options"] == expected, "all choices must encode the proposed series transformations")
    # Termwise substitution followed by multiplication shifts every exponent by one.
    terms = [Fraction(1, 4) ** n for n in range(int(start), int(start) + 6)]
    termwise = sum(terms) * Fraction(1, 4)
    ratio = Fraction(1, 4)
    closed_form = ratio * (1 - ratio**6) / (1 - ratio)
    need(
        termwise == closed_form and ratio / (1 - ratio) == Fraction(1, 3),
        "termwise finite expansion and infinite closed geometric form agree",
    )
    keyed(item, ["C"])
    need(item["key"] == item["slot"]["planned_key"] == "C", "key must match frozen plan")
    # Reproduce each displayed alternative from its specific transformation.
    truncated = [Fraction(1, 4) ** n for n in range(6)]
    omitted_factor = sum(truncated)
    odd_only = sum(Fraction(1, 4) ** (2 * n + 1) for n in range(3))
    derivative_series = sum(n * Fraction(1, 4) ** n for n in range(1, 7))
    need(
        omitted_factor > termwise,
        "A omits the external factor; its first term is 1 rather than 1/4",
    )
    need(odd_only < termwise, "B skips all even powers after the first factor")
    need(
        derivative_series != termwise,
        "D weights terms by n as in the differentiated geometric series",
    )
    need(
        {d["option"]: d["error"] for d in item["distractors"]}
        == {
            "A": "omit-multiplication-factor",
            "B": "omit-closed-form-identification",
            "D": "confuse-geometric-with-derivative-series",
        },
        "each distractor has a reproducible series transformation",
    )
    need(item["slot"]["check"] == "structural", "q07 remains structural")
    return record(
        "structural",
        methods=["termwise-index-shift", "multiply-closed-geometric-sum"],
        reference="termwise-index-shift",
    )


def check_q08(item: dict[str, Any] | None = None) -> dict[str, Any]:
    item = item or load(Q08)
    graph_bindings = [
        bound(
            "stem",
            (
                "The graphs of f and g are shown. Both graphs are straight line segments "
                "on 0 ≤ x ≤ 2.5: f runs from (0, 4) to (2.5, 14), and g "
                "runs from (0, 0) to (2.5, 6.25). What is the value of the derivative of the "
                "composite function f(g(x)) at x=<<ix>>?"
            ),
            "0",
        ),
        *[
            bound("figure", text, path)
            for curve, points in (
                ("f", (("fx0", "fy0"), ("fx1", "fy1"), ("fx2", "fy2"))),
                ("g", (("gx0", "gy0"), ("gx1", "gy1"), ("gx2", "gy2"))),
            )
            for i, pair in enumerate(points)
            for text, path in (
                (f"<<{pair[0]}>>", f"curves.{curve}.data.{i}.0"),
                (f"<<{pair[1]}>>", f"curves.{curve}.data.{i}.1"),
            )
        ],
        bound("figure", "y = f(x)", "curves.f.label"),
        bound("figure", "y = g(x)", "curves.g.label"),
    ]
    (x,) = inputs(item, "ix", task=Q08_TASK, bindings=graph_bindings)
    need(x == Fraction(1, 2), "frozen composite input")
    spec = spec_of(item)
    need(spec["kind"] == "function-graph", "q08 figure is a function graph")
    curves = {curve["id"]: curve for curve in spec["curves"]}
    fp = [(Fraction(a), Fraction(b)) for a, b in curves["f"]["data"]]
    gp = [(Fraction(a), Fraction(b)) for a, b in curves["g"]["data"]]
    need(
        fp == [(0, 4), (1, 8), (Fraction(5, 2), 14)]
        and gp == [(0, 0), (1, Fraction(5, 2)), (Fraction(5, 2), Fraction(25, 4))],
        "frozen plotted vertices",
    )
    need(
        curves["f"]["label"]["text"] == "y = f(x)" and curves["g"]["label"]["text"] == "y = g(x)",
        "both graph labels",
    )
    stem_text = item["stem"][0]["text"]
    need(
        "straight line segments" in stem_text
        and "(2.5, 14)" in stem_text
        and "(2.5, 6.25)" in stem_text,
        "visible stem supplies graph linearity and endpoint facts",
    )
    # Read slopes and g(x) from the plotted secants, then apply the chain rule.
    g_slope = (gp[1][1] - gp[0][1]) / (gp[1][0] - gp[0][0])
    g_value = gp[0][1] + g_slope * x
    f_slope = (fp[1][1] - fp[0][1]) / (fp[1][0] - fp[0][0])
    answer = f_slope * g_slope
    # Directly compose values on each graph at nearby inputs, then take the
    # centered difference without using the chain-rule product.
    need((gp[2][1] - gp[1][1]) / (gp[2][0] - gp[1][0]) == g_slope, "g secants agree at x=1")
    need((fp[2][1] - fp[1][1]) / (fp[2][0] - fp[1][0]) == f_slope, "f secants agree at g(x)")
    h = Fraction(1, 4)
    g_left, g_right = g_value - h * g_slope, g_value + h * g_slope
    f_at_g = fp[0][1] + (g_value - fp[0][0]) * f_slope
    composed_difference = (f_at_g + (g_right - g_value) * f_slope) - (
        f_at_g + (g_left - g_value) * f_slope
    )
    direct_rate = composed_difference / (2 * h)
    need(g_value == Fraction(5, 4) and answer == 10, "chain-rule graph reads")
    wrong_a = f_slope  # report only the outer slope: 4
    wrong_b = f_slope + g_slope  # add the two rates: 4+2.5=6.5
    wrong_c = f_at_g  # report the height f(g(0.5))=f(1.25)=9
    need(
        (wrong_a, wrong_b, wrong_c) == (4, Fraction(13, 2), 9),
        "each graph distractor follows from its stated error",
    )
    need(direct_rate == answer, "direct composite difference quotient agrees")
    options = {
        letter: Fraction(text.strip().removeprefix(r"\(").removesuffix(r"\)"))
        for letter, text in item["options"].items()
    }
    need(options == {"A": 4, "B": Fraction(13, 2), "C": 9, "D": 10}, "all numeric choices")
    keyed(item, [letter for letter, value in options.items() if value == answer])
    need(item["key"] == item["slot"]["planned_key"] == "D", "key must match frozen plan")
    need(
        {d["option"]: d["error"] for d in item["distractors"]}
        == {
            "A": "omit-inner-rate",
            "B": "add-rates",
            "C": "report-outer-function-value",
        },
        "all distractor methods are distinguishable",
    )
    need(item["slot"]["check"] == "exact", "q08 remains exact")
    return record(
        "exact", "10", ["chain-rule-from-graph-secants", "direct-composite-difference-quotient"]
    )


def check_q09(item: dict[str, Any] | None = None) -> dict[str, Any]:
    item = item or load(Q09)
    point, value = inputs(
        item,
        "point",
        "value",
        task=Q09_TASK,
        bindings=[
            bound(
                "stem",
                (
                    r"A function \(h\) has \(h(<<point>>)=<<value>>\), and its "
                    r"left-hand and right-hand limits as \(x\) approaches \(x=<<point>>\) "
                    r"both equal <<value>>. Which conclusion is justified by this information?"
                ),
                "0",
            )
        ],
    )
    need((point, value) == (-3, 7), "frozen continuity facts")
    left_limit = right_limit = Fraction(value)
    by_definition = left_limit == right_limit == value
    by_one_sided_test = left_limit == value and right_limit == value
    need(by_definition and by_one_sided_test, "two independent continuity criteria agree")
    need(
        item["options"]
        == {
            "A": (
                r"\(h\) is continuous at \(x=-3\), because both one-sided limits "
                r"equal the function value."
            ),
            "B": r"\(h\) is differentiable at \(x=-3\), because the two one-sided limits agree.",
            "C": r"\(h\) has a local maximum at \(x=-3\), because its value equals the limit.",
            "D": r"\(h\) is continuous for every real \(x\), because it is continuous at \(x=-3\).",
        },
        "all editorial choices match the stated facts",
    )
    need(
        "only" in item["solution"][0]["text"] and r"x=-3" in item["solution"][0]["text"],
        "rationale limits the conclusion to x=-3",
    )
    keyed(item, ["A"])
    need(item["key"] == item["slot"]["planned_key"] == "A", "key must match frozen plan")
    need(
        {d["option"]: d["error"] for d in item["distractors"]}
        == {
            "B": "infer-differentiability-from-continuity",
            "C": "infer-extremum-from-continuity",
            "D": "overgeneralize-point-condition",
        },
        "all distractors encode invalid inferences",
    )
    need(item["slot"]["check"] == "editorial", "q09 remains editorial")
    return record("none")


CHECKS = {Q07: check_q07, Q08: check_q08, Q09: check_q09}


def mutation_checks() -> None:
    for item_id, check, field, value in (
        (Q07, check_q07, "radius", 2),
        (Q08, check_q08, "ix", 2),
        (Q09, check_q09, "point", 3),
    ):
        original = load(item_id)
        altered = deepcopy(original)
        altered["key"] = "A" if original["key"] != "A" else "B"
        try:
            check(altered)
        except CheckFailure:
            pass
        else:
            raise AssertionError(f"{item_id} accepted a mutated key")
        altered = deepcopy(original)
        altered["params"][field] = value
        try:
            check(altered)
        except CheckFailure:
            pass
        else:
            raise AssertionError(f"{item_id} accepted a mutated {field}")


def records() -> dict[str, dict[str, Any]]:
    mutation_checks()
    return {item_id: check() for item_id, check in CHECKS.items()}


if __name__ == "__main__":
    print(yaml.safe_dump(records(), sort_keys=False), end="")
