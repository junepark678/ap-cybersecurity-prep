"""Machine checks of the hand-written questions on motion in the plane.

Each check works from the printed velocity by numbers.
"""

from __future__ import annotations

import re
from collections.abc import Callable
from fractions import Fraction

import mpmath

from apcy.trainer import mathread
from apcy.trainer.templates.bc._b549_read import (
    fit,
    formula,
    near,
    one,
    options,
    said,
    texts,
    vector,
    when_asked,
)

MOVES = r"A particle moves in the xy-plane"
LEAD_AT = MOVES + r"\. Its position at time \\\(t \\ge 0\\\) is "
LEAD = r"A particle moves in the xy-plane with velocity \\\(v\(t\) = (.*)\\\)"


def _parts(tex: str) -> list:
    return [
        (lambda t, e=mathread.read_expr(part): e(t=t) if e.variables else e())
        for part in vector(tex)
    ]


def _simple(value, tolerance: str = "1e-10") -> Fraction:
    exact = Fraction(mpmath.nstr(value, 20)).limit_denominator(100)
    if not near(mpmath.mpf(exact.numerator) / exact.denominator, value, tolerance):
        raise ValueError(f"not a simple number: {value}")
    return exact


def _s01(q) -> Fraction:
    f, g = _parts(fit(LEAD + r"\.", texts(q)[0])[1])
    at = int(fit(r"What is the speed of the particle at \\\(t = (\d+)\\\)\?", texts(q)[1])[1])
    with mpmath.workdps(30):
        return _simple(mpmath.hypot(f(at), g(at)))


def _s02(q) -> str:
    """Each option time is put into both components."""
    f, g = _parts(fit(LEAD + r"\.", texts(q)[0])[1])
    right = []
    for identifier, content in options(q):
        t = mathread.read_expr(formula(content))()
        if abs(f(t)) < 1e-9 and abs(g(t)) < 1e-9:
            right.append(identifier)
    return one(right)


def _s03(q) -> Fraction:
    lead = fit(
        LEAD + r", and at \\\(t = 0\\\) it is at \\\(\\left\((-?\d+), (-?\d+)\\right\)\\\)\.",
        texts(q)[0],
    )
    at = int(fit(r"How far is it from its starting point at \\\(t = (\d+)\\\)\?", texts(q)[1])[1])
    with mpmath.workdps(30):
        moved = [mpmath.quad(h, [0, at]) for h in _parts(lead[1])]
        return _simple(mpmath.hypot(*moved))


def _s04(q) -> Fraction:
    """A polyline through many of the printed positions."""
    found = fit(
        r"A particle is at \\\(\\left\((.*), (.*)\\right\)\\\) in the xy-plane at time "
        r"\\\(t\\\)\.",
        texts(q)[0],
    )
    x, y = (mathread.read_expr(found[i]) for i in (1, 2))
    with mpmath.workdps(20):
        steps = 20000
        places = [(x(t=t), y(t=t)) for t in mpmath.linspace(0, 2 * mpmath.pi, steps + 1)]
        total = mpmath.fsum(
            mpmath.hypot(b[0] - a[0], b[1] - a[1]) for a, b in zip(places, places[1:])
        )
        return _simple(total, "1e-6")


def _s05(q) -> Fraction:
    f, g = _parts(fit(LEAD + r" for \\\(t \\ge 0\\\)\.", texts(q)[0])[1])
    with mpmath.workdps(40):
        low, high = mpmath.mpf(0), mpmath.mpf(100)
        for _ in range(160):
            left, right = low + (high - low) / 3, high - (high - low) / 3
            if mpmath.hypot(f(left), g(left)) < mpmath.hypot(f(right), g(right)):
                high = right
            else:
                low = left
        return _simple(low, "1e-8")


def _rows(q) -> list[list[mpmath.mpf]]:
    """The printed table as numbers."""
    (table,) = [b for b in q.stem if b["type"] == "table"]
    return [[mathread.read_expr(str(cell))() for cell in row] for row in table["rows"]]


def _pick(q, value) -> str:
    """The option whose one formula has this value."""
    return one(
        [i for i, content in options(q) if near(mathread.read_expr(formula(content))(), value)]
    )


