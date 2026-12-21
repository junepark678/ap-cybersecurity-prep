"""Independent stdlib-only oracle for the graph point corpus (#349).

Checks app/src/calculator/plot/points-corpus.json without the app. Every closed form is evaluated
with Decimal at 60 digits, and every property the fixture claims is checked against the rows: a
root is a zero, an intersection is where the rows agree, a maximum or minimum beats its neighbours
on both sides, an endpoint is where the domain ends, and touching means no sign change. A stretch
note (zero, level) holds on its stretch, to within this oracle's precision, and stops at both ends;
a zero note of a pair says the rows are equal there, so every crossing of their rounding inside it
is covered. A gap note names an x where a row has no value. Each view is then scanned for points
the fixture would have missed: sign changes of each row and of each pair's difference, turns of
each row, and ends of each domain (of a pair's difference too, where it is zero), each refined in
Decimal and matched to a listed point, or to a gap note where the place it closes in on has no
value (a hole, or an open end of a domain).
Malformed rows must not parse here either.
"""

import ast
import json
import math
import re
from decimal import ROUND_FLOOR, Decimal, getcontext
from pathlib import Path

import pytest

CORPUS = Path(__file__).parents[1] / "app/src/calculator/plot/points-corpus.json"
getcontext().prec = 60
D = Decimal
PI = D("3.141592653589793238462643383279502884197169399375105820974944592307816406286")
TINY = D("1e-40")


class Undefined(Exception):
    """The row has no real value here."""


def d_sin(value):
    value = value % (2 * PI)
    if value > PI:
        value -= 2 * PI
    term = total = value
    n = 1
    while abs(term) > D("1e-70"):
        term *= -(value * value) / D((2 * n) * (2 * n + 1))
        total += term
        n += 1
    return total


def d_cos(value):
    return d_sin(PI / 2 - value)


def d_asin(value):
    if abs(value) > 1:
        raise Undefined
    lo, hi = -PI / 2, PI / 2
    for _ in range(240):
        mid = (lo + hi) / 2
        if d_sin(mid) < value:
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2


def guard(condition):
    if not condition:
        raise Undefined


DECIMAL = {
    "num": lambda text: D(text),
    "pi": PI,
    "e": D(1).exp(),
    "sqrt": lambda v: (guard(v >= 0), v.sqrt())[1],
    "ln": lambda v: (guard(v > 0), v.ln())[1],
    "exp": lambda v: v.exp(),
    "sin": d_sin,
    "cos": d_cos,
    "tan": lambda v: (lambda c: (guard(c != 0), d_sin(v) / c)[1])(d_cos(v)),
    "asin": d_asin,
    "abs": abs,
    "floor": lambda v: v.to_integral_value(rounding=ROUND_FLOOR),
    "max": max,
}

# The scan's fast path: the same rows in binary floating point; a domain error raises ValueError.
FLOAT = {
    "__builtins__": {},
    "pi": math.pi,
    "e": math.e,
    "sqrt": math.sqrt,
    "ln": math.log,
    "exp": math.exp,
    "sin": math.sin,
    "cos": math.cos,
    "tan": math.tan,
    "asin": math.asin,
    "abs": abs,
    "floor": math.floor,
    "max": max,
}


def python_text(source):
    """A row or closed form in calculator syntax: ^ is a power; 2x, 2sin(x), (x-1)(x-2) multiply."""
    text = source.replace("^", "**")
    text = re.sub(r"(\d)\s*\(", r"\1*(", text)
    # A digit before a name multiplies it (2x, 2pi, 2sin), except the e of a number such as 1e-6.
    text = re.sub(r"(\d)(?=[a-z])(?!e[+-]?\d)", r"\1*", text)
    text = re.sub(r"\)\s*\(", ")*(", text)
    return re.sub(r"\)\s*(?=[a-z])", ")*", text)


def parse(source):
    text = python_text(source)
    tree = ast.parse(text, mode="eval").body
    # Numbers keep their digits: a long decimal in a closed form must not pass through a float.
    for node in ast.walk(tree):
        if isinstance(node, ast.Constant):
            node.digits = ast.get_source_segment(text, node)
    return tree


def evaluate(tree, x, ops):
    def visit(node):
        if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)):
            return ops["num"](getattr(node, "digits", None) or str(node.value))
        if isinstance(node, ast.Name):
            if node.id == "x" and x is not None:
                return x
            if node.id in ("pi", "e"):
                return ops[node.id]
            raise ValueError(f"unknown name {node.id}")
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
                guard(right != 0)
                return left / right
            if isinstance(node.op, ast.Pow):
                guard(not (left == 0 and right < 0))
                return left**right
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and node.func.id in ops:
            return ops[node.func.id](*[visit(arg) for arg in node.args])
        raise ValueError(f"unsupported {ast.dump(node)}")

    return visit(tree)


