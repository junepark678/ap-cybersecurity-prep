"""What the ports share: drawing from a drill in tools/apcy/drills, which also supplies the key."""

from __future__ import annotations

import re
from collections.abc import Callable
from dataclasses import fields, is_dataclass, replace
from random import Random

from apcy.drills.model import Drill, Solution
from apcy.drills.model import Reject as DrillReject
from apcy.trainer.template import Reject


def local(names: dict[str, str]) -> Callable:
    """Print a unit's own registered names for the drill's: its accounts, addresses and files.

    Decorates a ``draw``, so the drill has read its own text first. An address is renamed by its
    first two numbers, which keeps every /24 and range as it was.
    """
    pattern = re.compile(
        "|".join(
            rf"(?<![\w.-]){re.escape(name)}" + (r"(?![\w-])" if name[-1].isalnum() else "")
            for name in names
        )
    )

    def renamed(value):
        if isinstance(value, str):
            return pattern.sub(lambda found: names[found[0]], value)
        if isinstance(value, (list, tuple)):
            return type(value)(map(renamed, value))
        if isinstance(value, dict):
            return {key: renamed(part) for key, part in value.items()}
        if is_dataclass(value):
            # A draft's identity is never printed, so it keeps the drill's wording.
            parts = (field.name for field in fields(value) if field.name != "identity")
            return replace(value, **{name: renamed(getattr(value, name)) for name in parts})
        return value

    def decorate(draw: Callable) -> Callable:
        def printed(rng: Random, level: str):
            return renamed(draw(rng, level))

        return printed

    return decorate


def drawn(rng: Random, drill: Drill, keep: Callable[[str, Solution], bool]) -> tuple[str, Solution]:
    """A problem the drill can solve and that suits the level."""
    for _ in range(600):
        text = drill.draw(rng)
        try:
            solution = drill.solve(text)
        except DrillReject:
            continue
        if keep(text, solution):
            return text, solution
    raise Reject("no drill draw suits this level")


def ranked(rng: Random, rank: int, key: int, *pools: list[tuple]) -> list[tuple] | None:
    """Three mistakes that leave the key's number ``rank``-th of the four, counted from the
    lowest, so that its size says nothing about it. None when a side runs short.

    A mistake is ``(number, ...)``. No number is offered twice, and an earlier pool is used up
    before a later one is touched.
    """
    found: dict = {}
    for pool in pools:
        for mistake in rng.sample(pool, len(pool)):
            if mistake[0] != key:
                found.setdefault(mistake[0], mistake)
    lower = [mistake for mistake in found.values() if mistake[0] < key]
    higher = [mistake for mistake in found.values() if mistake[0] > key]
    if len(lower) < rank - 1 or len(higher) < 4 - rank:
        return None
    return lower[: rank - 1] + higher[: 4 - rank]
