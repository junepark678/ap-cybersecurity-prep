"""Exact helpers for the SAT machine checks, standard library only.

The accepted forms of a student-produced response are decided here by two derivations that share
no code with each other or with `apcy.versioned` or `app/src/contracts/numeric-entry.ts`:

* `values_by_digit_cut` writes the key as text (long division, digit by digit), cuts the text to
  the characters that fit, and rounds on the next digit: "enter as many digits as fit, either
  truncated or rounded" read literally.
* `values_by_places` computes the same values with integer arithmetic at the number of decimal
  places each written form leaves.

`spellings` lists every entry of the grammar (an integer, a decimal or a fraction, at most five
characters, six after a minus sign), `accepted_spellings` keeps the ones that earn a key, and
`forms_of` is the short list a ledger row records.
"""

from __future__ import annotations

import functools
import itertools
import re
from collections.abc import Callable
from fractions import Fraction

LIMIT = 5
NUMERAL = re.compile(r"(-?)(?:(\d+)/(\d+)|(\d*)\.(\d+)|(\d+))")

Approximations = dict[str, set[Fraction]]


def parse(entry: str) -> Fraction | None:
    """The exact value of an entry of the grammar, or None (a zero denominator is None too)."""
    match = NUMERAL.fullmatch(entry)
    if match is None:
        return None
    sign = -1 if match.group(1) else 1
    if match.group(2) is not None:
        if int(match.group(3)) == 0:
            return None
        return sign * Fraction(int(match.group(2)), int(match.group(3)))
    if match.group(5) is not None:
        digits = match.group(4) + match.group(5)
        return sign * Fraction(int(digits), 10 ** len(match.group(5)))
    return sign * Fraction(int(match.group(6)))


def whole_digits(value: Fraction) -> int:
    """Digits of the whole part, cut toward zero; a value below one has none."""
    whole = abs(value.numerator) // value.denominator
    return 0 if whole == 0 else len(str(whole))


def decimal_text(value: Fraction, digits: int = 40) -> str | None:
    """The magnitude of `value` as a decimal numeral by long division: exact if it terminates within
    `digits` places, else None."""
    whole, remainder = divmod(abs(value.numerator), value.denominator)
    fraction = ""
    for _ in range(digits):
        if remainder == 0:
            break
        remainder *= 10
        digit, remainder = divmod(remainder, value.denominator)
        fraction += str(digit)
    if remainder:
        return None
    return f"{whole}.{fraction}" if fraction else str(whole)


def fits(value: Fraction) -> bool:
    """The exact decimal of the value, written without the zero before the point when it is below
    one, fits the five characters of the response field."""
    text = decimal_text(value)
    if text is None:
        return False
    if text.startswith("0."):
        text = text[1:]
    return len(text) <= LIMIT


def _expansion(value: Fraction, bare: bool, digits: int = 12) -> str:
    """The first `digits` places of the magnitude as text: `0.6666…`, or `.6666…` when bare."""
    whole, remainder = divmod(abs(value.numerator), value.denominator)
    places = ""
    for _ in range(digits):
        remainder *= 10
        digit, remainder = divmod(remainder, value.denominator)
        places += str(digit)
    lead = "" if whole == 0 and bare else str(whole)
    return f"{lead}.{places}"


def _cut(text: str) -> tuple[Fraction, Fraction]:
    """Cut an expansion to the field: the truncated value and the value rounded on the next
    digit."""
    kept = text[:LIMIT]
    if kept.endswith("."):
        kept = kept[:-1]
    places = len(kept.partition(".")[2])
    truncated = Fraction(kept if not kept.startswith(".") else "0" + kept)
    rest = text[len(kept) :]
    rest = rest[1:] if rest.startswith(".") else rest
    rounded = truncated + Fraction(1, 10**places) if int(rest[0]) >= 5 else truncated
    return truncated, rounded


def values_by_digit_cut(value: Fraction) -> Approximations:
    """The approximate values the key also accepts, by written form: `bare` (no zero before the
    point) and `zero` (with one) below one, `plain` otherwise. Empty when the exact decimal fits."""
    if fits(value):
        return {}
    sign = -1 if value < 0 else 1
    forms = {"bare": True, "zero": False} if whole_digits(value) == 0 else {"plain": False}
    found: Approximations = {}
    for name, bare in forms.items():
        truncated, rounded = _cut(_expansion(value, bare))
        found[name] = {sign * truncated, sign * rounded}
    return found


