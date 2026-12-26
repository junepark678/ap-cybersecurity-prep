"""Motion on a line: the templates of ``bc-u4-rectilinear-motion``.

A solver takes velocity and acceleration as numeric derivatives of the printed position, finds
turning points by sampling the velocity on a fine grid and bisecting, and reads the direction and
the change of speed from the speed just before and just after the moment.

``_rest_acceleration`` is marked hard and is medium: two known steps in a row. The other family of
its level is the hard one.
"""

from __future__ import annotations

import re
from collections.abc import Callable
from fractions import Fraction
from random import Random

import mpmath

from apcy.trainer import mathread, mathwrite
from apcy.trainer.template import (
    Choices,
    Draft,
    Option,
    Printed,
    Reject,
    Template,
    formulas,
    math,
    paragraph,
    plain_text,
)
from apcy.trainer.templates.bc._depth622 import graphs, option, page
from apcy.trainer.templates.bc._shared import (
    drawn,
    function_of_x,
    graph_value,
    match,
    nonzero,
    segments,
    tidy,
    typed,
    unprinted,
    work,
)

SKILL = "bc-u4-rectilinear-motion"
AUTHOR = "sonnet-5.6"  # of the templates; a blind solver is another line

ORDER = "wrong-derivative"
SPEED = "speed-and-velocity"
SIGNS = "sign-reading"
TURNS = "turns-missed"

MOVES = r"A particle moves along the \(x\)-axis. Its position at time \(t \ge 0\) is given below."
LEFT, RIGHT = "moving left", "moving right"
FASTER, SLOWER = "speeding up", "slowing down"


def _position(tex: str) -> list:
    return [paragraph(MOVES), math(f"x(t) = {tidy(tex)}", display=True)]


def _poly(*coefficients) -> str:
    top = len(coefficients) - 1
    return mathwrite.polynomial({top - i: c for i, c in enumerate(coefficients)}, "t")


def _value(coefficients: tuple, t) -> Fraction:
    total = Fraction(0)
    for c in coefficients:
        total = total * t + c
    return total


def _derivative(coefficients: tuple) -> tuple:
    top = len(coefficients) - 1
    return tuple(c * (top - i) for i, c in enumerate(coefficients[:-1]))


def _cubic(rng: Random) -> tuple:
    return (
        rng.choice((1, 2, -1, -2)),
        nonzero(rng, -9, 9),
        nonzero(rng, -12, 12),
        rng.randint(-9, 9),
    )


def _turning(rng: Random) -> tuple[tuple, int, int]:
    """A position whose velocity is 0 at two whole times."""
    r1, r2 = sorted(rng.sample((1, 2, 3, 4, 5, 6), 2))
    k = rng.choice((1, -1))
    c = rng.randint(-9, 9)
    # v = 6k (t - r1)(t - r2)
    return (2 * k, -3 * k * (r1 + r2), 6 * k * r1 * r2, c), r1, r2


# -- t1: a number -------------------------------------------------------------


def _rate_at(rng: Random) -> Draft:
    x = _cubic(rng)
    v, a = _derivative(x), _derivative(_derivative(x))
    t = rng.choice((1, 2, 3, 4))
    wanted = rng.choice(("velocity", "acceleration"))
    position, speed, gain = _value(x, t), _value(v, t), _value(a, t)
    if wanted == "velocity":
        key = speed
        mistakes = [
            (position, "That is the position. The velocity is its derivative.", ORDER),
            (gain, "That is the acceleration, the second derivative.", ORDER),
            (
                Fraction(position - _value(x, 0), t),
                "That is the average velocity since time 0.",
                ORDER,
            ),
            (abs(speed), "Velocity keeps its sign. Speed is the size of it.", SPEED),
        ]
    else:
        key = gain
        mistakes = [
            (speed, "That is the velocity. Differentiate once more.", ORDER),
            (position, "That is the position.", ORDER),
            (
                Fraction(speed - _value(v, 0), t),
                "That is the average acceleration since time 0.",
                ORDER,
            ),
            (-gain, "Keep the sign of the second derivative.", SIGNS),
        ]
    if not key:
        raise Reject("zero")
    return typed(
        [*_position(_poly(*x)), rf"What is the {wanted} of the particle at \(t = {t}\)?"],
        key,
        mistakes,
        work(
            r"Velocity is \(x'(t)\) and acceleration is \(x''(t)\).",
            rf"x{chr(39) * (1 if wanted == 'velocity' else 2)}({t}) = {key}",
        ),
    )


