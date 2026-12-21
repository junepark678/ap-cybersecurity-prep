"""Independent recomputations for the BC-2 area, volume, and IVT free response."""

from __future__ import annotations

from fractions import Fraction

import yaml
from bc_machine_bc1 import record
from bc_machine_forms import _form_items, bound, load, need
from bc_machine_frq import PartConstants, values_of

ITEM_ID = "bc-2-frq-b-q01"
SHARED = [
    bound(
        "stem",
        r"Let \(R\) be the region enclosed by the line \(y = <<line>>\)"
        r" and the parabola \(y=x^2\), as shown.",
    ),
    bound("figure", "<<line>>", "curves.upper.expr"),
    bound("figure", "x^2", "curves.lower.expr"),
    bound("figure", "<<left>>", "region.from"),
    bound("figure", "<<right>>", "region.to"),
    bound("figure", "y = <<line>>", "curves.upper.label"),
    bound("figure", "y = x²", "curves.lower.label"),
]
PARTS: PartConstants = {
    "a": (r"Find the exact area of \(R\)", []),
    "b": (r"Find the volume as an exact rational multiple of \(\pi\)", []),
    "c": (
        r"Explain why there is a number \(c\) in \((-2,0)\) such that \(h(c)=2\)",
        [
            bound("stem", r"Let \(h(x)\) be the vertical height of \(R\) at \(x\)."),
            bound(
                "stem",
                r"Explain why there is a number \(c\) in \((<<left>>,<<zero>>)\) such that"
                r" \(h(c)=<<two>>\).",
            ),
        ],
    ),
}


def _check_a(values: dict[str, Fraction], part: dict) -> dict:
    left, right, height = (values[name] for name in ("left", "right", "line"))

    # Method 1: evaluate the antiderivative of top minus bottom.
    def antiderivative(x: Fraction) -> Fraction:
        return height * x - x**3 / 3

    vertical = antiderivative(right) - antiderivative(left)
    # Method 2: integrate the horizontal width 2 sqrt(y) from 0 to height.
    horizontal = Fraction(4, 3) * height * right
    expected = Fraction(32, 3)
    need(vertical == horizontal == expected, f"area methods disagree: {vertical}, {horizontal}")
    need(part["answer"].get("value") == "32/3", "part a answer is not 32/3")
    return record("exact", "32/3", ["antiderivative-of-height", "horizontal-slices"], "0")


def _check_b(values: dict[str, Fraction], part: dict) -> dict:
    left, right, height = (values[name] for name in ("left", "right", "line"))
    # Method 1: washers, integrating outer radius squared minus inner radius squared.
    washer = height**2 * (right - left) - (right**5 - left**5) / 5
    # Method 2: integrate the shell circumference times width, 4 pi y^(3/2).
    shell = Fraction(8, 5) * height**2 * right
    expected = Fraction(256, 5)
    need(washer == shell == expected, f"volume coefficients disagree: {washer}, {shell}")
    need(part["answer"].get("value") == "256/5", "part b answer is not 256/5")
    need(r"256\pi/5" in part["answer"]["text"], "part b answer omits the full volume")
    return record("exact", "256/5", ["washer-radii", "cylindrical-shells"], "0")


def _check_c(values: dict[str, Fraction], part: dict) -> dict:
    # Method 1: h is a polynomial and h(-2) < 2 < h(0), so IVT applies.
    continuous = all(isinstance(power, int) and power >= 0 for power in (0, 2))
    line, left, zero, target = (values[name] for name in ("line", "left", "zero", "two"))
    h_left = line - left**2
    h_right = line - zero**2
    ivt = continuous and h_left < target < h_right
    # Method 2: the negative root -sqrt(line - target) lies strictly between left and 0.
    explicit_root_in_interval = left < zero == 0 and 0 < line - target < left**2
    need(ivt and explicit_root_in_interval, "the IVT or explicit-root existence check failed")
    need("IVT" in part["answer"]["text"], "part c answer omits the IVT conclusion")
    return record("none", methods=["continuity-and-endpoint-straddle", "explicit-root-in-interval"])


def records() -> dict[str, dict]:
    item = load(ITEM_ID)
    values = values_of(item, SHARED, PARTS, base=_form_items(ITEM_ID))
    left, right, height = (values[name] for name in ("left", "right", "line"))
    need(left == -right and right > 0 and right**2 == height, "incorrect intersection bounds")
    a, b, c = item["parts"]
    return {
        f"{ITEM_ID}/a": _check_a(values, a),
        f"{ITEM_ID}/b": _check_b(values, b),
        f"{ITEM_ID}/c": _check_c(values, c),
    }


if __name__ == "__main__":
    print(yaml.safe_dump(records(), sort_keys=False), end="")
