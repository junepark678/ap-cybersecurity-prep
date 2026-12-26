r"""Variants for Calculus BC, ``bc-u5-graph-connections``.

Every form gives f' as the corner points of its graph. Easy, one fact read from the table: on
which interval f rises or falls throughout; the value of f'' at a point. Medium, two things read
at once: which of four values of x has f rising or falling with a graph bending a given way; all
the intervals for one of the four pairs of direction and bend; how many points of inflection lie
where f increases or decreases. Hard: the same for g(x) = f(x) - px, whose derivative is the
table moved down by p.

The four options of an interval question are the sets for the four pairs, and each pair is asked
equally often, so the options alone do not tell which was asked.

``draw`` picks the values at the corners. ``solve`` reads the printed table, takes f' and f'' from
the segment over each of many points, and accepts an option only where it is exactly the set of
points that answer the question.
"""

from __future__ import annotations

import functools
import itertools
import re
from fractions import Fraction
from random import Random

import mpmath
import yaml

from apcy import bc_calc_expr as expr
from apcy.trainer.template import Draft, Printed, Reject, Template, paragraph, plain_text
from apcy.trainer.templates.bc._shared import decimal, drawn, match, unprinted
from apcy.trainer.templates.bc._u5_u8 import CONTENT, asked, crossings, drawn_curve
from apcy.trainer.templates.bc._u5_u8_draw import CORNERS, TABLE, four, number, table_stem, union
from apcy.trainer.templates.bc._u5_u8_read import corner_table, exactly, grid, sign_changes

SKILL = "bc-u5-graph-connections"
AUTHOR = "sonnet-5.6"  # of the templates; a blind solver is another line

GRAPH = "slope-not-height"
SIGN = "second-sign"

MIDDLES = (1, 3, 5, 7)
PAIRS = ((1, 1), (1, -1), (-1, 1), (-1, -1))  # the sign of f' and of f''
MOVES = {1: "increasing", -1: "decreasing"}
BENDS = {1: "up", -1: "down"}
AT_WHICH = r"At which of these values of \(x\) is \(f\) {} and the graph of \(f\) concave {}?"
SECOND_AT = r"What is the value of \(f''({})\)?"
THROUGHOUT = r"On which of these intervals is \(f\) {} throughout?"
ON = r"Which gives all the intervals on which \({}\) is {} and the graph of \({}\) is concave {}?"
COUNT = r"How many points of inflection does the graph of \(f\) have at which \(f\) is {}?"
SHIFTED = r"Let \(g(x) = f(x) {}\)."
EXTREMUM = r"At what value of \(x\) in \((0, 8)\) does \(g\) have a relative {}?"


def _sign(value) -> int:
    return (value > 0) - (value < 0)


def _values(rng: Random) -> list:
    return [rng.choice((-3, -2, -1, 0, 1, 2, 3)) for _ in CORNERS]


# -- easy -------------------------------------------------------------------


def _g_rises(rng: Random) -> Draft:
    values = _values(rng)
    wanted = rng.choice((1, -1))
    signed = [(wanted * a, wanted * b) for a, b in zip(values, values[1:])]
    holds = [min(a, b) >= 0 and max(a, b) > 0 for a, b in signed]
    if sum(holds) != 1:
        raise Reject("not one such interval")
    key = holds.index(True)
    others = [i for i in range(len(signed)) if i != key]
    # one wrong interval where f' moves the asked way (read as f), one where f' changes sign
    if not any(signed[i][1] > signed[i][0] for i in others):
        raise Reject("nothing for a reading of the slope")
    if not any(min(signed[i]) < 0 < max(signed[i]) for i in others):
        raise Reject("nothing for a reading of one end")
    sign = "positive" if wanted > 0 else "negative"
    way = "rises" if wanted > 0 else "falls"

    def told(i: int) -> tuple:
        a, b = values[i], values[i + 1]
        head = rf"Here \(f'\) goes from \({a}\) to \({b}\)"
        if i == key:
            return f"{head}, so it is {sign} between the ends.", None
        if signed[i][1] > signed[i][0]:
            return f"{head}. That \\(f'\\) {way} does not make it {sign} throughout.", GRAPH
        return f"{head}, so it is not {sign} throughout.", None

    order = [key, *others]
    rows = [(rf"\(({CORNERS[i]}, {CORNERS[i + 1]})\)", *told(i)) for i in order]
    return four(
        table_stem(values, THROUGHOUT.format(MOVES[wanted])),
        rows,
        [
            rf"\(f\) is {MOVES[wanted]} where \(f'\) is {sign}. Between \({CORNERS[key]}\) "
            rf"and \({CORNERS[key + 1]}\) the values of \(f'\) stay {sign}."
        ],
        identity=f"rises {values} {wanted}",
    )


