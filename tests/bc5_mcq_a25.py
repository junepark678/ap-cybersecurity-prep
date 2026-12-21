"""Bound-input checks for Calculus BC form 5 Part A q25–q27."""

from __future__ import annotations

from copy import deepcopy
from fractions import Fraction
from typing import Any

import yaml
from bc_machine_bc1 import keyed, record
from bc_machine_forms import CheckFailure, bound, inputs, load, need, spec_of

Q25 = "bc-5-mcq-a-q25"
Q26 = "bc-5-mcq-a-q26"
Q27 = "bc-5-mcq-a-q27"


def check_q25(item: dict[str, Any]) -> dict[str, Any]:
    start, end, time, power, bend = inputs(
        item,
        "t_start",
        "t_end",
        "time",
        "y_power",
        "bend",
        task="in which direction is the particle moving?",
        bindings=[
            bound(
                "stem",
                r"A particle follows the path shown for "
                r"\(<<t_start>>\leq t\leq <<t_end>>\), with "
                r"\(x(t)=t^2+<<bend>>t\) and \(y(t)=t^<<y_power>>\). "
                r"At \(t=<<time>>\), in which direction is the particle moving?",
                "0",
            ),
            bound("figure", "t^2+<<bend>>*t", "parametric.x"),
            bound("figure", "t^<<y_power>>", "parametric.y"),
            bound("figure", "<<t_start>>", "parametric.domain.0"),
            bound("figure", "<<t_end>>", "parametric.domain.1"),
        ],
    )
    need(
        (start, end, time, power, bend) == (-2, 2, -1, 3, Fraction(1, 10)),
        "frozen parametric path and time",
    )
    # Route 1: differentiate the parameterization at the stated time.
    velocity = (2 * time + bend, power * time ** (power - 1))
    # Route 2: compare positions symmetrically around the time; the positive scale
    # factor does not change the component signs.
    h = Fraction(1, 1000)

    def x(t: Fraction) -> Fraction:
        return t * t + bend * t

    def y(t: Fraction) -> Fraction:
        return t**power

    finite_change = (x(time + h) - x(time - h), y(time + h) - y(time - h))
    need(
        velocity == (Fraction(-19, 10), 3)
        and all(v < 0 for v in (velocity[0], finite_change[0]))
        and all(v > 0 for v in (velocity[1], finite_change[1])),
        "derivatives and local coordinate changes both show up-left motion",
    )
    spec = spec_of(item)
    need(
        spec["kind"] == "parametric-path"
        and spec["parametric"] == {"x": "t^2+0.1*t", "y": "t^3", "domain": [-2, 2]},
        "figure plots the stated path and domain",
    )
    need(
        item["figure"]["long_description"].find("(0.9, −1)") >= 0
        and item["figure"]["long_description"].find("(0, 0)") >= 0
        and item["figure"]["long_description"].find("(1.1, 1)") >= 0,
        "figure description gives correctly ordered checkpoints",
    )
    expected = {
        "A": "Down and to the right.",
        "B": "Up and to the left.",
        "C": "Up and to the right.",
        "D": "Down and to the left.",
    }
    need(item["options"] == expected, "all four direction choices")
    keyed(item, ["B"] if velocity[0] < 0 < velocity[1] else [])
    need(item["key"] == item["slot"]["planned_key"] == "B", "key matches the frozen plan")
    need(
        {d["option"]: d["error"] for d in item["distractors"]}
        == {
            "A": "reverse-horizontal-velocity",
            "C": "use-position-sign-for-horizontal-direction",
            "D": "reverse-vertical-velocity",
        },
        "all distractor diagnoses",
    )
    need(
        {d["option"]: d["note"] for d in item["distractors"]}
        == {
            "A": "Uses a positive horizontal component while correctly identifying "
            "positive vertical velocity.",
            "C": "Treats positive x-position as motion to the right and correctly "
            "identifies positive vertical velocity.",
            "D": "Correctly identifies negative horizontal velocity but treats the "
            "positive vertical velocity as negative.",
        },
        "each distractor explains its direction error",
    )
    rationale = item["solution"][0]["text"]
    need(
        "x'(t)=2t+0.1" in rationale and "y'(t)=3t^2" in rationale and "-1.9" in rationale,
        "rationale uses the correct first derivatives and evaluated velocity",
    )
    need(item["slot"]["check"] == "editorial", "frozen editorial check type")
    return record("editorial")


