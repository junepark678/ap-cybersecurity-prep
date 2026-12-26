r"""Variants for Calculus BC, ``bc-u8-motion-integral``.

``t1`` mixes typed numbers and choices of an expression about a particle on a line. Easy: a later
position from the velocity and a starting position; distance, displacement, the distance between
two positions or the average velocity. Medium: the total distance of a particle that turns once; a
position before or after the known one, or the displacement; a position from the acceleration; the
first three quantities of the easy form where the velocity has to be found from the acceleration.
Hard: the greatest distance from the start; the total distance from the acceleration, with a
velocity that is 0 twice.

In each choice form three or four questions share one set of options, and for each of them two of
the others are one slip away (an absolute value in the wrong place, a sign, a missing start).

``draw`` integrates polynomials by formula, split at the turn. ``solve`` reads the printed
velocity or acceleration, finds the turns by numbers and integrates by quadrature; from an
acceleration it uses one integral weighted by the time left.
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
from apcy.trainer.templates.bc._u5_u8_read import function, grid, settled, sign_changes

SKILL = "bc-u8-motion-integral"
AUTHOR = "sonnet-5.6"  # of the templates; a blind solver is another line

MOVED = "distance-for-displacement"
START = "initial-position"
TURN = "turn-missed"
AVERAGE = "average-confused"

MOVES = r"A particle moves along the \(x\)-axis with velocity \(v(t) = {}\)."
AT = r"Its position at \(t = {}\) is \(x({}) = {}\)."
WHERE = r"What is \(x({})\)?"
DISTANCE = r"What is the total distance the particle travels from \(t = {}\) to \(t = {}\)?"
ACCELERATES = (
    r"A particle moves along the \(x\)-axis with acceleration \(a(t) = {}\), and its velocity at "
    r"\(t = 0\) is \(v(0) = {}\)."
)
FAR = (
    r"What is the greatest distance between the particle and its position at \(t = 0\), for "
    r"\(0 \le t \le {}\)?"
)
WHICH = r"Which expression gives the {} from \(t = {}\) to \(t = {}\)?"
APART = (
    r"Which expression gives the distance between the particle's positions at \(t = {}\) and "
    r"\(t = {}\)?"
)
EARLIER = r"Which expression gives the position of the particle at \(t = {}\)?"


def _whole(terms: dict, low, high) -> Fraction:
    return sum(
        (
            Fraction(c) * (Fraction(high) ** (p + 1) - Fraction(low) ** (p + 1)) / (p + 1)
            for p, c in terms.items()
        ),
        Fraction(0),
    )


def _integral(low: int, high: int, body: str) -> str:
    return rf"\int_{{{low}}}^{{{high}}} {body}\,dt"


def _share(low: int, high: int, body: str) -> str:
    front = "" if high - low == 1 else rf"\frac{{1}}{{{high - low}}}"
    return front + _integral(low, high, body)


def _plain(body: str) -> str:
    return rf"\left({body}\right)"


def _moving(body: str) -> str:
    return rf"\left|{body}\right|"


def _linear_turn(rng: Random) -> tuple:
    """(terms, print, turn) of v = k(t - r)."""
    k, turn = nonzero(rng, -4, 4), rng.randint(1, 6)
    return {1: k, 0: -k * turn}, mathwrite.linear(k, -k * turn, "t"), turn


def _quadratic_turn(rng: Random) -> tuple:
    """(terms, print, turn) of v = k(t - r)(t + s), with one turn for t > 0."""
    k = rng.choice((1, 2, 3, -3))
    turn, other = rng.randint(1, 4), rng.randint(0, 3)
    terms = {2: k, 1: k * (other - turn), 0: -k * turn * other}
    return terms, mathwrite.polynomial(terms, "t"), turn


def _one_turn(rng: Random) -> tuple:
    return (_linear_turn if rng.random() < 0.5 else _quadratic_turn)(rng)


def _shape(terms: dict) -> str:
    """The velocity without its multiplier: a multiple of it is not another question."""
    lead = terms[max(terms)]
    return mathwrite.polynomial({p: Fraction(c, lead) for p, c in terms.items()}, "t")


# -- easy -------------------------------------------------------------------


def _e_position(rng: Random) -> Draft:
    a = rng.choice((0, 0, 1, 2))
    b = a + rng.randint(1, 4)
    start = nonzero(rng, -9, 12)
    lead, mid, last = rng.choice((0, 3, 6)), rng.choice((-6, -4, -2, 2, 4, 6)), rng.randint(-7, 9)
    terms = {2: lead, 1: mid, 0: last}
    moved = _whole(terms, a, b)
    key = start + moved
    speed = lambda t: lead * t * t + mid * t + last  # noqa: E731
    slips = [
        (moved, "This is the change in position. Add the starting position.", START),
        (start - moved, "The change is added: the position at the later time is asked.", None),
        (start + speed(b), "Integrate the velocity. This adds its value at one time.", None),
    ]
    return number(
        [
            MOVES.format(mathwrite.polynomial(terms, "t")) + " " + AT.format(a, a, start),
            WHERE.format(b),
        ],
        key,
        slips,
        work(
            "The position is the starting position plus the integral of the velocity.",
            rf"x({b}) = {start} + {_integral(a, b, _plain(mathwrite.polynomial(terms, 't')))} = "
            rf"{mathwrite.number(key)}",
        ),
        identity=f"position {lead} {mid} {a} {b}",
        places=True,
    )


def _four_quantities(
    rng: Random,
    first: str,
    body: str,
    last: tuple,
    low: int,
    high: int,
    step: tuple,
    identity: str,
    named_last: tuple | None = None,
) -> Draft:
    """Distance, the distance between two positions and displacement of one velocity. ``last``
    is the fourth option, asked for only where ``named_last`` gives its name and why it is right.
    ``step`` holds the lines that give the velocity."""
    signed = rf"{_integral(low, high, _plain(body))}"
    expressions = (
        _integral(low, high, _moving(body)),
        rf"\left|{signed}\right|",
        signed,
    )
    told = (
        "Distance adds the movement in both directions, so the speed is integrated.",
        "The positions differ by the size of the displacement: take the absolute value of the "
        "integral.",
        "Displacement is the integral of the velocity, with its sign.",
    )
    named = (
        "This is the total distance traveled: the absolute value is inside the integral.",
        "This is the distance between the two positions, which is never negative.",
        "This is the displacement, which keeps its sign.",
    )
    values = [mathread.read_expr(e)() for e in (*expressions, last[0])]
    if any(abs(x - y) < mpmath.mpf("1e-6") for i, x in enumerate(values) for y in values[:i]):
        raise Reject("two quantities of one value")
    if values[2] >= 0 or values[0] <= -values[2] + mpmath.mpf("1e-6"):
        raise Reject("the three quantities need a turn and a negative displacement")
    asked = rng.randrange(4 if named_last else 3)
    if asked == 3:
        name, why = named_last
        rows = [(rf"\({last[0]}\)", why, None)]
        rows += [(rf"\({expressions[i]}\)", named[i], last[2]) for i in (2, 1, 0)]
        return four(
            [first, WHICH.format(name, low, high)],
            rows,
            work(why, last[0]),
            identity=f"{identity} {asked}",
        )
    question = (
        WHICH.format("total distance traveled", low, high),
        APART.format(low, high),
        WHICH.format("displacement", low, high),
    )[asked]
    rows = [(rf"\({expressions[asked]}\)", told[asked], None)]
    rows += [(rf"\({expressions[i]}\)", named[i], MOVED) for i in range(3) if i != asked]
    rows.append((rf"\({last[0]}\)", last[1], last[2]))
    return four(
        [first, question],
        rows,
        work(*step, told[asked], expressions[asked]),
        identity=f"{identity} {asked}",
    )


def _e_four(rng: Random) -> Draft:
    terms, shown, turn = _one_turn(rng)
    low = rng.randint(0, turn - 1) if turn > 1 else 0
    high = turn + rng.randint(1, 4)
    if high - low < 2:
        raise Reject("an interval of length 1")
    mean = (
        _share(low, high, _plain(shown)),
        "This is the average velocity: it is divided by the time.",
        AVERAGE,
    )
    step = (rf"The velocity changes sign at \(t = {turn}\), between {low} and {high}.",)
    why = f"The average velocity is the displacement divided by the time {high - low}."
    return _four_quantities(
        rng,
        MOVES.format(shown),
        shown,
        mean,
        low,
        high,
        step,
        f"four {_shape(terms)} {low} {high}",
        ("average velocity", why),
    )


# -- medium -----------------------------------------------------------------


def _m_total(rng: Random) -> Draft:
    terms, shown, turn = _one_turn(rng)
    end = turn + rng.randint(1, 4)
    first, second = _whole(terms, 0, turn), _whole(terms, turn, end)
    key = abs(first) + abs(second)
    slips = [
        (first + second, "This is the displacement. Distance counts each part as positive.", MOVED),
        (abs(first + second), "The particle turns, so split the integral where v is 0.", TURN),
        (abs(second), "This is only the part after the turn.", TURN),
        (abs(first), "This is only the part before the turn.", TURN),
    ]
    return number(
        [MOVES.format(shown), DISTANCE.format(0, end)],
        key,
        slips,
        work(
            rf"The velocity changes sign at \(t = {turn}\). Integrate each part and add the sizes.",
            rf"{_integral(0, turn, _plain(shown))} = {mathwrite.number(first)}",
            rf"{_integral(turn, end, _plain(shown))} = {mathwrite.number(second)}",
            rf"\left|{mathwrite.number(first)}\right| + \left|{mathwrite.number(second)}\right| = "
            rf"{mathwrite.number(key)}",
        ),
        identity=f"total {_shape(terms)} {end}",
        places=True,
    )


def _m_four(rng: Random) -> Draft:
    terms, shown, turn = _one_turn(rng)
    low = rng.randint(0, turn - 1) if turn > 1 else 0
    high = turn + rng.randint(1, 4)
    start = nonzero(rng, -9, 12)
    asked = rng.randrange(3)
    # the known time: the earlier one for a later position, the later one for an earlier position
    known = (low, high, rng.choice((low, high)))[asked]
    change = _integral(low, high, _plain(shown))
    expressions = (
        rf"{start} + {change}",
        rf"{start} - {change}",
        change,
    )
    speed = rf"{start} + {_integral(low, high, _moving(shown))}"
    question = (
        EARLIER.format(high),
        EARLIER.format(low),
        WHICH.format("displacement", low, high),
    )[asked]
    told = (
        rf"The known position is at \(t = {low}\), before \(t = {high}\): add the change.",
        rf"The known position is at \(t = {high}\), after \(t = {low}\): take the change away.",
        "Displacement is the change in position, so the known position does not enter.",
    )
    named = (
        rf"This adds the change from {low} to {high} to the known position.",
        rf"This takes the change from {low} to {high} away from the known position.",
        "This is the change in position alone.",
    )
    rows = [(rf"\({expressions[asked]}\)", told[asked], None)]
    rows += [(rf"\({expressions[i]}\)", named[i], START) for i in range(3) if i != asked]
    rows.append(
        (rf"\({speed}\)", "This adds the distance traveled, not the change in position.", MOVED)
    )
    values = [mathread.read_expr(text[2:-2])() for text, _, _ in rows]
    if any(abs(x - y) < mpmath.mpf("1e-6") for i, x in enumerate(values) for y in values[:i]):
        raise Reject("two quantities of one value")
    return four(
        [MOVES.format(shown) + " " + AT.format(known, known, start), question],
        rows,
        work(told[asked], expressions[asked]),
        identity=f"later {_shape(terms)} {low} {high} {asked} {known == low}",
    )


def _m_accel(rng: Random) -> Draft:
    lead, last = rng.choice((0, 6, 12, -6)), rng.choice((-4, -2, 2, 4, 6))
    speed, start = nonzero(rng, -6, 8), nonzero(rng, -5, 9)
    end = rng.randint(1, 4)
    a_shown = mathwrite.linear(lead, last, "t") if lead else str(last)
    twice = Fraction(lead * end**3, 6) + Fraction(last * end**2, 2)
    key = start + speed * end + twice
    place = {3: Fraction(lead, 6), 2: Fraction(last, 2), 1: speed, 0: start}
    slips = [
        (start + twice, r"The first integral needs the constant \(v(0)\).", START),
        (speed * end + twice, r"Add the starting position \(x(0)\).", START),
        (
            speed + Fraction(lead * end**2, 2) + last * end,
            "This is the velocity, one integral.",
            None,
        ),
    ]
    return number(
        [
            ACCELERATES.format(a_shown, speed) + " " + AT.format(0, 0, start),
            WHERE.format(end),
        ],
        key,
        slips,
        work(
            "Integrate twice, fixing each constant from its value at 0.",
            rf"v(t) = {mathwrite.polynomial({2: Fraction(lead, 2), 1: last, 0: speed}, 't')}",
            rf"x(t) = {mathwrite.polynomial(place, 't')}",
            rf"x({end}) = {mathwrite.number(key)}",
        ),
        identity=f"accel {lead} {last} {speed} {end}",
        places=True,
    )


def _velocity(rng: Random) -> tuple:
    """(acceleration, v(0), velocity, velocity with the constant mishandled)."""
    kind = rng.choice(("exp", "power", "cos"))
    if kind == "exp":
        k = rng.randint(1, 6)
        right = mathwrite.signed_sum([(1, "e^{t}"), (-k - 1, "")])
        return "e^{t}", -k, right, mathwrite.signed_sum([(1, "e^{t}"), (-k, "")])
    if kind == "power":
        lead, k = rng.choice((1, 3)), rng.randint(1, 4)
        shown = mathwrite.polynomial({2: lead, 0: -lead * k * k}, "t")
        return (
            mathwrite.term(2 * lead, "t"),
            -lead * k * k,
            shown,
            mathwrite.polynomial({2: lead}, "t"),
        )
    lead = rng.randint(2, 6)
    speed = rng.choice((-1, 1)) * rng.randint(1, lead - 1)
    return (
        mathwrite.term(lead, r"\cos t"),
        speed,
        mathwrite.signed_sum([(lead, r"\sin t"), (speed, "")]),
        mathwrite.term(lead, r"\sin t"),
    )


def _m_accel_four(rng: Random) -> Draft:
    accel, speed, shown, wrong = _velocity(rng)
    high = rng.randint(2, 6)
    first = ACCELERATES.format(accel, speed)
    signed = _integral(0, high, _plain(wrong))
    slipped = rng.choice((_integral(0, high, _moving(wrong)), rf"\left|{signed}\right|", signed))
    last = (slipped, rf"This velocity does not have \(v(0) = {speed}\).", START)
    step = (rf"Integrate and use \(v(0) = {speed}\): \(v(t) = {shown}\).",)
    return _four_quantities(
        rng, first, shown, last, 0, high, step, f"accel four {accel} {speed} {high}"
    )


# -- hard -------------------------------------------------------------------


def _h_far(rng: Random) -> Draft:
    terms, shown, turn = _one_turn(rng)
    end = turn + rng.randint(1, 5)
    first, total = _whole(terms, 0, turn), _whole(terms, 0, end)
    if abs(first) == abs(total) or not total:
        raise Reject("a tie")
    key = max(abs(first), abs(total))
    slips = [
        (min(abs(first), abs(total)), "Compare the turn with the end of the interval.", TURN),
        (abs(first) + abs(total - first), "This is the total distance traveled.", MOVED),
    ]
    if total < 0:
        slips.append((total, "A distance is positive.", None))
    return number(
        [MOVES.format(shown), FAR.format(end)],
        key,
        slips,
        work(
            "The distance from the start is largest at a turn or at an end.",
            rf"x({turn}) - x(0) = {_integral(0, turn, _plain(shown))} = {mathwrite.number(first)}",
            rf"x({end}) - x(0) = {_integral(0, end, _plain(shown))} = {mathwrite.number(total)}",
        ),
        identity=f"far {_shape(terms)} {end}",
        places=True,
    )


def _h_turns(rng: Random) -> Draft:
    """The total distance from the acceleration: the velocity has to be found, it is 0 twice."""
    k = rng.choice((1, 2, 3, -1, -2, -3))
    first = rng.randint(1, 3)
    second = first + rng.randint(1, 4)
    end = second + rng.randint(1, 3)
    speed = k * first * second
    terms = {2: k, 1: -k * (first + second), 0: speed}
    shown = mathwrite.polynomial(terms, "t")
    parts = [_whole(terms, a, b) for a, b in ((0, first), (first, second), (second, end))]
    key = sum(abs(p) for p in parts)
    whole = sum(parts)
    slips = [
        (whole, "This is the displacement. Distance counts each part as positive.", MOVED),
        (abs(whole), "The particle turns twice, so split the integral where v is 0.", TURN),
        (
            abs(parts[0]) + abs(parts[1] + parts[2]),
            "v is 0 at a second time too, and the particle turns there.",
            TURN,
        ),
        (
            abs(parts[0] + parts[1]) + abs(parts[2]),
            "v is 0 at an earlier time too, and the particle turns there.",
            TURN,
        ),
    ]
    return number(
        [
            ACCELERATES.format(mathwrite.linear(2 * k, -k * (first + second), "t"), speed),
            DISTANCE.format(0, end),
        ],
        key,
        slips,
        work(
            rf"Integrate and use \(v(0) = {speed}\): \(v(t) = {shown}\). It is 0 at "
            rf"\(t = {first}\) and \(t = {second}\), so integrate three parts and add the sizes.",
            rf"{_integral(0, first, _plain(shown))} = {mathwrite.number(parts[0])}",
            rf"{_integral(first, second, _plain(shown))} = {mathwrite.number(parts[1])}",
            rf"{_integral(second, end, _plain(shown))} = {mathwrite.number(parts[2])}",
            " + ".join(rf"\left|{mathwrite.number(p)}\right|" for p in parts)
            + rf" = {mathwrite.number(key)}",
        ),
        identity=f"turns {first} {second} {end}",
        places=True,
    )


_T1 = {
    "easy": (_e_position, _e_four),
    "medium": (_m_total, _m_four, _m_accel, _m_accel_four),
    "hard": (_h_far, _h_turns, _h_turns),
}


def draw(rng: Random, level: str) -> Draft:
    return drawn([unprinted(f) for f in _T1[level]], rng, level)


# -- solving ------------------------------------------------------------------

_TEX = r"((?:(?!\\\)).)*)"
_PLACES = " Give a fraction or a decimal to three places."
_MOVES = r"A particle moves along the \\\(x\\\)-axis with velocity \\\(v\(t\) = " + _TEX + r"\\\)\."
_ACCELERATES = (
    r"A particle moves along the \\\(x\\\)-axis with acceleration \\\(a\(t\) = "
    + _TEX
    + r"\\\), and its velocity at \\\(t = 0\\\) is \\\(v\(0\) = (-?\d+)\\\)\."
)
_AT = r" Its position at \\\(t = (\d+)\\\) is \\\(x\((\d+)\) = (-?\d+)\\\)\."


def _to_the_ends(low, high, count: int) -> list:
    """A grid with a point just inside each end, so that a turn near an end is not missed."""
    near = mpmath.mpf("1e-9")
    return [low + near, *grid(low, high, count), high - near]


def _split(v, low, high):
    """(signed, unsigned) integrals of v from low to high."""
    cuts = [t for t, _ in sign_changes(v, _to_the_ends(low, high, 400))]
    ends = [low, *cuts, high]
    parts = [mpmath.quad(v, [a, b]) for a, b in zip(ends, ends[1:])]
    return sum(parts), sum(abs(p) for p in parts)


def _named(name: str, v, low: int, high: int):
    signed, unsigned = _split(v, low, high)
    return {
        "total distance traveled": unsigned,
        "displacement": signed,
        "average speed": unsigned / (high - low),
        "average velocity": signed / (high - low),
    }[name]


def _agreeing(q: Printed, truth) -> list[str]:
    return [
        identifier
        for identifier, content in q.options
        if abs(mathread.read_expr(formulas(content)[0])() - truth) < mpmath.mpf("1e-7")
    ]


def _exact(value) -> Fraction:
    return Fraction(float(value)).limit_denominator(1000)


def _velocity_of(line: str) -> tuple:
    """(v as a function, the known (time, position) or None) of the first paragraph."""
    if found := re.fullmatch(_MOVES + "(?:" + _AT + ")?", line):
        if found[2] != found[3]:
            raise ValueError("two times for one position")
        known = (int(found[2]), int(found[4])) if found[2] is not None else None
        return function(found[1], "t"), known
    found = match(_ACCELERATES + "(?:" + _AT + ")?", line)
    a, speed = function(found[1], "t"), int(found[2])
    if found[3] != found[4]:
        raise ValueError("two times for one position")
    known = (int(found[3]), int(found[5])) if found[3] is not None else None
    return lambda t: speed + mpmath.quad(a, [0, t], maxdegree=4), known


def solve(q: Printed):
    line = plain_text(q.stem[:1])
    last = plain_text([q.stem[-1]]).removesuffix(_PLACES)
    if found := re.fullmatch(r"What is \\\(x\((\d+)\)\\\)\?", last):
        end = int(found[1])
        if accelerates := re.fullmatch(_ACCELERATES + _AT, line):
            a, speed = function(accelerates[1], "t"), int(accelerates[2])
            time, position = int(accelerates[3]), int(accelerates[5])
            if time or accelerates[3] != accelerates[4]:
                raise ValueError("a position that is not the first")
            # x(T) = x(0) + v(0) T + the integral of (T - u) a(u)
            value = position + speed * end + mpmath.quad(lambda u: (end - u) * a(u), [0, end])
        else:
            v, (time, position) = _velocity_of(line)
            value = position + mpmath.quad(v, [time, end])
        return _exact(value)
    v, known = _velocity_of(line)
    if found := re.fullmatch(
        r"What is the total distance the particle travels from \\\(t = (\d+)\\\) to "
        r"\\\(t = (\d+)\\\)\?",
        last,
    ):
        if accelerates := re.fullmatch(_ACCELERATES, line):
            if int(found[1]):
                raise ValueError("an interval that does not start at 0")
            end = int(found[2])
            return _exact(_from_acceleration(accelerates, "total distance traveled", end))
        return _exact(_split(v, int(found[1]), int(found[2]))[1])
    if found := re.fullmatch(
        r"What is the greatest distance between the particle and its position at \\\(t = 0\\\), "
        r"for \\\(0 \\le t \\le (\d+)\\\)\?",
        last,
    ):
        end = int(found[1])
        times = [end, *(t for t, _ in sign_changes(v, _to_the_ends(0, end, 400)))]
        return _exact(max(abs(mpmath.quad(v, [0, t])) for t in times))
    if found := re.fullmatch(
        r"Which expression gives the position of the particle at \\\(t = (\d+)\\\)\?", last
    ):
        time, position = known
        return _agreeing(q, position - mpmath.quad(v, [int(found[1]), time]))
    if found := re.fullmatch(
        r"Which expression gives the distance between the particle's positions at "
        r"\\\(t = (\d+)\\\) and \\\(t = (\d+)\\\)\?",
        last,
    ):
        low, high = int(found[1]), int(found[2])
        if accelerates := re.fullmatch(_ACCELERATES, line):
            if low:
                raise ValueError("an interval that does not start at 0")
            return _agreeing(q, abs(_from_acceleration(accelerates, "displacement", high)))
        return _agreeing(q, abs(_split(v, low, high)[0]))
    found = match(
        r"Which expression gives the (.+) from \\\(t = (\d+)\\\) to \\\(t = (\d+)\\\)\?", last
    )
    if accelerates := re.fullmatch(_ACCELERATES, line):
        if int(found[2]):
            raise ValueError("an interval that does not start at 0")
        return _agreeing(q, _from_acceleration(accelerates, found[1], int(found[3])))
    return _agreeing(q, _named(found[1], v, int(found[2]), int(found[3])))


def _from_acceleration(given, name: str, high: int):
    """The quantity from a(t) alone: the integral of v over [s, e] is v(0)(e - s) plus the
    integral of a(u) times the part of [s, e] after u."""
    a, speed = function(given[1], "t"), int(given[2])
    v = lambda t: speed + mpmath.quad(a, [0, t], maxdegree=4)  # noqa: E731

    def over(s, e):
        weighted = lambda u: a(u) * (e - max(u, s))  # noqa: E731
        return speed * (e - s) + mpmath.quad(weighted, [0, s, e] if s else [0, e])

    cuts = [t for t, _ in sign_changes(v, _to_the_ends(0, high, 60))]
    ends = [0, *cuts, high]
    parts = [over(s, e) for s, e in zip(ends, ends[1:])]
    signed, unsigned = sum(parts), sum(abs(p) for p in parts)
    return {
        "total distance traveled": unsigned,
        "displacement": signed,
        "average speed": unsigned / high,
        "average velocity": signed / high,
    }[name]


TEMPLATES = [
    Template(
        "t1",
        1,
        ("easy", "medium", "hard"),
        draw,
        solve,
        est_seconds={"easy": 60, "medium": 100, "hard": 110},
        author=AUTHOR,
    ),
]


# -- machine checks of the hand-written questions ------------------------------


def _path(q) -> list:
    """The times and positions change read from the drawn velocity graph."""
    points = drawn_curve(SKILL, q, "v")
    # cut each segment where it crosses the axis, so that sizes of areas add
    cut = [points[0]]
    for (x0, y0), (x1, y1) in zip(points, points[1:]):
        if (y0 > 0.01 and y1 < -0.01) or (y0 < -0.01 and y1 > 0.01):
            cut.append((x0 - y0 * (x1 - x0) / (y1 - y0), 0.0))
        cut.append((x1, y1))
    return [(x1, (x1 - x0) * (y0 + y1) / 2) for (x0, y0), (x1, y1) in zip(cut, cut[1:])]


def _exactly(value) -> Fraction:
    return Fraction(round(float(value), 1)).limit_denominator(10)


def _s01(q, found) -> Fraction:
    return _exactly(sum(area for _, area in _path(q)))


def _s03(q, found) -> Fraction:
    return _exactly(sum(abs(area) for _, area in _path(q)))


def _s06(q, found) -> Fraction:
    total, best = 0, 0
    for _, area in _path(q):
        total += area
        best = max(best, abs(total))
    return _exactly(best)


def _s04(q, found) -> Fraction:
    (rows,) = [block["rows"] for block in q.stem if block["type"] == "table"]
    points = [(Fraction(t), Fraction(v)) for t, v in rows]
    return sum((x1 - x0) * (y0 + y1) / 2 for (x0, y0), (x1, y1) in zip(points, points[1:]))


def _s05(q, found) -> int:
    v = function(found[1], "t")
    return settled(mpmath.findroot(lambda t: mpmath.quad(v, [0, t]), 10))


def _s07(q, found) -> int:
    v, a, b = function(found[1], "t"), int(found[2]), int(found[3])
    times = [mpmath.mpf(a), mpmath.mpf(b)]
    times += [t for t, _ in sign_changes(v, grid(a, b, 400))]
    return settled(min(times, key=lambda t: mpmath.quad(v, [a, t])))


def _s08(q, found) -> Fraction:
    turn, again, end, out, back = (int(found[i]) for i in range(1, 6))
    if (turn, again, end) != (2, 2, 5) or out <= 0 or back >= 0:
        raise ValueError("the integrals do not fit the intervals where v has one sign")
    return Fraction(out - back, end)


GRAPH = (
    r"The graph shows the velocity \(v(t)\) of a particle moving along the \(x\)-axis for "
    r"\(0 \le t \le 8\)."
)


def _speed_area(points, a, b, size=abs) -> float:
    steps = 4000
    width = (b - a) / steps
    total = 0.0
    for i in range(steps):
        t = a + (i + 0.5) * width
        (x0, y0), (x1, y1) = next(p for p in zip(points, points[1:]) if p[0][0] <= t <= p[1][0])
        total += size(y0 + (t - x0) * (y1 - y0) / (x1 - x0)) * width
    return total


def _s09(q, found) -> Fraction:
    (table,) = [block for block in q.stem if block["type"] == "table"]
    rows = [[int(cell) for cell in row] for row in table["rows"]]
    if (rows[0][0], rows[-1][0]) != (int(found[1]), int(found[2])):
        raise ValueError("the table does not span the interval")
    return sum(Fraction(t1 - t0, 2) * (v0 + v1) for (t0, v0), (t1, v1) in zip(rows, rows[1:]))


def _s10(q, found) -> str:
    a, b = int(found[1]), int(found[2])
    points = drawn_curve(SKILL, q, "v")
    halves = [(a, (a + b) / 2), ((a + b) / 2, b)]
    first, second = (_speed_area(points, low, high) for low, high in halves)
    if abs(first - second) < 0.05:
        raise ValueError("the halves are equal")
    low, high = halves[0] if first > second else halves[1]
    truth = rf"From \(t = {low:g}\) to \(t = {high:g}\)."
    (identifier,) = [i for i, content in q.options.items() if plain_text(content) == truth]
    return identifier


def _s11(q, found) -> Fraction:
    points = drawn_curve(SKILL, q, "v")
    moved = _speed_area(points, 0, int(found[2]), size=lambda v: v)
    return int(found[1]) + Fraction(round(moved, 2)).limit_denominator(100)


def _s12(q, found) -> Fraction:
    at, rate, head, speed = (int(found[i]) for i in (1, 2, 3, 4))
    meet = mpmath.findroot(lambda t: at + rate * t**2 / 2 - head - speed * t, head)
    return settled(meet)


def _s14(q, found) -> Fraction:
    at, rate, head, speed = (int(found[i]) for i in (1, 2, 3, 4))
    gap = lambda t: head + speed * t - at - mpmath.mpf(rate) * t**2 / 2  # noqa: E731
    top = mpmath.findroot(lambda t: speed - rate * t, 1)
    return settled(gap(top))


def _s16(q, found) -> Fraction:
    slope, end, again = int(found[1]), int(found[2]), int(found[3])
    if end != again:
        raise ValueError("two different end times")
    bend = lambda t: t**2 - slope * t  # noqa: E731
    k = -mpmath.quad(bend, [0, end]) / end
    v = lambda t: bend(t) + k  # noqa: E731
    zeros = [z for z, _ in sign_changes(v, grid(0, end, 600))]
    return settled(mpmath.quad(lambda t: abs(v(t)), [0, *zeros, end]))


CHECKS = {
    "s01": asked(
        GRAPH, r"What is the displacement of the particle from \(t = 0\) to \(t = 8\)?", check=_s01
    ),
    "s03": asked(
        r"A toy car moves along a straight track. Its velocity \(v(t)\) is drawn below.",
        r"How far in all does the car travel from \(t = 0\) to \(t = 8\)?",
        check=_s03,
    ),
    "s04": asked(
        r"A car's velocity, in meters per second, is measured at the times in the table. The car "
        r"never goes backward.",
        r"Use a trapezoidal sum with the three subintervals in the table to estimate the distance, "
        r"in meters, the car travels for \(0 \le t \le 9\).",
        check=_s04,
    ),
    "s05": asked(
        r"A particle moves along the \(x\)-axis with velocity \(v(t) = §\). At what time "
        r"\(t > 0\) is it back at its position at \(t = 0\)?",
        check=_s05,
    ),
    "s06": asked(
        r"A cart rolls along a rail with the velocity shown. What is the farthest it ever gets "
        r"from where it was at \(t = 0\), for \(0 \le t \le 8\)?",
        check=_s06,
    ),
    "s07": asked(
        r"A particle moves along the \(x\)-axis with velocity \(v(t) = §\). At what time \(t\) in "
        r"\([§, §]\) is the particle farthest to the left?",
        check=_s07,
    ),
    "s08": asked(
        r"A particle moves along a line with velocity \(v(t)\), positive for \(0 < t < §\) and "
        r"negative for \(§ < t < §\), where \(\int_{0}^{2} v(t)\,dt = §\) and "
        r"\(\int_{2}^{5} v(t)\,dt = §\). What is its average speed for \(0 \le t \le 5\)?",
        check=_s08,
    ),
    "s09": asked(
        r"A particle moves along the \(x\)-axis with continuous velocity \(v(t)\). Use a "
        r"trapezoidal sum with the three subintervals in the table to estimate its "
        r"displacement, in meters, from \(t = §\) to \(t = §\).",
        check=_s09,
    ),
    "s10": asked(
        r"A particle moves along a line with the velocity \(v(t)\) shown for \(§ \le t \le "
        r"§\). In which half does it travel the greater distance?",
        check=_s10,
    ),
    "s11": asked(
        r"A particle moves along the \(x\)-axis with the velocity \(v(t)\) shown, and \(x(0) "
        r"= §\). What is \(x(§)\)?",
        check=_s11,
    ),
    "s12": asked(
        r"Particles A and B move along the \(x\)-axis. A starts at \(x = §\) with velocity "
        r"\(§t\). B starts at \(x = §\) with constant velocity §. At what time \(t > 0\) does "
        r"A reach B?",
        check=_s12,
    ),
    "s14": asked(
        r"Particle A starts at \(x = §\) with velocity \(§t\). Particle B starts at \(x = §\) "
        r"with constant velocity §. Until A reaches B, what is the greatest distance between "
        r"them?",
        check=_s14,
    ),
    "s16": asked(
        r"A particle moves along the \(x\)-axis with velocity \(v(t) = t^{2} - §t + k\), "
        r"where \(k\) is a constant. At \(t = §\) it is back where it was at \(t = 0\). What "
        r"total distance does it travel from \(t = 0\) to \(t = §\)? Give a fraction or a decimal "
        r"to three places.",
        check=_s16,
    ),
}
