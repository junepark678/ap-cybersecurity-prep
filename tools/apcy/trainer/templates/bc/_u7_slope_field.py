r"""Machine checks of the slope-field questions, which are all written by hand.

A question with a figure is judged from the drawing: each segment's point and angle are read out
of the SVG and compared with every option. The rest are solved from the printed equation by
stepping along it or by putting points into it. The engine skips a name that starts with ``_``.
"""

from __future__ import annotations

import hashlib
import math
import re
from collections.abc import Callable
from pathlib import Path

import mpmath

from apcy.trainer import mathread
from apcy.trainer.template import formulas, plain_text
from apcy.trainer.templates.bc._u6 import when_asked

SKILL = "bc-u7-slope-field"

_CONTENT = Path(__file__).resolve().parents[5] / "trainer" / "content" / "bc" / SKILL
_X_TICK = re.compile(r'<text x="([\d.]+)" y="[\d.]+">(−?\d+)</text>')
_Y_TICK = re.compile(r'<text x="[\d.]+" y="([\d.]+)" text-anchor="end">(−?\d+)</text>')
_SEGMENT = re.compile(r'<line class="seg" x1="([\d.]+)" y1="([\d.]+)" x2="([\d.]+)" y2="([\d.]+)"')
_DE = r"\frac{dy}{dx} = "


def _number(text: str) -> float:
    return float(text.replace("−", "-"))


def _scale(ticks: list) -> Callable:
    """Pixels to values, from the first and the last tick label."""
    (at_a, a), (at_b, b) = ticks[0], ticks[-1]
    a, b = _number(a), _number(b)
    return lambda pixel: a + (b - a) * (pixel - float(at_a)) / (float(at_b) - float(at_a))


def _angle(slope) -> float:
    return math.degrees(math.atan(float(slope)))


def _field(block: dict) -> dict:
    """The drawn segments as {(x, y): angle in degrees}, checked against the description."""
    raw = (_CONTENT / block["src"]).read_bytes()
    if hashlib.sha256(raw).hexdigest() != block["sha256"]:
        raise ValueError("the figure is not the one printed")
    svg = raw.decode()
    across = _scale(_X_TICK.findall(svg))
    # A y label sits 4 pixels under its grid line.
    up = _scale([(float(at) - 4, text) for at, text in _Y_TICK.findall(svg)])
    drawn = {}
    for found in _SEGMENT.finditer(svg):
        x1, y1, x2, y2 = map(float, found.groups())
        x, y = across((x1 + x2) / 2), up((y1 + y2) / 2)
        point = (round(x), round(y))
        if abs(x - point[0]) > 0.02 or abs(y - point[1]) > 0.02 or point in drawn:
            raise ValueError("a segment off the lattice or drawn twice")
        rise, run = up(y2) - up(y1), across(x2) - across(x1)
        drawn[point] = _angle(rise / run)
    described = {}
    for y, row in re.findall(r"at y = (−?\d+): ([^;]*?)(?=;|\.$)", block["long_description"]):
        for x, slope in zip(range(-3, 4), row.split(", ")):
            if slope != "none":
                top, _, bottom = slope.replace("−", "-").partition("/")
                described[x, int(_number(y))] = _angle(int(top) / int(bottom or 1))
    if set(described) != set(drawn):
        raise ValueError("the description and the drawing have different segments")
    if any(abs(described[point] - angle) > 1.5 for point, angle in drawn.items()):
        raise ValueError("the description and the drawing differ")
    return drawn


def _function(tex: str) -> Callable:
    """A printed formula in x, y or both as f(x, y)."""
    expr = mathread.read_expr(tex)

    def f(x, y=0):
        values = {"x": x, "y": y}
        return expr(**{name: values[name] for name in expr.variables})

    return f


def _equation(tex: str) -> Callable:
    """The right side of a printed ``dy/dx = ...``."""
    if not tex.startswith(_DE):
        raise ValueError(f"not an equation this knows: {tex!r}")
    return _function(tex.removeprefix(_DE))


def _stem_equation(q) -> Callable:
    found = [tex for block in q.stem for tex in formulas([block]) if tex.startswith(_DE)]
    (tex,) = found
    return _equation(tex.split(", where")[0])


def _tex(content: list) -> str:
    (block,) = content
    return block["tex"]


def _one(names: list) -> str:
    (name,) = names
    return name


def _off(f: Callable, drawn: dict) -> dict:
    """How far, in degrees, an equation is from the drawing at each point."""
    off = {}
    for (x, y), angle in drawn.items():
        try:
            off[x, y] = abs(_angle(f(x, y)) - angle)
        except (ZeroDivisionError, mathread.ReadError):
            off[x, y] = 180.0
    return off


def _matches(f: Callable, drawn: dict) -> bool:
    return max(_off(f, drawn).values()) < 2


