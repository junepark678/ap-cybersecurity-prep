r"""Variants for Calculus BC, ``bc-u8-net-change``.

``t1`` mixes typed numbers and choices of an expression about an amount that changes. Easy: the
amount after a polynomial rate has acted; the amount or the number that came or went, with one
rate in or out. Medium: an amount with a rate in and a rate out; with a rate that changes its
formula; a quantity of two rates. Hard: the least or greatest amount in a closed interval, reached
at an end or where the rates are equal; a quantity that starts from an amount known at a time other
than 0.

In each choice form the askable questions share one set of options, and for each of them two of
the others are one slip away (the start left out, a wrong sign, a rate left out, a wrong limit).

``draw`` integrates polynomials by formula. ``solve`` reads the printed rates and integrates them
numerically.
"""

from __future__ import annotations

import re
from fractions import Fraction
from random import Random

import mpmath

from apcy.trainer import mathread, mathwrite
from apcy.trainer.template import Draft, Printed, Reject, Template, formulas, plain_text
from apcy.trainer.templates.bc._shared import drawn, match, nonzero, unprinted, work
from apcy.trainer.templates.bc._u5_u8 import asked, drawn_curve
from apcy.trainer.templates.bc._u5_u8_draw import four, number
from apcy.trainer.templates.bc._u5_u8_read import function, settled, sign_changes

SKILL = "bc-u8-net-change"
AUTHOR = "sonnet-5.6"  # of the templates; a blind solver is another line

LEFT_OUT = "initial-amount"
ADDED = "rates-added"
RATE = "rate-for-amount"
AT_END = "end-or-turn"


# (the amount's sentence, the sentence of one rate in, of two rates, what is counted as a clause and
# as a noun)
SCENES = (
    (
        r"At \(t = {p}\) a tank holds {a} liters of water.",
        r"Water flows in at \(r(t) = {r}\) liters per minute.",
        r"Water flows in at \(r(t) = {r}\) liters per minute and out at \(s(t) = {s}\) liters per "
        r"minute.",
        ("liters are in the tank", "liters in the tank"),
    ),
    (
        r"At \(t = {p}\) a warehouse holds {a} boxes.",
        r"Boxes arrive at \(r(t) = {r}\) boxes per hour.",
        r"Boxes arrive at \(r(t) = {r}\) boxes per hour and leave at \(s(t) = {s}\) boxes per "
        r"hour.",
        ("boxes are in the warehouse", "boxes in the warehouse"),
    ),
    (
        r"At \(t = {p}\) a town has {a} people.",
        r"People move in at \(r(t) = {r}\) people per year.",
        r"Births add \(r(t) = {r}\) people per year and deaths remove \(s(t) = {s}\) people per "
        r"year.",
        ("people are in the town", "people in the town"),
    ),
)
HOW_MANY = r"How many {what} at \(t = {t}\)?"
MOST = r"What is the {kind} number of {what} for \(0 \le t \le {end}\)?"
PIECES = (
    r"At \(t = 0\) a tank holds {a} liters of water. Water flows in at \(r(t) = {first}\) liters "
    r"per minute for \(0 \le t \le {h}\), and at {after} liters per minute after that."
)
WHICH = "Which expression gives {}?"
# one rate that takes away, for each of SCENES
OUT = (
    r"Water drains out at \(s(t) = {s}\) liters per minute.",
    r"Boxes leave at \(s(t) = {s}\) boxes per hour.",
    r"People move away at \(s(t) = {s}\) people per year.",
)


def _whole(terms: dict, low, high) -> Fraction:
    return sum(
        (
            Fraction(c) * (Fraction(high) ** (p + 1) - Fraction(low) ** (p + 1)) / (p + 1)
            for p, c in terms.items()
        ),
        Fraction(0),
    )


def _at(terms: dict, x) -> Fraction:
    return sum((Fraction(c) * Fraction(x) ** p for p, c in terms.items()), Fraction(0))


def _countable(scene: tuple, rates: tuple, times: tuple) -> None:
    """Refuses a part of a box or of a person at a time that the question names; a part of a liter
    is water."""
    if scene is not SCENES[0] and any(
        _whole(rate, 0, t).denominator != 1 for rate in rates for t in times
    ):
        raise Reject("a part of a box")


