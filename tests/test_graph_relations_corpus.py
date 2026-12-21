"""Independent stdlib-only oracle for the graph relations corpus (#376).

Checks app/src/calculator/plot/relations-corpus.json without the app. Each row is split at its
comparison and its two sides are evaluated with Decimal at 60 digits. Every point the fixture lists
is checked against its rows: on both curves (a root is on the x axis), meeting without a sign change
where it is said to touch and with one where it is not. Every sample point is checked to satisfy
exactly the rows the fixture says, with the same answer at every point a tenth of a unit around it,
so no sample sits on a boundary. An overlap the fixture claims is found on a lattice of the view,
and one it denies is searched for on a fine lattice and must not be found. Each view is then scanned
for what the fixture would have missed: where each pair of rows meets (along x when one is a
function of x, along y when one is x = g(y)), where each row meets the x axis, and the turns and
domain ends of each function of x, each refined in Decimal and matched to a listed point. Rows said
to be unsupported must be a chain of comparisons or have neither x nor y.
"""

import ast
import json
import re
from decimal import Decimal, getcontext
from pathlib import Path

import pytest

CORPUS = Path(__file__).parents[1] / "app/src/calculator/plot/relations-corpus.json"
getcontext().prec = 60
D = Decimal
TINY = D("1e-40")
COMPARISON = re.compile(r"<=|>=|<|>|=")


class Undefined(Exception):
    """A side has no real value here."""


def python_text(source):
    """Calculator syntax as Python: ^ is a power; 2x, 2(x+1), (x-1)(x-2), x y multiply."""
    text = source.replace("^", "**")
    text = re.sub(r"(\d)\s*(?=[a-z(])", r"\1*", text)
    text = re.sub(r"\)\s*(?=[a-z\d(])", ")*", text)
    return re.sub(r"\b([xy])\s*(?=[a-z(])", r"\1*", text)


def parse(source):
    text = python_text(source)
    tree = ast.parse(text, mode="eval").body
    for node in ast.walk(tree):
        if isinstance(node, ast.Constant):
            node.digits = ast.get_source_segment(text, node)
    return tree


def sqrt(value):
    if value < 0:
        raise Undefined
    return value.sqrt()


def evaluate(tree, x, y):
    def visit(node):
        if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)):
            return D(getattr(node, "digits", None) or str(node.value))
        if isinstance(node, ast.Name) and node.id in ("x", "y"):
            value = x if node.id == "x" else y
            if value is None:
                raise ValueError(f"{node.id} in a closed form")
            return value
        if isinstance(node, ast.UnaryOp) and isinstance(node.op, (ast.USub, ast.UAdd)):
            value = visit(node.operand)
            return -value if isinstance(node.op, ast.USub) else value
        if isinstance(node, ast.BinOp):
            left, right = visit(node.left), visit(node.right)
            if isinstance(node.op, ast.Add):
                return left + right
            if isinstance(node.op, ast.Sub):
                return left - right
            if isinstance(node.op, ast.Mult):
                return left * right
            if isinstance(node.op, ast.Div):
                if right == 0:
                    raise Undefined
                return left / right
            if isinstance(node.op, ast.Pow):
                return left**right
        if (
            isinstance(node, ast.Call)
            and isinstance(node.func, ast.Name)
            and node.func.id == "sqrt"
        ):
            return sqrt(visit(node.args[0]))
        raise ValueError(f"unsupported {ast.dump(node)}")

    return visit(tree)


def closed(form):
    return evaluate(parse(form), None, None)


def names(side):
    return set(re.findall(r"[a-z]+", side))


class Row:
    """A row of the corpus: its sides, its comparison and the form the graph draws it in."""

    def __init__(self, source):
        self.source = source
        parts = COMPARISON.split(source)
        self.ops = COMPARISON.findall(source)
        uses = names(source) & {"x", "y"}
        self.unsupported = len(self.ops) != 1 or not uses
        if self.unsupported:
            return
        left, right = (part.strip() for part in parts)
        self.op = self.ops[0]
        self.left, self.right = parse(left), parse(right)
        if (left == "y" and "y" not in names(right)) or (right == "y" and "y" not in names(left)):
            self.form = "y"
            self.side = parse(right if left == "y" else left)
        elif (left == "x" and "x" not in names(right)) or (right == "x" and "x" not in names(left)):
            self.form = "x"
            self.side = parse(right if left == "x" else left)
        else:
            self.form = "implicit"

    def F(self, x, y):
        """Left minus right at (x, y), or None where a side has no value."""
        try:
            return evaluate(self.left, x, y) - evaluate(self.right, x, y)
        except Undefined:
            return None

    def holds(self, x, y):
        value = self.F(x, y)
        if value is None:
            return False
        return {
            "<": value < 0,
            "<=": value <= 0,
            ">": value > 0,
            ">=": value >= 0,
            "=": value == 0,
        }[self.op]

    def g(self, t):
        """Form y: f(x); form x: g(y). None where it has no value."""
        try:
            return (
                evaluate(self.side, t, None) if self.form == "y" else evaluate(self.side, None, t)
            )
        except Undefined:
            return None


