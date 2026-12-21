"""Author checks for Calculus BC form 5 Part A q13–q15."""

from __future__ import annotations

import math
from copy import deepcopy
from typing import Any

import yaml
from bc_machine_bc1 import keyed, record
from bc_machine_forms import CheckFailure, bound, inputs, load, need, spec_of

Q13 = "bc-5-mcq-a-q13"
Q14 = "bc-5-mcq-a-q14"
Q15 = "bc-5-mcq-a-q15"
TASK13 = r"What population value does the solution approach as \(x\) increases without bound?"
TASK14 = r"What is the \(x\)-coordinate of the particle at time \(t=2\)?"
TASK15 = r"Which integral gives the length of the curve from \(t=0\) to \(t=1\)?"


def _check_q13(item: dict[str, Any]) -> dict[str, Any]:
    growth, capacity, initial, start, end, unit = inputs(
        item,
        "growth_factor",
        "capacity",
        "initial",
        "start_time",
        "end_time",
        "unit_factor",
        task=TASK13,
        bindings=[
            bound(
                "stem",
                r"The solution to \(\frac{dP}{dx}=<<growth_factor>>P(1-P/<<capacity>>)\) "
                r"is graphed for \(x\geq<<start_time>>\), with the plotted portion from "
                r"\(x=<<start_time>>\) to \(x=<<end_time>>\). What population value "
                r"does the solution approach as \(x\) increases without bound?",
                "0",
            ),
            bound(
                "figure",
                "<<capacity>>/(1+((<<capacity>>/<<initial>>)-<<unit_factor>>)*exp(-<<growth_factor>>*x))",
                "curves.p.expr",
            ),
            bound("figure", "y = P(x)", "curves.p.label"),
        ],
    )
    need(
        (growth, capacity, initial, start, end, unit) == (0.25, 12, 3, 0, 8, 1),
        "frozen logistic parameters",
    )
    need(
        growth > 0 and 0 < initial < capacity and unit == 1,
        "positive logistic growth from below capacity",
    )
    spec = spec_of(item)
    need(spec["kind"] == "function-graph", "q13 requires a function graph")
    curve = spec["curves"][0]
    need(
        curve["id"] == "p" and curve["domain"] == [start, end],
        "graph spans the stated plotted interval",
    )
    # Route 1: nonzero equilibria satisfy 1-P/K=0.
    equilibrium = capacity
    # Route 2: the explicit logistic solution tends to K as exp(-r*x) tends to zero.
    explicit_limit = capacity / (1 + 0)
    endpoint = capacity / (1 + (capacity / initial - unit) * math.exp(-growth * curve["domain"][1]))
    need(equilibrium == explicit_limit == 12, "equilibrium and explicit-solution limits agree")
    need(
        math.isclose(endpoint, 8.53, abs_tol=0.01),
        "plotted curve endpoint matches the logistic solution",
    )
    need(
        item["options"] == {"A": r"\(3\)", "B": r"\(8\)", "C": r"\(12\)", "D": r"\(18\)"},
        "all population alternatives",
    )
    keyed(item, [k for k, v in item["options"].items() if v == r"\(12\)"])
    need(item["key"] == item["slot"]["planned_key"] == "C", "key and frozen plan")
    need(
        {d["option"]: d["error"] for d in item["distractors"]}
        == {
            "A": "use-initial-population-as-limit",
            "B": "confuse-intermediate-height-with-limit",
            "D": "add-half-capacity",
        },
        "all distractor reasons",
    )
    need(
        "equilibria" in item["solution"][0]["text"]
        and "P=12" in item["solution"][0]["text"],
        "rationale derives the capacity",
    )
    return record("exact", "12", ["solve-logistic-equilibrium", "take-explicit-solution-limit"])