def _average(rng: Random) -> Draft:
    x = _cubic(rng)
    v = _derivative(x)
    a = rng.choice((0, 1, 2))
    b = a + rng.choice((2, 3, 4))
    change = _value(x, b) - _value(x, a)
    key = Fraction(change, b - a)
    mean = Fraction(_value(v, a) + _value(v, b), 2)
    if not key or key == mean:
        raise Reject("alike")
    mistakes = [
        (mean, "The average velocity is not the average of the two end velocities.", ORDER),
        (change, "Divide the change in position by the length of the interval.", ORDER),
        (abs(key), "Average velocity keeps its sign.", SPEED),
        (_value(v, b), "That is the velocity at one instant.", ORDER),
        (Fraction(change, b), "Divide by the length of the interval, not by its end.", ORDER),
    ]
    return typed(
        [
            *_position(_poly(*x)),
            rf"What is the average velocity of the particle for \({a} \le t \le {b}\)?",
        ],
        key,
        mistakes,
        work(
            "Divide the change in position by the change in time.",
            rf"\frac{{x({b}) - x({a})}}{{{b - a}}} = {mathwrite.number(key)}",
        ),
    )


def _at_rest(rng: Random) -> Draft:
    x, r1, r2 = _turning(rng)
    later = rng.random() < 0.5
    key = r2 if later else r1
    other = r1 if later else r2
    mistakes = [
        (other, "The particle is at rest twice. Check which time is asked.", SIGNS),
        (Fraction(r1 + r2, 2), "That is where the acceleration is 0, not the velocity.", ORDER),
        (r1 + r2, "That is the sum of the two times at rest.", SIGNS),
    ]
    word = "later" if later else "earlier"
    return typed(
        [
            *_position(_poly(*x)),
            rf"The particle is at rest at two times. What is the {word} of these times?",
        ],
        key,
        mistakes,
        work(r"At rest means \(x'(t) = 0\).", rf"t = {r1} \text{{ or }} t = {r2}"),
    )


def _no_acceleration(rng: Random) -> Draft:
    k = rng.choice((1, -1))
    mid = rng.choice((1, 2, 3, 4))
    q, c = nonzero(rng, -12, 12), rng.randint(-9, 9)
    x = (k, -3 * k * mid, q, c)
    key = _value(x, mid)
    speed = _value(_derivative(x), mid)
    mistakes = [
        (mid, "That is the time. The question asks for the position then.", ORDER),
        (speed, "That is the velocity at that time.", ORDER),
        (c, "That is the position at time 0. Find when the acceleration is 0.", ORDER),
    ]
    if not key or key == speed:
        raise Reject("alike")
    return typed(
        [
            *_position(_poly(*x)),
            "What is the position of the particle when its acceleration is 0?",
        ],
        key,
        mistakes,
        work(r"Solve \(x''(t) = 0\), then evaluate \(x\).", rf"t = {mid}, \quad x({mid}) = {key}"),
    )


def _total_distance(rng: Random) -> Draft:
    x, r1, r2 = _turning(rng)
    end = r2 + rng.choice((1, 2))
    stops = (0, r1, r2, end)
    legs = [abs(_value(x, stops[i + 1]) - _value(x, stops[i])) for i in range(3)]
    key = sum(legs)
    change = _value(x, end) - _value(x, 0)
    one_turn = abs(_value(x, r1) - _value(x, 0)) + abs(_value(x, end) - _value(x, r1))
    mistakes = [
        (abs(change), "That is how far the end is from the start. Add each leg separately.", TURNS),
        (one_turn, "The particle turns twice.", TURNS),
        (change, "Distance travelled is never negative, and turns count.", SPEED),
        (legs[0] + legs[1], "Include the last part, after the second turn.", TURNS),
    ]
    if key == abs(change):
        raise Reject("no turn")
    return typed(
        [
            *_position(_poly(*x)),
            rf"What is the total distance travelled by the particle for \(0 \le t \le {end}\)?",
        ],
        key,
        mistakes,
        work(
            "Find where the velocity changes sign and add the size of each change in position.",
            " + ".join(map(str, legs)) + f" = {key}",
        ),
    )


