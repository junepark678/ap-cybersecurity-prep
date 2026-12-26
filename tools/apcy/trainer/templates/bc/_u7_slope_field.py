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
    """Walks the drawn rows from the printed start, up while the segments rise and down while
    they fall, to the first flat row."""
    rows = {}
    for (_, y), angle in _field(q.stem[0]).items():
        rows.setdefault(y, []).append(angle)
    if any(max(angles) - min(angles) > 0.5 for angles in rows.values()):
        raise ValueError("the slope changes along a row")
    start = re.search(r"passes through \\\(\((-?\d+), (-?\d+)\)\\\)\.", plain_text(q.stem[1:2]))
    y = int(start[2])
    step = 1 if rows[y][0] > 0 else -1
    while rows[y][0] * step > 0.5:
        y += step
    if abs(rows[y][0]) > 0.5:
        raise ValueError("no flat row ahead of the start")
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


def _slopes(block: dict) -> dict:
    return {point: math.tan(math.radians(angle)) for point, angle in _field(block).items()}


def _same_along(slopes: dict, axis: int) -> bool:
    """Whether the slope is one along every line with that coordinate fixed."""
    lines = {}
    for point, slope in slopes.items():
        lines.setdefault(point[axis], []).append(slope)
    return all(max(values) - min(values) < 1e-2 for values in lines.values())


def _constant_row(q) -> str:
    slopes = _slopes(q.stem[0])
    flat = [y for y in range(-3, 4) if all(abs(slopes[x, y]) < 1e-3 for x in range(-3, 4))]
    wanted = [f"y = {y}" for y in flat]
    return _one([name for name, content in q.options.items() if _tex(content) in wanted])


def _depends(q) -> str:
    slopes = _slopes(q.stem[0])
    columns, rows = _same_along(slopes, 0), _same_along(slopes, 1)
    if columns and not rows:
        wanted = r"\(F\) depends on \(x\) only."
    elif rows and not columns:
        wanted = r"\(F\) depends on \(y\) only."
    else:
        raise ValueError("a field this cannot name")
    return _one([name for name, content in q.options.items() if content[0]["text"] == wanted])


def _given(q) -> str:
    """The right side printed inside the first sentence that holds an equation."""
    said = " ".join(plain_text([block]) for block in q.stem if block["type"] == "paragraph")
    return re.search(r"\\\(\\frac\{dy\}\{dx\} = (.*?)\\\)", said)[1]


def _missing_line(q) -> str:
    f = _function(_given(q))
    right = []
    for name, content in q.options.items():
        letter, value = _tex(content).split(" = ")
        points = [(t, int(value)) if letter == "y" else (int(value), t) for t in (-5, 3, 7)]

        def undefined(point):
            try:
                f(*map(mpmath.mpf, point))
            except (ZeroDivisionError, mathread.ReadError):
                return True
            return False

        if all(undefined(point) for point in points):
            right.append(name)
    return _one(right)


def _parallel_point(q) -> str:
    f = _function(_given(q))
    at = re.search(r"the one at \\\(\((-?\d+), (-?\d+)\)\\\)", plain_text(q.stem))
    slope = f(int(at[1]), int(at[2]))
    return _one(
        [
            name
            for name, content in q.options.items()
            if mathread.close(f(*map(int, re.findall(r"-?\d+", _tex(content)))), slope)
        ]
    )


def _flat_x(q) -> mpmath.mpf:
    f = _function(_given(q))
    row = int(re.search(r"on the row \\\(y = (-?\d+)\\\)", plain_text(q.stem[:1]))[1])
    return mpmath.findroot(lambda x: f(x, row), 0.5)


def _steepest(q) -> str:
    slopes = _slopes(q.stem[0])
    size = {
        name: abs(slopes[tuple(map(int, re.findall(r"-?\d+", _tex(content))))])
        for name, content in q.options.items()
    }
    best = max(size, key=size.get)
    if sorted(size.values())[-2] > size[best] - 0.1:
        raise ValueError("two segments as steep")
    return best