def values_by_places(value: Fraction) -> Approximations:
    """The same values by integer arithmetic at the places each written form leaves."""
    if fits(value):
        return {}
    sign = -1 if value < 0 else 1
    whole = whole_digits(value)
    layout = (
        {"bare": LIMIT - 1, "zero": LIMIT - 2}
        if whole == 0
        else {"plain": max(0, LIMIT - whole - 1)}
    )
    found: Approximations = {}
    for name, places in layout.items():
        scale = 10**places
        scaled = abs(value) * scale
        down = scaled.numerator // scaled.denominator
        half_up = (2 * scaled.numerator + scaled.denominator) // (2 * scaled.denominator)
        found[name] = {sign * Fraction(down, scale), sign * Fraction(half_up, scale)}
    return found


@functools.cache
def spellings() -> tuple[str, ...]:
    """Every entry of the grammar within the character limits (the sign has its own character)."""
    found: list[str] = []
    for sign in ("", "-"):
        for width in range(1, LIMIT + 1):
            found += [sign + "".join(d) for d in itertools.product("0123456789", repeat=width)]
        for before in range(0, LIMIT - 1):
            for after in range(1, LIMIT - before):
                for left in itertools.product("0123456789", repeat=before):
                    for right in itertools.product("0123456789", repeat=after):
                        found.append(f"{sign}{''.join(left)}.{''.join(right)}")
        for top in range(1, LIMIT - 1):
            for bottom in range(1, LIMIT - top):
                for n in itertools.product("0123456789", repeat=top):
                    for d in itertools.product("0123456789", repeat=bottom):
                        found.append(f"{sign}{''.join(n)}/{''.join(d)}")
    return tuple(found)


def lead_of(entry: str) -> str | None:
    """`bare` or `zero` for a decimal whose whole part is empty or only zeros, else None."""
    match = NUMERAL.fullmatch(entry)
    if match is None or match.group(5) is None or int(match.group(4) or "0") != 0:
        return None
    return "zero" if match.group(4) else "bare"


def accepts(entry: str, key: Fraction, approximations: Approximations) -> bool:
    """Whether an entry earns the key: its value is the key's, or it is the value of a truncated or
    rounded form that its own written form allows. A decimal below one is held to the values of
    its own form (`.666` is not the three-place `0.667` of the other form); any other entry may
    take the value of either."""
    value = parse(entry)
    if value is None:
        return False
    if value == key:
        return True
    lead = lead_of(entry)
    if lead is not None and lead in approximations:
        return value in approximations[lead]
    return any(value in values for values in approximations.values())


@functools.cache
def _spelling_positions_by_value() -> dict[Fraction, tuple[int, ...]]:
    """The spelling positions for each valid exact value, in grammar enumeration order."""
    positions: dict[Fraction, list[int]] = {}
    for position, entry in enumerate(spellings()):
        value = parse(entry)
        if value is not None:
            positions.setdefault(value, []).append(position)
    return {value: tuple(found) for value, found in positions.items()}


def accepted_spellings(
    key: Fraction, derive: Callable[[Fraction], Approximations] = values_by_digit_cut
) -> list[str]:
    approximations = derive(key)
    by_value = _spelling_positions_by_value()
    candidate_positions = set(by_value.get(key, ()))
    for values in approximations.values():
        for value in values:
            candidate_positions.update(by_value.get(value, ()))
    entries = spellings()
    return [
        entries[position]
        for position in sorted(candidate_positions)
        if accepts(entries[position], key, approximations)
    ]


def forms_of(key: Fraction) -> list[str]:
    """The accepted entries a ledger row lists: the shortest spelling of every accepted value, in
    value order."""
    shortest: dict[Fraction, str] = {}
    for entry in sorted(accepted_spellings(key), key=lambda e: (len(e), e)):
        value = parse(entry)
        assert value is not None
        shortest.setdefault(value, entry)
    return [shortest[v] for v in sorted(shortest)]