def _s06(q) -> str:
    """Both graphs are rebuilt from the points that the description lists."""
    (figure,) = [b for b in q.stem if b["type"] == "figure"]
    solid, dashed = re.findall(r"graph of [xy]′\(t\) goes from (.*?)\.", figure["long_description"])

    def graph(listed: str):
        points = [
            (int(a), int(b.replace("−", "-"))) for a, b in re.findall(r"\((\d+), (−?\d+)\)", listed)
        ]

        def value(t):
            for (a, b), (c, d) in zip(points, points[1:]):
                if a <= t <= c:
                    return b + Fraction(d - b, c - a) * (t - a)
            raise ValueError("outside the graph")

        return value

    across, up = graph(solid), graph(dashed)
    right = []
    for identifier, content in options(q):
        t = Fraction(formula(content))
        if across(t) == 0 and up(t) > 0:
            right.append(identifier)
    return one(right)


def _s07(q) -> str:
    rows = _rows(q)
    if any(b[0] <= a[0] for a, b in zip(rows, rows[1:])):
        raise ValueError("the times do not rise")
    fastest = max(rows, key=lambda row: mpmath.hypot(row[1], row[2]))
    return _pick(q, fastest[0])


def _s08(q) -> Fraction:
    """The crossing is found by bisection and the velocity by numerical derivatives."""
    lead = fit(LEAD_AT + r"\\\(\\left\\langle (.*), (.*) \\right\\rangle\\\)\.", texts(q)[0])
    x, y = (mathread.read_expr(lead[i]) for i in (1, 2))
    with mpmath.workdps(40):
        times = [(mpmath.mpf(i) + 0.3) / 7 for i in range(700)]
        (crossing,) = [
            mpmath.findroot(lambda t: x(t=t), (a, b), solver="bisect")
            for a, b in zip(times, times[1:])
            if x(t=a) * x(t=b) < 0
        ]
        parts = [mathread.derivative(lambda t, e=e: e(t=t), crossing) for e in (x, y)]
        return _simple(mpmath.hypot(*parts), "1e-8")


def _s09(q) -> Fraction:
    said = texts(q)[0]
    curve = mathread.read_expr(fit(r".* the curve \\\(y = (.*?)\\\)\. .*", said)[1])
    at = int(fit(r".* when \\\(x = (-?\d+)\\\), .*", said)[1])
    across = int(fit(r".*\{dx\}\{dt\} = (-?\d+)\\\)\.", said)[1])
    with mpmath.workdps(40):
        up = mathread.derivative(lambda x: curve(x=x), mpmath.mpf(at)) * across
        return _simple(mpmath.hypot(across, up), "1e-8")


def _s11(q) -> str:
    """Every time where the two printed particles share a point, and then what is said of it."""
    found = fit(
        r".*particle A is at \\\(\\left\\langle (.*?), (.*?) \\right\\rangle\\\) and particle B "
        r"is at \\\(\\left\\langle (.*?), (.*?) \\right\\rangle\\\) in the xy-plane\.",
        texts(q)[0],
    )
    ax, ay, bx, by = (mathread.read_expr(found[i]) for i in range(1, 5))
    meetings = [t for t in range(0, 101) if ax(t=t) == bx(t=t) and ay(t=t) == by(t=t)]
    right = []
    for identifier, content in options(q):
        text = said(content)
        if text == "They never collide.":
            true = not meetings
        else:
            claim = fit(r"They collide (once|twice), at (.*)\.", text)
            times = [int(n) for n in re.findall(r"t = (\d+)", claim[2])]
            true = times == meetings and len(times) == {"once": 1, "twice": 2}[claim[1]]
        if true:
            right.append(identifier)
    return one(right)


def _s14(q) -> Fraction:
    speeds = [(row[0], mpmath.hypot(row[1], row[2])) for row in _rows(q)]
    total = sum((b - a) * (u + v) / 2 for (a, u), (b, v) in zip(speeds, speeds[1:]))
    return _simple(total)


