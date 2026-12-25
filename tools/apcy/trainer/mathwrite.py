"""Canonical numeric formatting for template answers."""

from fractions import Fraction


def fraction(value: Fraction | int) -> str:
    value = Fraction(value)
    return (
        str(value.numerator) if value.denominator == 1 else f"{value.numerator}/{value.denominator}"
    )


def polynomial(terms: dict[int, int]) -> str:
    pieces = []
    for power, coefficient in sorted(terms.items(), reverse=True):
        if coefficient == 0:
            continue
        magnitude = abs(coefficient)
        variable = "" if power == 0 else "x" if power == 1 else f"x^{power}"
        body = ("" if magnitude == 1 and variable else str(magnitude)) + variable
        if not pieces:
            pieces.append(("-" if coefficient < 0 else "") + body)
        else:
            pieces.append((" - " if coefficient < 0 else " + ") + body)
    return "".join(pieces) or "0"