def records():
    data = json.loads(CORPUS.read_text(encoding="utf-8"))
    return [
        pytest.param({**data["defaults"], **record}, id=record["name"])
        for record in data["records"]
    ]


def along(row):
    """A row's curve as t -> (x, y), and which coordinate t is; None for an implicit row."""
    if row is None:
        return (lambda t: (t, D(0))), "x"
    if row.form == "y":
        return (lambda t: (lambda v: None if v is None else (t, v))(row.g(t))), "x"
    if row.form == "x":
        return (lambda t: (lambda v: None if v is None else (v, t))(row.g(t))), "y"
    return None


def meeting(a, b):
    """h(t), zero where curve a meets row b (t along x or y), and the point at t (None: x axis)."""
    path = along(a)
    if path is None:
        path, b = along(b), a
    if path is None:
        return None
    point, axis = path

    def h(t):
        at = point(t)
        return None if at is None else b.F(*at)

    return h, point, axis


def sides_of(h, t, step):
    return [h(t + s * D(step)) for s in (-1, 1)]


def check_point(rows, point):
    x, y = closed(point["x"]), closed(point["y"])
    on = [rows[i] for i in point["ids"]]
    if point["kinds"] == ["root"] or "root" in point["kinds"]:
        assert y == 0, "a root's y is 0"
        (row,) = on
        value = row.F(x, y)
        assert value is not None and abs(value) <= TINY, f"root not on {row.source}"
        pair = (None, row)
    else:
        for row in on:
            value = row.F(x, y)
            assert value is not None and abs(value) <= TINY, (
                f"({x}, {y}) not on {row.source}: {value}"
            )
        pair = tuple(on)
    if "intersection" in point["kinds"] or point["kinds"] == ["root"]:
        found = meeting(*pair)
        assert found is not None, "listed where neither row is searched"
        h, _, axis = found
        t = x if axis == "x" else y
        near = [value for step in ("1e-5", "1e-9") for value in sides_of(h, t, step)]
        assert all(value is not None for value in near), "undefined beside a meeting"
        if point.get("touch"):
            assert all(value * near[0] > 0 for value in near), "said to touch, but crosses"
        else:
            assert near[0] * near[1] < 0 and near[2] * near[3] < 0, "said to cross, but touches"
    for extreme, sign in (("maximum", 1), ("minimum", -1)):
        if extreme in point["kinds"]:
            (row,) = on
            for step in ("1e-2", "1e-5", "1e-9"):
                for value in sides_of(row.g, x, step):
                    assert value is not None and sign * (y - value) > 0, f"not a {extreme}"
    if "endpoint" in point["kinds"]:
        (row,) = on
        assert [row.g(x + s * D("1e-30")) is None for s in (-1, 1)].count(True) == 1, (
            "not an end of the domain"
        )


def check_sample(rows, sample):
    x, y = closed(sample["x"]), closed(sample["y"])
    for index in sample["in"] + sample["out"]:
        row = rows[index]
        want = index in sample["in"]
        assert row.holds(x, y) is want, f"({x}, {y}) {'in' if want else 'out of'} {row.source}"
        # No sample on a boundary: the same answer a tenth of a unit away in eight directions.
        for dx, dy in ((1, 0), (1, 1), (0, 1), (-1, 1), (-1, 0), (-1, -1), (0, -1), (1, -1)):
            assert row.holds(x + D(dx) / 10, y + D(dy) / 10) is want, (
                f"({x}, {y}) is within a tenth of {row.source}'s boundary"
            )


def lattice(view, step):
    xs, ys = [], []
    x = D(str(view["xMin"]))
    while x <= D(str(view["xMax"])):
        xs.append(x)
        x += step
    y = D(str(view["yMin"]))
    while y <= D(str(view["yMax"])):
        ys.append(y)
        y += step
    return xs, ys


def refine(h, a, b):
    """Bisects a sign change of h on [a, b]; None at a pole, a jump or a gap."""
    fa = h(a)
    for _ in range(160):
        mid = (a + b) / 2
        fm = h(mid)
        if fm is None:
            return None
        if fm == 0:
            return mid
        if (fm > 0) == (fa > 0):
            a, fa = mid, fm
        else:
            b = mid
    mid = (a + b) / 2
    return mid if abs(h(mid)) <= D("1e-30") else None