def _integral(low: int, high: int, body: str) -> str:
    return rf"\int_{{{low}}}^{{{high}}} {body}\,dt"


def _apart(expressions: tuple) -> None:
    values = [mathread.read_expr(e)() for e in expressions]
    if any(abs(x - y) < mpmath.mpf("1e-6") for i, x in enumerate(values) for y in values[:i]):
        raise Reject("two quantities of one value")


def _rate(rng: Random) -> dict:
    """A rate that stays positive for t of at least 0."""
    terms = {0: rng.randint(3, 30), 1: rng.choice((0, 2, 4, 6, 8)), 2: rng.choice((0, 0, 3))}
    if not terms[1] and not terms[2]:
        raise Reject("a constant rate")
    return terms


def _shown(terms: dict) -> str:
    return mathwrite.polynomial(terms, "t")


def _changing(terms: dict) -> str:
    """The rate without its constant term, which alone does not make another question."""
    return _shown({power: c for power, c in terms.items() if power})


# -- easy -------------------------------------------------------------------


def _e_amount(rng: Random) -> Draft:
    rate = _rate(rng)
    end, start = rng.randint(2, 8), rng.choice((50, 80, 120, 200, 350, 500))
    scene = rng.choice(SCENES)
    added = _whole(rate, 0, end)
    key = start + added
    slips = [
        (added, "This is what was added. Add the amount at the start.", LEFT_OUT),
        (start + _at(rate, end) * end, "The rate changes, so integrate it.", RATE),
        (start + _at(rate, end), "This adds the rate at one time, not the amount it brings.", RATE),
    ]
    return number(
        [
            scene[0].format(p=0, a=start) + " " + scene[1].format(r=_shown(rate)),
            HOW_MANY.format(what=scene[3][0], t=end),
        ],
        key,
        slips,
        work(
            "The amount is the starting amount plus the integral of the rate.",
            rf"{start} + {_integral(0, end, mathwrite.group(_shown(rate)))} = "
            rf"{mathwrite.number(key)}",
        ),
        identity=f"amount {_changing(rate)} {end}",
        places=True,
    )


def _four_of(stem: list, rows: list, asked: int, step: str, identity: str) -> Draft:
    """``rows`` are (expression, what it is, trap) in a fixed order; ``asked`` is the key."""
    _apart(tuple(row[0] for row in rows))
    key = rows[asked]
    ordered = [(rf"\({key[0]}\)", step, None)]
    ordered += [(rf"\({e}\)", told, trap) for i, (e, told, trap) in enumerate(rows) if i != asked]
    return four(stem, ordered, work(step, key[0]), identity=identity)


def _e_four(rng: Random) -> Draft:
    rate = _rate(rng)
    shown = _shown(rate)
    body = mathwrite.group(shown)
    end, start = rng.randint(2, 6), rng.choice((200, 350, 500, 800, 1200))
    number_of = rng.randrange(len(SCENES))
    scene = SCENES[number_of]
    what = scene[3][1].split()[0]
    # 0: the amount with a rate in, 1: the amount with a rate out, 2: how much came or went
    asked = rng.randrange(3)
    into = asked == 0 if asked < 2 else rng.random() < 0.5
    # also where the rate comes in: an option below zero could not be an amount
    if _whole(rate, 0, end) >= start:
        raise Reject("an amount below zero")
    total = _integral(0, end, body)
    at_end = mathwrite.number(_at(rate, end))
    rows = [
        (f"{start} + {total}", "This adds what the rate brings to the start.", LEFT_OUT),
        (f"{start} - {total}", "This takes what the rate brings from the start.", LEFT_OUT),
        (total, "This is what came or went, without the amount at the start.", LEFT_OUT),
        (
            rf"{end} \cdot {at_end}",
            "The rate changes with t, so one value of it times the time is not what it brings.",
            RATE,
        ),
    ]
    sentence = scene[1].format(r=shown) if into else OUT[number_of].format(s=shown)
    moved = "come in" if into else "go out"
    question = (
        rf"the number of {scene[3][1]} at \(t = {end}\)"
        if asked < 2
        else rf"the number of {what} that {moved} from \(t = 0\) to \(t = {end}\)"
    )
    step = (
        f"The amount is the {start} at the start plus the integral of the rate in.",
        f"The rate takes away, so its integral is taken from the {start} at the start.",
        "The number that moved is the integral of the rate alone.",
    )[asked]
    return _four_of(
        [scene[0].format(p=0, a=start) + " " + sentence, WHICH.format(question)],
        rows,
        asked,
        step,
        f"one {_changing(rate)} {end} {into} {asked}",
    )


