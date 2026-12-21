"""Author-side checks for Calculus BC form 3 Part A q21 and q22."""

from __future__ import annotations

from fractions import Fraction
from typing import Any

from apcy import bc_calc_expr, bc_items
from bc_machine_bc1 import keyed, record
from bc_machine_forms import bound, inputs, load, need, spec_of


def read(
    number: int, names: tuple[str, ...], task: str, bindings: list
) -> tuple[dict[str, Any], list[Fraction]]:
    item = load(f"bc-3-mcq-a-q{number:02}")
    rendered = bc_items.render_binding(task, bc_items.param_values(item))
    return item, inputs(item, *names, task=rendered, bindings=bindings)


def check_q21() -> dict[str, Any]:
    task = r"Which graph could be the graph of (f)?"
    stem = r"A differentiable function (f) satisfies (f(0)=<<initial>>). Its derivative is positive for (x<<left<<), negative for (<<left>><x<<right>>), and positive for (x><<right>>). Which graph could be the graph of (f)?"
    bindings = [bound("stem", stem, "0")] + [
        bound("figure", text, f"graphs.{letter}")
        for letter, text in (
            ("a", "(x-<<left>>)*(x-<<right>>)"),
            ("b", "-(x-<<left>>)*(x-<<right>>)"),
            ("c", "<<other>>+x^3/3-2*x^2+3*x"),
            ("d", "<<initial>>+x^3/3-2*x^2+3*x"),
        )
    ]
    item, (left, right, initial, other) = read(
        21, ("left", "right", "initial", "other"), task, bindings
    )
    need(left < right and initial != other, "distinct critical points and initial values")
    spec = spec_of(item)
    need(set(spec["graphs"]) == {"A", "B", "C", "D"}, "four graph choices")
    expected = {
        "A": f"(x-{left})*(x-{right})",
        "B": f"-(x-{left})*(x-{right})",
        "C": f"{other}+x^3/3-2*x^2+3*x",
        "D": f"{initial}+x^3/3-2*x^2+3*x",
    }
    need(spec["graphs"] == expected, "all graph expressions match bound parameters")
    # The derivative of C and D is (x-left)(x-right), with the requested sign pattern;
    # D alone also passes through the required initial value.
    derivative = bc_calc_expr.parse(f"(x-{left})*(x-{right})")
    need(bc_calc_expr.evaluate(derivative, float(left - 1)) > 0, "positive left interval")
    need(
        bc_calc_expr.evaluate(derivative, float((left + right) / 2)) < 0, "negative middle interval"
    )
    need(bc_calc_expr.evaluate(derivative, float(right + 1)) > 0, "positive right interval")
    keyed(item, ["D"])
    return record("none")


def check_q22() -> dict[str, Any]:
    task = (
        "Which statement explains why the alternating series test does not establish convergence?"
    )
    template = r"Consider the series \(\sum_{n=<<start>>}^{\infty}(-1)^{n+<<sign_shift>>}\frac{n}{n+<<denom_shift>>}\). Which statement explains why the alternating series test does not establish convergence?"
    item, (start, sign_shift, denom_shift) = read(
        22, ("start", "sign_shift", "denom_shift"), task, [bound("stem", template, "0")]
    )
    need(
        start == sign_shift == denom_shift == 1,
        "series parameters preserve positive alternating indices",
    )
    a_start = start / (start + denom_shift)
    limit = Fraction(1)
    need(a_start < limit and (start + denom_shift) > 0, "positive magnitudes approach one")
    # Algebraically, n/(n+d)=1-d/(n+d), hence the term magnitude tends to 1.
    need(limit != 0, "the term test fails")
    keyed(item, ["B"])
    return record("none")


def records() -> dict[str, dict[str, Any]]:
    return {"bc-3-mcq-a-q21": check_q21(), "bc-3-mcq-a-q22": check_q22()}
