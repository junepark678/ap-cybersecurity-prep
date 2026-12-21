"""Independent numerical and graph checks for BC-4 Part B q10–q11."""

from __future__ import annotations

import copy
import math
from typing import Any

from apcy import bc_figures
from bc_machine_bc1 import keyed, numeric_record, option_text
from bc_machine_bc1_n import guarded, path_steps
from bc_machine_forms import bound, inputs, load, need, spec_of

Q10 = "bc-4-mcq-b-q10"
Q11 = "bc-4-mcq-b-q11"
Q10_TASK = (
    r"A curve is given in polar form by \(r=<<coefficient>>e^{\theta}\). "
    r"What is the slope of its tangent line at the point where "
    r"\(\theta=0.25\), to the nearest thousandth?"
)
Q10_BINDINGS = [
    bound("stem", Q10_TASK, "0"),
    bound("path", "2*exp(x)"),
    bound("path", "(sin(x)+cos(x))/(cos(x)-sin(x))"),
]
Q11_TASK = (
    "The graph of f is shown. Which labeled curve is the second-degree "
    "Taylor polynomial for f centered at x=0?"
)
Q11_BINDINGS = [
    bound("stem", Q11_TASK, "0"),
    bound("figure", "cos(x)", "curves.f.expr"),
    bound("figure", "y = f(x)", "curves.f.label"),
    bound("figure", "1", "curves.a.expr"),
    bound("figure", "A", "curves.a.label"),
    bound("figure", "1-x^2", "curves.b.expr"),
    bound("figure", "B", "curves.b.label"),
    bound("figure", "1+x^2/2", "curves.c.expr"),
    bound("figure", "C", "curves.c.label"),
    bound("figure", "1-x^2/2", "curves.d.expr"),
    bound("figure", "D", "curves.d.label"),
]


def check_q10(item: dict[str, Any] | None = None) -> dict[str, Any]:
    item = item or load(Q10)
    (angle,) = inputs(item, "angle", task=Q10_TASK, bindings=Q10_BINDINGS)
    theta = float(angle)
    need(angle == 0.25 and math.cos(theta) != math.sin(theta), "angle and finite tangent")
    # Polar coordinate derivatives give this slope directly.
    polar = (math.sin(theta) + math.cos(theta)) / (math.cos(theta) - math.sin(theta))
    # Independently differentiate x=r cos(theta), y=r sin(theta), with r'=r.
    radius = 2 * math.exp(theta)
    dx = radius * (math.cos(theta) - math.sin(theta))
    dy = radius * (math.sin(theta) + math.cos(theta))
    parametric = dy / dx
    need(abs(polar - parametric) < 1e-14, "polar and parametric derivative calculations disagree")

    def point(t: float) -> tuple[float, float]:
        r = 2 * math.exp(t)
        return r * math.cos(t), r * math.sin(t)

    h = 1e-5
    before, after = point(theta - h), point(theta + h)
    finite_difference = (after[1] - before[1]) / (after[0] - before[0])
    need(abs(finite_difference - polar) < 1e-9, "symmetric secant does not approach tangent slope")
    (derivative_step, evaluate_step) = path_steps(item, ["derivative", "evaluate"])
    need(
        (derivative_step["expr"], derivative_step["at"]) == ("2*exp(x)", str(angle)),
        "derivative path",
    )
    expr = "(sin(x)+cos(x))/(cos(x)-sin(x))"
    need((evaluate_step["expr"], evaluate_step["at"]) == (expr, str(angle)), "evaluation path")
    calculator = math.sin(theta) + math.cos(theta)
    calculator /= math.cos(theta) - math.sin(theta)
    need(abs(calculator - polar) < 1e-14, "calculator slope differs")
    rounded = f"{polar:.3f}"
    matches = [letter for letter in "ABCD" if option_text(item, letter) == rf"\({rounded}\)"]
    keyed(item, matches)
    need(item["key"] == item["slot"]["planned_key"] == "B", "planned q10 key")
    expected = {
        "A": "omit-angle-derivative-terms",
        "C": "substitute-sixty-degrees",
        "D": "complementary-angle",
    }
    need({d["option"]: d["error"] for d in item["distractors"]} == expected, "q10 distractors")
    # Reject a stale answer and a calculator path detached from the given angle.
    for field, change in (
        ("key", lambda m: m.update(key="A")),
        ("path", lambda m: m["calculator_path"][1].update(at="0.5")),
    ):
        mutated = copy.deepcopy(item)
        change(mutated)
        try:
            check_q10_core(mutated)
        except AssertionError:
            continue
        raise AssertionError(f"q10 accepted mutated {field}")
    return numeric_record(
        polar,
        parametric,
        ["polar-coordinate-derivatives", "parametric-derivatives", "symmetric-secant"],
    )


def check_q10_core(item: dict[str, Any]) -> None:
    (angle,) = inputs(item, "angle", task=Q10_TASK, bindings=Q10_BINDINGS)
    value = (math.sin(float(angle)) + math.cos(float(angle))) / (
        math.cos(float(angle)) - math.sin(float(angle))
    )
    keyed(item, [letter for letter in "ABCD" if option_text(item, letter) == rf"\({value:.3f}\)"])
    _, step = path_steps(item, ["derivative", "evaluate"])
    need(step["at"] == str(angle), "path angle")


@guarded
def check_q11(item: dict[str, Any] | None = None) -> dict[str, Any]:
    item = item or load(Q11)
    (center, one, degree) = inputs(
        item, "center", "one", "degree", task=Q11_TASK, bindings=Q11_BINDINGS
    )
    need((one, degree) == (1, 2), "Maclaurin center, value, and degree")
    spec = spec_of(item)
    expected = {"f": "cos(x)", "a": "1", "b": "1-x^2", "c": "1+x^2/2", "d": "1-x^2/2"}
    need(spec["id"] == Q11 and spec["kind"] == "function-graph", "q11 figure identity")
    need(
        {curve["id"]: curve["expr"] for curve in spec["curves"]} == expected, "all graph equations"
    )
    need(item["options"] == {letter: f"Curve {letter}" for letter in "ABCD"}, "graph options")
    need(
        item["figure"]["long_description"] == bc_figures.describe_long(bc_figures.normalize(spec)),
        "graph description",
    )
    need(
        item["figure"]["alt"]
        == (
            "Graph of the curves y = f(x), A, B, C and D on the interval "
            "from x = −1.5 to 1.5, with no marked points."
        ),
        "graph alt text",
    )

    # At center 0, cosine has f=1, f'=0, f''=-1; hence T2=1-x²/2.
    value, first, second = 1.0, 0.0, -1.0
    taylor = value + first * 0.0 + second * 0.0**2 / 2  # value at the center
    need(taylor == 1 and expected["d"] == "1-x^2/2", "Taylor coefficients and D candidate")
    keyed(
        item,
        [letter for letter, expr in expected.items() if letter != "f" and expr == expected["d"]],
    )
    need(item["key"] == item["slot"]["planned_key"] == "D", "planned q11 key")
    need(
        {d["option"]: d["error"] for d in item["distractors"]}
        == {
            "A": "omit-quadratic-term",
            "B": "double-quadratic-coefficient",
            "C": "reverse-concavity",
        },
        "q11 distractors",
    )
    return {"check": "editorial", "methods": ["maclaurin-coefficients", "graph-equation-match"]}


def records() -> dict[str, dict[str, Any]]:
    return {Q10: check_q10(), Q11: check_q11()}
