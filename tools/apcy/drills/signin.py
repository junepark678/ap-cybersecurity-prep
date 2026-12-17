"""Failed sign-ins: count failures per source inside a time window and name the pattern.

Rows are auth-log rows (`specs/calibration.yaml`, `auth_log`) from the library catalog's sign-in
service. Patrons sign in with a library card number, so no row needs an account name beyond what
the `study` namespace reserves. Parsing, the window, per-source counts and the top source come from
`apcy.verify.helpers.logs` (`parse_rows`, `select`, `group_by`, `top`). The pattern is named from
the counted rows with the framework's indicators (EK 4.4.D.1, 4.4.D.3, 4.4.D.4):

- online guessing against one account: repeated failures for a single card;
- password spraying: failures for many different cards within seconds from one address;
- credential stuffing: a burst of failures the service flags as the card's preset PIN, which this
  course counts as a default credential.

A draw whose top source fits none of these, or more than one, is degenerate and redrawn.
"""

from __future__ import annotations

import random
import re
from collections import Counter
from dataclasses import dataclass
from datetime import datetime, time, timedelta

from apcy.drills.core import Degenerate, Problem, arrange, fence, read_fence
from apcy.drills.pool import DEFAULT, Pool, host_in, subnet
from apcy.verify.helpers import logs as lg

COVERAGE = ("LO-4.4.D", "EK-4.4.D.1", "EK-4.4.D.3", "EK-4.4.D.4")
MONTHS = ("Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec")
FAILED = "sign-in failed"
PRESET = "(preset PIN)"
GUESSING = "online guessing against one account"
SPRAYING = "password spraying"
STUFFING = "credential stuffing"
PATTERNS = (GUESSING, SPRAYING, STUFFING)
SPRAY_SECONDS = 30  # "within seconds"
MIN_BURST = 4
_CARD = re.compile(r"\bcard (\d{5})\b")
_WINDOW = re.compile(r"from (\d{2}:\d{2}:\d{2}) to (\d{2}:\d{2}:\d{2}) inclusive")
_OPTION = re.compile(r"`([\d.]+)`: (\d+) failed sign-ins?, (.+)")


@dataclass(frozen=True)
class Event:
    at: datetime
    outcome: str  # "failed" or "accepted"
    card: str
    source: str
    preset: bool = False

    def message(self) -> str:
        verb = FAILED if self.outcome == "failed" else "sign-in accepted"
        tail = f" {PRESET}" if self.preset else ""
        return f"{verb} for card {self.card} from {self.source}{tail}"


@dataclass(frozen=True)
class LogSpec:
    host: str
    pid: int
    events: tuple[Event, ...]
    start: datetime
    end: datetime

    def rows(self) -> list[str]:
        ordered = sorted(self.events, key=lambda event: event.at)
        return [
            f"{number} - {event.at.strftime('%b')} {event.at.day:2d} "
            f"{event.at.strftime('%H:%M:%S')} {self.host} catalog-auth[{self.pid}]: "
            f"{event.message()}"
            for number, event in enumerate(ordered, 1)
        ]

    def window_text(self) -> str:
        return f"from {self.start:%H:%M:%S} to {self.end:%H:%M:%S} inclusive"


def card_of(row: lg.LogRow) -> str | None:
    found = _CARD.search(row.fields.get("message", row.text))
    return found[1] if found else None


@dataclass(frozen=True)
class Reading:
    """What the helpers find in the printed rows."""

    counts: dict[str, int]
    top: list[str]
    whole_counts: dict[str, int]
    pattern: str | None  # None when the top source fits no pattern or more than one


