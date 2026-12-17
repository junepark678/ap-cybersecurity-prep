"""A draw contains only the text to print. Solvers receive no generator state."""

from collections import deque
from collections.abc import Callable, Iterable
from dataclasses import dataclass
from random import Random


class Reject(ValueError):
    """A well-formed draw that would make a trivial or ambiguous problem."""


def require(condition: bool, message: str) -> None:
    if not condition:
        raise Reject(message)


def unique[T](candidates: Iterable[T]) -> T:
    matches = list(candidates)
    require(len(matches) == 1, f"expected one solution, found {len(matches)}")
    return matches[0]


@dataclass(frozen=True)
class Solution:
    answer: str
    reason: str
    # Where the stimulus has incidental fields, identify just the task being solved.
    identity: str | None = None


@dataclass(frozen=True)
class Drill:
    title: str
    instructions: str
    draw: Callable[[Random], str]
    solve: Callable[[str], Solution]
    coverage: tuple[str, ...]
    table: bool = False

    def problems(self, seed: int, count: int) -> list[tuple[str, Solution]]:
        if count < 1:
            raise ValueError("count must be positive")
        rng = Random(f"{self.title}/{seed}")
        questions = []
        # Keep repeats out of a sheet without exhausting a finite domain on large runs.
        recent: deque[str] = deque(maxlen=100)
        for index in range(count):
            for _ in range(256):
                text = self.draw(rng)
                try:
                    solution = self.solve(text)
                except Reject:
                    continue
                identity = solution.identity or text
                if identity in recent:
                    continue
                recent.append(identity)
                questions.append((text, solution))
                break
            else:
                raise ValueError(f"could not draw problem {index + 1} for seed {seed}")
        return questions