def _rest_acceleration(rng: Random) -> Draft:
    x, r1, r2 = _turning(rng)
    a = _derivative(_derivative(x))
    later = rng.random() < 0.5
    at = r2 if later else r1
    key = _value(a, at)
    word = "second" if later else "first"
    mistakes = [
        (-key, "That is the acceleration at the other time the particle is at rest.", SIGNS),
        (_value(x, at), "That is the position at that time.", ORDER),
        (at, "That is the time. Put it into the second derivative.", ORDER),
    ]
    return typed(
        [
            *_position(_poly(*x)),
            rf"What is the acceleration of the particle the {word} time it is at rest?",
        ],
        key,
        mistakes,
        work(r"Solve \(x'(t) = 0\), then evaluate \(x''\).", rf"t = {at}, \quad x''({at}) = {key}"),
    )


# -- t2: descriptions ---------------------------------------------------------


def _grid(
    rows: tuple, columns: tuple, key: tuple[int, int], template: str, feedback: tuple, traps: tuple
) -> Choices:
    """Four statements from two decisions; ``feedback`` names each decision."""
    options = []
    for i, first in enumerate(rows):
        for j, second in enumerate(columns):
            wrong = [(n, pick) for n, pick in enumerate((i, j)) if pick != key[n]]
            said = " ".join(feedback[n] for n, _ in wrong) or " ".join(feedback)
            options.append(
                Option(
                    paragraph(template.format(first, second)),
                    said,
                    not wrong,
                    traps[wrong[0][0]] if wrong else None,
                )
            )
    return Choices(tuple(options))


def _describe(stem: list, answer: Choices, explanation: list) -> Draft:
    identity = " ".join(block.get("tex", block.get("text", "")) for block in stem)
    return Draft(stem=stem, answer=answer, explanation=explanation, identity=identity)


def _in_case(rng: Random, times: tuple, signs: Callable) -> tuple:
    """A position and a time in a case drawn first, so that each case has the same share."""
    wanted = (rng.choice((1, -1)), rng.choice((1, -1)))
    for _ in range(200):
        x, t = _cubic(rng), rng.choice(times)
        first, second = signs(x, t)
        if first * wanted[0] > 0 and second * wanted[1] > 0:
            return x, t
    raise Reject("no position in the case")


def _side(rng: Random) -> Draft:
    x, t = _in_case(rng, (1, 2, 3), lambda x, t: (_value(x, t), _value(_derivative(x), t)))
    position, speed = _value(x, t), _value(_derivative(x), t)
    answer = _grid(
        (LEFT, RIGHT),
        ("left of the origin", "right of the origin"),
        (int(speed > 0), int(position > 0)),
        "It is {} and is {}.",
        (
            rf"The sign of \(x'({t})\) gives the direction.",
            rf"The sign of \(x({t})\) gives the side.",
        ),
        (SIGNS, ORDER),
    )
    return _describe(
        [*_position(_poly(*x)), paragraph(rf"Which describes the particle at \(t = {t}\)?")],
        answer,
        work(
            "Position gives the side and velocity gives the direction.",
            rf"x({t}) = {position}, \quad x'({t}) = {speed}",
        ),
    )


def _speed_of(rng: Random) -> Draft:
    x = _cubic(rng)
    t = rng.choice((1, 2, 3))
    position, speed = _value(x, t), _value(_derivative(x), t)
    if not speed or not position or abs(position) == abs(speed):
        raise Reject("alike")
    sizes = sorted((abs(speed), abs(position)))
    answer = _grid(
        ("left", "right"),
        (str(sizes[0]), str(sizes[1])),
        (int(speed > 0), sizes.index(abs(speed))),
        "Moving {} at speed {}",
        (
            r"The sign of the velocity gives the direction.",
            r"Speed is the size of the velocity \(x'(t)\), not of the position.",
        ),
        (SIGNS, ORDER),
    )
    return _describe(
        [*_position(_poly(*x)), paragraph(rf"Which describes the motion at \(t = {t}\)?")],
        answer,
        work(r"Speed is \(|x'(t)|\).", rf"x'({t}) = {speed}"),
    )