def _g_second(rng: Random) -> Draft:
    values = _values(rng)
    x = rng.choice(MIDDLES)
    i = (x - 1) // 2
    before, after = values[i], values[i + 1]
    key = Fraction(after - before, 2)
    if not key:
        raise Reject("a level segment")
    slips = [
        (
            after - before,
            r"This is the change in \(f'\). Divide it by the change in \(x\).",
            None,
        ),
        (
            Fraction(before + after, 2),
            rf"This is \(f'({x})\), the height of the graph. \(f''({x})\) is its slope.",
            GRAPH,
        ),
        (-key, r"The sign is wrong: take the change from left to right.", None),
        (Fraction(2, after - before), r"This is run over rise.", None),
    ]
    return number(
        table_stem(values, SECOND_AT.format(x)),
        key,
        slips,
        [
            rf"\(f''({x})\) is the slope of the segment of \(f'\) over \(x = {x}\): "
            rf"\(\frac{{{after} - ({before})}}{{2}} = {decimal(key)}\)."
        ],
        identity=f"second {before} {after} {x}",
    )


# -- medium -----------------------------------------------------------------


@functools.cache
def _point_rows() -> dict:
    """The corner values whose four segments show the four pairs at their middles, by the order
    of the pairs."""
    found = {}
    for values in itertools.product(range(-3, 4), repeat=len(CORNERS)):
        pairs = tuple((_sign(a + b), _sign(b - a)) for a, b in zip(values, values[1:]))
        if len(set(pairs)) == 4 and all(pair in PAIRS for pair in pairs):
            found.setdefault(pairs, []).append(values)
    return found


def _g_point(rng: Random) -> Draft:
    rows = _point_rows()
    order = rng.choice(sorted(rows))
    values = list(rng.choice(rows[order]))
    asked = rng.choice(PAIRS)
    key = MIDDLES[order.index(asked)]

    def told(x: int) -> str:
        moves, bends = order[MIDDLES.index(x)]
        return (
            rf"At \(x = {x}\), \(f'\) is {'positive' if moves > 0 else 'negative'} and "
            rf"{'rising' if bends > 0 else 'falling'}, so \(f\) is {MOVES[moves]} with a graph "
            rf"that is concave {BENDS[bends]}."
        )

    shown = [(key, None)]
    for x, pair in zip(MIDDLES, order):
        if x != key:
            shown.append((x, SIGN if pair[0] == asked[0] else GRAPH))
    rows_ = [(rf"\(x = {x}\)", told(x), trap) for x, trap in shown]
    return four(
        table_stem(values, AT_WHICH.format(MOVES[asked[0]], BENDS[asked[1]])),
        rows_,
        [
            rf"\(f\) is {MOVES[asked[0]]} where \(f'\) is "
            rf"{'positive' if asked[0] > 0 else 'negative'}, and its graph is concave "
            rf"{BENDS[asked[1]]} where \(f'\) {'rises' if asked[1] > 0 else 'falls'}. Both hold "
            rf"at \(x = {key}\)."
        ],
        identity=f"point {values} {asked}",
    )


