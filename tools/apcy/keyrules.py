"""Answer-key pattern rules, shared by `apcy blueprint check` (planned keys) and `apcy keys check`.

A grid is a list of QUESTIONS entries, a letter or None where no key is known yet (an undrafted
question). A gap breaks runs and patterns, so a partly drafted exam is judged on what exists.
"""

from __future__ import annotations

from collections import Counter

from apcy import blueprint_constants as K
from apcy.rulelib import Violation

Grid = list[str | None]


def make_grid(keys: dict[int, str]) -> Grid:
    return [keys.get(number) for number in range(1, K.QUESTIONS + 1)]


def _runs(grid: Grid) -> list[tuple[int, int, str]]:
    """Maximal runs of one letter as (first number, length, letter)."""
    runs: list[tuple[int, int, str]] = []
    start = 0
    while start < len(grid):
        letter = grid[start]
        if letter is None:
            start += 1
            continue
        end = start
        while end + 1 < len(grid) and grid[end + 1] == letter:
            end += 1
        runs.append((start + 1, end - start + 1, letter))
        start = end + 1
    return runs


def period_window(period: int) -> int:
    """Questions a pattern of this period must cover to count as repeating."""
    return max(K.KEY_PERIOD_MIN_SPAN, 2 * period)


def _periodic(grid: Grid, period: int) -> list[tuple[int, int]]:
    """Maximal stretches (first number, length) where grid[i] == grid[i + period] without a gap."""
    found: list[tuple[int, int]] = []
    start: int | None = None
    count = 0
    for index in range(len(grid) - period + 1):
        match = (
            index + period < len(grid)
            and grid[index] is not None
            and grid[index] == grid[index + period]
        )
        if match:
            if start is None:
                start = index
            count += 1
        elif start is not None:
            found.append((start + 1, count + period))
            start = None
            count = 0
    return found


def grid_violations(
    where: str, grid: Grid, set_of: dict[int, str | None], complete: bool
) -> list[Violation]:
    """Key count (when complete), run length, runs of the maximum, patterns and uniform sets."""
    found: list[Violation] = []
    if complete:
        counts = Counter(letter for letter in grid if letter is not None)
        for letter in K.OPTION_LETTERS:
            if counts[letter] != K.KEYS_PER_LETTER:
                found.append(
                    Violation(
                        "key count",
                        f"{where} key {letter}",
                        str(counts[letter]),
                        f"exactly {K.KEYS_PER_LETTER}",
                    )
                )
    runs = _runs(grid)
    for first, length, letter in runs:
        if length > K.KEY_MAX_RUN:
            found.append(
                Violation(
                    "run length",
                    f"{where} questions {first} to {first + length - 1}",
                    f"{length} in a row on {letter}",
                    f"at most {K.KEY_MAX_RUN}",
                )
            )
    long_runs = [run for run in runs if run[1] == K.KEY_MAX_RUN]
    if len(long_runs) > K.KEY_MAX_LONG_RUNS:
        where_runs = ", ".join(f"{first} ({letter})" for first, _, letter in long_runs)
        found.append(
            Violation(
                "run count",
                where,
                f"{len(long_runs)} runs of {K.KEY_MAX_RUN} (at {where_runs})",
                f"at most {K.KEY_MAX_LONG_RUNS}",
            )
        )
    reported: list[tuple[int, int]] = []
    for period in range(K.KEY_PERIOD_RANGE[0], K.KEY_PERIOD_RANGE[1] + 1):
        window = period_window(period)
        for first, length in _periodic(grid, period):
            end = first + length - 1
            if length < window or any(a <= first and end <= b for a, b in reported):
                continue
            reported.append((first, end))
            found.append(
                Violation(
                    "periodic pattern",
                    f"{where} questions {first} to {end}",
                    f"period {period} repeats across {length} questions",
                    f"fewer than {window} for period {period}",
                )
            )
    by_set: dict[str, list[str | None]] = {}
    for number, set_id in set_of.items():
        if set_id is not None and 1 <= number <= len(grid):
            by_set.setdefault(set_id, []).append(grid[number - 1])
    for set_id, keys in sorted(by_set.items()):
        known = [key for key in keys if key is not None]
        if len(known) == len(keys) and len(keys) > 1 and len(set(known)) == 1:
            found.append(
                Violation(
                    "set uniform key",
                    f"{where} set {set_id}",
                    f"all {len(keys)} questions keyed {known[0]}",
                    "at least two different letters",
                )
            )
    return found


def grid_distance(first: Grid, second: Grid) -> int:
    """Positions where both grids have a key and the keys differ."""
    return sum(
        1 for a, b in zip(first, second, strict=True) if a is not None and b is not None and a != b
    )


def distance_violations(
    names: list[str], grids: list[Grid], minimum: int = K.KEY_GRID_MIN_DISTANCE
) -> list[Violation]:
    found: list[Violation] = []
    for i, first in enumerate(grids):
        for j in range(i + 1, len(grids)):
            distance = grid_distance(first, grids[j])
            if distance < minimum:
                found.append(
                    Violation(
                        "cross-exam key distance",
                        f"{names[i]} and {names[j]}",
                        f"{distance} of {K.QUESTIONS} positions differ",
                        f"at least {minimum}",
                    )
                )
    return found