def _change_of_speed(rng: Random) -> Draft:
    x, t = _in_case(
        rng,
        (1, 2, 3, 4),
        lambda x, t: (_value(_derivative(x), t), _value(_derivative(_derivative(x)), t)),
    )
    speed = _value(_derivative(x), t)
    gain = _value(_derivative(_derivative(x)), t)
    answer = _grid(
        (LEFT, RIGHT),
        (SLOWER, FASTER),
        (int(speed > 0), int(speed * gain > 0)),
        "It is {} and {}.",
        (
            "The sign of the velocity gives the direction.",
            "It speeds up when velocity and acceleration have the same sign.",
        ),
        (SIGNS, SPEED),
    )
    return _describe(
        [*_position(_poly(*x)), paragraph(rf"Which describes the particle at \(t = {t}\)?")],
        answer,
        work(
            r"Compare the signs of \(x'(t)\) and \(x''(t)\).",
            rf"x'({t}) = {speed}, \quad x''({t}) = {gain}",
        ),
    )


def _from_table(rng: Random) -> Draft:
    signs = [(1, 1), (1, -1), (-1, 1), (-1, -1)]
    rng.shuffle(signs)
    values = [(s * rng.randint(1, 12), g * rng.randint(1, 9)) for s, g in signs]
    times = sorted(rng.sample(range(1, 13), 4))
    direction = rng.choice((LEFT, RIGHT))
    change = rng.choice((FASTER, SLOWER))
    way = 1 if direction == RIGHT else -1
    wanted = (way, way if change == FASTER else -way)
    options = []
    for time, (s, g) in zip(times, signs, strict=True):
        right = (s, g) == wanted
        if right:
            said, trap = "The velocity and acceleration have the signs needed.", None
        elif s != way:
            said, trap = "The velocity there has the other sign: check the direction.", SIGNS
        else:
            said = "Speeding up needs velocity and acceleration of one sign."
            trap = SPEED
        options.append(Option(paragraph(rf"At \(t = {time}\)"), said, right, trap))
    table = {
        "type": "table",
        "columns": [r"\(t\)", *map(str, times)],
        "rows": [
            [r"\(v(t)\)", *(str(v) for v, _ in values)],
            [r"\(a(t)\)", *(str(a) for _, a in values)],
        ],
    }
    stem = [
        paragraph(
            r"A particle moves along the \(x\)-axis with velocity \(v\) and acceleration \(a\). "
            "Some values are shown."
        ),
        table,
        paragraph(rf"At which time is the particle {direction} and {change}?"),
    ]
    return Draft(
        stem=stem,
        answer=Choices(tuple(options)),
        explanation=work(
            r"The sign of \(v\) gives the direction, and equal signs of \(v\) and \(a\) "
            "mean speeding up.",
            rf"v {'>' if wanted[0] > 0 else '<'} 0, \quad a {'>' if wanted[1] > 0 else '<'} 0",
        ),
        identity=f"{times} {values} {direction} {change}",
    )


def _means(rng: Random) -> Draft:
    x = _cubic(rng)
    v = _derivative(x)
    a, b = 0, rng.choice((2, 3, 4))
    average = Fraction(_value(x, b) - _value(x, a), b - a)
    mean = Fraction(_value(v, a) + _value(v, b), 2)
    if average == mean or average.denominator > 1 or mean.denominator > 1:
        raise Reject("alike")
    low, high = sorted((average, mean))
    greater = average > mean
    answer = _grid(
        (str(low), str(high)),
        ("less than", "greater than"),
        ((low, high).index(average), int(greater)),
        "It is {}, which is {} the mean of the two end velocities.",
        (
            "Average velocity is the change in position over the change in time.",
            "Compare it with half the sum of the velocities at the two ends.",
        ),
        (ORDER, SIGNS),
    )
    return _describe(
        [
            *_position(_poly(*x)),
            paragraph(rf"Which describes the average velocity for \({a} \le t \le {b}\)?"),
        ],
        answer,
        work(
            "Compare the two quantities.",
            rf"\frac{{x({b}) - x({a})}}{{{b - a}}} = {average}, \quad "
            rf"\frac{{x'({a}) + x'({b})}}{{2}} = {mean}",
        ),
    )