# -- medium -----------------------------------------------------------------


def _m_two_rates(rng: Random) -> Draft:
    into, out = _rate(rng), _rate(rng)
    end, start = rng.randint(2, 7), rng.choice((200, 350, 500, 800, 1200))
    scene = rng.choice(SCENES)
    change = _whole(into, 0, end) - _whole(out, 0, end)
    key = start + change
    if key <= 0 or not change:
        raise Reject("no amount left")
    slips = [
        (
            start + _whole(into, 0, end) + _whole(out, 0, end),
            "What leaves has to be taken away.",
            ADDED,
        ),
        (change, "This is the change. Add the amount at the start.", LEFT_OUT),
        (start + _whole(into, 0, end), "This leaves out what goes away.", None),
    ]
    return number(
        [
            scene[0].format(p=0, a=start) + " " + scene[2].format(r=_shown(into), s=_shown(out)),
            HOW_MANY.format(what=scene[3][0], t=end),
        ],
        key,
        slips,
        work(
            "Integrate the rate in less the rate out and add the starting amount.",
            rf"{start} + \int_{{0}}^{{{end}}} \left(r(t) - s(t)\right)\,dt"
            rf" = {mathwrite.number(key)}",
        ),
        identity=f"two {into} {out} {end}",
        places=True,
    )


def _m_pieces(rng: Random) -> Draft:
    k, h = rng.choice((2, 4, 6, 8)), rng.randint(2, 6)
    after = rng.randint(3, 25)
    end = h + rng.randint(2, 6)
    start = rng.choice((40, 75, 100, 250, 600))
    first = Fraction(k * h * h, 2)
    key = start + first + after * (end - h)
    if after == k * h:
        raise Reject("no change of rate")
    slips = [
        (start + Fraction(k * end * end, 2), rf"The formula changes at \(t = {h}\).", None),
        (first + after * (end - h), "Add the amount at the start.", LEFT_OUT),
        (start + first + after * end, rf"The second rate acts only after \(t = {h}\).", None),
        (
            start + k * h * h + after * (end - h),
            r"The integral of \(kt\) is \(\frac{kt^{2}}{2}\).",
            None,
        ),
    ]
    return number(
        [
            PIECES.format(a=start, first=mathwrite.term(k, "t"), h=h, after=after),
            HOW_MANY.format(what="liters are in the tank", t=end),
        ],
        key,
        slips,
        work(
            "Integrate each rate over its own interval.",
            rf"{start} + \int_{{0}}^{{{h}}} {mathwrite.term(k, 't')}\,dt"
            rf" + {after} \cdot {end - h} = {mathwrite.number(key)}",
        ),
        identity=f"pieces {k} {h} {after} {end}",
        places=True,
    )


def _two_linear(rng: Random) -> tuple:
    """(into, out) with into - out = k(t - turn)."""
    turn = rng.randint(1, 6)
    k = nonzero(rng, -3, 3)
    slope_out = rng.randint(1, 5)
    slope_in = slope_out + k
    if slope_in < 0:
        raise Reject("a falling rate in")
    low = rng.randint(2, 9) + abs(k) * turn
    into = {0: low - k * turn, 1: slope_in}
    out = {0: low, 1: slope_out}
    if into[0] <= 0:
        raise Reject("a negative rate")
    return into, out, k, turn


