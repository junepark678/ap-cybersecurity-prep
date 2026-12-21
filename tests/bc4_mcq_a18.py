"""Editorial recomputation for Calculus BC form 4 Part A q18."""

from __future__ import annotations

from typing import Any

from apcy import bc_items, bc_calc_expr
from bc_machine_bc1 import keyed, record
from bc_machine_forms import bound, inputs, load, need, spec_of

Q18 = "bc-4-mcq-a-q18"
TASK = "Which graph could be the graph of f?"
GRAPH_BINDINGS = {
    "A": "x^3/3-x^2/2-2*x",
    "B": "-x^3/3+x^2/2+2*x",
    "C": "x^4/4-3*x^2/2-2*x",
    "D": "x^2/2+x",
}
BINDINGS = [
    bound("stem", r"The table gives the sign of \(f'(x)\) for a differentiable function \(f\). Which graph could be the graph of \(f\)?", "0"),
    *[bound("figure", text, f"graphs.{letter.lower()}") for letter, text in GRAPH_BINDINGS.items()],
]


def check_q18(item: dict[str, Any] | None = None) -> dict[str, Any]:
    item = item or load(Q18)
    stationary, minimum = inputs(item, "stationary", "minimum", task=TASK, bindings=BINDINGS)
    need(stationary < minimum, "stationary point precedes minimum")
    need(item["slot"]["check"] == "editorial", "the frozen slot requires editorial review")
    need(item["slot"]["seconds"] == 120 and item["slot"]["number"] == 18, "preserve frozen slot timing and position")
    need(item["options"] == {k: f"Graph {k}" for k in "ABCD"}, "panel choices")
    spec = spec_of(item)
    values = bc_items.param_values(item)
    rendered = {k: bc_items.render_binding(v, values) for k, v in GRAPH_BINDINGS.items()}
    need(spec["graphs"] == rendered, "figure expressions must match bound choices")
    need(item["figure"]["spec"].endswith("bc-4-mcq-a-q18.fig.yaml"), "figure spec linkage")

    lo, hi = map(float, spec["window"]["x"])
    s, m = float(stationary), float(minimum)
    need(lo < s < m < hi, "both stationary locations are visible in the window")
    # Differentiate the plotted expressions using symmetric secants around each boundary.
    def slope(expression: str, x: float) -> float:
        f = bc_calc_expr.compile_expr(expression)
        h = 1e-4
        return (f(x + h) - f(x - h)) / (2 * h)

    probes = [lo + (s - lo) / 2, (s + m) / 2, m + (hi - m) / 2]
    expected = [-1, -1, 1]
    signs: dict[str, list[int]] = {}
    for letter, expression in rendered.items():
        signs[letter] = [1 if slope(expression, x) > 0 else -1 for x in probes]
    matches = [letter for letter, chart in signs.items() if chart == expected]
    keyed(item, matches)
    need(item["key"] == item["slot"]["planned_key"] == "C", "key must follow the sign table and frozen plan")
    need(signs["A"] == [1, -1, 1], "A has an extra maximum at the stationary location")
    need(signs["B"] == [1, 1, -1], "B reverses the required sign pattern")
    need(signs["D"] == [-1, 1, 1], "D changes sign at the stationary location")
    errors = {d["option"]: d["error"] for d in item["distractors"]}
    need(errors == {"A": "treat-zero-as-sign-change", "B": "miss-negative-to-positive-change", "D": "confuse-stationary-point-with-minimum"}, "distractor diagnoses")
    return record("none")


def records() -> dict[str, dict[str, Any]]:
    return {Q18: check_q18()}