def classify(rows: list[lg.LogRow]) -> str | None:
    """The one pattern the failures from one source fit, or None."""
    if len(rows) < MIN_BURST:
        return None
    cards = lg.group_by(rows, card_of)
    flagged = [PRESET in row.text for row in rows]
    span = (max(row.time for row in rows) - min(row.time for row in rows)).total_seconds()
    fits = []
    if all(flagged) and span <= 2 * SPRAY_SECONDS:
        fits.append(STUFFING)
    if not any(flagged):
        if len(cards) == 1 and len(rows) >= MIN_BURST:
            fits.append(GUESSING)
        if len(cards) == len(rows) >= MIN_BURST and span <= SPRAY_SECONDS:
            fits.append(SPRAYING)
    return fits[0] if len(fits) == 1 else None


def read(rows: list[lg.LogRow], window: tuple[time, time]) -> Reading:
    failed = lg.select(rows, FAILED, window)
    counts = lg.group_by(failed, "source")
    top = lg.top(counts)
    whole = lg.group_by(lg.select(rows, FAILED), "source")
    pattern = None
    if len(top) == 1:
        pattern = classify([row for row in failed if lg.source_address(row) == top[0]])
    return Reading(dict(counts), top, dict(whole), pattern)


def option_text(source: str, count: int, pattern: str) -> str:
    return f"`{source}`: {count} failed sign-in{'s' if count != 1 else ''}, {pattern}"