def closed(form):
    return evaluate(parse(form), None, DECIMAL)


class Row:
    def __init__(self, source):
        self.tree = parse(source)
        # Only names and operators that parsed above reach this, with no builtins.
        self.function = eval("lambda x: " + python_text(source), FLOAT)  # noqa: S307

    def at(self, x):
        """Decimal value, or None where undefined."""
        try:
            return evaluate(self.tree, D(x), DECIMAL)
        except Undefined:
            return None

    def fast(self, x):
        try:
            value = self.function(x)
        except (OverflowError, ValueError, ZeroDivisionError):
            return None
        return value if isinstance(value, (int, float)) and math.isfinite(value) else None


def records():
    data = json.loads(CORPUS.read_text(encoding="utf-8"))
    return [
        pytest.param({**data["defaults"], **record}, id=record["name"])
        for record in data["records"]
    ]


def close_to(a, b, tolerance=D("1e-30")):
    return abs(a - b) <= tolerance * max(D(1), abs(b))


def check_point(rows, point, view):
    """Every property the fixture states for one point, in Decimal arithmetic."""
    x, y = closed(point["x"]), closed(point["y"])
    assert D(view["xMin"]) <= x <= D(view["xMax"]), "outside the view"
    functions = [rows[i] for i in point["ids"]]
    kinds = set(point["kinds"])
    if "intersection" in kinds:
        f, g = functions

        def h(t):
            a, b = f.at(t), g.at(t)
            return None if a is None or b is None else a - b

        assert f.at(x) is not None and close_to(f.at(x), y), "y is not f(x)"
        assert close_to(g.at(x), y), "y is not g(x)"
        zero = h
    else:
        (f,) = functions
        value = f.at(x)
        if "endpoint" in kinds:
            # The domain ends here: defined at x and on one side, undefined just past the other.
            assert value is not None, "undefined at its endpoint"
            sides = [f.at(x - D("1e-30")) is None, f.at(x + D("1e-30")) is None]
            assert sides.count(True) == 1, "not the end of the domain"
        assert value is not None and close_to(value, y, D("1e-25")), f"y is not f(x): {value}"
        zero = f.at
    if "root" in kinds or "intersection" in kinds:
        assert y == 0 or "intersection" in kinds, "a root's y is 0"
        assert abs(zero(x)) <= TINY, "not a zero"
        # Closer than any two roots of the corpus (1 and 1.001 are the closest).
        sides = [zero(x + s * D(h)) for s in (-1, 1) for h in ("1e-5", "1e-9")]
        defined = [v for v in sides if v is not None]
        if point.get("touch"):
            assert len(defined) == 4, "undefined beside a touching point"
            assert all(v * defined[0] > 0 for v in defined), "said to touch, but crosses"
        elif len(defined) == 2:
            # At an end of the domain (of a row, or of the pair's difference): one side only.
            assert (sides[0] is None) == (sides[1] is None) != (sides[2] is None), "not at an end"
        elif "endpoint" not in kinds:
            assert len(defined) == 4, "undefined beside a crossing"
            assert sides[0] * sides[2] < 0 and sides[1] * sides[3] < 0, "said to cross, but touches"
    for extreme, sign in (("maximum", 1), ("minimum", -1)):
        if extreme in kinds:
            for h in ("1e-2", "1e-5", "1e-9"):
                for s in (-1, 1):
                    other = f.at(x + s * D(h))
                    assert other is not None, f"undefined beside a {extreme}"
                    assert sign * (f.at(x) - other) > 0, f"not a {extreme}: x {s:+} {h}"


def check_note(rows, note, view):
    """A stretch holds between its ends and stops at both; a gap is where a row has no value."""
    kind = note["kind"]
    functions = [rows[i] for i in note["ids"]]
    if kind in ("zero", "level"):
        start, stop = closed(note["from"]), closed(note["to"])
        level = closed(note["y"]) if kind == "level" else D(0)
        if len(functions) == 2:
            f, g = functions

            def value(t):
                a, b = f.at(t), g.at(t)
                return None if a is None or b is None else a - b
        else:
            value = functions[0].at
        # Equal to within this oracle's own precision: sin(x)^2 + cos(x)^2 - 1 is 1e-60, not 0.
        for i in range(1, 10):
            t = start + (stop - start) * i / 10
            assert abs(value(t) - level) <= TINY, f"{kind}: not {level} at {t}"
        for end, outside in ((start, D(view["xMin"])), (stop, D(view["xMax"]))):
            if end == outside:
                continue
            step = D("1e-9") if end < outside else D("-1e-9")
            assert abs(value(end + step) - level) > TINY, f"{kind}: goes on past {end}"
    elif kind == "gap":
        x = closed(note["at"])
        assert any(f.at(x) is None for f in functions), "a gap where every row has a value"
        near = [all(f.at(x + s * D("1e-9")) is not None for f in functions) for s in (-1, 1)]
        assert any(near), "no value on either side of the gap"