def _m_four(rng: Random) -> Draft:
    into, out, k, turn = _two_linear(rng)
    end, start = rng.randint(2, 8), rng.choice((200, 350, 500, 800, 1200))
    scene = rng.choice(SCENES)
    what, _, place = scene[3][1].partition(" ")
    _countable(scene, (into, out), (end,))
    r, s = _shown(into), _shown(out)
    net = _integral(0, end, rf"\left({r} - {mathwrite.group(s)}\right)")
    gross = _integral(0, end, mathwrite.group(r))
    rows = [
        (f"{start} + {net}", "This is the start plus the net change.", LEFT_OUT),
        (net, "This is the net change alone, without the start.", LEFT_OUT),
        (gross, "This is only what comes in, without the start.", ADDED),
        (
            f"{start} + {gross}",
            "This is the start plus what comes in, with nothing going out.",
            ADDED,
        ),
    ]
    asked = rng.randrange(4)
    question = (
        rf"the number of {scene[3][1]} at \(t = {end}\)",
        rf"the change in the number of {what} from \(t = 0\) to \(t = {end}\)",
        rf"the number of {what} that come in from \(t = 0\) to \(t = {end}\)",
        rf"the number of {what} that would be {place} at \(t = {end}\) if none went out",
    )[asked]
    step = (
        f"The amount is the {start} at the start plus the integral of the rate in less the rate "
        "out.",
        "The change is the integral of the rate in less the rate out, without the start.",
        "What comes in is the integral of the rate in alone.",
        f"With nothing going out, only the rate in is added to the {start} at the start.",
    )[asked]
    return _four_of(
        [scene[0].format(p=0, a=start) + " " + scene[2].format(r=r, s=s), WHICH.format(question)],
        rows,
        asked,
        step,
        f"four {r} {s} {end} {asked}",
    )


# -- hard -------------------------------------------------------------------


def _h_most(rng: Random) -> Draft:
    into, out, k, turn = _two_linear(rng)
    # in half of the draws the last end wins and not the turn; the first end is printed as the start
    kind = rng.choice(("least", "greatest"))
    if (kind == "least") == (k > 0):
        end = turn + rng.randint(1, 6)
    else:
        end = 2 * turn + rng.randint(1, 4)
    start = rng.choice((200, 350, 500, 800, 1200))
    scene = rng.choice(SCENES)
    change = lambda t: Fraction(k * t * t, 2) - k * turn * t  # noqa: E731
    at = {t: change(t) for t in (0, turn, end)}
    pick = min if kind == "least" else max
    best = pick(at.values())
    found = [t for t, v in at.items() if v == best]
    if len(found) != 1:
        raise Reject("two times")
    if any(value.denominator != 1 for value in at.values()):
        raise Reject("a part of a box")
    key = start + best
    slips = [
        (
            start + at[turn],
            "This is the amount where the rates are equal. Compare it with the ends.",
            AT_END,
        ),
        (
            start + at[end],
            rf"This is the amount at \(t = {end}\). Compare it with the others.",
            AT_END,
        ),
        (start, r"This is the amount at \(t = 0\). Compare it with the others.", AT_END),
        (best, "This is the change. Add the amount at the start.", LEFT_OUT),
    ]
    slips = [slip for slip in slips if slip[0] != key]
    return number(
        [
            scene[0].format(p=0, a=start) + " " + scene[2].format(r=_shown(into), s=_shown(out)),
            MOST.format(end=end, what=scene[3][1], kind=kind),
        ],
        key,
        slips,
        work(
            rf"The amount changes at the rate \(r - s\), which is 0 at \(t = {turn}\). Compare "
            "the amount then with the amounts at both ends.",
            rf"A(0) = {start},\quad A({turn}) = {mathwrite.number(start + at[turn])},\quad "
            rf"A({end}) = {mathwrite.number(start + at[end])}",
        ),
        # the size of k only scales the change
        identity=f"most {k > 0} {turn} {end} {kind}",
    )


