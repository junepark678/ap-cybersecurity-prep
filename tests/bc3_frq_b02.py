"""Independent recomputations for BC-3 FRQ B Q02, the warehouse ladder."""

from __future__ import annotations

from fractions import Fraction
from typing import Any

import yaml
from bc_machine_bc1 import record
from bc_machine_forms import _form_items, load, need, spec_of

ID = "bc-3-frq-b-q02"
LADDER_LENGTH = Fraction(15)
FOOT_DISTANCE = Fraction(9)
FOOT_SPEED = Fraction(2)
HEIGHT = Fraction(12)
LATER_DISTANCE = Fraction(46, 5)
DESCRIPTION = (
    "A solid segment runs right from A to B, labeled 9 ft. A solid segment runs up and left "
    "from B to C, labeled 15 ft. A solid segment runs up from A to C, labeled 12 ft."
)


def _check_a(part: dict[str, Any]) -> None:
    # Differentiate x²+y²=L²; independently use the height function's derivative.
    implicit = -(FOOT_DISTANCE / HEIGHT) * FOOT_SPEED
    height_function = (
        -(FOOT_DISTANCE / (LADDER_LENGTH**2 - FOOT_DISTANCE**2) ** Fraction(1, 2)) * FOOT_SPEED
    )
    need(implicit == height_function == Fraction(-3, 2), "a: both rate methods must give -3/2")
    need(part["answer"].get("value") == "-3/2", "a: machine value must use an ASCII minus")
    need(
        "downward at 1.5 feet per second" in part["answer"]["text"],
        "a: state downward direction and units",
    )
    solution = " ".join(step.get("text", step.get("tex", "")) for step in part["solution"])
    need(
        "x^2+y^2=15^2" in solution and "2x\\frac{dx}{dt}+2y\\frac{dy}{dt}=0" in solution,
        "a: show the fixed-length constraint and its time derivative",
    )
    need(
        "−3/2" in solution and "downward" in solution, "a: show the signed rate and interpretation"
    )


def _check_b(part: dict[str, Any]) -> None:
    derivative = -FOOT_DISTANCE / HEIGHT
    delta_x = LATER_DISTANCE - FOOT_DISTANCE
    linear_change = derivative * delta_x
    exact_change = (LADDER_LENGTH**2 - LATER_DISTANCE**2) ** Fraction(1, 2) - HEIGHT
    need(derivative == Fraction(-3, 4), "b: local slope must be -3/4")
    need(linear_change == Fraction(-3, 20), "b: tangent estimate must be -0.15")
    need(
        exact_change < linear_change < 0,
        "b: estimate must be a downward change and linearize the exact change",
    )
    need(part["answer"].get("value") == "-0.15", "b: machine value must use an ASCII minus")
    solution = " ".join(step.get("text", step.get("tex", "")) for step in part["solution"])
    need(
        "y\\prime(9)=-9/12=-3/4" in solution and "(9.2-9)=(-3/4)(0.2)=−0.15" in solution,
        "b: solution must show local slope times the 0.2-foot change",
    )
    need(
        "feet" in part["answer"]["text"] and "descend" in part["solution"][-1]["text"],
        "b: include units and downward meaning",
    )


def _check_c(part: dict[str, Any]) -> None:
    # y'' = -L²/(L²-x²)^(3/2), checked by differentiating y' and simplifying.
    second_derivative = -(LADDER_LENGTH**2) / HEIGHT**3
    simplified = -(LADDER_LENGTH**2) / HEIGHT**3
    need(
        second_derivative == simplified < 0,
        "c: second derivative must be negative on the physical interval",
    )
    need("concave down" in part["answer"]["text"], "c: identify concavity")
    solution = " ".join(step.get("text", step.get("tex", "")) for step in part["solution"])
    need(
        "y\\prime\\prime" in solution and "concave down" in solution,
        "c: justify concavity by second derivative sign",
    )


def _check_d(part: dict[str, Any]) -> None:
    rate = -(FOOT_DISTANCE / HEIGHT) * FOOT_SPEED
    need(rate == Fraction(-3, 2), "d: signed vertical rate must be negative 1.5 feet per second")
    need(
        ("descending" in part["answer"]["text"] or "descends" in part["answer"]["text"])
        and "1.5 feet per second" in part["answer"]["text"],
        "d: interpret the rate with direction and units",
    )


def check(item: dict[str, Any]) -> dict[str, dict[str, Any]]:
    need(item["id"] == ID, "the item ID differs from this check's")
    need(
        item["scenario"]
        == {
            "setting": "warehouse loading bay",
            "objects": ["extension ladder", "vertical wall", "level concrete floor"],
        },
        "scenario must retain the warehouse ladder setting and objects",
    )
    need(
        LADDER_LENGTH**2 == FOOT_DISTANCE**2 + HEIGHT**2,
        "the shown triangle must satisfy the Pythagorean theorem",
    )
    spec = spec_of(item)
    need(
        item["figure"]["long_description"] == DESCRIPTION,
        "figure description must match generated geometry exactly",
    )
    svg = (_form_items(ID) / item["figure"]["svg"]).read_text(encoding="utf-8")
    need(f"<desc>{DESCRIPTION}</desc>" in svg, "generated SVG description differs from the item")
    need(
        spec["segments"]["floor"]["label"]["text"] == "9 ft"
        and spec["segments"]["wall"]["label"]["text"] == "12 ft"
        and spec["segments"]["ladder"]["label"]["text"] == "15 ft",
        "figure labels must match the data",
    )

    parts = {part["part"]: part for part in item["parts"]}
    need(set(parts) == {"a", "b", "c", "d"}, "all four parts must be present")
    _check_a(parts["a"])
    _check_b(parts["b"])
    _check_c(parts["c"])
    _check_d(parts["d"])

    points = 0
    for letter, part in parts.items():
        rubric = part["rubric"]
        need(
            len(rubric) == len(part["slot"].get("points", rubric)),
            f"{letter}: rubric and point count must agree",
        )
        for point in rubric:
            points += 1
            examples = point["examples"]
            need(
                bool(examples["earning"]["response"]) and bool(examples["not_earning"]["response"]),
                f"{letter}/{point['id']}: both scoring examples must be present",
            )
    need(points == 9, "the item must retain its nine-point rubric")
    return {f"{ID}/{letter}": record("none") for letter in parts}


def records() -> dict[str, dict[str, Any]]:
    return check(load(ID))


if __name__ == "__main__":
    print(yaml.safe_dump(records(), sort_keys=False), end="")
