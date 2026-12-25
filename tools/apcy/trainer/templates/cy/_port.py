"""Adapters from the original drill generators and independent solvers."""

from __future__ import annotations

from random import Random

from apcy.drills import CRYPTO, FILES, NETWORK, RECORDS
from apcy.drills.model import Drill
from apcy.trainer.template import Draft, Printed

DRILLS: dict[str, Drill] = {
    **{f"crypto-{name}": drill for name, drill in CRYPTO.items()},
    **{f"files-{name}": drill for name, drill in FILES.items()},
    **{f"network-{name}": drill for name, drill in NETWORK.items()},
    **{f"records-{name}": drill for name, drill in RECORDS.items()},
}


def make_draw(name: str):
    drill = DRILLS[name]

    def draw(rng: Random, level: str) -> Draft:
        del level  # the original solver defines the full difficulty envelope
        prompt = f"{drill.title}. {drill.instructions}"
        stimulus = drill.draw(rng)
        solution = drill.solve(stimulus)
        return Draft(
            f"{prompt}\n\nSTIMULUS:\n{stimulus}",
            solution.answer,
            solution.reason,
            format_hint="the exact result, including labels and punctuation",
        )

    return draw


def make_solve(name: str):
    drill = DRILLS[name]

    def solve(printed: Printed) -> str:
        _, marker, stimulus = printed.stem.partition("\n\nSTIMULUS:\n")
        if not marker or not stimulus:
            raise ValueError("printed question is missing its stimulus")
        return drill.solve(stimulus).answer

    return solve