def _flat_lines(q) -> str:
    f = _function(_given(q))
    lattice = [(x / 2, y / 2) for x in range(-12, 13) for y in range(-12, 13)]
    flat = [f(x, y) == 0 for x, y in lattice]
    means = {
        r"The lines \(y = 2\) and \(x = -3\)": lambda x, y: y == 2 or x == -3,
        r"The line \(y = 2\) only": lambda x, y: y == 2,
        r"The point \((-3, 2)\) only": lambda x, y: (x, y) == (-3, 2),
        r"The lines \(y = -2\) and \(x = 3\)": lambda x, y: y == -2 or x == 3,
    }
    return _one(
        [
            name
            for name, content in q.options.items()
            if [means[content[0]["text"]](x, y) for x, y in lattice] == flat
        ]
    )


def _unbounded(q) -> str:
    """Walks the rows of a field in x alone... of y: the slope between rows is interpolated."""
    slopes = _slopes(q.stem[0])
    if not _same_along(slopes, 1):
        raise ValueError("the slope changes along a row")
    rows = {y: slopes[0, y] for y in range(-3, 4)}

    def grows(start) -> bool:
        """Above the top flat row with rising segments up to the top of the window."""
        above = [rows[y] for y in range(-3, 4) if y > start]
        return (
            start >= -3
            and bool(above)
            and all(slope > 1e-3 for slope in above)
            and (rows[math.floor(start)] >= -1e-3)
        )

    samples = [-2.5, -1.5, -0.5, 0.5, 1.5, 2.5]
    truths = [grows(c) for c in samples]
    means = {
        "y(0) > 1": lambda c: c > 1,
        "y(0) > -2": lambda c: c > -2,
        "y(0) < -2": lambda c: c < -2,
        r"y(0) < -2 \text{ or } y(0) > 1": lambda c: c < -2 or c > 1,
    }
    return _one(
        [
            name
            for name, content in q.options.items()
            if [means[_tex(content)](c) for c in samples] == truths
        ]
    )


def _table_equation(q) -> str:
    (table,) = [block for block in q.stem if block["type"] == "table"]
    rows = [
        (tuple(map(int, re.findall(r"-?\d+", point))), int(slope.replace("−", "-")))
        for point, slope in table["rows"]
    ]
    return _one(
        [
            name
            for name, content in q.options.items()
            if all(mathread.close(_equation(_tex(content))(*point), slope) for point, slope in rows)
        ]
    )


def _parallel_lines(q) -> str:
    right = []
    for name, content in q.options.items():
        f = _equation(_tex(content))
        if all(mathread.close(f(x, x + c), f(0, c)) for c in (-2, 1, 3) for x in (-1.5, 0.5, 2)):
            right.append(name)
    return _one(right)


def _minimum_point(q) -> str:
    """A flat drawn segment with a falling one on its left and a rising one on its right."""
    slopes = _slopes(q.stem[0])
    right = []
    for name, content in q.options.items():
        x, y = map(int, re.findall(r"-?\d+", _tex(content)))
        flat = abs(slopes[x, y]) < 1e-2
        if flat and slopes[x - 1, y] < -1e-2 and slopes[x + 1, y] > 1e-2:
            right.append(name)
    return _one(right)


def _rising_count(q) -> int:
    f = _function(_given(q))
    ends = re.search(r"from \\\((-?\d+)\\\) to \\\((-?\d+)\\\)", plain_text(q.stem[:1]))
    grid = range(int(ends[1]), int(ends[2]) + 1)
    return sum(f(x, y) > 0 for x in grid for y in grid)


def _maximum_column(q) -> str:
    slopes = _slopes(q.stem[0])
    if not _same_along(slopes, 0):
        raise ValueError("the slope changes along a column")
    columns = {x: slopes[x, 0] for x in range(-3, 4)}
    peaks = [
        f"x = {x}"
        for x in range(-2, 3)
        if abs(columns[x]) < 1e-3 and columns[x - 1] > 0 > columns[x + 1]
    ]
    return _one([name for name, content in q.options.items() if _tex(content) in peaks])