def _which(q) -> str:
    """The equation the drawing fits; every other one must be plainly wrong near the middle."""
    drawn = _field(q.stem[0])
    right = []
    for name, content in q.options.items():
        off = _off(_equation(_tex(content)), drawn)
        if max(off.values()) < 2:
            right.append(name)
            continue
        plain = [point for point, degrees in off.items() if degrees > 20]
        if len(plain) < 3 or not any(abs(x) <= 1 and abs(y) <= 1 for x, y in plain):
            raise ValueError(f"the drawing hardly tells option {name} from the key")
    return _one(right)


def _drawn_and_printed(q) -> Callable:
    """The equation a stem states beside its figure, once the figure is seen to fit it."""
    f = _stem_equation(q)
    if not _matches(f, _field(q.stem[0])):
        raise ValueError("the figure is not of the printed equation")
    return f


def _step(f: Callable, x, y, h):
    """One Runge-Kutta step of the equation."""
    a = f(x, y)
    b = f(x + h / 2, y + h * a / 2)
    c = f(x + h / 2, y + h * b / 2)
    d = f(x + h, y + h * c)
    return y + h * (a + 2 * b + 2 * c + d) / 6


def _slope_at(q) -> mpmath.mpf:
    """The printed right side at the printed point."""
    f = _stem_equation(q)
    point = re.search(r"\((-?\d+), (-?\d+)\)", plain_text(q.stem[-1:]))
    return f(mpmath.mpf(int(point[1])), mpmath.mpf(int(point[2])))


def _long_run(q) -> mpmath.mpf:
    """Walks up the drawn rows from the printed start while the segments rise."""
    rows = {}
    for (_, y), angle in _field(q.stem[0]).items():
        rows.setdefault(y, []).append(angle)
    if any(max(angles) - min(angles) > 0.5 for angles in rows.values()):
        raise ValueError("the slope changes along a row")
    start = re.search(r"passes through \\\(\((-?\d+), (-?\d+)\)\\\)\.", plain_text(q.stem[1:2]))
    y = int(start[2])
    while rows[y][0] > 0.5:
        y += 1
    if abs(rows[y][0]) > 0.5:
        raise ValueError("no flat row above the start")
    return mpmath.mpf(y)


def _find_k(q) -> mpmath.mpf:
    """k from every row of the table; the rows must agree."""
    table = next(block for block in q.stem if block["type"] == "table")
    found = []
    for point, slope in table["rows"]:
        x, y = map(int, re.findall(r"-?\d+", point))
        if y:
            found.append((mpmath.mpf(int(slope.replace("−", "-"))) - x) / y)
        elif int(slope.replace("−", "-")) != x:
            raise ValueError("a row that no k fits")
    if len(found) < 2 or any(not mathread.close(found[0], k) for k in found):
        raise ValueError("the rows do not agree on k")
    return found[0]


def _line_of_slope_one(q) -> str:
    f = _stem_equation(q)
    right = []
    for name, content in q.options.items():
        line = _function(_tex(content).removeprefix("y = "))
        if all(mathread.close(f(x, line(x)), 1) for x in (-2.0, 0.3, 1.7)):
            right.append(name)
    return _one(right)


def _solutions(q, through: tuple | None, points: tuple) -> str:
    """The option y = ... that is a solution of the drawn equation."""
    f = _drawn_and_printed(q)
    right = []
    for name, content in q.options.items():
        curve = _function(_tex(content).removeprefix("y = "))
        fits = through is None or mathread.close(curve(through[0]), through[1])
        for x in points:
            x = mpmath.mpf(x)
            rate = mathread.derivative(lambda t, curve=curve: curve(t), x)
            fits = fits and abs(rate - f(x, curve(x))) < mpmath.mpf("1e-6")
        if fits:
            right.append(name)
    return _one(right)


def _through(q) -> str:
    return _solutions(q, (0, 2), ("-1.3", "0.4", "1.7"))


def _straight(q) -> str:
    return _solutions(q, None, ("-1.3", "0.4", "1.7"))


def _flat_count(q) -> mpmath.mpf:
    said = plain_text(q.stem[:1])
    f = _function(re.search(r"\\\(\\frac\{dy\}\{dx\} = (.*?)\\\)", said)[1])
    return mpmath.mpf(sum(f(x, y) == 0 for x in range(-3, 4) for y in range(-3, 4)))


_REGION = re.compile(r"(.*?) ([<>]) (.*)")


def _region(q, holds: Callable) -> str:
    """The option whose inequality is true at exactly the points where ``holds`` is."""
    points = [(i / 3 + 0.05, j / 3 + 0.02) for i in range(-9, 10) for j in range(-9, 10)]
    right = []
    for name, content in q.options.items():
        left, sign, other = _REGION.fullmatch(_tex(content)).groups()
        low, high = _function(left), _function(other)
        inside = [(low(x, y) < high(x, y)) == (sign == "<") for x, y in points]
        if inside == [holds(x, y) for x, y in points]:
            right.append(name)
    return _one(right)


