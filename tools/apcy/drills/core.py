"""Problem model, the seeded redraw loop and the Markdown worksheet and answer pages.

A kind turns a random draw into a `spec` (the raw parameters), refuses degenerate specs, poses a
spec as a printed problem with four options, and judges a printed problem. `judge` reads only the
printed stem, stimulus and options, never the spec or the key, and asks the A0.5 helpers which
options are correct. Generation keeps a problem only when exactly one option is correct and it is
the one the kind meant; any other outcome is a bug and stops generation.
"""

from __future__ import annotations

import random
from collections.abc import Callable, Sequence
from dataclasses import dataclass, field
from typing import Any, Protocol

LETTERS = "ABCD"
OPTIONS = 4
MAX_DRAWS = 400  # per problem; a kind that cannot find a sound draw in this many is broken
SEED_PREFIX = "apcy-drills"


class Degenerate(Exception):
    """A draw that would make a weak or ambiguous problem; the generator redraws."""


class GenerationError(RuntimeError):
    """A kind produced a problem its own judge does not accept, or could not draw at all."""


@dataclass(frozen=True)
class Problem:
    kind: str
    stem: str  # Markdown prose that asks the question
    stimulus: str  # Markdown block (fenced code or table), may be empty
    options: tuple[str, ...]  # inline Markdown, printed as A to D
    key: int  # index of the correct option
    answer: str  # the computed value, for the answer page
    work: str  # one or two sentences showing how the value follows
    facts: dict[str, Any] = field(default_factory=dict, compare=False)

    @property
    def letter(self) -> str:
        return LETTERS[self.key]


class Kind(Protocol):
    name: str
    title: str
    coverage: tuple[str, ...]
    intro: str

    def draw(self, rng: random.Random) -> Any: ...

    def check(self, spec: Any) -> None: ...

    def pose(self, spec: Any, rng: random.Random) -> Problem: ...

    def judge(self, problem: Problem) -> list[bool]: ...


def rng_for(kind: str, seed: int) -> random.Random:
    """String seeds hash with SHA-512, so the stream is the same on every run and platform."""
    return random.Random(f"{SEED_PREFIX}:{kind}:{seed}")


def arrange(
    rng: random.Random,
    correct: str,
    distractors: Sequence[str],
    is_correct: Callable[[str], bool],
    meaning: Callable[[str], object] = lambda text: text,
) -> tuple[tuple[str, ...], int]:
    """Four options: the correct one and the first three distractors that the predicate rejects and
    that mean something different from every option already chosen (`meaning` maps an option to
    what it says, so `2` and `2^1 (2)` are one option), shuffled. Too few such distractors is a
    degenerate draw."""
    chosen: list[str] = []
    meanings = {meaning(correct)}
    for text in distractors:
        if meaning(text) in meanings or is_correct(text):
            continue
        meanings.add(meaning(text))
        chosen.append(text)
        if len(chosen) == OPTIONS - 1:
            break
    if len(chosen) < OPTIONS - 1:
        raise Degenerate("fewer than three distinct wrong options")
    options = [correct, *chosen]
    rng.shuffle(options)
    return tuple(options), options.index(correct)


@dataclass
class Stats:
    drawn: int = 0
    rejected: int = 0
    reasons: dict[str, int] = field(default_factory=dict)

    def reject(self, reason: str) -> None:
        self.rejected += 1
        self.reasons[reason] = self.reasons.get(reason, 0) + 1


def verify(kind: Kind, problem: Problem) -> None:
    """The judge, reading only the printed problem, must find one correct option: the key."""
    flags = kind.judge(problem)
    if len(flags) != len(problem.options) or flags.count(True) != 1 or not flags[problem.key]:
        raise GenerationError(
            f"{kind.name}: judge found {flags} for key {problem.letter}:\n{render_problem(problem)}"
        )


