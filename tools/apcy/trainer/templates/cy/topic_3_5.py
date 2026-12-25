"""Topic 3.5: what a threshold rule reports from a connection log.

Easy counts different hosts inside one stated minute. Medium slides a 60 second window along the
log. Hard counts ports host by host, so that a source may be loud without tripping the rule. Each
log is drawn until the slips that the feedback names give the options it gives them.
solvers/topic_3_5.py opens a window at each log line and reads forward, and judges every option.
"""

from __future__ import annotations

import re
from fractions import Fraction
from random import Random
from typing import NamedTuple

from apcy.trainer import distract
from apcy.trainer.template import (
    Choices,
    Draft,
    Numeric,
    Option,
    Reject,
    Template,
    log,
    paragraph,
)
from apcy.trainer.templates.cy.solvers import topic_3_5 as solvers

SKILL = "cy-3-5"
AUTHOR = "sonnet-5.6"  # of the templates; a blind solver is another line

# Unit 3's organizations, hosts and address block in registry/scenarios.yaml.
PLACES = (
    "Ambergill Hospital",
    "Kestrelmoor College",
    "Drumlin Freight",
    "Sablecroft Hotel",
    "Nettleby Arena",
    "Vellacott Winery",
    "Orrery Observatory",
)
HOSTS = (
    "ward-ws-03",
    "lab-pc-14",
    "freight-db",
    "council-web",
    "dmz-web",
    "int-dns",
    "dhcp-63",
    "syslog-63",
    "dome-ctl",
    "arena-ap",
)
SOURCES = ("10.63.6.20", "10.63.6.31", "10.63.6.44", "10.63.6.52", "10.63.7.18", "10.63.7.25")
PORTS = (21, 22, 23, 25, 80, 443, 445, 3389)
WHOLE = ("whole",)
ROLLING = ("rolling",)


class Line(NamedTuple):
    at: int  # seconds after midnight
    source: str
    host: str
    port: int


# -- counting, and the ways of counting it wrongly ---------------------------------


def _shares(window: tuple, one: int, other: int) -> bool:
    """Whether a line at ``other`` still counts when the line at ``one`` is read."""
    kind = window[0]
    if kind == "rolling":
        return 0 <= one - other <= 59
    if kind == "minute":
        return other <= one and one // 60 == other // 60
    if kind == "blocks":
        origin = window[1]
        return other <= one and (one - origin) // 60 == (other - origin) // 60
    if kind == "fixed":
        start, end = window[1:]
        return start <= other <= one <= end
    return other <= one


def _count(held: list[Line], line: Line, thing: str) -> int:
    if thing == "lines":
        return len(held)
    if thing == "hosts":
        return len({other.host for other in held})
    if thing == "ports":  # on the host of the line being read
        return len({other.port for other in held if other.host == line.host})
    return len({other.port for other in held})  # "anyports"


def _most(lines: list[Line], window: tuple, thing: str) -> tuple[int, int, int]:
    """The highest count the lines of one source reach, and the first and last time it spans."""
    best = (0, 0, 0)
    for index, line in enumerate(lines):
        held = [o for o in lines[: index + 1] if _shares(window, line.at, o.at)]
        if not held:
            continue
        found = _count(held, line, thing)
        if found > best[0]:
            if thing == "ports":
                held = [o for o in held if o.host == line.host]
            best = (found, held[0].at, line.at)
    return best


def _first(lines: list[Line], need: int, window: tuple, thing: str, merged=False) -> int | None:
    """When the count first reaches ``need``, source by source unless ``merged``."""
    for index, line in enumerate(lines):
        held = [
            o
            for o in lines[: index + 1]
            if (merged or o.source == line.source) and _shares(window, line.at, o.at)
        ]
        if held and line in held and _count(held, line, thing) >= need:
            return line.at
    return None


def _closed(lines: list[Line], need: int, window: tuple, thing: str) -> int | None:
    """The last line of the window that first reaches the threshold: what a reader reports who
    waits for the window to finish."""
    at = _first(lines, need, window, thing)
    if at is None:
        return None
    line = next(o for o in lines if o.at == at)
    mine = _of(lines, line.source)
    if window[0] == "fixed":
        return max(o.at for o in mine if window[1] <= o.at <= window[2])
    start = next(o.at for o in mine if o.at >= at - 59)
    return max(o.at for o in mine if o.at <= start + 59)