def _interval(rng: Random) -> Draft:
    while True:
        x, r1, r2 = _turning(rng)
        if x[0] > 0 and (r1 + r2) % 2 == 0 and r2 - r1 >= 2:
            break
    middle = (r1 + r2) // 2
    end = r2 + 2
    spans = ((0, r1), (r1, middle), (middle, r2), (r2, end))
    said = ((RIGHT, SLOWER), (LEFT, FASTER), (LEFT, SLOWER), (RIGHT, FASTER))
    index = rng.randrange(4)
    direction, change = said[index]
    options = []
    for n, (low, high) in enumerate(spans):
        way, pace = said[n]
        right = n == index
        if right:
            feedback, trap = "Both signs fit on all of this interval.", None
        else:
            feedback = f"Here the particle is {way} and {pace}."
            trap = SIGNS if way != direction else SPEED
        options.append(Option(paragraph(rf"\({low} < t < {high}\)"), feedback, right, trap))
    return Draft(
        stem=[
            *_position(_poly(*x)),
            paragraph(rf"On which of these intervals is the particle {direction} and {change}?"),
        ],
        answer=Choices(tuple(options), order="fixed"),
        explanation=work(
            r"Find the signs of \(x'(t)\) and \(x''(t)\) on each interval.",
            rf"x'(t) = 0 \text{{ at }} t = {r1}, {r2}, \quad x''(t) = 0 \text{{ at }} t = {middle}",
        ),
        identity=f"{x} {index}",
    )


# -- solvers ------------------------------------------------------------------


def _read(q: Printed):
    if plain_text([q.stem[0]]) != MOVES:
        raise ValueError("an introduction this does not know")
    tex = match(r"x\(t\) = (.*)", formulas([q.stem[1]])[0])[1]
    expr = mathread.read_expr(tex)
    return lambda t: expr(t=t)


def _roots(function, low, high) -> list:
    """Sign changes of a function on a grid, refined by bisection."""
    found = []
    steps = 400
    grid = [low + (high - low) * mpmath.mpf(i) / steps for i in range(steps + 1)]
    for left, right in zip(grid, grid[1:], strict=False):
        a, b = function(left), function(right)
        if abs(b) < mpmath.mpf("1e-15"):
            found.append(right)
        elif a * b < 0:
            found.append(mpmath.findroot(function, (left, right), solver="bisect"))
    return found


def _exact(value) -> mpmath.mpf:
    found = Fraction(float(value)).limit_denominator(1000)
    return mpmath.mpf(found.numerator) / found.denominator


def _solve_t1(q: Printed) -> mpmath.mpf:
    x = _read(q)
    question = plain_text([q.stem[-1]])
    with mpmath.workdps(mathread.DPS):

        def v(t):
            return mpmath.diff(x, t)

        if asked := re.fullmatch(
            r"What is the (velocity|acceleration) of the particle at \\\(t = (\d+)\\\)\?", question
        ):
            order = 1 if asked[1] == "velocity" else 2
            return _exact(mpmath.diff(x, int(asked[2]), order))
        if question.startswith("What is the average"):
            a, b = map(int, match(r".* for \\\((\d+) \\le t \\le (\d+)\\\)\?", question).groups())
            return _exact((x(b) - x(a)) / (b - a))
        if question.startswith("The particle is at rest at two times"):
            word = match(r".*What is the (later|earlier) of these times\?", question)[1]
            times = _roots(v, mpmath.mpf(0), mpmath.mpf(20))
            if len(times) != 2:
                raise ValueError("not two rests")
            return _exact(times[1] if word == "later" else times[0])
        if question.startswith("What is the position"):
            match(r"What is the position of the particle when its acceleration is 0\?", question)
            (when,) = _roots(lambda t: mpmath.diff(x, t, 2), mpmath.mpf(0), mpmath.mpf(20))
            return _exact(x(when))
        if question.startswith("What is the total distance"):
            end = int(match(r".* for \\\(0 \\le t \\le (\d+)\\\)\?", question)[1])
            stops = [mpmath.mpf(0), *_roots(v, mpmath.mpf(0), mpmath.mpf(end)), mpmath.mpf(end)]
            return _exact(sum(abs(x(b) - x(a)) for a, b in zip(stops, stops[1:], strict=False)))
        word = match(
            r"What is the acceleration of the particle the (first|second) time it is at rest\?",
            question,
        )[1]
        times = _roots(v, mpmath.mpf(0), mpmath.mpf(20))
        return _exact(mpmath.diff(x, times[word == "second"], 2))


def _moving(x, t) -> tuple[str, str]:
    """The direction at t and whether the speed grows, from the speed beside t."""
    step = mpmath.mpf("1e-8")
    v = mpmath.diff(x, t)
    faster = abs(mpmath.diff(x, t + step)) > abs(mpmath.diff(x, t - step))
    return RIGHT if v > 0 else LEFT, FASTER if faster else SLOWER