def hole(functions, x):
    """The round x a point found in Decimal closes in on, where a row has no value; else None."""
    for digits in (12, 9, 6):
        rounded = x.quantize(D(1).scaleb(-digits))
        if any(f.at(rounded) is None for f in functions):
            return rounded
    return None


def gap_listed(record, x, ids):
    return any(
        note["kind"] == "gap" and note["ids"] == ids and close_to(closed(note["at"]), x, D("1e-9"))
        for note in record["notes"]
    )


def refine_zero(fn, a, b):
    """Bisects a sign change of `fn` on [a, b] in Decimal: the zero, or None at a pole or a jump."""
    a, b = D(repr(a)), D(repr(b))
    fa = fn(a)
    for _ in range(200):
        mid = (a + b) / 2
        fm = fn(mid)
        if fm is None:
            return None
        if fm == 0:
            return mid
        if (fm > 0) == (fa > 0):
            a, fa = mid, fm
        else:
            b = mid
    mid = (a + b) / 2
    return mid if abs(fn(mid)) <= D("1e-30") else None


def refine_turn(fn, a, b, sign):
    """Golden-section search for a maximum (sign 1) or minimum (-1) on [a, b], in Decimal."""
    a, b = D(repr(a)), D(repr(b))
    ratio = (D(5).sqrt() - 1) / 2
    for _ in range(260):
        c, d = b - ratio * (b - a), a + ratio * (b - a)
        fc, fd = fn(c), fn(d)
        if fc is None or fd is None:
            return None
        if sign * fc > sign * fd:
            b = d
        else:
            a = c
    return (a + b) / 2


def strict_turn(fn, x, sign):
    """A true, continuous local extremum: it beats both sides at every scale, and does not jump."""
    value = fn(x)
    if value is None:
        return False
    for h in ("1e-3", "1e-6", "1e-12"):
        for s in (-1, 1):
            other = fn(x + s * D(h))
            if other is None or not sign * (value - other) > 0:
                return False
            if abs(value - other) > D(h).sqrt() * 100:
                return False
    return True


def matches(found, expected, kind, ids):
    return any(
        kind in point["kinds"]
        and point["ids"] == ids
        and close_to(closed(point["x"]), found, D("1e-9"))
        for point in expected
    )