def scan(h, low, high, count=2000):
    """The zeros of h found by sign changes over [low, high] on `count` intervals, refined."""
    zeros = []
    step = (high - low) / count
    previous_t, previous = low, h(low)
    if previous == 0:
        zeros.append(low)
    for i in range(1, count + 1):
        t = low + step * i
        value = h(t)
        if value is not None and value == 0:
            zeros.append(t)
        elif (
            value is not None
            and previous is not None
            and previous != 0
            and (value > 0) != (previous > 0)
        ):
            zero = refine(h, previous_t, t)
            if zero is not None:
                zeros.append(zero)
        previous_t, previous = t, value
    return zeros


def listed(points, x, y, kinds, ids):
    return any(
        set(kinds) <= set(point["kinds"])
        and point["ids"] == ids
        and abs(closed(point["x"]) - x) <= D("1e-9")
        and abs(closed(point["y"]) - y) <= D("1e-9")
        for point in points
    )


@pytest.mark.parametrize("record", records())
def test_record(record):
    rows = [Row(source) for source in record["rows"]]
    view = record["view"]
    x_min, x_max = D(str(view["xMin"])), D(str(view["xMax"]))
    y_min, y_max = D(str(view["yMin"])), D(str(view["yMax"]))
    unsupported = record.get("unsupported", [])
    for index, row in enumerate(rows):
        assert row.unsupported is (index in unsupported), f"{row.source}: supported or not"

    for point in record["points"]:
        assert x_min <= closed(point["x"]) <= x_max, "outside the view"
        check_point(rows, point)
    for sample in record["inside"]:
        check_sample(rows, sample)

    drawn = [(index, row) for index, row in enumerate(rows) if not row.unsupported]
    shaded = [row for _, row in drawn if row.op != "="]
    if "overlap" in record:
        assert len(shaded) >= 2, "an overlap needs two shaded rows"
        xs, ys = lattice(view, D("0.05"))
        hit = next(((x, y) for x in xs for y in ys if all(row.holds(x, y) for row in shaded)), None)
        assert (hit is not None) is record["overlap"]["found"], f"overlap: found {hit}"

    # The notes the fixture lists: a pair neither of which is searched, and every row not drawn.
    expected = []
    for index in unsupported:
        expected.append({"kind": "notDrawn", "ids": [index]})
    for i, (a_index, a) in enumerate(drawn):
        for b_index, b in drawn[i + 1 :]:
            if a.form == "implicit" and b.form == "implicit":
                expected.append({"kind": "notSearched", "ids": [a_index, b_index]})
    assert sorted(map(json.dumps, record["notes"])) == sorted(map(json.dumps, expected)), "notes"

    # Nothing missed: every meeting in view, every root, every turn and domain end of a function.
    points = record["points"]
    for i, (a_index, a) in enumerate(drawn):
        found = meeting(None, a) if a.form != "y" else None
        if a.form == "y":

            def f(t, a=a):
                return a.g(t)

            for x in scan(f, x_min, x_max):
                assert listed(points, x, D(0), ["root"], [a_index]), (
                    f"{a.source}: root at {x} not listed"
                )
            step = (x_max - x_min) / 2000
            samples = [(x_min + step * k, f(x_min + step * k)) for k in range(2001)]
            for k in range(1, 2000):
                (_, before), (t, value), (_, after) = samples[k - 1], samples[k], samples[k + 1]
                if None in (before, value, after):
                    continue
                if value < before and value < after or value > before and value > after:
                    kind = "minimum" if value < before else "maximum"
                    assert any(
                        kind in p["kinds"]
                        and p["ids"] == [a_index]
                        and abs(closed(p["x"]) - t) <= 2 * step
                        for p in points
                    ), f"{a.source}: {kind} near {t} not listed"
            for k in range(2000):
                (t0, v0), (t1, v1) = samples[k], samples[k + 1]
                if (v0 is None) != (v1 is None):
                    inside, outside = (t0, t1) if v0 is not None else (t1, t0)
                    for _ in range(200):
                        mid = (inside + outside) / 2
                        if f(mid) is None:
                            outside = mid
                        else:
                            inside = mid
                    assert any(
                        "endpoint" in p["kinds"]
                        and p["ids"] == [a_index]
                        and abs(closed(p["x"]) - inside) <= D("1e-9")
                        for p in points
                    ), f"{a.source}: end of domain at {inside} not listed"
        elif found is not None:
            h, _, _ = found
            for x in scan(h, x_min, x_max):
                assert listed(points, x, D(0), ["root"], [a_index]), (
                    f"{a.source}: root at {x} not listed"
                )
        for b_index, b in drawn[i + 1 :]:
            pair = meeting(a, b)
            if pair is None:
                continue
            h, point_at, axis = pair
            low, high = (x_min, x_max) if axis == "x" else (y_min, y_max)
            for t in scan(h, low, high):
                x, y = point_at(t)
                if not (x_min <= x <= x_max):
                    continue
                assert listed(points, x, y, ["intersection"], [a_index, b_index]), (
                    f"{a.source} and {b.source} meet at ({x}, {y}), not listed"
                )