def _minimum_everywhere(q) -> str:
    """Where the slope is 0, two steps to each side."""
    f = _function(_given(q))
    h = 1e-3
    kinds = set()
    for y in (-2, -1, 0, 1, 2):
        x = float(mpmath.findroot(lambda x, y=y: f(x, y), 1))
        left, right = _step(f, x, y, -h), _step(f, x, y, h)
        kinds.add("minimum" if left > y < right else "maximum" if left < y > right else "none")
    wanted = {
        "minimum": "The solution has a relative minimum there.",
        "maximum": "The solution has a relative maximum there.",
    }[_one(list(kinds))]
    return _one([name for name, content in q.options.items() if content[0]["text"] == wanted])


def _bends_up(q) -> str:
    """The sign of F times its change with y, from the rows of the drawing."""
    slopes = _slopes(q.stem[0])
    if not _same_along(slopes, 1):
        raise ValueError("the slope changes along a row")
    rows = [slopes[0, y] for y in range(-3, 4)]
    # The parabola through three rows, checked at the others.
    a, b, c = (rows[5] + rows[1] - 2 * rows[3]) / 8, (rows[5] - rows[1]) / 4, rows[3]
    if any(abs(a * y * y + b * y + c - rows[y + 3]) > 1e-2 for y in range(-3, 4)):
        raise ValueError("rows this does not know")
    samples = [-2.5, -1.5, -0.5, 0.5, 1.5, 2.5]
    truths = [(a * y * y + b * y + c) * (2 * a * y + b) > 0 for y in samples]
    means = {
        r"-2 < c < 0 \text{ or } c > 2": lambda v: -2 < v < 0 or v > 2,
        "c > 2": lambda v: v > 2,
        r"c < -2 \text{ or } c > 2": lambda v: v < -2 or v > 2,
        r"c < -2 \text{ or } 0 < c < 2": lambda v: v < -2 or 0 < v < 2,
    }
    return _one(
        [
            name
            for name, content in q.options.items()
            if [means[_tex(content)](v) for v in samples] == truths
        ]
    )


def _also_solves(q) -> str:
    """A solution of the line fitted to the rows, turned each way and put back."""
    slopes = _slopes(q.stem[0])
    if not _same_along(slopes, 1):
        raise ValueError("the slope changes along a row")
    m, q0 = (slopes[0, 1] - slopes[0, -1]) / 2, slopes[0, 0]
    if any(abs(m * y + q0 - slopes[0, y]) > 1e-2 for y in range(-3, 4)):
        raise ValueError("rows that are not on a line")

    def f(x):
        return mpmath.exp(m * x) - q0 / m

    means = {
        "y = f(x + 2)": lambda x: f(x + 2),
        "y = f(x) + 2": lambda x: f(x) + 2,
        "y = f(-x)": lambda x: f(-x),
        "y = -f(x)": lambda x: -f(x),
    }
    right = []
    for name, content in q.options.items():
        g = means[_tex(content)]
        if all(
            abs(mathread.derivative(g, mpmath.mpf(x)) - (m * g(x) + q0)) < 1e-2 for x in (-1, 0, 1)
        ):
            right.append(name)
    return _one(right)


def _long_line(q) -> mpmath.mpf:
    """Far along one solution, the height less the slope there times x."""
    f = _function(_given(q))
    x, y, h = 0.0, 1.0, 0.01
    for _ in range(2000):
        y = _step(f, x, y, h)
        x += h
    return mpmath.nint((y - f(x, y) * x) * 10**4) / 10**4


def _second_from_table(q) -> mpmath.mpf:
    (table,) = [block for block in q.stem if block["type"] == "table"]
    rows = [
        (list(map(int, re.findall(r"-?\d+", point))), int(slope)) for point, slope in table["rows"]
    ]
    a, b = mpmath.lu_solve(
        mpmath.matrix([point for point, _ in rows]), mpmath.matrix([slope for _, slope in rows])
    )
    at = re.search(r"through \\\(\((-?\d+), (-?\d+)\)\\\)", plain_text(q.stem[-1:]))
    x, y = int(at[1]), int(at[2])
    return mpmath.nint((a + b * (a * x + b * y)) * 10**6) / 10**6


