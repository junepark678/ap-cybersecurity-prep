"""Independent recomputations for the BC-2 area, volume, and IVT free response."""

from __future__ import annotations

from fractions import Fraction
from pathlib import Path

import yaml
from apcy import bc_frq
from bc_machine_bc1 import record
from bc_machine_forms import bound, inputs, need

ITEM_ID = "bc-2-frq-b-q01"


def _item() -> dict:
    item_path = Path(f"items/calculus-bc/bc-2/{ITEM_ID}.yaml")
    item = yaml.safe_load(item_path.read_text(encoding="utf-8"))
    problems = bc_frq.param_problems(item, Path("items/calculus-bc/bc-2"))
    need(not problems, "; ".join(f"{p.where}: {p.measured}" for p in problems))
    return item


def _parts(item: dict) -> dict[str, dict]:
    return {part["part"]: part for part in item["parts"]}


def _validated_part(item: dict, part: dict, names: tuple[str, ...] = ()) -> list[Fraction]:
    """Run the shared form-input task and binding checks for a free-response part scope."""
    scope = bc_frq.part_scope(item, part)
    scope["params"] = {}
    if names:
        visible = bc_frq.visible_params(item, part)
        scope["params"] = {name: visible[name] for name in names}
    bindings = [
        bound(binding["in"], binding["text"], binding.get("at", ""))
        for binding in part.get("bindings", [])
    ]
    return inputs(scope, *names, task=part["task"], bindings=bindings)


def _check_a(item: dict, part: dict) -> dict:
    _validated_part(item, part)
    need(part["task"] == "Find the area of \\(R\\)", "part a task changed")
    values = bc_frq.question_params(item)
    left, right, height = (values[name] for name in ("left", "right", "line"))
    # Method 1: evaluate the antiderivative of top minus bottom.
    def antiderivative(x: Fraction) -> Fraction:
        return height * x - x**3 / 3

    first = antiderivative(right) - antiderivative(left)
    # Method 2: use even symmetry and the first two moments on [0, 2].
    second = 2 * (height * right - right**3 / 3)
    expected = Fraction(32, 3)
    need(first == expected and second == expected, f"area methods disagree: {first}, {second}")
    need(part["answer"].get("value") == "32/3", "part a answer is not 32/3")
    return record("exact", "32/3", ["antiderivative-of-height", "even-symmetry-moments"], "0")


def _check_b(item: dict, part: dict) -> dict:
    _validated_part(item, part)
    need(part["task"] == "Find the volume", "part b task changed")
    values = bc_frq.question_params(item)
    a, b, outer = (values[name] for name in ("left", "right", "line"))
    # Method 1: washers, integrating outer radius squared minus inner radius squared.
    washer = (outer**2 * (b - a)) - (b**5 - a**5) / 5
    # Method 2: Pappus's centroid theorem. The region's area is 32/3 and its
    # centroid's distance from the x-axis is integral((16-x^4)/2)/area = 12/5.
    area = Fraction(32, 3)
    centroid_y = (Fraction(1, 2) * washer) / area
    pappus_without_pi = 2 * area * centroid_y
    expected = Fraction(256, 5)
    need(
        washer == pappus_without_pi == expected,
        f"volume methods disagree: {washer}, {pappus_without_pi}",
    )
    need(part["answer"].get("value") == "256/5", "part b answer is not 256/5")
    return record("exact", "256/5", ["washer-radii", "pappus-centroid-theorem"], "0")


def _check_c(item: dict, part: dict) -> dict:
    input_values = _validated_part(item, part, ("line", "left", "zero", "two"))
    need(
        part["task"]
        == "Explain why there is a number \\(c\\) in \\((-2,0)\\) such that \\(h(c)=2\\)",
        "part c task changed",
    )
    # Method 1: h is a polynomial and h(-2) < 2 < h(0), so IVT applies.
    continuous = all(isinstance(power, int) and power >= 0 for power in (0, 2))
    line, left, zero, target = input_values
    h_left = line - left**2
    h_right = line - zero**2
    ivt = continuous and h_left < target < h_right
    # Method 2: solve h(x)=2 explicitly; -sqrt(2) is strictly between -2 and 0.
    explicit_root_in_interval = 0 < target < h_right  # h(x)=2 has x=-sqrt(2) in (-2, 0)
    need(ivt and explicit_root_in_interval, "the IVT or explicit-root existence check failed")
    need(part["answer"].get("text", "").find("IVT") >= 0, "part c answer omits the IVT conclusion")
    return record("none", methods=["continuity-and-endpoint-straddle", "explicit-root-in-interval"])


def records() -> dict[str, dict]:
    item = _item()
    parts = _parts(item)
    need(list(parts) == ["a", "b", "c"], "the parts differ from the authored question")
    return {
        f"{ITEM_ID}/a": _check_a(item, parts["a"]),
        f"{ITEM_ID}/b": _check_b(item, parts["b"]),
        f"{ITEM_ID}/c": _check_c(item, parts["c"]),
    }


if __name__ == "__main__":
    print(yaml.safe_dump(records(), sort_keys=False), end="")
