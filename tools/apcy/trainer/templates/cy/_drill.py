"""Draw from a drill in tools/apcy/drills, which also supplies the key."""

from __future__ import annotations

from collections.abc import Callable
from random import Random

from apcy.drills.model import Drill, Solution
from apcy.drills.model import Reject as DrillReject
from apcy.trainer.template import Reject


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