def _pieces(values: list) -> list:
    """(left, right, sign of f', sign of its slope) of the stretches, joined where neighbors
    agree."""
    cut = []
    for (x0, v0), (x1, v1) in zip(zip(CORNERS, values), zip(CORNERS[1:], values[1:])):
        slope = _sign(v1 - v0)
        if not slope:
            raise Reject("a level piece")
        ends = [(Fraction(x0), v0), (Fraction(x1), v1)]
        if v0 * v1 < 0:
            where = x0 + Fraction(2 * v0, v0 - v1)
            if (2 * where).denominator != 1:
                raise Reject("a crossing that is hard to read")
            ends.insert(1, (where, 0))
        for (a, u), (b, w) in zip(ends, ends[1:]):
            cut.append((a, b, _sign(u + w), slope))
    joined = [cut[0]]
    for a, b, moves, bends in cut[1:]:
        last = joined[-1]
        if (moves, bends) == last[2:]:
            joined[-1] = (last[0], b, moves, bends)
        else:
            joined.append((a, b, moves, bends))
    return joined


def _printed_end(value: Fraction) -> str:
    return decimal(value)


def _sets(values: list, pairs: tuple = PAIRS) -> dict:
    """The option text of each pair's set; every pair named needs one or two intervals."""
    found = {pair: [] for pair in PAIRS}
    for a, b, moves, bends in _pieces(values):
        found[moves, bends].append((_printed_end(a), _printed_end(b)))
    if not all(1 <= len(found[pair]) <= 2 for pair in pairs):
        raise Reject("a pair with no interval, or too many")
    return {pair: union(*found[pair]) for pair in pairs}


def _told(name: str, pair: tuple) -> str:
    return (
        rf"Here \({name}'\) is {'positive' if pair[0] > 0 else 'negative'} and "
        rf"{'rising' if pair[1] > 0 else 'falling'}: \({name}\) is {MOVES[pair[0]]} and its "
        rf"graph is concave {BENDS[pair[1]]}."
    )


def _why(name: str, pair: tuple) -> str:
    return (
        rf"\({name}\) is {MOVES[pair[0]]} where \({name}'\) is "
        rf"{'positive' if pair[0] > 0 else 'negative'}, and its graph is concave "
        rf"{BENDS[pair[1]]} where \({name}'\) {'rises' if pair[1] > 0 else 'falls'}."
    )


def _times(p: int) -> str:
    return "x" if p == 1 else f"{p}x"


def _g_intervals(rng: Random) -> Draft:
    values = _values(rng)
    sets = _sets(values)
    asked = rng.choice(PAIRS)
    order = [asked, *(pair for pair in PAIRS if pair != asked)]
    rows = [
        (
            sets[pair],
            _told("f", pair),
            None if pair == asked else SIGN if pair[0] == asked[0] else GRAPH,
        )
        for pair in order
    ]
    return four(
        table_stem(values, ON.format("f", MOVES[asked[0]], "f", BENDS[asked[1]])),
        rows,
        [_why("f", asked)],
        identity=f"intervals {values} {asked}",
    )


def _g_count(rng: Random) -> Draft:
    values = _values(rng)
    steps = [b - a for a, b in zip(values, values[1:])]
    if not all(steps):
        raise Reject("a level piece")
    turns = [
        (CORNERS[i], _sign(values[i]))
        for i in range(1, len(steps))
        if (steps[i - 1] > 0) != (steps[i] > 0)
    ]
    if any(not sign for _, sign in turns):
        raise Reject("a turn on the axis")
    wanted = rng.choice((1, -1))
    here = [x for x, sign in turns if sign == wanted]
    key = len(here)
    if key != rng.choice((0, 1, 2, 2)):
        raise Reject("keeps the counts even")
    crossings = sum(
        a * b < 0 for a, b in zip([v for v in values if v], [v for v in values if v][1:])
    )
    slips = [
        (
            len(turns),
            rf"This counts every point of inflection, also those where \(f\) is "
            rf"{MOVES[-wanted]}.",
            None,
        ),
        (
            len(turns) - key,
            rf"These are the points of inflection where \(f\) is {MOVES[-wanted]}.",
            GRAPH,
        ),
        (crossings, r"These are the sign changes of \(f'\), which give extrema of \(f\).", GRAPH),
        (key + 1, r"An end of the interval is not a point of inflection.", None),
    ]
    listed = " and ".join(rf"\(x = {x}\)" for x in here)
    return number(
        table_stem(values, COUNT.format(MOVES[wanted])),
        key,
        slips,
        [
            rf"Points of inflection are where \(f'\) turns. \(f\) is {MOVES[wanted]} where "
            rf"\(f'\) is {'positive' if wanted > 0 else 'negative'}.",
            r"\(f'\) turns at "
            + ", ".join(rf"\(x = {x}\) (\(f' = {values[x // 2]}\))" for x, _ in turns)
            + ". "
            + (f"Count {listed}." if here else "None of these counts."),
        ],
        identity=f"count {values} {wanted}",
    )