def next_problem(
    kind: Kind, rng: random.Random, seen: set[str], stats: Stats | None = None
) -> Problem:
    stats = stats if stats is not None else Stats()
    for _ in range(MAX_DRAWS):
        stats.drawn += 1
        spec = kind.draw(rng)
        try:
            kind.check(spec)
            problem = kind.pose(spec, rng)
        except Degenerate as reason:
            stats.reject(str(reason))
            continue
        text = problem.stem + problem.stimulus
        if text in seen:
            stats.reject("repeats an earlier problem on the worksheet")
            continue
        verify(kind, problem)
        seen.add(text)
        return problem
    raise GenerationError(f"{kind.name}: no sound draw in {MAX_DRAWS} attempts")


def generate(kind: Kind, seed: int, count: int, stats: Stats | None = None) -> list[Problem]:
    if count < 1:
        raise ValueError("count must be at least 1")
    rng = rng_for(kind.name, seed)
    seen: set[str] = set()
    return [next_problem(kind, rng, seen, stats) for _ in range(count)]


# -- Markdown ---------------------------------------------------------------------------------


def render_problem(problem: Problem, number: int | None = None) -> str:
    parts = []
    if number is not None:
        parts.append(f"## Problem {number}")
    parts.append(problem.stem)
    if problem.stimulus:
        parts.append(problem.stimulus)
    parts.append("\n".join(f"- **{LETTERS[i]}.** {text}" for i, text in enumerate(problem.options)))
    return "\n\n".join(parts)


def command_line(kind: str, seed: int, count: int) -> str:
    return f"apcy drills generate --kind {kind} --seed {seed} --count {count}"


def worksheet(kind: Kind, seed: int, problems: list[Problem], answers_link: str, label: str) -> str:
    head = [
        f"# {kind.title}: {label}",
        "",
        f"Kind `{kind.name}`, seed {seed}, {len(problems)} problems. "
        f"Framework: {', '.join(kind.coverage)}.",
        "",
        f"The problems are those of `{command_line(kind.name, seed, len(problems))}`. "
        "Generated; do not edit by hand. "
        f"Answers are on the [separate answer page]({answers_link}).",
        "",
        kind.intro,
    ]
    body = [render_problem(problem, number) for number, problem in enumerate(problems, 1)]
    return "\n".join(head) + "\n\n" + "\n\n".join(body) + "\n"


def answer_page(
    kind: Kind, seed: int, problems: list[Problem], worksheet_link: str, label: str
) -> str:
    lines = [
        f"# {kind.title}: {label} answers",
        "",
        f"Kind `{kind.name}`, seed {seed}. Back to the [worksheet]({worksheet_link}).",
        "",
        "Every answer below was computed from the printed problem by the repository's checking "
        "helpers, which also confirmed that no other option is correct.",
        "",
        "| Problem | Option | Answer |",
        "| --- | --- | --- |",
    ]
    for number, problem in enumerate(problems, 1):
        lines.append(f"| {number} | {problem.letter} | {problem.answer} |")
    lines.extend(["", "## Working", ""])
    for number, problem in enumerate(problems, 1):
        lines.append(f"{number}. **{problem.letter}.** {problem.work}")
    return "\n".join(lines) + "\n"


def markdown_table(header: Sequence[str], rows: Sequence[Sequence[str]]) -> str:
    lines = ["| " + " | ".join(header) + " |", "| " + " | ".join("---" for _ in header) + " |"]
    lines.extend("| " + " | ".join(row) + " |" for row in rows)
    return "\n".join(lines)


def read_table(text: str) -> tuple[list[str], list[list[str]]]:
    """The header and body rows of the first Markdown pipe table in text."""
    rows = [
        [cell.strip() for cell in line.strip().strip("|").split("|")]
        for line in text.splitlines()
        if line.strip().startswith("|")
    ]
    if len(rows) < 2:
        raise ValueError("no table")
    return rows[0], [row for row in rows[2:]]


def fence(text: str) -> str:
    return f"```text\n{text}\n```"


def read_fence(text: str) -> list[str]:
    """The lines inside the first fenced block of text."""
    lines = text.splitlines()
    start = next(i for i, line in enumerate(lines) if line.startswith("```"))
    end = next(i for i in range(start + 1, len(lines)) if lines[i].startswith("```"))
    return lines[start + 1 : end]


def strip_code(text: str) -> str:
    return text.strip().strip("`").strip()