class FailedLogins:
    name = "failed-logins"
    title = "Count failed sign-ins and name the pattern"
    coverage = COVERAGE
    intro = (
        "Each problem prints rows from the library catalog's sign-in service; patrons sign in "
        "with a five-digit card number. Count only `sign-in failed` rows, only inside the stated "
        "window, grouped by the address after `from`. Then name the pattern the busiest source "
        "shows: repeated failures for one card are online guessing against one account; "
        "failures for many different cards within seconds are password spraying; a burst the "
        f"service flags `{PRESET}` (the starting PIN printed on new cards, a default "
        "credential) is credential stuffing."
    )

    def __init__(self, pool: Pool = DEFAULT) -> None:
        self.pool = pool

    def draw(self, rng: random.Random) -> LogSpec:
        block = rng.choice(self.pool.networks())
        sources: list[str] = []
        while len(sources) < 4:
            address = str(host_in(rng, subnet(rng, block, 24)))
            if address not in sources:
                sources.append(address)
        top, *rest = sources
        day = datetime(2026, rng.randint(1, 12), rng.randint(1, 28), rng.randint(8, 20))
        start = day + timedelta(minutes=rng.randrange(0, 50))
        length = timedelta(minutes=rng.choice((5, 10)))
        end = start + length - timedelta(seconds=1)
        pattern = rng.choice(PATTERNS)
        cards = [f"{rng.randrange(10000, 99999)}" for _ in range(12)]
        events: list[Event] = []
        burst = rng.randint(MIN_BURST, 7)

        def moment(low: datetime, high: datetime) -> datetime:
            return low + timedelta(seconds=rng.randrange(int((high - low).total_seconds()) + 1))

        if pattern == GUESSING:
            card = cards[0]
            for _ in range(burst):
                events.append(Event(moment(start, end), "failed", card, top))
        else:
            begin = moment(start, end - timedelta(seconds=SPRAY_SECONDS))
            for index in range(burst):
                at = begin + timedelta(seconds=rng.randrange(SPRAY_SECONDS + 1))
                card = cards[index] if pattern == SPRAYING or rng.random() < 0.8 else cards[0]
                events.append(Event(at, "failed", card, top, preset=pattern == STUFFING))
        # Other sources in the window: fewer failures each, some for one card, some flagged.
        for source in rest:
            for _ in range(rng.randint(0, burst - 1)):
                events.append(
                    Event(
                        moment(start, end),
                        "failed",
                        rng.choice(cards),
                        source,
                        preset=rng.random() < 0.2,
                    )
                )
        # Outside the window: failures that would change the answer if the window were ignored.
        before = (start - timedelta(minutes=12), start - timedelta(seconds=1))
        after = (end + timedelta(seconds=1), end + timedelta(minutes=12))
        loud = rng.choice(rest + [top])
        for _ in range(rng.randint(2, burst + 1)):
            events.append(Event(moment(*rng.choice((before, after))), "failed", cards[1], loud))
        # Accepted sign-ins, which are not failures, in and out of the window.
        for _ in range(rng.randint(1, 3)):
            events.append(
                Event(moment(start, end), "accepted", rng.choice(cards), rng.choice(sources))
            )
        if rng.random() < 0.5:
            events.append(Event(moment(start, end), "accepted", cards[0], top))
        return LogSpec(
            rng.choice(self.pool.hosts), rng.randint(300, 9800), tuple(events), start, end
        )

    def reading(self, spec: LogSpec) -> Reading:
        rows = lg.parse_rows(spec.rows(), family="auth_log", year=None)
        return read(rows, (spec.start.time(), spec.end.time()))

    def check(self, spec: LogSpec) -> None:
        times = [event.at for event in spec.events]
        if len(set(times)) != len(times):
            raise Degenerate("two rows share a timestamp")
        if any(t.date() != spec.start.date() for t in times):
            raise Degenerate("rows cross midnight")
        reading = self.reading(spec)
        if len(reading.top) != 1:
            raise Degenerate("no single busiest source in the window")
        top = reading.top[0]
        if reading.pattern is None:
            raise Degenerate("the busiest source fits no pattern, or more than one")
        whole_top = lg.top(Counter(reading.whole_counts))
        if whole_top == [top] and reading.whole_counts[top] == reading.counts[top]:
            raise Degenerate("ignoring the window gives the same answer")

    def pose(self, spec: LogSpec, rng: random.Random) -> Problem:
        reading = self.reading(spec)
        top = reading.top[0]
        count = reading.counts[top]
        assert reading.pattern is not None
        correct = option_text(top, count, reading.pattern)
        rows = lg.parse_rows(spec.rows(), family="auth_log")
        all_from_top = [
            row
            for row in lg.select(rows, window=(spec.start.time(), spec.end.time()))
            if lg.source_address(row) == top
        ]
        runner_up = sorted(
            (source for source in reading.whole_counts if source != top),
            key=lambda source: -reading.whole_counts[source],
        )
        wrong = [
            option_text(top, reading.whole_counts[top], reading.pattern),
            option_text(top, len(all_from_top), reading.pattern),
            *(option_text(top, count, other) for other in PATTERNS if other != reading.pattern),
            *(
                option_text(source, reading.whole_counts[source], reading.pattern)
                for source in runner_up
            ),
            option_text(top, count + 1, reading.pattern),
            option_text(top, count - 1, reading.pattern),
        ]
        options, key = arrange(rng, correct, wrong, lambda text: text == correct)
        others = ", ".join(
            f"`{source}` {reading.counts[source]}"
            for source in sorted(reading.counts, key=lambda s: -reading.counts[s])
            if source != top
        )
        return Problem(
            self.name,
            "Which source has the most failed sign-ins "
            f"{spec.window_text()}, how many, and which pattern do they show?",
            fence("\n".join(spec.rows())),
            options,
            key,
            correct,
            f"Inside the window `{top}` has {count} failed sign-ins"
            + (f" (others: {others})" if others else "")
            + f"; they fit {reading.pattern}.",
        )

    def judge(self, problem: Problem) -> list[bool]:
        rows = lg.parse_rows(read_fence(problem.stimulus), family="auth_log")
        found = _WINDOW.search(problem.stem)
        if not found:
            raise ValueError("no window in the stem")
        window = tuple(time.fromisoformat(part) for part in found.groups())
        reading = read(rows, window)  # type: ignore[arg-type]
        flags = []
        for text in problem.options:
            option = _OPTION.fullmatch(text)
            if not option:
                raise ValueError(f"not a count option: {text!r}")
            source, count, pattern = option[1], int(option[2]), option[3]
            flags.append(
                reading.top == [source]
                and reading.counts[source] == count
                and reading.pattern == pattern
            )
        return flags
