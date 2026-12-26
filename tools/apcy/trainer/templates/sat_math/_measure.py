"""What the data and geometry templates share. Not a template: the name starts with an underscore.
It is to be joined with ``_common.py`` of the algebra templates.

Drawing within a family, typed answers, numbers as they are printed, and the pieces a solver reads
a printed sentence with. Nothing here computes an answer.
"""

from __future__ import annotations

import re
from collections.abc import Callable, Sequence
from fractions import Fraction
from random import Random

from apcy.trainer import distract, mathread, mathwrite
from apcy.trainer.template import Draft, Numeric, Printed, Reject, formulas, plain_text

SECONDS = {"easy": 45, "medium": 70, "hard": 95}
LEVELS = ("easy", "medium", "hard")


# -- drawing -----------------------------------------------------------------------


def drawn(families: Sequence[Callable], rng: Random) -> Draft:
    """One family, drawn until it gives a question. Rejecting the whole draw instead would pick
    the family again and starve the ones that reject most."""
    family = rng.choice(families)
    for _ in range(500):
        try:
            draft = family(rng)
        except Reject:
            continue
        copied = isinstance(draft.answer, Numeric) and _printed(draft.answer.accept, draft.stem)
        if not copied or getattr(family, "picks", False):
            return draft
    raise Reject(f"{family} gives nothing")


def picks(family: Callable) -> Callable:
    """Marks a family whose answer is one of the listed data by nature, as a median or a mode is.
    Any other typed answer that the question already prints is drawn again: it can be copied."""
    family.picks = True
    return family


def _printed(key, stem) -> bool:
    """Whether a typed answer is a number the question already shows, so it can be copied."""
    # Read here and not with ``number``: a solver reads with that, and shares nothing with a draw.
    shown = (Fraction(found.replace(",", "")) for found in re.findall(NUMBER, plain_text(stem)))
    return Fraction(key) in shown


def typed(key, slips, *, minimum: int = 2, negative: bool = False) -> Numeric:
    """A typed answer with every slip the entry box can hold, the likeliest first: 8/3 may be
    typed as it stands or as 2.667, but a number of six digits does not fit."""
    usable = [row for row in slips if abs(row[0]) < 100_000 and (negative or row[0] > 0)]
    return Numeric(key, distract.near(key, usable, minimum=minimum, most=6), entry="sat")


def words(value) -> str:
    """A number as a sentence prints it: thousands separated, a decimal and never a fraction."""
    value = Fraction(value)
    if value.denominator == 1:
        return f"{value.numerator:,}"
    text = f"{float(value):,.6f}".rstrip("0")
    if Fraction(text.replace(",", "")) != value:
        raise Reject("no exact decimal")
    return text


def tex(value) -> str:
    """The same inside a formula: no separators, a fraction where no decimal is exact."""
    try:
        return words(value).replace(",", "")
    except Reject:
        return mathwrite.number(value)


# -- reading -----------------------------------------------------------------------

NUMBER = r"-?\d[\d,]*(?:\.\d+)?"


def number(text: str) -> Fraction:
    return Fraction(text.replace(",", ""))


def match(pattern: str, text: str) -> re.Match:
    """The whole of a printed sentence, or a refusal. ``N`` in a pattern is a number."""
    whole = re.sub(r"(?<![A-Za-z\\])N(?![A-Za-z])", lambda _: f"({NUMBER})", pattern)
    found = re.fullmatch(whole, text)
    if not found:
        raise ValueError(f"unknown sentence: {text!r}")
    return found


def story(q: Printed, kind: str = "text") -> str:
    """The first block's text (or a figure's description), and there is one question block."""
    return q.stem[0][kind]


def question(q: Printed) -> str:
    return plain_text(q.stem[-1:])


def asks(line: str, check: Callable) -> Callable:
    """The check of a hand-written question, refused when its last line is another question."""

    def checked(q):
        if plain_text(q.stem[-1:]) != line:
            raise ValueError(f"another question: {plain_text(q.stem[-1:])!r}")
        return check(q)

    return checked


def printed(block: dict) -> str:
    """A block as a solver reads it: a figure by its description, a table by its cells."""
    if block["type"] == "figure":
        return block["long_description"]
    if block["type"] == "table":
        return " / ".join(" | ".join(row) for row in [block["columns"], *block["rows"]])
    return plain_text([block])


def says(q: Printed, *patterns: str) -> list[Fraction]:
    """The numbers of a hand-written question whose every block reads as its pattern, in order; any
    other wording is refused. ``#`` in a pattern is a number that the check reads."""
    if len(q.stem) != len(patterns):
        raise ValueError(f"{len(q.stem)} blocks, not {len(patterns)}")
    found: list[Fraction] = []
    for block, pattern in zip(q.stem, patterns, strict=True):
        whole = re.escape(pattern).replace(re.escape("#"), f"({NUMBER})")
        read = re.fullmatch(whole, printed(block))
        if not read:
            raise ValueError(f"another question: {printed(block)!r}")
        found += [number(text) for text in read.groups()]
    return found


def walk(gap: Callable[[float], float], low: float, high: float) -> float:
    """The point between low and high where gap changes sign, found by halving."""
    below = gap(low) < 0
    if (gap(high) < 0) == below:
        raise ValueError("no sign change")
    for _ in range(200):
        mid = (low + high) / 2
        if (gap(mid) < 0) == below:
            low = mid
        else:
            high = mid
    return (low + high) / 2


def exact(value: float) -> Fraction:
    """The simple fraction a measured number stands for."""
    found = Fraction(value).limit_denominator(1000)
    if abs(float(found) - value) > 1e-6:
        raise ValueError(f"{value} is no simple number")
    return found


def exact_options(q, holds: Callable) -> list[str]:
    """The ids of the options whose one formula ``holds``. Printed options are (id, blocks)."""
    rows = q.options.items() if isinstance(q.options, dict) else q.options
    return [ident for ident, content in rows if holds(formulas(content)[0])]


def reads(tex_text: str, at: Sequence[dict], wanted: Callable) -> bool:
    """Whether an expression takes the wanted value at every one of the points."""
    expr = mathread.read_expr(tex_text)
    return all(
        expr.exact(**{name: point[name] for name in expr.variables}) == wanted(point)
        for point in at
    ) and bool(at)