# -- hard -------------------------------------------------------------------


def _g_shifted_intervals(rng: Random) -> Draft:
    """The four sets are the two steps crossed: the table moved or not, and the direction asked
    or the other one. The bend, which the move leaves alone, is the one asked in all four."""
    values = _values(rng)
    shift = rng.choice((1, -1, 2, -2))
    moved = [v - shift for v in values]
    asked = rng.choice(PAIRS)
    other = (-asked[0], asked[1])
    size = abs(shift)
    sign = "-" if shift > 0 else "+"
    step = f"subtract \\({size}\\) from" if shift > 0 else f"add \\({size}\\) to"
    unmoved = (
        rf"This reads the table for \(f\). \(g'(x) = f'(x) {sign} {size}\), so {step} each "
        r"value first."
    )
    shifted, own = _sets(moved, (asked, other)), _sets(values, (asked, other))
    rows = [
        (shifted[asked], _told("g", asked), None),
        (shifted[other], r"Here \(g'\) has the other sign, so \(g\) goes the other way.", GRAPH),
        (own[asked], unmoved, None),
        (
            own[other],
            rf"This is where \(f\) is {MOVES[other[0]]}. Both steps are off: move the "
            rf"values first, then look for where \(g'\) is "
            rf"{'positive' if asked[0] > 0 else 'negative'}.",
            GRAPH,
        ),
    ]
    stem = table_stem(values, ON.format("g", MOVES[asked[0]], "g", BENDS[asked[1]]))
    stem.insert(-1, SHIFTED.format(f"- {_times(shift)}" if shift > 0 else f"+ {_times(-shift)}"))
    return four(
        stem,
        rows,
        [
            rf"\(g'(x) = f'(x) {sign} {size}\): {'lower' if shift > 0 else 'raise'} the values "
            rf"of the table by {size}.",
            _why("g", asked),
        ],
        identity=f"shifted {values} {asked} {shift}",
    )


def _g_shifted_extremum(rng: Random) -> Draft:
    values = _values(rng)
    shift = rng.choice((1, -1, 2, -2))
    moved = [v - shift for v in values]
    kind = rng.choice((1, -1))  # 1 asks for the maximum
    found, own = [], []
    for heights, into in ((moved, found), (values, own)):
        before = None
        for (x0, v0), (x1, v1) in zip(zip(CORNERS, heights), zip(CORNERS[1:], heights[1:])):
            if not v0 and not v1:
                raise Reject("a stretch at zero")
        for i, (x, v) in enumerate(zip(CORNERS, heights)):
            if not v:
                continue
            if before is not None and (before > 0) != (v > 0):
                last = heights[i - 1]
                where = x - 2 if not last else x - 2 + Fraction(2 * last, last - v)
                into.append((Fraction(where), 1 if v > 0 else -1))
            before = v
    asked = [x for x, way in found if way == -kind]
    if len(asked) != 1:
        raise Reject("not one such extremum")
    (key,) = asked
    if (2 * key).denominator != 1:
        raise Reject("a place that is hard to read")
    word = "maximum" if kind > 0 else "minimum"
    slips = [
        (
            x,
            rf"This is a relative {word} of \(f\). \(g'\) is zero where \(f'(x) = {shift}\).",
            GRAPH,
        )
        for x, way in own
        if way == -kind and x != key
    ]
    slips += [
        (x, r"\(g'\) changes sign the other way there.", SIGN) for x, way in found if way == kind
    ]
    slips += [
        (x, rf"Here \(f'(x) = {-shift}\). The sign of the added term was turned.", None)
        for x, v in zip(CORNERS, values)
        if v == -shift and 0 < x < 8
    ]
    turned = [x for x, v in zip(CORNERS, values) if 0 < x < 8 and v == max(values)]
    slips += [
        (x, r"This is where \(f'\) is greatest, which is not where \(g\) turns.", GRAPH)
        for x in turned
    ]
    way = "positive to negative" if kind > 0 else "negative to positive"
    term = f"- {_times(shift)}" if shift > 0 else f"+ {_times(-shift)}"
    stem = table_stem(values, EXTREMUM.format(word))
    stem.insert(-1, SHIFTED.format(term))
    return number(
        stem,
        key,
        slips,
        [
            rf"\(g'(x) = f'(x) {'-' if shift > 0 else '+'} {abs(shift)}\), so \(g'\) is zero "
            rf"where \(f'(x) = {shift}\).",
            rf"\(g'\) goes from {way} only at \(x = {decimal(key)}\).",
        ],
        identity=f"shifted extremum {values} {shift} {kind}",
    )