def scan(record):
    """Points the fixture would have missed, as messages; empty when the fixture is complete."""
    view, expected = record["view"], record["points"]
    malformed = set(record.get("malformed", []))
    named = {f"r{i + 1}": text for i, text in enumerate(record["rows"])}
    rows = {name: Row(text) for name, text in named.items() if name not in malformed}
    count = 200_000
    shift = (math.sqrt(2) - 1) / 7  # off any round number, so no sample falls on a point exactly
    xs = [view["xMin"] + (view["xMax"] - view["xMin"]) * (i + shift) / count for i in range(count)]
    missed = []

    stretches = [
        (note["ids"], closed(note["from"]), closed(note["to"]))
        for note in record["notes"]
        if note["kind"] == "zero"
    ]

    def covered(x, ids):
        # Inside a stretch where the curve is zero, or the rows are equal: every x there is one.
        return any(on == ids and start <= x <= stop for on, start, stop in stretches)

    def listed(found, kind, ids):
        # A point, or where the place it closes in on has no value, a gap note there.
        if kind in ("root", "intersection") and covered(found, ids):
            return True
        place = hole([rows[i] for i in ids], found)
        if place is not None:
            return gap_listed(record, place, ids)
        return matches(found, expected, kind, ids)

    def zeros(name, values, exact, ids):
        for i in range(count - 1):
            a, b = values[i], values[i + 1]
            if a is None or b is None or a == 0 or (a > 0) == (b > 0):
                continue
            # A sign change of rounding inside a stretch the fixture says is zero: nothing to refine
            if covered(D(repr(xs[i])), ids) and covered(D(repr(xs[i + 1])), ids):
                continue
            found = refine_zero(exact, xs[i], xs[i + 1])
            if found is not None and not listed(found, name, ids):
                missed.append(f"{name} of {ids} near {found:.12f}")

    def turns(ids, values, exact, kinds):
        # Steps below the samples' rounding have no direction; a turn is a real step the other way.
        floor = 1e-12 * max(1.0, max((abs(v) for v in values if v is not None), default=1.0))
        last = None  # (index, rising) of the last real step since the curve was last undefined
        for i in range(count - 1):
            a, b = values[i], values[i + 1]
            if a is None or b is None:
                last = None
                continue
            step = b - a
            if abs(step) <= floor:
                continue
            rising = step > 0
            if last is None or last[1] == rising:
                last = (i, rising)
                continue
            start = last[0]
            last = (i, rising)
            if covered(D(repr(xs[start])), ids) and covered(D(repr(xs[i + 1])), ids):
                continue
            sign = -1 if rising else 1
            found = refine_turn(exact, xs[start], xs[i + 1], sign)
            if found is None or not strict_turn(exact, found, sign):
                continue
            kind = "maximum" if sign == 1 else "minimum"
            if kinds == "difference":
                # A turn of f - g that reaches zero is a touching intersection.
                touching = abs(exact(found)) <= D("1e-20")
                if touching and not listed(found, "intersection", ids):
                    missed.append(f"touching intersection of {ids} near {found:.12f}")
            elif not listed(found, kind, ids):
                missed.append(f"{kind} of {ids} near {found:.12f}")

    def ends(ids, values, exact):
        """Ends of a domain where the curve settles: endpoints of a row (roots too where it is 0),
        or of a pair's difference where it is 0 (intersections). An end the rows have no value at
        must be a gap note instead."""
        for i in range(1, count - 2):
            # The domain ends: two undefined samples on one side, two defined on the other.
            before, after = values[i - 1 : i + 1], values[i + 1 : i + 3]
            if all(v is None for v in before) and all(v is not None for v in after):
                inside, outside = D(repr(xs[i + 1])), D(repr(xs[i]))
            elif all(v is not None for v in before) and all(v is None for v in after):
                inside, outside = D(repr(xs[i])), D(repr(xs[i + 1]))
            else:
                continue
            for _ in range(220):
                mid = (inside + outside) / 2
                if exact(mid) is None:
                    outside = mid
                else:
                    inside = mid
            # Listed only where the curve settles on a value as it ends.
            near, nearer = exact(inside), exact(inside + (outside - inside) * D("-1e20"))
            if near is None or nearer is None or abs(near - nearer) >= D("1e-6"):
                continue
            zero = abs(near) <= D("1e-20")
            if len(ids) == 2 and not zero:
                continue
            kinds = ["intersection"] if len(ids) == 2 else ["endpoint"] + (["root"] if zero else [])
            if not all(listed(inside, kind, ids) for kind in kinds):
                missed.append(f"{'+'.join(kinds)} of {ids} near {inside:.12f}")

    for name, row in rows.items():
        values = [row.fast(x) for x in xs]
        zeros("root", values, row.at, [name])
        turns([name], values, row.at, "row")
        ends([name], values, row.at)
    names = list(rows)
    for i, first in enumerate(names):
        for second in names[i + 1 :]:
            f, g = rows[first], rows[second]

            def exact(x, f=f, g=g):
                a, b = f.at(x), g.at(x)
                return None if a is None or b is None else a - b

            fast = [f.fast(x) for x in xs]
            other = [g.fast(x) for x in xs]
            values = [None if a is None or b is None else a - b for a, b in zip(fast, other)]
            zeros("intersection", values, exact, [first, second])
            turns([first, second], values, exact, "difference")
            ends([first, second], values, exact)
    return missed


@pytest.mark.parametrize("record", records())
def test_every_listed_point_has_its_properties(record):
    malformed = set(record.get("malformed", []))
    rows = {}
    for i, text in enumerate(record["rows"]):
        name = f"r{i + 1}"
        if name in malformed:
            with pytest.raises(SyntaxError):
                parse(text)
            continue
        rows[name] = Row(text)
    for point in record["points"]:
        assert not malformed & set(point["ids"]), "a malformed row has a point"
        check_point(rows, point, record["view"])
    for note in record["notes"]:
        if note["kind"] in ("zero", "level", "gap") and ("from" in note or "at" in note):
            check_note(rows, note, record["view"])


@pytest.mark.parametrize("record", records())
def test_the_view_holds_no_point_the_fixture_misses(record):
    assert scan(record) == []


def test_the_pinned_texts_are_the_closed_forms_to_twelve_significant_digits():
    """A pinned twelve-digit number is its closed form rounded to twelve significant digits."""
    data = json.loads(CORPUS.read_text(encoding="utf-8"))
    for record in data["records"]:
        for point in record["points"]:
            if "text" not in point:
                continue
            printed = point["text"].strip("()").split(", ")
            for text, form in zip(printed, (point["x"], point["y"])):
                exact = closed(form)
                digits = len(re.sub(r"[^0-9]", "", text.split("e")[0]).lstrip("0"))
                where = f"{record['name']}: {text}"
                if digits >= 12:
                    assert D(text) == +exact.quantize(D(1).scaleb(exact.adjusted() - 11)), where
                else:
                    # Fewer digits: the closed form is that short, to the twelfth digit.
                    assert abs(D(text) - exact) <= D("1e-12") * max(D(1), abs(exact)), where