def _s15(q) -> Fraction:
    """The highest point is searched for among the positions, each found by quadrature."""
    lead = fit(
        LEAD + r" for \\\(t \\ge 0\\\), and at \\\(t = 0\\\) it is at "
        r"\\\(\\left\((-?\d+), (-?\d+)\\right\)\\\)\.",
        texts(q)[0],
    )
    across, up = _parts(lead[1])
    start = int(lead[2])
    with mpmath.workdps(30):
        low, high = mpmath.mpf(0), mpmath.mpf(20)
        for _ in range(90):
            left, right = low + (high - low) / 3, high - (high - low) / 3
            if mpmath.quad(up, [0, left]) < mpmath.quad(up, [0, right]):
                low = left
            else:
                high = right
        place = start + mpmath.quad(across, [0, low])
        return _simple(place, "1e-8")


def _with_alt(alt: str, check: Callable) -> Callable:
    """``check``, refused when the figure says another thing to a screen reader."""

    def read(q):
        if [block["alt"] for block in q.stem if block["type"] == "figure"] != [alt]:
            raise ValueError("another figure")
        return check(q)

    return read


CHECKS = {
    "s01": when_asked(
        [LEAD + r"\.", r"What is the speed of the particle at \\\(t = \d+\\\)\?"], _s01
    ),
    "s02": when_asked([LEAD + r"\.", r"At which of these times is the particle at rest\?"], _s02),
    "s03": when_asked(
        [
            LEAD + r", and at \\\(t = 0\\\) it is at \\\(\\left\(-?\d+, -?\d+\\right\)\\\)\.",
            r"How far is it from its starting point at \\\(t = \d+\\\)\?",
        ],
        _s03,
    ),
    "s04": when_asked(
        [
            r"A particle is at \\\(\\left\(.*, .*\\right\)\\\) in the xy-plane at time "
            r"\\\(t\\\)\.",
            r"What is the total distance it travels for \\\(0 \\le t \\le 2\\pi\\\)\?",
        ],
        _s04,
    ),
    "s05": when_asked(
        [LEAD + r" for \\\(t \\ge 0\\\)\.", r"At what time is its speed least\?"], _s05
    ),
    "s06": when_asked(
        [
            MOVES + r"\. The graphs show the components \\\(x'\(t\)\\\) and \\\(y'\(t\)\\\) of "
            r"its velocity\.",
            r"Graphs of x′\(t\), solid, and y′\(t\), dashed, .*",
            r"At which of these times is the particle moving straight up, parallel to the "
            r"positive y-axis\?",
        ],
        _s06,
    ),
    "s07": when_asked(
        [
            MOVES + r"\. The table gives the components of its velocity at four times\.",
            r".*",
            r"At which time in the table is the speed of the particle greatest\?",
        ],
        _s07,
    ),
    "s08": when_asked(
        [LEAD_AT + r".*", r"What is its speed at the instant it crosses the y-axis\?"], _s08
    ),
    "s09": when_asked(
        [
            r"A particle moves along the curve \\\(y = [^=]*\\\)\. At the instant when "
            r"\\\(x = -?\d+\\\), \\\(\\dfrac\{dx\}\{dt\} = -?\d+\\\)\.",
            r"What is the speed of the particle at that instant\?",
        ],
        _s09,
    ),
    "s11": when_asked(
        [
            r"At time \\\(t \\ge 0\\\), particle A is at .* in the xy-plane\.",
            r"Which statement about the two particles is true\?",
        ],
        _s11,
    ),
    "s14": when_asked(
        [
            MOVES + r"\. The table gives the components of its velocity at three times\.",
            r".*",
            r"Using a trapezoidal sum with the two intervals in the table, what is the estimate "
            r"of the total distance traveled for \\\(0 \\le t \\le 4\\\)\?",
        ],
        _s14,
    ),
    "s15": when_asked(
        [
            LEAD + r" for .*, and at \\\(t = 0\\\) it is at .*",
            r"What is its x-coordinate when it is at its highest point\?",
        ],
        _s15,
    ),
}
CHECKS["s06"] = _with_alt(
    "Graphs of x′(t), solid, and y′(t), dashed, for t from 0 to 6, each made of straight segments.",
    CHECKS["s06"],
)