def _h_four(rng: Random) -> Draft:
    into, out, k, turn = _two_linear(rng)
    p = rng.randint(1, 5)
    q = p + rng.randint(2, 5)
    known = rng.choice((200, 350, 500, 800, 1200))
    scene = rng.choice(SCENES)
    what = scene[3][1].split()[0]
    _countable(scene, (into, out), (p, q))
    r, s = _shown(into), _shown(out)
    body = rf"\left({r} - {mathwrite.group(s)}\right)"
    between = _integral(p, q, body)
    average = rf"\frac{{1}}{{{q - p}}}{between}"
    # 0: a later amount, 1: an earlier one, 2: the average rate of change between
    asked = rng.randrange(3)
    time = (p, q, rng.choice((p, q)))[asked]
    change = lambda t: Fraction(k * t * t, 2) - k * turn * t  # noqa: E731
    if min(known + change(t) - change(time) for t in (0, p, q, min(max(turn, 0), q))) <= 0:
        raise Reject("an amount below zero")
    rows = [
        (f"{known} + {between}", rf"This adds the change from {p} to {q} to {known}.", RATE),
        (f"{known} - {between}", rf"This takes the change from {p} to {q} from {known}.", RATE),
        (between, "This is the change in the amount alone.", LEFT_OUT),
        (average, "This is the average rate of change, not an amount.", RATE),
    ]
    if asked == 2:
        rows[2] = (between, "This is the change. Divide it by the time that it takes.", RATE)
    question = (
        rf"the number of {scene[3][1]} at \(t = {q}\)",
        rf"the number of {scene[3][1]} at \(t = {p}\)",
        rf"the average rate of change of the number of {what} from \(t = {p}\) to \(t = {q}\)",
    )[asked]
    step = (
        rf"The amount {known} is known at \(t = {p}\): add the change from {p} to {q}.",
        rf"The amount {known} is known at \(t = {q}\): take away the change from {p} to {q}.",
        "The average rate of change is the integral of the net rate divided by the time it takes; "
        "the known amount plays no part.",
    )[asked]
    return _four_of(
        [
            scene[0].format(p=time, a=known) + " " + scene[2].format(r=r, s=s),
            WHICH.format(question),
        ],
        rows,
        (0, 1, 3)[asked],  # the third question asks for the average, the fourth row
        step,
        f"later {r} {s} {p} {q} {asked} {time}",
    )


_T1 = {
    "easy": (_e_amount, _e_four),
    "medium": (_m_two_rates, _m_pieces, _m_four),
    "hard": (_h_most, _h_four),
}


def draw(rng: Random, level: str) -> Draft:
    return drawn([unprinted(f) for f in _T1[level]], rng, level)


# -- solving ------------------------------------------------------------------

_TEX = r"((?:(?!\\\)).)*)"
_PLACES = " Give a fraction or a decimal to three places."
_START = r"At \\\(t = (\d+)\\\) .+? (?:holds|has) (\d+) .+?\."


def _scene(text: str) -> tuple:
    """(time, amount, rate in, rate out or None) of a first paragraph."""
    start = match(_START + r" (.+)", text)
    rates = dict(re.findall(r"\\\(([rs])\(t\) = " + _TEX + r"\\\)", start[3]))
    into = function(rates["r"], "t") if "r" in rates else (lambda t: mpmath.mpf(0))
    out = function(rates["s"], "t") if "s" in rates else None
    return int(start[1]), int(start[2]), into, out


def _net(into, out):
    return into if out is None else (lambda t: into(t) - out(t))


def _exact(value) -> Fraction:
    return Fraction(float(value)).limit_denominator(1000)


def _agreeing(q: Printed, truth) -> list[str]:
    return [
        identifier
        for identifier, content in q.options
        if abs(mathread.read_expr(formulas(content)[0])() - truth) < mpmath.mpf("1e-7")
    ]