_T1 = {
    "easy": (_g_rises, _g_second),
    "medium": (_g_point, _g_intervals, _g_count),
    "hard": (_g_shifted_intervals, _g_shifted_intervals, _g_shifted_extremum),
}


def draw(rng: Random, level: str) -> Draft:
    # the key of these is a place or a count read from what is printed
    read = (_g_count, _g_shifted_extremum)
    forms = [f if f in read else unprinted(f) for f in _T1[level]]
    return drawn(forms, rng, level)


# -- solving ------------------------------------------------------------------


def _read(q: Printed, shift: int = 0):
    """f' minus ``shift`` and f'' as functions of x, from the printed table."""
    match(re.escape(plain_text([paragraph(TABLE)])), plain_text(q.stem[:1]))
    points = corner_table(q)

    def segments(x):
        """(x0, f'(x0), slope) of the one segment over x, or of both at a corner."""
        found = [
            (x0, v0, mpmath.mpf(v1 - v0) / (x1 - x0))
            for (x0, v0), (x1, v1) in zip(points, points[1:])
            if x0 <= x <= x1
        ]
        if not found:
            raise ValueError("outside the table")
        return found

    def first(x):
        x0, v0, slope = segments(x)[0]
        return v0 + slope * (x - x0) - shift

    def second(x):
        """The slope of f'. At a corner there is none, but a sign both sides share still tells
        the concavity; 0 where they do not share one."""
        slopes = {slope for _, _, slope in segments(x)}
        if len(slopes) == 1:
            return slopes.pop()
        if all(s > 0 for s in slopes) or all(s < 0 for s in slopes):
            return min(slopes, key=abs)
        return 0

    def exact(x):
        if len({slope for _, _, slope in segments(x)}) > 1:
            raise ValueError("f'' does not exist at a corner")
        return segments(x)[0][2]

    second.exact = exact
    return first, second


def _shift(q: Printed) -> int:
    """p of g(x) = f(x) - px, or 0 where the question is about f."""
    text = plain_text([q.stem[-2]])
    found = re.fullmatch(r"Let \\\(g\(x\) = f\(x\) ([+-]) (\d?)x\\\)\.", text)
    if not found:
        return 0
    size = int(found[2] or 1)
    return size if found[1] == "-" else -size


def _is(value, word: str) -> bool:
    return value > 0 if word in ("increasing", "up") else value < 0