def _of(lines: list[Line], source: str) -> list[Line]:
    return [line for line in lines if line.source == source]


def _clock(at: int) -> str:
    return f"{at // 3600:02d}:{at // 60 % 60:02d}:{at % 60:02d}"


def _shown(lines: list[Line]) -> list[str]:
    return [f"{_clock(o.at)} {o.source} > {o.host}:{o.port}" for o in lines]


# -- one source's lines ------------------------------------------------------------


def _times(rng: Random, start: int, count: int, gap: tuple[int, int]) -> list[int]:
    times = [start]
    while len(times) < count:
        times.append(times[-1] + rng.randint(*gap))
    return times


def _burst(rng: Random, kind: str, need: int, rule: str, start: int) -> list[tuple]:
    """(time, host, port) for one source. ``kind`` is what the source does."""
    one_host = rng.choice(HOSTS)
    hosts = rng.sample(HOSTS, 8)
    ports = rng.sample(PORTS, 8)
    port = rng.choice(PORTS)
    if kind == "over":
        count = need + (rng.random() < 0.3)
        # Under the port rule the host is fixed and the port changes, and the other way round.
        targets = [
            (one_host, ports[i]) if rule == "ports" else (hosts[i], port) for i in range(count)
        ]
        if rng.random() < 0.6:
            targets.insert(rng.randrange(1, len(targets)), rng.choice(targets))
        gap = (3, 58 // (len(targets) - 1))
    elif kind == "repeats":
        distinct = [
            (one_host, ports[i]) if rule == "ports" else (hosts[i], port) for i in range(need - 1)
        ]
        targets = distinct + rng.choices(distinct, k=rng.randint(1, 2))
        rng.shuffle(targets)
        gap = (3, 58 // (len(targets) - 1))
    elif kind == "spread":
        count = need + (rng.random() < 0.3)
        targets = [
            (one_host, ports[i]) if rule == "ports" else (hosts[i], port) for i in range(count)
        ]
        gap = (19, 34) if need > 3 else (31, 42)
    elif kind == "scattered":  # many ports, but not on one host
        count = need + rng.randint(0, 1)
        targets = [(hosts[i % 2], ports[i]) for i in range(count)]
        gap = (3, 58 // (len(targets) - 1))
    else:  # "quiet"
        count = rng.randint(2, need - 1)
        targets = [
            (one_host, ports[i]) if rule == "ports" else (hosts[i], port) for i in range(count)
        ]
        gap = (8, 30)
    times = _times(rng, start, len(targets), gap)
    return [(at, host, port) for at, (host, port) in zip(times, targets)]


def _merge(bursts: dict[str, list[tuple]]) -> list[Line] | None:
    lines = sorted(Line(at, source, h, p) for source, rows in bursts.items() for at, h, p in rows)
    if len({line.at for line in lines}) != len(lines) or len(lines) > 13:
        return None
    # A rule that says "within any 60 seconds" must not turn on whether 60 apart is inside.
    for i, one in enumerate(lines):
        if any(other.at - one.at == 60 for other in lines[i + 1 :]):
            return None
    return lines


def _base(rng: Random) -> int:
    return 3600 * rng.randint(7, 19) + 60 * rng.randint(2, 55)


def _rule_text(place: str, need: int, rule: str, window: tuple) -> str:
    things = "different hosts" if rule == "hosts" else "different ports on one host"
    when = (
        f"from {_clock(window[1])} through {_clock(window[2])}"
        if window[0] == "fixed"
        else "within any 60 seconds"
    )
    return f"{place} alerts as soon as one source has tried {need} or more {things} {when}."


def _setup(rng: Random, level: str) -> tuple[str, int, str, tuple, int]:
    """The place, the threshold, what is counted, the window and the time the log turns on."""
    base = _base(rng)
    rule = "ports" if level == "hard" else "hosts"
    need = rng.choice((3, 4) if level != "medium" else (4, 5))
    window = ("fixed", base, base + 59) if level == "easy" else ROLLING
    return rng.choice(PLACES), need, rule, window, base


def _stem(place, need, rule, window, lines, *tail) -> list:
    return [
        paragraph(_rule_text(place, need, rule, window)),
        paragraph("Each line is one connection try: time, source > host:port."),
        log(_shown(lines)),
        *(paragraph(text) for text in tail),
    ]


def _start(rng: Random, level: str, kind: str, base: int) -> int:
    if level == "easy":
        # Lines just before the window matter only to the source that they should fool.
        return base - rng.randint(35, 90) if kind == "spread" else base + rng.randint(0, 12)
    if kind == "over" and rng.random() < 0.5:
        return base + rng.randint(35, 50)  # across the turn of a minute
    return base + rng.randint(0, 100)


UNDER = {
    "easy": ("repeats", "spread"),
    "medium": ("repeats", "spread"),
    "hard": ("repeats", "scattered", "scattered", "spread"),
}


# What the rule is there to notice.
SCAN = {
    "hosts": "One source trying host after host is what a network scan looks like.",
    "ports": "One source trying port after port on a host is what a port scan looks like.",
}


# -- which sources -----------------------------------------------------------------

SOURCE_QUESTION = "Which sources does the rule alert on?"


def _things(rule: str, count: int) -> str:
    if rule == "hosts":
        return f"{count} different host{'s' if count > 1 else ''}"
    return f"{count} different port{'s' if count > 1 else ''} on one host"


def _told(lines: list[Line], source: str, need: int, rule: str, window: tuple) -> str:
    """Why the rule does or does not alert on a source."""
    mine = _of(lines, source)
    best, start, end = _most(mine, window, rule)
    inside = "inside the window" if window[0] == "fixed" else "within 60 seconds"
    if best >= need:
        said = (
            f"{source} reaches {_things(rule, best)} from {_clock(start)} to {_clock(end)}, "
            "so the rule alerts on it."
        )
        if best == need:
            said += f" {need} meets “{need} or more”."
        if window == ROLLING and _first(mine, need, ("minute",), rule) is None:
            said += " The 60 seconds need not start on a whole minute."
        return said
    busy = _most(mine, window, "lines")[0]
    if rule == "ports" and _most(mine, window, "anyports")[0] >= need:
        tried = _most(mine, window, "anyports")[0]
        return (
            f"{source} tries {tried} ports {inside}, but on more than one host: "
            f"{best} at most on any one."
        )
    if busy >= need:
        return (
            f"{source} has {busy} lines {inside}, but they reach {_things(rule, best)}. "
            "A repeat adds nothing."
        )
    total = _most(mine, WHOLE, rule)[0]
    if total >= need:
        whole = _things(rule, total)
        return f"{source} reaches {whole} in the whole log, but {best} at most {inside}."
    return f"{source} reaches {_things(rule, best)} {inside}, short of {need}."


def _trap(lines: list[Line], source: str, need: int, window: tuple, rule: str) -> str | None:
    """The slip that alerting on this source would be: the sheet's trap of taking a loud source
    for the attack, or counting past the window, which the sheet has no trap for."""
    mine = _of(lines, source)
    if _most(mine, window, "lines")[0] >= need:
        return "loud-not-odd"
    return "window" if _most(mine, WHOLE, rule)[0] >= need else None


def _which_sources(rng: Random, level: str) -> Draft:
    # Drawn first: which of the two sources the rule alerts on.
    verdict = (rng.random() < 0.5, rng.random() < 0.5)
    place, need, rule, window, base = _setup(rng, level)
    sources = sorted(rng.sample(SOURCES, 2), key=lambda s: tuple(map(int, s.split("."))))
    for _ in range(400):
        kinds = ["over" if over else rng.choice(UNDER[level]) for over in verdict]
        bursts = {
            source: _burst(rng, kind, need, rule, _start(rng, level, kind, base))
            for source, kind in zip(sources, kinds)
        }
        lines = _merge(bursts)
        if lines is None:
            continue
        found = tuple(_most(_of(lines, s), window, rule)[0] >= need for s in sources)
        # A source under the threshold must look over it to one who counts wrongly.
        tempting = all(
            over or _trap(lines, s, need, window, rule) for s, over in zip(sources, verdict)
        )
        if found == verdict and tempting:
            break
    else:
        raise Reject("no log gives this verdict")
    first, second = sources
    words = {
        (True, False): f"{first}, not {second}",
        (False, True): f"{second}, not {first}",
        (True, True): "Both sources",
        (False, False): "Neither source",
    }
    told = {s: _told(lines, s, need, rule, window) for s in sources}

    def option(said: tuple[bool, bool]) -> Option:
        if said == verdict:
            return Option(words[said], " ".join(told.values()), True)
        missed = [s for s, one, true in zip(sources, said, verdict) if one != true]
        traps = [
            _trap(lines, s, need, window, rule)
            for s, one, true in zip(sources, said, verdict)
            if one and not true
        ]
        return Option(
            words[said],
            " ".join(told[s] for s in missed),
            False,
            "loud-not-odd" if "loud-not-odd" in traps else None,
        )

    return Draft(
        stem=_stem(place, need, rule, window, lines, SOURCE_QUESTION),
        answer=Choices(tuple(option(said) for said in words)),
        explanation=(
            f"{SCAN[rule]} Take one source at a time and count "
            + ("different hosts" if rule == "hosts" else "different ports on each host")
            + ". "
            + " ".join(told.values())
        ),
        identity=f"who {need} {rule} {[tuple(line) for line in lines]}",
    )


# -- when the first alert comes ----------------------------------------------------

TIME_QUESTION = "At what time does the rule raise its first alert?"
NO_ALERT = "It raises no alert"


def _slips(lines: list[Line], need: int, rule: str, window: tuple) -> dict[str, int | None]:
    """When each misreading of the rule has it alert first."""
    found = {}
    if rule == "ports":  # first: where this and "lines" agree, no try was a repeat
        found["anyports"] = _first(lines, need, window, "anyports")
    found |= {
        "lines": _first(lines, need, window, "lines"),
        "whole": _first(lines, need, WHOLE, rule),
        "merged": _first(lines, need, window, rule, merged=True),
        "more": _first(lines, need + 1, window, rule),
        "end": _closed(lines, need, window, rule),
    }
    if window == ROLLING:
        found["minute"] = _first(lines, need, ("minute",), rule)
        found["blocks"] = _first(lines, need, ("blocks", lines[0].at), rule)
    else:
        later = ("fixed", window[1] + 1, window[2])
        found["start"] = _first(lines, need, later, rule)
    return found


SLIP_TOLD = {
    "lines": "This counts every line. A repeat of the same {thing} adds nothing.",
    "whole": "This counts lines that are too far apart, or outside the window.",
    "merged": "This adds the two sources together. The rule counts one source at a time.",
    "anyports": "This counts ports on different hosts together. The rule takes one host.",
    "more": "This waits for more than {need}. “{need} or more” includes {need}.",
    "end": "This is that source’s last try in the minute. The count was reached before it.",
    "minute": "This starts a new count at each clock minute. Any 60 seconds may be taken.",
    "blocks": "This counts in fixed minutes from the first line. Any 60 seconds may be taken.",
    "start": "This leaves out the first second of the window, which “from” includes.",
}


def _first_alert(rng: Random, level: str) -> Draft:
    # Drawn first: no alert, or the place of the true time among the three offered.
    place_of_key = rng.choice((None, 0, 1, 2))
    place, need, rule, window, base = _setup(rng, level)
    sources = rng.sample(SOURCES, 2)
    for _ in range(1500):
        if place_of_key is None:
            kinds = [rng.choice(UNDER[level]), rng.choice(UNDER[level])]
        else:
            kinds = ["over", rng.choice((*UNDER[level], "quiet"))]
        bursts = {
            source: _burst(rng, kind, need, rule, _start(rng, level, kind, base))
            for source, kind in zip(sources, kinds)
        }
        lines = _merge(bursts)
        if lines is None:
            continue
        key = _first(lines, need, window, rule)
        if (key is None) != (place_of_key is None):
            continue
        by_time: dict[int | None, list[str]] = {}
        for slip, at in _slips(lines, need, rule, window).items():
            if at != key:
                by_time.setdefault(at, []).append(slip)
        times = sorted(at for at in by_time if at is not None)
        if key is None:
            if len(times) < 3:
                continue
            wrong = rng.sample(times, 3)
            break
        below = [at for at in times if at < key]
        above = [at for at in times if at > key]
        # "No alert" is always offered, so some misreading has to lead there.
        if None in by_time and len(below) >= place_of_key and len(above) >= 2 - place_of_key:
            wrong = [
                *rng.sample(below, place_of_key),
                *rng.sample(above, 2 - place_of_key),
                None,
            ]
            break
    else:
        raise Reject("no log gives this answer")
    thing = "host" if rule == "hosts" else "port"

    def words(at: int | None) -> str:
        return NO_ALERT if at is None else f"At {_clock(at)}"

    if key is None:
        reached = "; ".join(
            f"{s} reaches {_things(rule, _most(_of(lines, s), window, rule)[0])} at most"
            for s in sources
        )
        right = f"No source gets to {need}: {reached}."
    else:
        (source,) = {line.source for line in lines if line.at == key}
        best, start, _ = _most([o for o in _of(lines, source) if o.at <= key], window, rule)
        right = (
            f"{source} has then reached {_things(rule, need)}, counting from {_clock(start)}, "
            "and no source got there sooner."
        )
    options = [Option(words(key), right, True)]
    for at in wrong:
        slip = by_time[at][0]
        trap = "loud-not-odd" if slip == "lines" else None
        told = SLIP_TOLD[slip].format(thing=thing, need=need)
        options.append(Option(words(at), told, False, trap))
    return Draft(
        stem=_stem(place, need, rule, window, lines, TIME_QUESTION),
        answer=Choices(tuple(options)),
        explanation=f"{SCAN[rule]} {right}",
        identity=f"when {need} {rule} {[tuple(line) for line in lines]}",
    )


# -- how many, typed ---------------------------------------------------------------

COUNT_QUESTION = "How many different hosts does the rule count for it?"


def _how_many(rng: Random, level: str) -> Draft:
    place, need, rule, window, base = _setup(rng, level)
    sources = rng.sample(SOURCES, 2)
    asked = sources[0]
    hosts = rng.sample(HOSTS, 9)
    port = rng.choice(PORTS)
    for _ in range(400):
        inside = rng.randint(2, 5)
        repeats = rng.randint(1, 2)
        mine = hosts[:inside] + rng.choices(hosts[:inside], k=repeats)
        rng.shuffle(mine)
        times = sorted(rng.sample(range(base, base + 60), len(mine)))
        rows = [(at, host, port) for at, host in zip(times, mine)]
        outside = rng.randint(1, 2)
        early = sorted(rng.sample(range(base - 100, base - 5), outside))
        rows += [(at, host, port) for at, host in zip(early, hosts[inside : inside + outside])]
        noise = sorted(rng.sample(range(base, base + 60), rng.randint(2, 3)))
        lines = _merge(
            {
                asked: rows,
                sources[1]: [(at, host, port) for at, host in zip(noise, hosts[6:9])],
            }
        )
        if lines is not None:
            break
    else:
        raise Reject("no log")
    held = [o for o in _of(lines, asked) if base <= o.at <= base + 59]
    key = len({o.host for o in held})
    whole = len({o.host for o in _of(lines, asked)})
    merged = len({o.host for o in lines if base <= o.at <= base + 59})
    verdict = "reaches" if key >= need else "is short of"
    return Draft(
        stem=_stem(
            place,
            need,
            rule,
            window,
            lines,
            f"Check the source {asked} against this rule.",
            COUNT_QUESTION,
        ),
        answer=Numeric(
            key,
            distract.near(
                str(key),
                [
                    (
                        str(len(held)),
                        "That counts lines. A host tried twice counts once.",
                        "loud-not-odd",
                    ),
                    (str(whole), "That also counts lines from before the window."),
                    (str(merged), "That also counts the other source's hosts."),
                    (str(len(_of(lines, asked))), "That counts every line of this source."),
                ],
            ),
        ),
        explanation=(
            f"Keep the lines of {asked} inside the window and count each host once: {key}. "
            f"That {verdict} the {need} that the rule asks for."
        ),
        identity=f"count {need} {asked} {[tuple(line) for line in lines]}",
    )


def alert(rng: Random, level: str) -> Draft:
    # The form is drawn first, so that each takes about half of its level.
    second = rng.random() < 0.5
    if not second:
        return _which_sources(rng, level)
    return (_how_many if level == "easy" else _first_alert)(rng, level)


TEMPLATES = [
    Template(
        "t1",
        1,
        ("easy", "medium", "hard"),
        alert,
        solvers.alert,
        est_seconds={"easy": 60, "medium": 80, "hard": 100},
        lo=("3.5.E",),
        code="3.D",
        author=AUTHOR,
    )
]


# -- checks for the hand-written questions ----------------------------------------
# Each reads the rule and the thing asked about from the page and returns the option id.


def _text(printed, kind, place="passage"):
    blocks = [b for b in getattr(printed, place) if b["type"] == kind]
    return " ".join(block["text"] for block in blocks)


def _items(printed):
    (block,) = [b for b in printed.passage if b["type"] == "list"]
    return block["items"]


def _option(printed, words):
    (found,) = [key for key, content in printed.options.items() if content[0]["text"] == words]
    return found


def _sites(printed):
    """Which of two sites alerts on one score."""
    text = _text(printed, "paragraph")
    first, high, second, low = re.search(
        r"The (\w+) alerts at a score of (\d+)% or higher, the (\w+) at (\d+)% or higher", text
    ).groups()
    score = int(re.search(r"score of (\d+)% at both sites", text).group(1))
    alerts = (score >= int(high), score >= int(low))
    words = {
        (True, False): f"The {first}’s, not the {second}’s",
        (False, True): f"The {second}’s, not the {first}’s",
        (True, True): "Both sites’ staff",
        (False, False): "Neither site’s staff",
    }
    return _option(printed, words[alerts])


def _rating(printed):
    """The line of the rating list that the score and the system fall under."""
    text = _text(printed, "paragraph")
    score, holds = re.search(
        r"gives (\d+)% to .+, which stores (patient notes|no patient notes)", text
    ).groups()
    score, notes = int(score), holds == "patient notes"
    fits = []
    for line in _items(printed):
        level, rest = line.split(": ", 1)
        clauses = re.findall(
            r"(\d+% or more|under \d+%|\d+ to \d+%),? "
            r"(on a system with patient notes|with patient notes|elsewhere)",
            rest,
        )
        for span, scope in clauses:
            numbers = [int(n) for n in re.findall(r"\d+", span)]
            if "or more" in span:
                within = score >= numbers[0]
            elif "under" in span:
                within = score < numbers[0]
            else:
                within = numbers[0] <= score <= numbers[1]
            if within and notes == (scope != "elsewhere"):
                fits.append(level)
    (level,) = fits
    return _option(printed, level)


def _off_usual(printed):
    """The hours whose reading is further from their own usual figure than the rule allows."""
    limit = int(re.search(r"more than (\d+)% above or below", _text(printed, "paragraph")).group(1))
    (table_,) = [b for b in printed.passage if b["type"] == "table"]
    hours = [
        hour
        for hour, usual, today in table_["rows"]
        if abs(int(today) - int(usual)) * 100 > limit * int(usual)
    ]
    words = "Each of the three" if len(hours) == len(table_["rows"]) else " and ".join(hours)
    return _option(printed, words)


def _quiet_and_catching(printed):
    """The setting that holds every harmless reading and leaves out the flood."""
    text = _text(printed, "paragraph")
    usual = int(re.search(r"from the usual (\d+) by more than", text).group(1))
    low, high = map(int, re.search(r"run from (\d+) to (\d+) an hour", text).groups())
    flood = int(re.search(r"flood reached (\d+)", text).group(1))
    fits = []
    for content in printed.options.values():
        percent = int(content[0]["text"].rstrip("%"))
        within = [abs(value - usual) * 100 <= percent * usual for value in (low, high, flood)]
        if within == [True, True, False]:
            fits.append(f"{percent}%")
    (words,) = fits
    return _option(printed, words)


def _checking_hours(printed):
    text = _text(printed, "paragraph")
    alerts = int(re.search(r"about (\d+) alerts a day", text).group(1))
    minutes = int(re.search(r"spends (\d+) minutes", text).group(1))
    return Fraction(alerts * minutes, 60)


def _fewest_missed(printed):
    """The detector that misses fewest among those inside both limits."""
    alerts, delay = re.search(
        r"at most (\d+) alerts a day and a delay under (\d+) seconds", _text(printed, "paragraph")
    ).groups()
    inside = []
    for line in _items(printed):
        name, count, missed, seconds = re.fullmatch(
            r"(\w): (\d+) alerts a day, misses (\d+), delay ([\d.]+) s", line
        ).groups()
        if int(count) <= int(alerts) and float(seconds) < int(delay):
            inside.append((int(missed), name))
    inside.sort()
    if len(inside) > 1 and inside[0][0] == inside[1][0]:
        raise ValueError("two detectors tie")
    return _option(printed, f"Detector {inside[0][1]}")


def _unexplained_answer(printed):
    """The resolver whose answer neither the move nor a kept old answer accounts for."""
    text = _text(printed, "paragraph")
    moved_at, old, new = re.search(
        r"Monday (\d\d):00: \S+ moved from ([\d.]+) to ([\d.]+)\.", text
    ).groups()
    kept = int(re.search(r"for up to (\d+) hours", text).group(1))
    looked = int(re.search(r"on Monday at (\d\d):00", text).group(1))
    allowed = {new} | ({old} if looked - int(moved_at) <= kept else set())
    lines = _text(printed, "code").splitlines()
    answers = [re.fullmatch(r"resolver (\w):\s+([\d.]+)", line).groups() for line in lines]
    odd = [name for name, address in answers if address not in allowed]
    if len(odd) > 1:
        raise ValueError("more than one answer is unexplained")
    return _option(printed, f"{odd[0]}’s answer" if odd else "No answer here")


def _true_order(printed):
    """The events in order once each source's clock is set right."""
    text = _text(printed, "paragraph")
    slow = int(re.search(r"desk PC’s clock is (\d+) minutes slow", text).group(1))
    fast = int(re.search(r"NIDS clock is (\d+) minutes fast", text).group(1))
    events = {"desk": "trouble", "switch": "join", "gateway": "table", "nids": "claim"}
    correction = {"desk": slow, "nids": -fast}
    (record,) = [b for b in printed.passage if b["type"] == "log"]
    timed = []
    for row in record["rows"]:
        source, hours, minutes = re.match(r"(\w+)\s+(\d\d):(\d\d) ", row["text"]).groups()
        timed.append((60 * int(hours) + int(minutes) + correction.get(source, 0), events[source]))
    if len({at for at, _ in timed}) != len(timed):
        raise ValueError("two events fall in one minute")
    words = ", ".join(event for _, event in sorted(timed))
    return _option(printed, words[0].upper() + words[1:])


def _first_line_that_fits(printed):
    text = _text(printed, "paragraph")
    holds = {
        "an approved test sent the requests": "No test was booked" not in text,
        "replies are reaching a server": "the server got no replies" not in text,
        "the gateway passed the requests on": "gateway drops requests to broadcast" not in text,
        "anything else": True,
    }
    for line in _items(printed):
        outcome, condition = line.split(": ", 1)
        if holds[condition]:
            return _option(printed, outcome)


def _port_in_use(printed):
    """The port the switch now sees the forged address on."""
    text = _text(printed, "paragraph")
    forged = re.search(r"at the hardware address ending (\w+)", text).group(1)
    rows = _text(printed, "code").splitlines()[1:]
    (port,) = [row.split()[0] for row in rows if row.split()[1] == f"...{forged}"]
    return _option(printed, f"Port {port}")


CHECKS = {
    "s19": _sites,
    "s21": _rating,
    "s27": _off_usual,
    "s29": _quiet_and_catching,
    "s30": _checking_hours,
    "s33": _fewest_missed,
    "s37": _unexplained_answer,
    "s40": _true_order,
    "s42": _first_line_that_fits,
    "s44": _port_in_use,
}
