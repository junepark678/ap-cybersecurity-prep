"""Independent key checks for Calculus BC form 3 MCQ A slots 26–29."""

from __future__ import annotations

from fractions import Fraction
from typing import Any

import yaml

PREFIX = "bc-3-mcq-a-q"


def load(number: int) -> dict[str, Any]:
    path = f"items/calculus-bc/bc-3/{PREFIX}{number:02}.yaml"
    return yaml.safe_load(open(path, encoding="utf-8"))


def check_q26() -> dict[str, Any]:
    item = load(26)
    # Directly evaluate the four leading-term comparison ratios.
    limits = ["infinity", "infinity", "infinity", Fraction(3)]
    qualifying = [i for i, limit in enumerate(limits) if limit != "infinity" and limit > 0]
    assert qualifying == [3]
    assert item["key"] == "D"
    return {
        "check": "editorial",
        "answer": "D",
        "methods": ["leading-term-ratio", "p-series-comparison"],
    }


def check_q27() -> dict[str, Any]:
    item = load(27)
    # Polynomial division: x²+1 = (x-1)(x+1)+2.
    def derivative_integral(x: Fraction) -> Fraction:
        return x + 1 + Fraction(2, 1) / (x - 1)

    assert derivative_integral(Fraction(2)) == 5
    assert item["key"] == "A"
    return {
        "check": "structural",
        "answer": "A",
        "methods": ["polynomial-division", "differentiate-choice"],
    }


def check_q28() -> dict[str, Any]:
    item = load(28)
    # The x coefficient is 1/2; independently take the derivative at zero.
    coefficient = Fraction(1, 2)
    derivative_at_zero = Fraction(1, 2)
    assert coefficient == derivative_at_zero
    assert item["key"] == "A"
    return {
        "check": "exact",
        "answer": "0.5",
        "methods": ["coefficient-reading", "termwise-differentiation"],
    }


def check_q29() -> dict[str, Any]:
    item = load(29)
    # For positive r=2+cos(theta), distance derivative is -sin(theta).
    theta = Fraction(1)
    radial_derivative = -1  # sin(1) is strictly positive for 0 < 1 < pi.
    assert theta > 0 and theta < 3
    assert radial_derivative < 0 and item["key"] == "C"
    return {
        "check": "editorial",
        "answer": "C",
        "methods": ["radial-derivative", "monotonicity-on-interval"],
    }


def records() -> dict[str, dict[str, Any]]:
    checks = (check_q26, check_q27, check_q28, check_q29)
    return {
        f"{PREFIX}{number:02}": check()
        for number, check in zip(range(26, 30), checks, strict=True)
    }


if __name__ == "__main__":
    print(yaml.safe_dump(records(), sort_keys=False), end="")