def check_q26(item: dict[str, Any]) -> dict[str, Any]:
    px, py, power = inputs(
        item,
        "point_x",
        "point_y",
        "parabola_power",
        task="What is the minimum distance",
        bindings=[
            bound(
                "stem",
                r"What is the minimum distance from the point "
                r"\( (<<point_x>>,<<point_y>>) \) to the parabola "
                r"\(y=x^<<parabola_power>>\)?",
                "0",
            )
        ],
    )
    need((px, py, power) == (0, Fraction(17, 4), 2), "frozen point and parabola")
    # Minimize D²(u)=u²+(u²−17/4)²; derivative vanishes at u=0 or u²=15/4.
    u2 = (2 * py - 1) / 2
    squared_distance = u2 + (u2 - py) ** 2
    # Orthogonality to tangent (1,2u) gives -1+2(py-u²)=0.
    perpendicular_u2 = py - Fraction(1, 2)
    need(
        u2 == perpendicular_u2 == Fraction(15, 4) and squared_distance == 4,
        "distance minimization and perpendicularity agree on distance two",
    )
    need(
        py**2 > squared_distance,
        "the vertex candidate is farther than the nonzero stationary points",
    )
    expected = {"A": r"\(2\)", "B": r"\(2.136\)", "C": r"\(3.4\)", "D": r"\(4.25\)"}
    need(item["options"] == expected, "all distance choices")
    keyed(item, ["A"])
    need(item["key"] == item["slot"]["planned_key"] == "A", "key matches frozen plan")
    need(
        {d["option"]: d["error"] for d in item["distractors"]}
        == {
            "B": "wrong-stationary-coordinate",
            "C": "test-nonminimizing-point",
            "D": "compare-at-vertex-only",
        },
        "all q26 distractor diagnoses",
    )
    need(
        {d["option"]: d["note"] for d in item["distractors"]}
        == {
            "B": "Uses x² = 3 instead of x² = 15/4, giving sqrt(3 + 1.25²) ≈ 2.136.",
            "C": "Evaluates the distance at x = 1, giving sqrt(1 + 3.25²) = 3.4.",
            "D": "Evaluates the distance at x = 0, giving the vertical distance 4.25.",
        },
        "all q26 distractors reproduce",
    )
    need(
        "x^2=3.75" in item["solution"][0]["text"]
        and "minimum distance is 2" in item["solution"][0]["text"],
        "rationale states the minimizing coordinate and answer",
    )
    need(item["slot"]["check"] == "exact", "frozen exact check type")
    return record("exact", "2", ["minimize-squared-distance", "perpendicular-radius"])


def check_q27(item: dict[str, Any]) -> dict[str, Any]:
    start, upper, xc, yc = inputs(
        item,
        "start",
        "upper",
        "x_coefficient",
        "y_coefficient",
        task="What is the length of the curve on this interval?",
        bindings=[
            bound(
                "stem",
                r"A curve is given by \(x(t)=<<x_coefficient>>t\) and "
                r"\(y(t)=<<y_coefficient>>t\) for "
                r"\(<<start>>\leq t\leq <<upper>>\). "
                r"What is the length of the curve on this interval?",
                "0",
            )
        ],
    )
    need((start, upper, xc, yc) == (0, 1, 3, 4), "frozen linear parameterization and interval")
    # Route 1: integrate the constant parametric speed.
    speed_squared = xc**2 + yc**2
    by_integral = (upper - start) * 5
    # Route 2: use the endpoint displacement of this straight segment.
    by_displacement = ((xc * (upper - start)) ** 2 + (yc * (upper - start)) ** 2) ** Fraction(1, 2)
    need(
        speed_squared == 25 and by_integral == by_displacement == 5,
        "speed integral and straight-line displacement agree",
    )
    expected = {"A": r"\(5\)", "B": r"\(7\)", "C": r"\(8\)", "D": r"\(17\)"}
    need(item["options"] == expected, "all length choices")
    keyed(item, ["A"])
    need(item["key"] == item["slot"]["planned_key"] == "A", "key matches frozen plan")
    need(
        {d["option"]: d["error"] for d in item["distractors"]}
        == {"B": "add-component-rates", "C": "use-squared-speed", "D": "square-vertical-component"},
        "all q27 distractor diagnoses",
    )
    need(
        {d["note"] for d in item["distractors"]}
        == {
            "Adds the horizontal and vertical component speeds to get 7 for one unit of time.",
            "Adds the squared component speeds and then divides by the interval "
            "length to report 8.",
            "Squares the vertical component speed and integrates over one unit, "
            "adds the unit interval endpoint to 4², giving 17.",
        },
        "all q27 distractors are explained",
    )
    need(
        "speed is \\(\\sqrt{3^2+4^2}=5\\)" in item["solution"][0]["text"]
        and "\\int_0^1 5\\,dt=5" in item["solution"][0]["text"],
        "rationale derives and integrates speed",
    )
    need(item["slot"]["check"] == "exact", "frozen exact check type")
    return record("exact", "5", ["integrate-parametric-speed", "recognize-perfect-square-speed"])


CHECKS = {Q25: check_q25, Q26: check_q26, Q27: check_q27}


def mutation_checks() -> None:
    for item_id, check, parameter in (
        (Q25, check_q25, "time"),
        (Q26, check_q26, "point_y"),
        (Q27, check_q27, "y_coefficient"),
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
        changed["params"][parameter] += 1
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
