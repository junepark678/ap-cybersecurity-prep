"""How the checks of hand-written questions read the options. Not a template."""

from __future__ import annotations

from collections.abc import Callable
from fractions import Fraction

from apcy.trainer.mathread import ReadError, read_expr
from apcy.trainer.template import formulas, plain_text


def text(content) -> str:
    return plain_text(content)


def choose(q, holds: Callable) -> str:
    """The id of the one option whose content ``holds``; none or two is a refusal."""
    (found,) = [ident for ident, content in q.options.items() if holds(content)]
    return found


def val(content, **names):
    """The value of an option: its formula, or a number printed with a sign of money or percent."""
    found = formulas(content)
    if found:
        expr = read_expr(found[0].replace("\\%", ""))
        try:
            return expr.exact(**names)
        except ReadError:
            return expr(**names)  # a value with pi or a root in it
    return Fraction(plain_text(content).strip("$%.").replace(",", ""))


def equals(q, value) -> str:
    """The option that has this value."""
    return choose(q, lambda content: abs(float(val(content)) - float(value)) < 1e-9)


def nearest(q, value) -> str:
    """The option whose value is nearest; two as near are a refusal."""
    ranked = sorted(q.options, key=lambda ident: abs(float(val(q.options[ident])) - float(value)))
    first, second = (abs(float(val(q.options[i])) - float(value)) for i in ranked[:2])
    if second - first < 1e-9:
        raise ValueError("two options are as near")
    return ranked[0]


def same_as(q, wanted: Callable, *names: str) -> str:
    """The option whose formula takes the wanted value at every one of several trial values."""
    trials = [
        {name: Fraction(3 * turn + 7 * place + 5, 2) for place, name in enumerate(names)}
        for turn in range(4)
    ]

    def holds(content) -> bool:
        expr = read_expr(formulas(content)[0])
        return all(
            abs(float(expr.exact(**trial)) - float(wanted(**trial))) < 1e-9 for trial in trials
        )

    return choose(q, holds)


def statements(q, claims: dict[str, bool], wanted: bool = True) -> str:
    """The option whose sentence is true (or false) by the claims worked out from the page; a
    sentence that no claim covers is a refusal."""
    for content in q.options.values():
        if plain_text(content) not in claims:
            raise ValueError(f"unknown statement: {plain_text(content)!r}")
    return choose(q, lambda content: claims[plain_text(content)] == wanted)