def _concave_up(q) -> str:
    """y'' from two steps along the solution through each point."""
    f = _stem_equation(q)
    h = 1e-4

    def bends_up(x, y):
        return _step(f, x, y, h) - 2 * y + _step(f, x, y, -h) > 0

    return _region(q, bends_up)


def _falling(q) -> str:
    if "do the segments slope downward?" not in plain_text(q.stem[-1:]):
        raise ValueError("a question this does not know")
    f = _stem_equation(q)
    return _region(q, lambda x, y: f(x, y) < 0)


def _flat_then_slope(q) -> mpmath.mpf:
    """k from the flat segment, then the slope asked for."""
    said = plain_text(q.stem[:1])
    f = re.search(r"\\\(\\frac\{dy\}\{dx\} = (.*?)\\\)", said)[1]
    expr = mathread.read_expr(f)
    flat = re.search(r"at \\\(\((-?\d+), (-?\d+)\)\\\)", said)
    x0, y0 = int(flat[1]), int(flat[2])
    k = mpmath.findroot(lambda k: expr(x=x0, y=y0, k=k), 1)
    asked = re.search(r"\((-?\d+), (-?\d+)\)", plain_text(q.stem[-1:]))
    return expr(x=int(asked[1]), y=int(asked[2]), k=k)


def _classify(q) -> str:
    """What the solution through the printed point does there, from two steps to each side."""
    said = plain_text(q.stem[:1])
    f = _function(re.search(r"\\\(\\frac\{dy\}\{dx\} = (.*?)\\\)", said)[1])
    x, y = re.search(r"\\\(f\((-?\d+)\) = (-?\d+)\\\)", said).groups()
    x, y = int(x), int(y)
    h = 1e-3
    left, right = _step(f, x, y, -h), _step(f, x, y, h)
    flat = abs(f(x, y)) < 1e-9
    if flat and left < y > right:
        verdict = "A relative maximum"
    elif flat and left > y < right:
        verdict = "A relative minimum"
    elif flat:
        verdict = "No extreme, although the slope is 0 there"
    else:
        verdict = "No extreme, because the slope is not 0 there"
    return _one([name for name, content in q.options.items() if content[0]["text"] == verdict])


def _field_only(q) -> str:
    """The curve through the origin that runs with the segments, read between them."""
    drawn = _field(q.stem[0])
    if "passes through \\((0, 0)\\)." not in plain_text(q.stem[1:2]):
        raise ValueError("a start this does not know")
    slopes = {point: math.tan(math.radians(angle)) for point, angle in drawn.items()}

    def between(x, y) -> float:
        """The slope at a point, from the four segments around it."""
        i, j = min(math.floor(x), 2), min(math.floor(y), 2)
        a, b = x - i, y - j
        low = (1 - a) * slopes[i, j] + a * slopes[i + 1, j]
        high = (1 - a) * slopes[i, j + 1] + a * slopes[i + 1, j + 1]
        return (1 - b) * low + b * high

    right = []
    for name, content in q.options.items():
        curve = _function(_tex(content).removeprefix("y = "))
        off = []
        for n in range(-25, 16):
            x = n / 10
            y = curve(x)
            if -3 <= y <= 3:
                rate = mathread.derivative(lambda t, curve=curve: curve(t), mpmath.mpf(x))
                off.append(abs(_angle(rate) - _angle(between(x, float(y)))))
        if abs(curve(0)) < 1e-9 and max(off) < 3:
            right.append(name)
    return _one(right)


def _falling_concave_up(q) -> str:
    """The point from which the solution falls and bends upward, found by stepping."""
    f = _stem_equation(q)
    h = 1e-3
    right = []
    for name, content in q.options.items():
        x, y = map(int, re.findall(r"-?\d+", _tex(content)))
        left, after = _step(f, x, y, -h), _step(f, x, y, h)
        if after < left and after - 2 * y + left > 0:
            right.append(name)
    return _one(right)


CHECKS = {
    "s01": _slope_at,
    "s02": _which,
    "s03": _which,
    "s04": when_asked(
        r"Judging by the field, what value does \(y\) approach on this solution as \(x\) grows "
        "without bound?",
        _long_run,
    ),
    "s05": when_asked(r"What is \(k\)?", _find_k),
    "s06": when_asked("On which line does every segment have slope 1?", _line_of_slope_one),
    "s07": when_asked(r"Which is the solution with \(y(0) = 2\), for \(-2 < x < 2\)?", _through),
    "s08": when_asked("Which line is it?", _straight),
    "s09": _which,
    "s10": when_asked("How many of its segments are horizontal?", _flat_count),
    "s11": when_asked("In which region are they concave up?", _concave_up),
    "s12": _falling,
    "s13": _flat_then_slope,
    "s14": _which,
    "s15": when_asked(r"What does \(f\) have at \(x = 2\)?", _classify),
    "s16": when_asked("Which of these can be that solution?", _field_only),
    "s17": when_asked(
        "At which point is the solution through it both decreasing and concave up?",
        _falling_concave_up,
    ),
}
