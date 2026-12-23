"""Independent mathematical check for SAT-4 module 1 question 19."""

from __future__ import annotations

from math import isclose
from typing import Any

import pytest
import sat_form_checks as checks


def q19(item: dict[str, Any] | None = None) -> dict[str, Any]:
    item = checks.load("sat-4-m1-q19") if item is None else item
    chord, distance = checks.inputs(
        item, "chord", "distance", task="What is the diameter of the circle?",
        bindings=[
            checks.bound(
                "stem",
                (
                    r"In the figure, \(O\) is the center of the circle, "
                    r"\(A\) and \(C\) lie on the circle, so \(OA\) and \(OC\) are radii, "
                    r"and \(D\) lies between \(A\) and \(C\) on chord \(AC\). "
                    r"The segment \(OD\) meets \(AC\) at a right angle at \(D\). "
                    r"The chord has length <<chord>>, and \(OD\) has length <<distance>>."
                ),
            ),
            checks.bound("figure", "Circle with chord AC and center O", "title"),
            checks.bound("figure", "7", "segments.od.label"),
        ],
    )
    radius_squared = (chord / 2) ** 2 + distance**2
    diameter = 2 * radius_squared**0.5
    checks.need((chord, distance, radius_squared) == (10, 7, 74), "circle lengths changed")
    checks.need(isclose(diameter, 2 * 74**0.5), "diameter calculation failed")
    options = item["options"]
    checks.keyed(item, [k for k, v in options.items() if v == r"\(2\sqrt{74}\)"])
    wrong = {
        "uses-full-chord": r"\(\sqrt{149}\)",
        "reports-radius": r"\(\sqrt{74}\)",
        "adds-perpendicular-lengths": r"\(24\)",
    }
    for dis in item["distractors"]:
        checks.need(options[dis["option"]] == wrong[dis["error"]], f"unreproduced {dis['error']}")
    return checks.record(
        "exact", "r²=5²+7²=74; diameter=2√74",
        ["bisect the chord", "apply the Pythagorean theorem"],
    )


def test_real_item_passes() -> None:
    q19()


@pytest.mark.parametrize("field", ["chord", "distance"])
def test_changed_input_fails(field: str) -> None:
    item = checks.load("sat-4-m1-q19")
    item["params"][field] += 1
    with pytest.raises(checks.CheckFailure):
        q19(item)
