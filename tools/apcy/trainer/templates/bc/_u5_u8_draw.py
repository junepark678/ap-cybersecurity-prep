"""Printing shared by the draw side of the unit 5 and unit 8 templates. No solver imports this."""

from __future__ import annotations

from dataclasses import replace
from decimal import Decimal
from fractions import Fraction
from random import Random

from apcy.trainer.template import Choices, Draft, Option, Reject, paragraph, plain_text, table
from apcy.trainer.templates.bc._shared import PLAIN_LENGTH, terminates, typed

TABLE = (
    r"The graph of \(f'\), the derivative of a function \(f\), consists of line segments "
    r"joining the points in the table, in order, for \(0 \le x \le 8\)."
)
CORNERS = (0, 2, 4, 6, 8)
THREE_PLACES = " Give a fraction or a decimal to three places."


def span(low, high) -> str:
    """The open interval as TeX, with None for infinity."""
    left = r"-\infty" if low is None else str(low)
    right = r"\infty" if high is None else str(high)
    return f"({left}, {right})"


def union(*ends) -> str:
    """One or two intervals as an option, each given as a pair of ends."""
    return " and ".join(rf"\({span(*pair)}\)" for pair in ends)


def blocks(stem: list) -> list:
    return [paragraph(block) if isinstance(block, str) else block for block in stem]


def four(stem: list, rows: list, explanation: list, identity: str | None = None) -> Draft:
    """A choice among ``(text, feedback, trap)`` rows, the key first."""
    if len({text for text, _, _ in rows}) != 4:
        raise Reject("two options alike")
    printed = blocks(stem)
    return Draft(
        stem=printed,
        answer=Choices(
            tuple(
                Option(paragraph(text), feedback, index == 0, trap)
                for index, (text, feedback, trap) in enumerate(rows)
            )
        ),
        explanation=blocks(explanation),
        identity=identity or plain_text(printed),
    )


def exact_decimal(value: Fraction) -> str:
    """A terminating value with every digit. ``_shared.decimal`` keeps six significant ones."""
    text = format(Decimal(value.numerator) / Decimal(value.denominator), "f")
    if len(text) > PLAIN_LENGTH:
        raise Reject("too long to type")
    return text


def number(
    stem: list, key, slips: list, explanation: list, identity: str | None = None, places=False
) -> Draft:
    """A typed number. An exact decimal key is stored as one, since the app shows it; any other
    needs ``places`` or is refused."""
    key = Fraction(key)
    if not terminates(key):
        if not places:
            raise Reject("a key with no exact decimal")
        stem = [*stem[:-1], stem[-1] + THREE_PLACES]
    draft = typed(stem, key, slips, blocks(explanation), identity=identity)
    if terminates(key):
        draft = replace(draft, answer=replace(draft.answer, accept=exact_decimal(key)))
    return draft


def table_stem(values: list, question: str) -> list:
    """f' as the corner points of its graph."""
    rows = [[str(x), str(v)] for x, v in zip(CORNERS, values)]
    return [TABLE, table((r"\(x\)", r"\(f'(x)\)"), rows), question]


def pick_row(rng: Random, rows: list):
    return rng.choice(rows)