def _check_q14(item: dict[str, Any]) -> dict[str, Any]:
    coefficient, vertical, x0, y0, start, target = inputs(
        item,
        "velocity_coefficient",
        "vertical_velocity",
        "initial_x",
        "initial_y",
        "start_time",
        "target_time",
        task=TASK14,
        bindings=[
            bound(
                "stem",
                r"A particle moves in the plane with velocity "
                r"\(\langle <<velocity_coefficient>>t,<<vertical_velocity>>\rangle\). "
                r"Its position at time \(t=<<start_time>>\) is "
                r"\(\langle <<initial_x>>,<<initial_y>>\rangle\). "
                r"What is the \(x\)-coordinate of the particle at time \(t=<<target_time>>\)?",
                "0",
            )
        ],
    )
    need(
        (coefficient, vertical, x0, y0, start, target) == (2, 3, 1, 2, 0, 2),
        "frozen particle parameters",
    )
    # Route 1: integrate horizontal velocity over the interval.
    displacement = coefficient * (target**2 - start**2) / 2
    by_displacement = x0 + displacement
    # Route 2: integrate to x(t)=coefficient*t^2/2+C and apply x(start)=x0.
    constant = x0 - coefficient * start**2 / 2
    by_position_function = coefficient * target**2 / 2 + constant
    need(
        by_displacement == by_position_function == 5,
        "displacement and position-function methods agree",
    )
    expected = {"A": r"\(3\)", "B": r"\(5\)", "C": r"\(7\)", "D": r"\(9\)"}
    need(item["options"] == expected, "all coordinate alternatives")
    keyed(item, [k for k, v in item["options"].items() if v == r"\(5\)"])
    need(item["key"] == item["slot"]["planned_key"] == "B", "key and frozen plan")
    need(
        {d["option"]: d["error"] for d in item["distractors"]}
        == {
            "A": "omit-initial-coordinate-and-integrate-wrongly",
            "C": "omit-initial-position",
            "D": "double-displacement",
        },
        "all distractor reasons",
    )
    solution = item["solution"][0]["text"]
    need(
        "[t^2]_0^2=4" in solution and "1+4=5" in solution,
        "rationale integrates and applies the initial position",
    )
    return record("exact", "5", ["integrate-velocity-displacement", "recover-position-function"])


def _check_q15(item: dict[str, Any]) -> dict[str, Any]:
    x_rate, y_coeff, power, start, end = inputs(
        item,
        "x_rate",
        "y_coefficient",
        "y_power",
        "t_start",
        "t_end",
        task=TASK15,
        bindings=[
            bound(
                "stem",
                r"A curve is given parametrically by \(x(t)=<<x_rate>>t\) and "
                r"\(y(t)=<<y_coefficient>>t^<<y_power>>\) for \(<<t_start>>\leq t\leq <<t_end>>\). "
                r"Which integral gives the length of the curve from "
                r"\(t=<<t_start>>\) to \(t=<<t_end>>\)?",
                "0",
            )
        ],
    )
    need((x_rate, y_coeff, power, start, end) == (3, 4, 2, 0, 1), "frozen arc-length parameters")
    dx = x_rate
    dy_coefficient = y_coeff * power
    # Route 1: parametric arc length uses the Euclidean norm of the derivative.
    radicand = (
        dx**2 + (dy_coefficient**2) * start ** (2 * power - 2),
        (dx**2 + dy_coefficient**2 * end ** (2 * power - 2)),
    )
    # Route 2: velocity magnitude is sqrt((dx/dt)^2+(dy/dt)^2) pointwise.
    speed_squared = (dx**2, dx**2 + dy_coefficient**2)
    need(
        radicand == speed_squared == (9, 73),
        "arc-length formula and velocity norm give the same integrand endpoints",
    )
    expected = {
        "A": r"\(\int_0^1 \sqrt{9+16t^2}\,dt\)",
        "B": r"\(\int_0^1 \sqrt{3+8t}\,dt\)",
        "C": r"\(\int_0^1 (3+8t)\,dt\)",
        "D": r"\(\int_0^1 \sqrt{9+64t^2}\,dt\)",
    }
    need(item["options"] == expected, "all arc-length setup alternatives")
    keyed(item, ["D"])
    need(item["key"] == item["slot"]["planned_key"] == "D", "key and frozen plan")
    need(
        {d["option"]: d["error"] for d in item["distractors"]}
        == {
            "A": "square-y-derivative-as-y",
            "B": "square-root-each-coordinate-speed-term",
            "C": "omit-square-root-of-speed",
        },
        "all distractor reasons",
    )
    need(
        "dx/dt=3" in item["solution"][0]["text"] and "dy/dt=8t" in item["solution"][0]["text"],
        "rationale differentiates both coordinates",
    )
    return record(
        "structural", methods=["parametric-arc-length-formula", "velocity-magnitude-integral"]
    )


def mutation_checks() -> None:
    for item_id, check, field, value in (
        (Q13, _check_q13, "capacity", 10),
        (Q14, _check_q14, "target_time", 3),
        (Q15, _check_q15, "y_coefficient", 5),
    ):
        original = load(item_id)
        bad_key = deepcopy(original)
        bad_key["key"] = "A" if original["key"] != "A" else "B"
        try:
            check(bad_key)
        except CheckFailure:
            pass
        else:
            raise AssertionError(f"{item_id} accepted a mutated key")
        bad_param = deepcopy(original)
        bad_param["params"][field] = value
        try:
            check(bad_param)
        except CheckFailure:
            pass
        else:
            raise AssertionError(f"{item_id} accepted an unpropagated {field} mutation")


CHECKS = {Q13: _check_q13, Q14: _check_q14, Q15: _check_q15}


def records() -> dict[str, dict[str, Any]]:
    mutation_checks()
    return {item_id: check(load(item_id)) for item_id, check in CHECKS.items()}


if __name__ == "__main__":
    print(yaml.safe_dump(records(), sort_keys=False), end="")