def _solve_t2(q: Printed) -> list[str]:
    question = plain_text([q.stem[-1]])
    right = []
    with mpmath.workdps(mathread.DPS):
        if question.startswith("At which time"):
            direction, change = match(
                r"At which time is the particle (moving \w+) and (\w+ \w+)\?", question
            ).groups()
            table = q.stem[1]
            times = table["columns"][1:]
            velocity, acceleration = (list(map(int, row[1:])) for row in table["rows"])
            fits = [
                time
                for time, v, a in zip(times, velocity, acceleration, strict=True)
                # a moment later the speed is larger exactly when the particle speeds up
                if (v > 0) == (direction == RIGHT)
                and (abs(v + a / 100) > abs(v)) == (change == FASTER)
            ]
            for identifier, content in q.options:
                if match(r"At \\\(t = (\d+)\\\)", plain_text(content))[1] in fits:
                    right.append(identifier)
            return right
        x = _read(q)
        if question.startswith("On which"):
            direction, change = match(
                r"On which of these intervals is the particle (moving \w+) and (\w+ \w+)\?",
                question,
            ).groups()
            for identifier, content in q.options:
                low, high = map(
                    int, match(r"\\\((\d+) < t < (\d+)\\\)", plain_text(content)).groups()
                )
                points = [low + (high - low) * mpmath.mpf(n) / 9 for n in range(1, 9)]
                if all(_moving(x, t) == (direction, change) for t in points):
                    right.append(identifier)
            return right
        if "average velocity" in question:
            a, b = map(int, match(r".* for \\\((\d+) \\le t \\le (\d+)\\\)\?", question).groups())
            average = (x(b) - x(a)) / (b - a)
            mean = (mpmath.diff(x, a) + mpmath.diff(x, b)) / 2
            word = "greater than" if average > mean else "less than"
            for identifier, content in q.options:
                value, said = match(
                    r"It is (-?\d+), which is (\w+ than) the mean of the two end velocities\.",
                    plain_text(content),
                ).groups()
                if said == word and mathread.close(int(value), _exact(average)):
                    right.append(identifier)
            return right
        t = int(match(r"Which describes .* at \\\(t = (\d+)\\\)\?", question)[1])
        direction, change = _moving(x, t)
        for identifier, content in q.options:
            said = plain_text(content)
            if said.startswith("Moving"):
                way, speed = match(r"Moving (left|right) at speed (\d+)", said).groups()
                fits = direction.endswith(way) and mathread.close(
                    int(speed), _exact(abs(mpmath.diff(x, t)))
                )
            elif "origin" in said:
                way, side = match(
                    r"It is (moving \w+) and is (left|right) of the origin\.", said
                ).groups()
                fits = way == direction and (x(t) > 0) == (side == "right")
            else:
                way, pace = match(r"It is (moving \w+) and (\w+ \w+)\.", said).groups()
                fits = (way, pace) == (direction, change)
            if fits:
                right.append(identifier)
    return right


FAMILIES = {
    "t1": {
        "easy": (_rate_at, _average),
        "medium": (_at_rest, _no_acceleration),
        "hard": (_total_distance, _rest_acceleration),
    },
    "t2": {
        "easy": (_side, _speed_of),
        "medium": (_change_of_speed, _from_table),
        "hard": (_means, _interval),
    },
}


def _draw_t1(rng: Random, level: str) -> Draft:
    return drawn([unprinted(family) for family in FAMILIES["t1"][level]], rng, level)


def _draw_t2(rng: Random, level: str) -> Draft:
    return drawn(FAMILIES["t2"][level], rng, level)


TEMPLATES = [
    Template(
        "t1",
        1,
        ("easy", "medium", "hard"),
        _draw_t1,
        _solve_t1,
        est_seconds={"easy": 45, "medium": 70, "hard": 110},
        author=AUTHOR,
    ),
    Template(
        "t2",
        1,
        ("easy", "medium", "hard"),
        _draw_t2,
        _solve_t2,
        est_seconds={"easy": 45, "medium": 60, "hard": 100},
        author=AUTHOR,
    ),
]


# -- machine checks of the hand-written questions ----------------------------


def _fraction(value) -> str:
    return str(Fraction(float(value)).limit_denominator(1000))


def _velocity(q):
    """The velocity graph of a question, sampled at every tenth of a second."""
    (figure,) = (block for block in q.stem if "long_description" in block)
    pieces = segments(figure["long_description"])

    def v(t: Fraction) -> Fraction:
        x1, y1, x2, y2, _, _ = next(p for p in pieces if p[0] <= t <= p[2])
        return y1 + (y2 - y1) * (t - x1) / (x2 - x1)

    return v