def _quantity(line: str, time: int, amount: int, into, out):
    """The value of what the choice asks, from the amount known at ``time``."""
    net = _net(into, out)
    total = lambda f, a, b: mpmath.quad(f, [a, b])  # noqa: E731
    if found := re.fullmatch(
        r"the number of \w+ that would be in the \w+ at \\\(t = (\d+)\\\) if none went out",
        line,
    ):
        return amount + total(into, time, int(found[1]))
    if found := re.fullmatch(r"the number of \w+ in the \w+ at \\\(t = (\d+)\\\)", line):
        return amount + total(net, time, int(found[1]))
    if found := re.fullmatch(
        r"the number of \w+ added from \\\(t = (\d+)\\\) to \\\(t = (\d+)\\\)", line
    ):
        return total(into, int(found[1]), int(found[2]))
    if found := re.fullmatch(
        r"the average rate at which \w+ are added from \\\(t = (\d+)\\\) to \\\(t = (\d+)\\\)", line
    ):
        a, b = int(found[1]), int(found[2])
        return total(into, a, b) / (b - a)
    if found := re.fullmatch(
        r"the number of \w+ that (come in|go out) from \\\(t = (\d+)\\\) to \\\(t = (\d+)\\\)", line
    ):
        return total(into if found[1] == "come in" else out, int(found[2]), int(found[3]))
    if found := re.fullmatch(
        r"the change in the number of \w+ from \\\(t = (\d+)\\\) to \\\(t = (\d+)\\\)", line
    ):
        return total(net, int(found[1]), int(found[2]))
    found = match(
        r"the average rate of change of the number of \w+ from \\\(t = (\d+)\\\) to "
        r"\\\(t = (\d+)\\\)",
        line,
    )
    a, b = int(found[1]), int(found[2])
    return total(net, a, b) / (b - a)


def solve(q: Printed):
    first = plain_text(q.stem[:1])
    last = plain_text([q.stem[-1]]).removesuffix(_PLACES)
    if found := re.fullmatch(
        r"At \\\(t = 0\\\) a tank holds (\d+) liters of water\. Water flows in at "
        r"\\\(r\(t\) = " + _TEX + r"\\\) liters per minute for \\\(0 \\le t \\le (\d+)\\\), and at "
        r"(\d+) liters per minute after that\.",
        first,
    ):
        amount, rate, turn, after = (
            int(found[1]),
            function(found[2], "t"),
            int(found[3]),
            int(found[4]),
        )
        end = int(match(r"How many liters are in the tank at \\\(t = (\d+)\\\)\?", last)[1])
        speed = lambda t: rate(t) if t <= turn else after  # noqa: E731
        return _exact(amount + mpmath.quad(speed, [0, turn, end]))
    time, amount, into, out = _scene(first)
    if found := re.fullmatch(r"Which expression gives (.+)\?", last):
        return _agreeing(q, _quantity(found[1], time, amount, into, out))
    net = _net(into, out)
    if found := re.fullmatch(r"How many \w+ are in the \w+ at \\\(t = (\d+)\\\)\?", last):
        return _exact(amount + mpmath.quad(net, [time, int(found[1])]))
    found = match(
        r"What is the (least|greatest) number of \w+ in the \w+ for \\\(0 \\le t \\le (\d+)\\\)\?",
        last,
    )
    end = int(found[2])
    points = [end * (i + mpmath.mpf("0.3719")) / 200 for i in range(200)]
    times = [mpmath.mpf(0), mpmath.mpf(end), *(t for t, _ in sign_changes(net, points))]
    pick = min if found[1] == "least" else max
    return settled(pick(amount + mpmath.quad(net, [0, t]) for t in times))


TEMPLATES = [
    Template(
        "t1",
        1,
        ("easy", "medium", "hard"),
        draw,
        solve,
        est_seconds={"easy": 60, "medium": 90, "hard": 110},
        author=AUTHOR,
    ),
]


# -- machine checks of the hand-written questions ------------------------------


def _line(points: list):
    """The drawn graph as a function."""

    def at(x):
        (x0, y0), (x1, y1) = next(
            pair for pair in zip(points, points[1:]) if pair[0][0] - 1e-6 <= x <= pair[1][0] + 1e-6
        )
        return y0 + (x - x0) * (y1 - y0) / (x1 - x0)

    return at


def _summed(f, a: float, b: float, parts: int = 800) -> float:
    step = (b - a) / parts
    return sum(f(a + step * (i + 0.5)) for i in range(parts)) * step


def _s02(q, found) -> Fraction:
    return Fraction(int(found[1]) + int(found[2]))


def _s03(q, found) -> Fraction:
    into = _line(drawn_curve(SKILL, q, "r"))
    out = _line(drawn_curve(SKILL, q, "s"))
    end = float(found[1])
    return Fraction(round(_summed(lambda t: into(t) - out(t), 0.0, end), 1)).limit_denominator(10)


