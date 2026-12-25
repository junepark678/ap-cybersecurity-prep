"""Print numbers, signed terms and polynomials as tidy TeX, and check that maths is tidy.

``faults(tex)`` is the rule the engine applies to every formula a template prints: no ``1x``,
no ``+ -3``, no ``x^1``, no unreduced fraction and no empty term. Working shown in an
explanation or feedback may write ``9 - 0``, ``5^{1}`` or ``\\frac{6}{8} = \\frac{3}{4}``.
"""

from __future__ import annotations

import re
from collections.abc import Iterable, Mapping, Sequence
from fractions import Fraction
from math import gcd

Number = int | Fraction


def plain(value: Number) -> str:
    """``3``, ``-4`` or ``-3/2``: the form of an accept string."""
    return str(Fraction(value))


def number(value: Number) -> str:
    """``3``, ``-4`` or ``-\\frac{3}{2}``."""
    value = Fraction(value)
    if value.denominator == 1:
        return str(value.numerator)
    sign = "-" if value < 0 else ""
    return rf"{sign}\frac{{{abs(value.numerator)}}}{{{value.denominator}}}"


def power(base: str, exponent: Number) -> str:
    """``base`` to the ``exponent``, without ``^0`` or ``^1``. Bracket a compound base first."""
    if exponent == 0:
        return "1"
    if exponent == 1:
        return base
    return f"{base}^{{{number(exponent)}}}"


def term(coefficient: Number, factor: str = "") -> str:
    """One product such as ``-x``, ``3x^{2}`` or ``\\frac{1}{2}\\sin x``. Zero is ``0``."""
    coefficient = Fraction(coefficient)
    if factor.startswith("-") and not _is_sum(factor[1:]):
        # A signed factor joins the sign: term(3, "-x") is -3x, never 3-x.
        coefficient, factor = -coefficient, factor[1:]
    else:
        factor = group(factor)  # term(2, "x - 1") is 2(x - 1), never 2x - 1
    if coefficient == 0:
        return "0"
    if not factor or factor == "1":
        return number(coefficient)
    if coefficient == 1:
        return factor
    if coefficient == -1:
        return f"-{factor}"
    head = number(coefficient)
    if factor[0].isdigit():
        head += r" \cdot "
    return head + factor


def signed_sum(terms: Iterable[tuple[Number, str]]) -> str:
    """Join (coefficient, factor) pairs with their signs, leaving out zero terms."""
    text = ""
    for coefficient, factor in terms:
        if not coefficient:
            continue
        part = term(coefficient, factor)
        if not text:
            text = part
        elif part.startswith("-"):
            text += f" - {part[1:]}"
        else:
            text += f" + {part}"
    return text or "0"


def polynomial(coefficients: Mapping[int, Number] | Sequence[Number], var: str = "x") -> str:
    """A polynomial from {power: coefficient}, or coefficients listed from the constant up."""
    if not isinstance(coefficients, Mapping):
        coefficients = dict(enumerate(coefficients))
    return signed_sum(
        (coefficients[exponent], power(var, exponent) if exponent else "")
        for exponent in sorted(coefficients, reverse=True)
    )


def linear(slope: Number, intercept: Number, var: str = "x") -> str:
    return polynomial({1: slope, 0: intercept}, var)


def shift(var: str, by: Number) -> str:
    """``x - 3``, ``x + 2`` or ``x``: the variable less ``by``."""
    return linear(1, -Fraction(by), var)


# A braced or bracketed part with nothing bracketed inside it.
_ENCLOSED = re.compile(
    r"\{[^{}]*\}|\\left\s*[(\[|][^()\[\]|]*?\\right\s*[)\]|]|\([^()]*\)|\[[^\[\]]*\]"
)


def _is_sum(tex: str) -> bool:
    """Whether a plus or minus stands outside every bracket."""
    found = 1
    while found:
        tex, found = _ENCLOSED.subn("", tex)
    return re.search(r"(?<!^) [+-] ", tex) is not None


def group(tex: str) -> str:
    """Bracket a sum so it can be multiplied or raised to a power."""
    if _is_sum(tex) or tex.startswith("-"):
        return rf"\left({tex}\right)"
    return tex


# -- the tidiness rule ---------------------------------------------------------