def _faster(v, t: Fraction) -> bool:
    """Whether the speed just after t exceeds the speed just before it."""
    step = Fraction(1, 1000)
    return abs(v(t + step)) > abs(v(t - step))


def _s02(q) -> str:
    formula = match(
        r"A particle moves along a line with velocity \\\(v\(t\) = (.*)\\\) for \\\(t \\ge 0\\\)\.",
        plain_text([q.stem[0]]),
    )[1]
    match(r"At what time does it turn around\?", plain_text([q.stem[-1]]))
    v = mathread.read_expr(formula)
    with mpmath.workdps(mathread.DPS):
        return _fraction(mpmath.findroot(lambda t: v(t=t), 1))


def _s03(q) -> str:
    formula = match(
        r"A ball thrown straight up is \\\(h\(t\) = (.*)\\\) meters above .*",
        plain_text([q.stem[0]]),
    )[1]
    height = int(
        match(
            r"What is its speed, .*, when it is (\d+) meters up on the way down\?",
            plain_text([q.stem[-1]]),
        )[1]
    )
    h = mathread.read_expr(formula)
    with mpmath.workdps(mathread.DPS):
        times = _roots(lambda t: h(t=t) - height, mpmath.mpf(0), mpmath.mpf(10))
        return _fraction(abs(mpmath.diff(lambda t: h(t=t), times[-1])))


def _s04(q) -> str:
    match(
        r"For how many seconds in all, .* is the particle speeding up\?", plain_text([q.stem[-1]])
    )
    v = _velocity(q)
    # midpoints of cells of a hundredth of a second
    cells = [Fraction(2 * n + 1, 200) for n in range(800)]
    return str(Fraction(sum(1 for t in cells if _faster(v, t) and v(t)), 100))


def _s07(q) -> str:
    wanted = int(
        match(
            r"Use the two times in the table nearest to \\\(t = (\d+)\\\), one on each side\. "
            r"Which is the estimate of the cart's acceleration at \\\(t = \1\\\)\?",
            plain_text([q.stem[-1]]),
        )[1]
    )
    table = q.stem[1]
    times = [int(cell) for cell in table["columns"][1:]]
    values = [int(cell) for cell in table["rows"][0][1:]]
    low = max(i for i, t in enumerate(times) if t < wanted)
    rate = Fraction(values[low + 1] - values[low], times[low + 1] - times[low])
    (only,) = [
        identifier
        for identifier, content in q.options.items()
        if plain_text(content) == rf"\({rate}\) meters per second per second"
    ]
    return only


FIG = r"FIGURE (.*)"


def _s08(q) -> str:
    said, _ = page(
        q,
        r"A particle moves along a line\. The graph shows its position \\\(x\\\), in meters, at "
        r"time \\\(t\\\) seconds\.",
        FIG,
        r"(On which interval is the speed of the particle greatest\?)",
    )
    speeds = {}
    for x1, y1, x2, y2, _left, _right in graphs(said)["x"]:
        speeds[rf"\\\({x1} < t < {x2}\\\)"] = abs((y2 - y1) / (x2 - x1))
    fastest = max(speeds, key=speeds.get)
    if list(speeds.values()).count(speeds[fastest]) != 1:
        raise ValueError("two intervals share the greatest speed")
    return option(q, fastest)


def _s09(q) -> str:
    low, high, said = page(
        q,
        r"A particle moves along a line\. The graph shows its velocity \\\(v\\\) at time \\\(t\\\) "
        r"for \\\((\d+) \\le t \\le (\d+)\\\)\.",
        FIG,
        r"At what time does the particle change direction\?",
    )
    pieces = graphs(said)["v"]
    step = Fraction(1, 1000)
    changes = []
    previous = 0
    for k in range(int(low) * 1000, int(high) * 1000 + 1):
        v = graph_value(pieces, k * step)
        if v == 0:
            continue
        sign = 1 if v > 0 else -1
        if previous and sign != previous:
            last = k
            while graph_value(pieces, (last - 1) * step) != 0:
                last -= 1
            changes.append((last - 1) * step)
        previous = sign
    (only,) = changes
    return str(only)


