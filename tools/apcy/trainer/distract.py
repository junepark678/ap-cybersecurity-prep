"""Build wrong options and near values from the mistakes that lead to them.

Each mistake is ``(value, feedback)`` or ``(value, feedback, trap)``, listed with the likeliest
first. A mistake that happens to give the right answer, or repeats another, is left out; a draw
with too few real mistakes is rejected.

The shape of an option must not say that it is the key, so ``check`` counts over a template's
variants how often the key wins at each of ``RULES``, and ``choices`` can pick the mistakes so
that it does not.
"""

from __future__ import annotations

import itertools
import re
from collections.abc import Callable, Iterable, Sequence
from difflib import SequenceMatcher
from fractions import Fraction
from functools import lru_cache
from random import Random

from apcy.trainer import mathwrite
from apcy.trainer.template import Choices, Near, Option, Reject, as_blocks, math, plain_text

_MARKUP = re.compile(r"\\(?:left|right|frac(?![a-zA-Z])|[()\[\]])|[{}^_]")
_NUMBER = re.compile(r"\d+(?:,\d{3})*(?:\.\d+)?")
_RAISED = re.compile(r"\^\s*\{")


def _visible(content: Sequence[dict]) -> int:
    """About how many characters an option takes up, TeX's own markup left out."""
    text = _MARKUP.sub("", plain_text(content)).replace(r"\sqrt", "√").replace(r"\infty", "∞")
    return len(re.sub(r"\\(?=[a-zA-Z])", "", text))


def _largest(content: Sequence[dict]) -> float:
    """The largest number an option shows outside its exponents."""
    text = plain_text(content)
    while found := _RAISED.search(text):
        depth, end = 1, found.end()
        while depth and end < len(text):
            depth += {"{": 1, "}": -1}.get(text[end], 0)
            end += 1
        text = text[: found.start()] + text[end:]
    text = re.sub(r"\^\s*(?:\d+|.)", "", text)
    return max((float(n.replace(",", "")) for n in _NUMBER.findall(text)), default=0.0)


def _tokens(content: Sequence[dict]) -> tuple[str, ...]:
    """TeX commands, numbers and signs; letters one by one in a formula and as words in text."""
    text = re.sub(r"\\(?:left|right|[()])", "", plain_text(content))
    formula = content[0]["type"].startswith("math") if content else False
    letters = "[A-Za-z]" if formula else "[A-Za-z]+"
    return tuple(re.findall(rf"\\[a-zA-Z]+|\d+|{letters}|\S", text))


@lru_cache(maxsize=4096)
def _alike(first: tuple[str, ...], second: tuple[str, ...]) -> float:
    return SequenceMatcher(None, first, second, autojunk=False).ratio()


# Each takes the four options' blocks and gives a score for each.
def lengths(options: list) -> list[int]:
    return [_visible(option) for option in options]


def shortness(options: list) -> list[int]:
    return [-_visible(option) for option in options]


def largest_numbers(options: list) -> list[float]:
    return [_largest(option) for option in options]


def sharing(options: list) -> list[float]:
    """How much each option has in common with the other three."""
    split = [_tokens(option) for option in options]
    return [
        round(sum(_alike(one, other) for j, other in enumerate(split) if j != i), 9)
        for i, one in enumerate(split)
    ]


# What a student who cannot do the question might go by.
RULES = (
    ("the longest", lengths),
    ("the shortest", shortness),
    ("the one with the largest number outside exponents", largest_numbers),
    ("the one that shares most with the others", sharing),
)


def _shown(value):
    """Text stays text; a number becomes a formula, so Cybersecurity passes ``show=str``."""
    if isinstance(value, (int, Fraction)):
        return math(mathwrite.number(value))
    return value


def _distinct(right, mistakes: Iterable[Sequence], show: Callable) -> list[tuple]:
    used_values = [right]
    used_shown = [show(right)]
    found = []
    for value, feedback, *trap in mistakes:
        shown = show(value)
        if value in used_values or shown in used_shown:
            continue
        used_values.append(value)
        used_shown.append(shown)
        found.append((value, shown, feedback, trap[0] if trap else None))
    return found


def choices(
    right,
    mistakes: Iterable[Sequence],
    *,
    why: str,
    show: Callable = _shown,
    order: str = "shuffle",
    trap: str | None = None,
    rng: Random | None = None,
) -> Choices:
    """The key and the first three real mistakes. ``show`` turns a value into option content.

    Given ``rng`` and more than three real mistakes, the three are not the first: the key's place
    among the four is drawn three times, by length, by largest number and by what it shares with
    the others, and the three mistakes that come nearest are taken. ``order="fixed"`` lists the
    values from smallest to largest.
    """
    wrong = _distinct(right, mistakes, show)
    if len(wrong) < 3:
        raise Reject("fewer than three different wrong options")
    wrong = wrong[:3] if rng is None else _placed(as_blocks(show(right)), wrong, rng)
    rows = [(right, Option(show(right), why, True))]
    rows += [
        (value, Option(shown, feedback, False, trap)) for value, shown, feedback, trap in wrong
    ]
    if order == "fixed":
        rows.sort(key=lambda row: row[0])
    return Choices(tuple(option for _, option in rows), order)


def _placed(right: list, pool: list[tuple], rng: Random) -> list[tuple]:
    """Three of ``pool`` that leave the key, by each order, a drawn number of options above it."""
    orders = (lengths, largest_numbers, sharing)
    places = [rng.randrange(4) for _ in orders]  # a tied option counts as half above
    triples = list(itertools.combinations(pool, 3))
    rng.shuffle(triples)  # among equally near ones, any

    def distance(triple: tuple) -> int:
        options = [right, *(as_blocks(shown) for _, shown, _, _ in triple)]
        total = 0
        for order, place in zip(orders, places):
            scores = order(options)
            above = sum(score > scores[0] for score in scores)
            total += abs(above + (scores.count(scores[0]) - 1) / 2 - place)
        return total

    return list(min(triples, key=distance))


def near(
    right, mistakes: Iterable[Sequence], *, minimum: int = 2, most: int = 3
) -> tuple[Near, ...]:
    """Near values for a typed answer. ``right`` and the values are strings or exact numbers."""
    found = _distinct(right, mistakes, str)[:most]
    if len(found) < minimum:
        raise Reject("too few different near values")
    return tuple(Near(shown, feedback, trap) for _, shown, feedback, trap in found)