_BOUNDS = re.compile(
    r"\\(?:int|sum)\s*_(?:\{(?:[^{}]|\{[^{}]*\})*\}|\\?\w+)\s*\^(?:\{(?:[^{}]|\{[^{}]*\})*\}|\\?\w+)"
)
_ONE_SIDED = re.compile(r"\^(?:\{\s*[+-]\s*\}|[+-])")
# The dx of an integral or of separated variables multiplies nothing the rules care about.
_DIFFERENTIAL = re.compile(r"(?:\\mathrm\{d\}|(?<![\\A-Za-z])d)\s*(?:\\theta|[A-Za-z](?![A-Za-z]))")
# Honest working breaks these: 9 - 0, 5^{0} + 5^{1}. Fraction rules are skipped there too.
_NOT_IN_WORKING = ("a zero term", "a power of 0 or 1")
_RULES = (
    ("a coefficient of 1", re.compile(r"(?<![\d.^_])1(?=\s*(?:[A-Za-z(]|\\left\(|\\[a-z]+))")),
    ("a coefficient of 0", re.compile(r"(?<![\d.^_])0(?=\s*(?:[A-Za-z]|\\left\(|\\frac|\\sqrt))")),
    ("two signs together", re.compile(r"[+-]\s*[+-]")),
    ("a power of 0 or 1", re.compile(r"\^\s*(?:[01](?![\d.])|\{\s*[01]\s*\})")),
    ("a zero term", re.compile(r"[+-]\s*0(?![\d.])|(?:^|[=(])\s*0\s*[+-]")),
    ("an empty term", re.compile(r"(?:^|[=(\[{,&])\s*\+|[+-]\s*(?=$|[=)\]},&]|\\right)")),
    ("empty brackets", re.compile(r"\{\s*\}|\(\s*;?\s*\)")),
)
# Commands that may follow a 1 or 0 without being multiplied by it.
_NOT_FACTORS = re.compile(
    r"\\(?:,|;|:| |quad|qquad|to|rightarrow|le|leq|ge|geq|lt|gt|ne|neq|approx|right|end|\\|"
    r"cdot|times|div|circ|pm|text|langle|rangle)(?![A-Za-z])"
)
_FRACTION = re.compile(
    r"\\[dt]?frac\s*\{((?:[^{}]|\{(?:[^{}]|\{[^{}]*\})*\})*)\}\s*"
    r"\{((?:[^{}]|\{(?:[^{}]|\{[^{}]*\})*\})*)\}"
)
_SLASH = re.compile(r"(?<![\d.])(\d+)\s*/\s*(\d+)(?![\d.])")


def _coefficients(side: str) -> list[int] | None:
    """The leading whole number of each term of a simple sum, 1 where none is written."""
    if re.search(r"\\(?:left|right|frac|sqrt)|[()\[\]]", side):
        return None
    flat = re.sub(r"\^\{[^{}]*\}|\^.", "", side).strip()
    found = []
    for part in re.split(r"(?<!^)[+-]", flat):
        part = part.strip().lstrip("+-").strip()
        digits = re.match(r"\d+", part)
        if part[digits.end() :].startswith(".") if digits else False:
            return None
        found.append(int(digits[0]) if digits else 1)
    return found


def _fraction_faults(tex: str) -> Iterable[str]:
    for match in _FRACTION.finditer(tex):
        top, bottom = match[1].strip(), match[2].strip()
        if bottom == "1":
            yield f"a denominator of 1 in {match[0]}"
        if bottom.startswith("-"):
            yield f"a negative denominator in {match[0]}"
        upper, lower = _coefficients(top), _coefficients(bottom)
        if upper and lower and gcd(*upper, *lower) > 1:
            yield f"an unreduced fraction {match[0]}"
        if top == bottom:
            yield f"an unreduced fraction {match[0]}"
        # Fractions nested inside this one.
        yield from _fraction_faults(match[1])
        yield from _fraction_faults(match[2])
    for match in _SLASH.finditer(tex):
        top, bottom = int(match[1]), int(match[2])
        if bottom == 1 or gcd(top, bottom) > 1:
            yield f"an unreduced fraction {match[0]}"


def faults(tex: str, working: bool = False) -> list[str]:
    """Everything untidy in one formula. An empty list means it passes.

    ``working`` is for the steps shown in an explanation or feedback, where a zero term, a
    power of 0 or 1 and a fraction not yet reduced are part of the arithmetic.
    """
    checked = _DIFFERENTIAL.sub("§", _ONE_SIDED.sub("", _BOUNDS.sub(r"\\int ", tex)))
    checked = _NOT_FACTORS.sub(lambda found: " " if found[0] in (r"\,", r"\;") else ";", checked)
    found = []
    for name, rule in _RULES:
        if not (working and name in _NOT_IN_WORKING) and rule.search(checked):
            found.append(name)
    if not working:
        found.extend(_fraction_faults(tex))
    return found