def _s04(q, found) -> Fraction:
    (rows,) = [block["rows"] for block in q.stem if block["type"] == "table"]
    points = [(Fraction(t), Fraction(r)) for t, r in rows]
    area = sum((x1 - x0) * (y0 + y1) / 2 for (x0, y0), (x1, y1) in zip(points, points[1:]))
    return int(found[1]) + area


def _s05(q, found) -> str:
    into, out, at = function(found[1], "t"), function(found[2], "t"), int(found[3])
    truth = "Increasing" if into(at) > out(at) else "Decreasing"
    reason = rf"because \(r({at}) {'>' if into(at) > out(at) else '<'} s({at})\)."
    (identifier,) = [
        identifier
        for identifier, content in q.options.items()
        if plain_text(content) == f"{truth}, {reason}"
    ]
    return identifier


def _s06(q, found) -> Fraction:
    speed, rate, end = int(found[1]), function(found[2], "t"), int(found[3])
    return _exact(mpmath.quad(lambda t: speed - rate(t), [0, end]) / end)


def _s07(q, found) -> Fraction:
    into = _line(drawn_curve(SKILL, q, "r"))
    out = _line(drawn_curve(SKILL, q, "s"))
    low, high = 0.0, float(found[1])
    times = [low + (high - low) * i / 800 for i in range(801)]
    amounts, total = [], 0.0
    for a, b in zip(times, times[1:]):
        total += _summed(lambda t: into(t) - out(t), a, b, 1)
        amounts.append((total, b))
    return Fraction(round(max(amounts)[1], 1)).limit_denominator(10)


def _s08(q, found) -> int:
    held, into, out = int(found[1]), int(found[2]), function(found[3], "t")
    amount = lambda t: held + mpmath.quad(lambda u: into - out(u), [0, t])  # noqa: E731
    return settled(mpmath.findroot(amount, 20))


def _s09(q, found) -> Fraction:
    into, out = function(found[1], "t"), function(found[2], "t")
    return _exact(mpmath.quad(lambda t: into(t) + out(t), [int(found[3]), int(found[4])]))


def _s10(q, found) -> int:
    (rows,) = [block["rows"] for block in q.stem if block["type"] == "table"]
    held = {int(t): int(liters) for t, liters in rows}
    return held[int(found[1])] + int(found[3]) - held[int(found[2])]


def _s13(q, found) -> str:
    # a stand-in rate: only an expression that turns minutes into hours matches it
    rate = lambda t: t * t + 3  # noqa: E731
    truth = mpmath.quad(lambda t: 60 * rate(t), [int(found[1]), int(found[2])])
    option = r"\\\((?:(60)|\\frac\{1\}\{(60)\})?\\int_\{(\d+)\}\^\{(\d+)\} r\(t\)\\,dt\\\)"
    right = []
    for identifier, content in q.options.items():
        times, parts, low, high = re.fullmatch(option, plain_text(content)).groups()
        factor = mpmath.mpf(times or 1) / int(parts or 1)
        if abs(factor * mpmath.quad(rate, [int(low), int(high)]) - truth) < mpmath.mpf("1e-7"):
            right.append(identifier)
    (identifier,) = right
    return identifier


def _drawn(q) -> tuple:
    return _line(drawn_curve(SKILL, q, "r")), _line(drawn_curve(SKILL, q, "s"))


def _s14(q, found) -> Fraction:
    into, out = _drawn(q)
    end = int(found[1])
    times = [end * i / 800 for i in range(801)]
    gaps = [round(into(t) - out(t), 3) for t in times]
    (best,) = [t for t, gap in zip(times, gaps) if gap == max(gaps)]
    return Fraction(round(best, 2)).limit_denominator(100)


def _s16(q, found) -> Fraction:
    into, out = _drawn(q)
    end = int(found[2])
    times = [end * i / 800 for i in range(801)]
    amount, flowed, most = float(found[1]), 0.0, (float(found[1]), 0.0)
    for a, b in zip(times, times[1:]):
        amount += _summed(lambda t: into(t) - out(t), a, b, 1)
        flowed += _summed(into, a, b, 1)
        most = max(most, (amount, flowed))
    return Fraction(round(most[1], 1)).limit_denominator(10)