def solve(q: Printed):
    last = plain_text([q.stem[-1]])
    if found := re.fullmatch(
        r"At which of these values of \\\(x\\\) is \\\(f\\\) (increasing|decreasing) and the "
        r"graph of \\\(f\\\) concave (up|down)\?",
        last,
    ):
        first, second = _read(q)
        chosen = []
        for identifier, content in q.options:
            x = int(match(r"\\\(x = (\d)\\\)", plain_text(content))[1])
            if _is(first(x), found[1]) and _is(second(x), found[2]):
                chosen.append(identifier)
        return chosen
    if found := re.fullmatch(
        r"On which of these intervals is \\\(f\\\) (increasing|decreasing) throughout\?", last
    ):
        first, _ = _read(q)
        chosen = []
        for identifier, content in q.options:
            a, b = match(r"\\\(\((\d), (\d)\)\\\)", plain_text(content)).groups()
            if all(_is(first(x), found[1]) for x in grid(int(a), int(b), 40)):
                chosen.append(identifier)
        return chosen
    if found := re.fullmatch(r"What is the value of \\\(f''\((\d)\)\\\)\?", last):
        _, second = _read(q)
        return mpmath.mpf(second.exact(int(found[1])))
    if found := re.fullmatch(
        r"Which gives all the intervals on which \\\((f|g)\\\) is (increasing|decreasing) and "
        r"the graph of \\\(\1\\\) is concave (up|down)\?",
        last,
    ):
        shift = _shift(q) if found[1] == "g" else 0
        if (found[1] == "g") != bool(shift):
            raise ValueError("g is not defined as expected")
        first, second = _read(q, shift)
        return exactly(
            q.options,
            lambda x: _is(first(x), found[2]) and _is(second(x), found[3]),
            grid(0, 8, 320),
        )
    if found := re.fullmatch(
        r"How many points of inflection does the graph of \\\(f\\\) have at which \\\(f\\\) is "
        r"(increasing|decreasing)\?",
        last,
    ):
        first, second = _read(q)
        return sum(_is(first(x), found[1]) for x, _ in sign_changes(second, grid(0, 8, 160)))
    found = match(
        r"At what value of \\\(x\\\) in \\\(\(0, 8\)\\\) does \\\(g\\\) have a relative "
        r"(maximum|minimum)\?",
        last,
    )
    shift = _shift(q)
    if not shift:
        raise ValueError("g is not defined as expected")
    first, _ = _read(q, shift)
    want = -1 if found[1] == "maximum" else 1
    (x,) = [x for x, way in sign_changes(first, grid(0, 8, 320)) if way == want]
    return mpmath.mpf(round(x * 2)) / 2


TEMPLATES = [
    Template(
        "t1",
        1,
        ("easy", "medium", "hard"),
        draw,
        solve,
        est_seconds={"easy": 60, "medium": 90, "hard": 120},
        author=AUTHOR,
        count={"easy": 10, "medium": 15, "hard": 12},
    ),
]


# -- machine checks of the hand-written questions ------------------------------

_SHOWN = (
    r"The graph of \(f'\), the derivative of a function \(f\), is shown for \(-3 \le x \le 6\)."
)


def _falling_above(q, floor) -> str:
    """The option that holds exactly where the drawn f' is above ``floor`` and falling."""
    points = drawn_curve(SKILL, q)

    def holds(x):
        for (x0, y0), (x1, y1) in zip(points, points[1:]):
            if x0 <= x <= x1:
                return y0 + (y1 - y0) * (x - x0) / (x1 - x0) > floor and y1 < y0
        raise ValueError("outside the drawing")

    (only,) = exactly(q.options.items(), holds, grid(-3, 6, 360))
    return only


def _s04(q, found) -> str:
    return _falling_above(q, 0)


def _s09(q, found) -> str:
    return _falling_above(q, -1)


def _s10(q, found) -> int:
    return sum(way == -1 for _, way in crossings(drawn_curve(SKILL, q), 1))


def _s19(q, found) -> int:
    return len(crossings(drawn_curve(SKILL, q), -1.5))


def _graphs(name: str) -> dict:
    path = CONTENT / SKILL / "figures" / f"{name}.yaml"
    spec = yaml.safe_load(path.read_text())
    return {letter: expr.compile_expr(text, ("x",)) for letter, text in spec["graphs"].items()}


def _letter(q, letter: str) -> str:
    (identifier,) = [
        i for i, content in q.options.items() if plain_text(content) == f"Graph {letter}"
    ]
    return identifier