def _s10(q) -> str:
    said, at = page(
        q,
        r"The graph shows the velocity \\\(v\\\), in meters per second, of a sled at time "
        r"\\\(t\\\) seconds\.",
        FIG,
        r"What is the acceleration of the sled, in meters per second per second, at "
        r"\\\(t = (\d+)\\\)\?",
    )
    pieces = graphs(said)["v"]
    h = Fraction(1, 100)
    slopes = {
        (graph_value(pieces, int(at) + h) - graph_value(pieces, int(at))) / h,
        (graph_value(pieces, int(at)) - graph_value(pieces, int(at) - h)) / h,
    }
    (slope,) = slopes
    return str(slope)


def _s12(q) -> str:
    v, a, at = page(
        q,
        r"A particle moves along a line\. At \\\(t = \d+\\\) its velocity is \\\((-?\d+)\\\) and "
        r"its acceleration is \\\((-?\d+)\\\)\.",
        r"Which explains why its speed is increasing at \\\(t = (\d+)\\\)\?",
    )
    if not (int(v) < 0 and int(a) < 0):
        raise ValueError("not both negative")
    return option(q, r"The velocity and the acceleration are both negative\.")


def _s13(q) -> str:
    at, xa, va, xb, vb, asked = page(
        q,
        r"At \\\(t = (\d+)\\\), "
        r"particle \\\(A\\\) is at \\\(x = (-?\d+)\\\) with velocity (-?\d+), "
        r"and particle \\\(B\\\) is at \\\(x = (-?\d+)\\\) with velocity (-?\d+)\. Both move on "
        r"the same line, and \\\(t\\\) is in seconds\.",
        r"How is the distance between them changing at \\\(t = (\d+)\\\)\?",
    )
    if at != asked:
        raise ValueError("another time")
    h = Fraction(1, 1000)
    gap = lambda s: abs((int(xb) + int(vb) * s) - (int(xa) + int(va) * s))  # noqa: E731
    rate = (gap(h) - gap(-h)) / (2 * h)
    word = "increasing" if rate > 0 else "decreasing"
    units = "unit" if abs(rate) == 1 else "units"
    return option(q, rf"It is {word} by {abs(rate)} {units} per second\.")


def _printed_position(said: str):
    formula = match(
        r"A particle moves along the \\\(x\\\)-axis with position \\\(x\(t\) = (.*)\\\) for "
        r"\\\(t \\ge 0\\\)(?:, where \\\(k\\\) is a constant)?\.",
        said,
    )[1]
    return formula


def _s14(q) -> str:
    formula = _printed_position(plain_text([q.stem[0]]))
    match(
        r"Which describes all the times at which it is moving toward the origin\?",
        plain_text([q.stem[-1]]),
    )
    f = function_of_x(formula.replace("t", "x"))
    with mpmath.workdps(30):
        times = [mpmath.mpf(k) / 20 + mpmath.mpf("0.013") for k in range(0, 200)]
        toward = [abs(f(t + mpmath.mpf("1e-6"))) < abs(f(t)) for t in times]
    claims = {
        r"\(0 < t < 1\) and \(3 < t < 5\)": lambda t: 0 < t < 1 or 3 < t < 5,
        r"\(0 < t < 3\)": lambda t: 0 < t < 3,
        r"\(3 < t < 5\) only": lambda t: 3 < t < 5,
        r"\(1 < t < 3\) and \(t > 5\)": lambda t: 1 < t < 3 or t > 5,
    }
    (found,) = (
        name
        for name, content in q.options.items()
        if [claims[plain_text(content)](t) for t in times] == toward
    )
    return found


def _s15(q) -> str:
    formula = _printed_position(plain_text([q.stem[0]]))
    match(
        r"What is the least value of \\\(k\\\) for which the particle never moves to the left\?",
        plain_text([q.stem[-1]]),
    )
    x = mathread.read_expr(formula)
    with mpmath.workdps(40):
        slowest = min(
            mpmath.diff(lambda s: x(t=s, k=0), mpmath.mpf(n) / 100) for n in range(0, 1001)
        )
    return f"{float(mpmath.nint(-slowest * 10) / 10):g}"


CHECKS = {
    "s02": _s02,
    "s03": _s03,
    "s04": _s04,
    "s07": _s07,
    "s08": _s08,
    "s09": _s09,
    "s10": _s10,
    "s12": _s12,
    "s13": _s13,
    "s14": _s14,
    "s15": _s15,
}