def _outside(q) -> mpmath.mpf:
    """k, a and b fitted to the drawing."""
    slopes = _slopes(q.stem[0])
    a = _one([x for x in range(-3, 4) if all(abs(slopes[x, y]) < 1e-3 for y in range(-3, 4))])
    b = _one([y for y in range(-3, 4) if all(abs(slopes[x, y]) < 1e-3 for x in range(-3, 4))])
    k = slopes[0, 0] / ((0 - a) * (0 - b))
    if any(abs(k * (x - a) * (y - b) - slope) > 0.05 for (x, y), slope in slopes.items()):
        raise ValueError("a field of another kind")
    at = re.search(r"at \\\(\((-?\d+), (-?\d+)\)\\\)", plain_text(q.stem[-1:]))
    return mpmath.nint(k * (int(at[1]) - a) * (int(at[2]) - b) * 1000) / 1000


SHOWN = r"The slope field of \(\frac{dy}{dx} = F(x, y)\) is shown."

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
    "s18": when_asked("Which of these is a constant solution of the equation?", _constant_row),
    "s19": when_asked(r"Which describes how \(F\) depends on \(x\) and \(y\)?", _depends),
    "s20": when_asked("On which line are segments missing?", _missing_line),
    "s21": when_asked(
        r"In the slope field of \(\frac{dy}{dx} = 2x + y\), which of "
        r"these points has a segment parallel to the one at \((1, 3)\)?",
        _parallel_point,
    ),
    "s22": when_asked(
        r"At what value of \(x\) is it? Give a fraction or a decimal.",
        _flat_x,
        r"In the slope field of \(\frac{dy}{dx} = y - 4x\), one segment on the row \(y = 6\) is "
        "horizontal.",
    ),
    "s23": when_asked(
        "In the field shown, at which of these points is the segment steepest?", _steepest
    ),
    "s24": when_asked(
        r"Which describes all the points at which the slope field of "
        r"\(\frac{dy}{dx} = (y - 2)(x + 3)\) has horizontal segments?",
        _flat_lines,
    ),
    "s27": when_asked(
        r"Judging by the field, which describes all values of \(y(0)\) for which the solution "
        "increases without bound?",
        _unbounded,
    ),
    "s28": when_asked("Which differential equation fits every row?", _table_equation),
    "s29": when_asked(
        r"In which equation's slope field are all the segments along each line \(y = x + c\) "
        "parallel to one another?",
        _parallel_lines,
    ),
    "s30": when_asked(
        r"The slope field of \(\frac{dy}{dx} = F(x, y)\) is shown. At which of these points "
        "does the solution through it have a relative minimum?",
        _minimum_point,
    ),
    "s31": when_asked("How many of these slopes are positive?", _rising_count),
    "s32": when_asked("Which of these is the rule?", _which),
    "s33": when_asked(
        r"At which of these values of \(x\) does the solution through \((0, 0)\) have a relative "
        "maximum?",
        _maximum_column,
    ),
    "s34": when_asked(
        "Which is true at every point where a solution has a horizontal tangent?",
        _minimum_everywhere,
    ),
    "s35": when_asked(
        r"A solution has \(y(0) = c\). Which describes all values of \(c\) for which its graph "
        r"is concave up near \(x = 0\)?",
        _bends_up,
    ),
    "s36": when_asked(
        r"If \(y = f(x)\) is a solution, which of these is certainly a solution too?",
        _also_solves,
    ),
    "s37": when_asked(r"What is the \(y\)-intercept of that line?", _long_line),
    "s39": when_asked(
        r"What is \(\frac{d^{2}y}{dx^{2}}\) on the solution through \((3, 1)\), at that point?",
        _second_from_table,
        r"A slope field belongs to \(\frac{dy}{dx} = ax + by\), where \(a\) and \(b\) are "
        "constants.",
    ),
    "s40": when_asked(
        r"What is the slope of the field at \((5, 8)\)?",
        _outside,
        r"The field shown belongs to \(\frac{dy}{dx} = k(x - a)(y - b)\), where \(k\), \(a\) and "
        r"\(b\) are constants.",
    ),
}