def _s22(q, found) -> str:
    if any(found[i] != "0" for i in (1, 2, 3, 5, 8, 9)):
        raise ValueError("the signs are compared with 0")
    if not found[4] == found[6] == found[7] == found[10]:
        raise ValueError("one corner only")
    corner, limit = float(found[7]), float(found[11])
    step = 1e-4
    broken = {}
    for letter, f in _graphs("corner-four").items():
        slope = lambda x: (f(x + step) - f(x - step)) / (2 * step)  # noqa: E731
        bend = lambda x: f(x + step) - 2 * f(x) + f(x - step)  # noqa: E731
        probes = [0.05 + 0.1 * i for i in range(60) if abs(0.05 + 0.1 * i - corner) > 0.02]
        misses = [
            any((slope(x) > 0) != (x < corner) for x in probes),
            abs((f(corner + step) - f(corner)) / step - (f(corner) - f(corner - step)) / step)
            < 0.1,
            any(bend(x) <= 0 for x in probes),
            abs(f(40.0) - limit) > 0.01,
        ]
        broken[letter] = sum(misses)
    if any(count > 2 for count in broken.values()):
        raise ValueError(f"a wrong graph breaks too much: {broken}")
    (letter,) = [letter for letter, count in broken.items() if count == 0]
    return _letter(q, letter)


def _s24(q, found) -> str:
    spec = yaml.safe_load((CONTENT / SKILL / "figures" / "positive-slope.yaml").read_text())
    drawn = expr.compile_expr(spec["curves"][0]["expr"], ("x",))
    low, high, top, bottom = (float(found[i]) for i in (1, 2, 3, 4))
    xs = [low + 0.01 * i for i in range(int(round((high - low) * 100)) + 1)]
    heights = [drawn(x) for x in xs]
    if min(heights) <= 0:
        raise ValueError("the derivative does not stay above the axis")
    turns = [
        (round(x, 2), now > before)
        for x, before, now, after in zip(xs[1:], heights, heights[1:], heights[2:])
        if (now - before) * (after - now) <= 0 and now != before
    ]
    if turns != [(top, True), (bottom, False)]:
        raise ValueError(f"other high and low points: {turns}")
    step = 1e-4
    off = {}
    for letter, f in _graphs("bend-choices").items():
        off[letter] = max(abs((f(x + step) - f(x - step)) / (2 * step) - drawn(x)) for x in xs)
    (letter,) = [letter for letter, worst in off.items() if worst < 0.05]
    return _letter(q, letter)


CHECKS = {
    "s04": asked(
        r"A function \(f\) has the derivative \(f'\) drawn here on the interval \([-3, 6]\).",
        r"Which choice gives every interval on which \(f\) increases while its graph is concave "
        r"down?",
        check=_s04,
    ),
    "s09": asked(
        r"The graph shown is of \(f'\) on \([-3, 6]\), and a second function is "
        r"\(h(x) = f(x) + x\).",
        r"Which gives all the intervals on which \(h\) is increasing and its graph is concave "
        r"down?",
        check=_s09,
    ),
    "s10": asked(
        _SHOWN,
        r"At how many values of \(x\) in \((-3, 6)\) is the tangent line to the graph of \(f\) "
        r"parallel to \(y = x\) while the graph of \(f\) is concave down?",
        check=_s10,
    ),
    "s19": asked(
        _SHOWN,
        r"Let \(h(x) = f(x) + \frac{3x}{2}\). At how many values of \(x\) in \((-3, 6)\) does "
        r"\(h\) have a relative extremum?",
        check=_s19,
    ),
    "s22": asked(
        r"The function \(f\) is continuous for \(x \ge §\), \(f'(x) > §\) on \((§, §)\), "
        r"\(f'(x) < §\) for \(x > §\), and \(f'(§)\) does not exist.",
        r"Also \(f''(x) > §\) for every \(x > §\) except \(x = §\), and \(f(x)\) tends to § "
        r"as \(x \to \infty\).",
        r"Which graph could be the graph of \(f\)?",
        check=_s22,
    ),
    "s24": asked(
        r"The graph of \(f'\), the derivative of \(f\), is shown for \(§ \le x \le §\). It stays "
        r"above the \(x\)-axis, with a high point at \(x = §\) and a low point at \(x = §\).",
        r"Which graph could be the graph of \(f\)?",
        check=_s24,
    ),
}