def _s17(q, found) -> Fraction:
    most, amount = int(found[1]), float(found[2])
    into, slope, end = int(found[3]), int(found[4]), int(found[5])
    step = end / 100000
    for i in range(100000):
        amount = min(most, amount + (into - slope * (i + 0.5) * step) * step)
    return Fraction(round(amount, 2)).limit_denominator(100)


CHECKS = {
    "s02": asked(
        r"A lake holds § fish at \(t = 0\). The number of fish changes at the rate \(R(t)\) per "
        r"month, and \(\int_{0}^{6} R(t)\,dt = §\). How many fish does the lake hold at "
        r"\(t = 6\)?",
        check=_s02,
    ),
    "s03": asked(
        r"Water enters a tank at the rate \(r(t)\) and leaves at the rate \(s(t)\) shown. By how "
        r"many liters does the amount of water change from \(t = 0\) to \(t = §\)?",
        check=_s03,
    ),
    "s04": asked(
        r"A tank holds § liters of water at \(t = 0\). The rate \(R(t)\) at which water is added, "
        r"in liters per minute, is measured at the times in the table.",
        r"Use a trapezoidal sum with the three subintervals in the table to estimate the number "
        r"of liters in the tank at \(t = 7\).",
        check=_s04,
    ),
    "s05": asked(
        r"Water enters a tank at \(r(t) = §\) and leaves at \(s(t) = §\), in liters per minute. Is "
        r"the amount in the tank increasing or decreasing at \(t = §\), and why?",
        check=_s05,
    ),
    "s06": asked(
        r"Water enters a tank at § liters per minute and leaves at \(§\) liters per minute. What "
        r"is the average rate of change of the amount of water, in liters per minute, from "
        r"\(t = 0\) to \(t = §\)?",
        check=_s06,
    ),
    "s07": asked(
        r"A tank fills at the rate \(r(t)\) and drains at the rate \(s(t)\) for "
        r"\(0 \le t \le §\). At what time is the tank fullest?",
        check=_s07,
    ),
    "s08": asked(
        r"A tank holds § liters at \(t = 0\). Water enters at § liters per minute and leaves at "
        r"\(§\) liters per minute. At what time \(t > 0\) is the tank first empty?",
        check=_s08,
    ),
    "s09": asked(
        r"A sensor at the door of a library adds 1 to its count for each person who passes, "
        r"whether going in or coming out. With \(t\) in hours, people go in at \(E(t) = §\) people "
        r"per hour and come out at \(L(t) = §\) people per hour.",
        r"By how much does the count go up from \(t = §\) to \(t = §\)?",
        check=_s09,
    ),
    "s10": asked(
        r"From \(t = §\) to \(t = §\), § liters of water flowed into the cistern. How many liters "
        r"flowed out of it during the same time?",
        check=_s10,
    ),
    "s13": asked(
        r"A sump pump removes water from a cellar at \(r(t)\) liters per minute, where \(t\) is "
        r"the time in hours.",
        r"Which expression gives the number of liters that the pump removes from \(t = §\) to "
        r"\(t = §\)?",
        check=_s13,
    ),
    "s14": asked(
        r"Cider flows into a vat at the rate \(r(t)\) and out of it at the rate \(s(t)\) for "
        r"\(0 \le t \le §\), with \(t\) in minutes. At what time is the amount of cider in the vat "
        r"increasing fastest?",
        check=_s14,
    ),
    "s16": asked(
        r"A syrup tank at a bottling plant holds § liters at \(t = 0\). Syrup flows in at the "
        r"rate \(r(t)\) and out at the rate \(s(t)\) for \(0 \le t \le §\), with \(t\) in minutes. "
        r"How many liters have flowed into the tank by the time when it holds the most?",
        check=_s16,
    ),
    "s17": asked(
        r"A fountain holds at most § liters, and any water that would raise it higher spills "
        r"over. It holds § liters at \(t = 0\). Water is pumped in at § liters per minute, and a "
        r"drain that is slowly opened lets water out at \(§t\) liters per minute, with \(t\) in "
        r"minutes.",
        r"How many liters are in the fountain at \(t = §\)?",
        check=_s17,
    ),
}
