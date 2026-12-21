"""Independent stdlib-only oracle for the graph curves corpus (#363).

Checks app/src/calculator/plot/curves-corpus.json without the app. Rows are calculator text and are
evaluated with Decimal at 60 digits (sine and cosine from their series, pi from a constant).

Piecewise functions: each piece is read from the braces and its comparison chain is evaluated. The
function is sampled a hair (1e-20) left of, at and right of every bound that appears in a condition,
and the piece that applies at each of the three is noted. Where the same piece applies at all three
the place is smooth and carries no end; otherwise the piece on each side ends there, closed when it
also applies at the place and open when not, and a piece that applies only at the place is a closed
point. The ends so found must be exactly the ends the fixture lists, and each value the fixture
lists must be what the function gives (or no value). The pieces drawn are counted by walking between
the bounds and joining two stretches only where the function is defined at the bound and agrees with
both sides.

Paths: the range is read from the row (one turn when none is written, in the angle unit of the
fixture), every listed sample is recomputed (a polar point from r and the angle, converted from
degrees), the invariant the fixture names (circle, line, cardioid) is checked at 400 parameter
values of the range, and the places where the path has no value are found on a lattice and must be
the listed gaps. Sums and sequences are computed term by term. Each refused row is classified by
its own rule: a condition that is not x against numbers, a range of one bound, a downward or too
long range, a term count over the limit read from limits.ts, a bound that is not whole, a
misplaced index name, an unconditioned piece before the last.
"""

import ast
import json
import re
from decimal import Decimal, getcontext
from pathlib import Path

import pytest

ROOT = Path(__file__).parents[1] / "app/src/calculator"
CORPUS = ROOT / "plot/curves-corpus.json"
getcontext().prec = 60
D = Decimal
PI = D("3.14159265358979323846264338327950288419716939937510582097494")
DELTA = D("1e-20")
COMPARISON = re.compile(r"(<=|>=|<|>|=)")

DATA = json.loads(CORPUS.read_text())
DEFAULT_TOLERANCE = D(DATA["defaults"]["tolerance"])
VIEW = DATA["defaults"]["view"]


class Undefined(Exception):
    """An expression has no real value here."""


class Unsupported(Exception):
    """A row the graph refuses; args are (reason, code)."""


def sin_cos(value):
    """Sine and cosine of an angle in radians: the Taylor series after reducing by whole turns."""
    turn = 2 * PI
    value = value - turn * (value / turn).to_integral_value(rounding="ROUND_FLOOR")
    sin_total = cos_total = D(0)
    term = D(1)
    for k in range(0, 80):
        # term holds value^k / k!
        if k % 4 == 0:
            cos_total += term
        elif k % 4 == 1:
            sin_total += term
        elif k % 4 == 2:
            cos_total -= term
        else:
            sin_total -= term
        term = term * value / (k + 1)
    return sin_total, cos_total


def python_text(source):
    """Calculator syntax as Python: ^ is a power, 2t and 2(t+1) multiply."""
    text = source.replace("^", "**")
    text = re.sub(r"(\d)\s*(?=[a-z(])", r"\1*", text)
    return re.sub(r"\)\s*(?=[a-z\d(])", ")*", text)


def parse(source):
    text = python_text(source.strip())
    tree = ast.parse(text, mode="eval").body
    for node in ast.walk(tree):
        if isinstance(node, ast.Constant):
            node.digits = ast.get_source_segment(text, node)
    return tree


def names_in(source):
    return set(re.findall(r"[a-z]+", source)) - {"sin", "cos", "sqrt", "sum", "seq"}


def evaluate(tree, env):
    def visit(node, scope):
        if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)):
            return D(getattr(node, "digits", None) or str(node.value))
        if isinstance(node, ast.Name):
            if node.id == "pi" and node.id not in scope:
                return PI
            if node.id not in scope:
                raise KeyError(node.id)
            return scope[node.id]
        if isinstance(node, ast.UnaryOp) and isinstance(node.op, (ast.USub, ast.UAdd)):
            value = visit(node.operand, scope)
            return -value if isinstance(node.op, ast.USub) else value
        if isinstance(node, ast.BinOp):
            left, right = visit(node.left, scope), visit(node.right, scope)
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
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Name):
            name = node.func.id
            if name in ("sin", "cos"):
                angle = visit(node.args[0], scope)
                if scope.get("__angle__") == "degrees":
                    angle = angle * PI / 180
                sine, cosine = sin_cos(angle)
                return sine if name == "sin" else cosine
            if name == "floor":
                return visit(node.args[0], scope).to_integral_value(rounding="ROUND_FLOOR")
            if name == "sqrt":
                value = visit(node.args[0], scope)
                if value < 0:
                    raise Undefined
                return value.sqrt()
            if name in ("sum", "seq"):
                index = node.args[1].id
                low, high = visit(node.args[2], scope), visit(node.args[3], scope)
                assert low == low.to_integral_value() and high == high.to_integral_value()
                total = D(0)
                for k in range(int(low), int(high) + 1):
                    total += visit(node.args[0], {**scope, index: D(k)})
                return total
        raise ValueError(f"unsupported {ast.dump(node)}")

    return visit(tree, env)


def value_of(source, env=None):
    return evaluate(parse(source), env or {})


def environment(rows):
    """The `name = number` rows of a fixture, in order."""
    env = {}
    for row in rows:
        match = re.fullmatch(r"\s*([a-z]+)\s*=\s*([^=<>]+?)\s*", row)
        if match and "(" not in match.group(1):
            env[match.group(1)] = value_of(match.group(2), env)
    return env


def target(rows):
    """The row that is plotted: the last one."""
    return rows[-1]


def close(actual, expected, tolerance=DEFAULT_TOLERANCE):
    expected = D(expected)
    return abs(actual - expected) <= tolerance * max(D(1), abs(expected))


# ---------------------------------------------------------------- piecewise


def split_top(text, separator):
    """Split at a separator outside parentheses."""
    parts, depth, start = [], 0, 0
    for at, char in enumerate(text):
        if char == "(":
            depth += 1
        elif char == ")":
            depth -= 1
        elif char == separator and depth == 0:
            parts.append(text[start:at])
            start = at + 1
    parts.append(text[start:])
    return parts


def pieces_of(row):
    """Each piece as (operands, operators, value source); operands None for a bare piece."""
    text = row.strip()
    if text.startswith("y"):
        text = text.split("=", 1)[1].strip()
    assert text.startswith("{") and text.endswith("}"), row
    out = []
    for piece in split_top(text[1:-1], ","):
        if len(split_top(piece, ":")) == 1:
            out.append((None, None, piece.strip()))
            continue
        condition, value = split_top(piece, ":")
        parts = COMPARISON.split(condition)
        out.append(([p.strip() for p in parts[0::2]], parts[1::2], value.strip()))
    return out


def holds(operands, ops, x, env):
    if operands is None:
        return True
    values = [value_of(o, {**env, "x": x}) for o in operands]
    for op, left, right in zip(ops, values, values[1:]):
        if not {
            "<": left < right,
            "<=": left <= right,
            ">": left > right,
            ">=": left >= right,
            "=": left == right,
        }[op]:
            return False
    return True


def piece_at(pieces, x, env):
    """Index of the first piece that applies at x, or None."""
    for index, (operands, ops, _) in enumerate(pieces):
        if holds(operands, ops, x, env):
            return index
    return None


def f_at(pieces, x, env):
    index = piece_at(pieces, x, env)
    if index is None:
        return None, None
    try:
        return index, value_of(pieces[index][2], {**env, "x": x})
    except Undefined:
        return index, None


def places(pieces, env):
    """Every bound written in a condition: the operands that do not mention x."""
    found = set()
    for operands, _, _ in pieces:
        for operand in operands or []:
            if "x" not in names_in(operand):
                found.add(value_of(operand, env))
    return sorted(found)


def ends_of(pieces, env):
    """The ends of pieces as sorted (x, y, closed): an open end under a closed one is dropped."""
    marks = {}
    for b in places(pieces, env):
        left, here, right = (f_at(pieces, b + off, env) for off in (-DELTA, D(0), DELTA))
        if left[0] == here[0] == right[0]:
            continue
        for side, (index, value) in (("left", left), ("here", here), ("right", right)):
            if index is None or value is None:
                continue
            closed = side == "here" or index == here[0]
            key = (b, round(value, 12))
            marks[key] = marks.get(key, False) or closed
    return sorted((x, y, closed) for (x, y), closed in marks.items())


def drawn_pieces(pieces, env):
    """How many connected stretches the function has inside the view."""
    bounds = (
        [D(VIEW["xMin"])]
        + [b for b in places(pieces, env) if VIEW["xMin"] < b < VIEW["xMax"]]
        + [D(VIEW["xMax"])]
    )
    stretches = []
    for low, high in zip(bounds, bounds[1:]):
        _, value = f_at(pieces, (low + high) / 2, env)
        stretches.append(value is not None)
    count = 0
    for at, present in enumerate(stretches):
        if not present:
            continue
        joined = False
        if at > 0 and stretches[at - 1]:
            b = bounds[at]
            _, here = f_at(pieces, b, env)
            _, left = f_at(pieces, b - DELTA, env)
            _, right = f_at(pieces, b + DELTA, env)
            joined = (
                here is not None
                and abs(here - left) < D("1e-12")
                and abs(here - right) < D("1e-12")
            )
        count += 0 if joined else 1
    return count


def jump_places(pieces, env):
    """Where the two sides differ in value or only one has a value: the curve must be cut."""
    cuts = []
    for b in places(pieces, env):
        _, left = f_at(pieces, b - DELTA, env)
        _, here = f_at(pieces, b, env)
        _, right = f_at(pieces, b + DELTA, env)
        continuous = (
            None not in (left, here, right)
            and abs(here - left) < D("1e-12")
            and abs(here - right) < D("1e-12")
        )
        if not continuous and left is not None and right is not None:
            cuts.append(b)
        elif not continuous and (left is None) != (right is None):
            cuts.append(b)
    return cuts


PIECEWISE = [r for r in DATA["records"] if r["kind"] == "piecewise"]


@pytest.mark.parametrize("record", PIECEWISE, ids=lambda r: r["name"])
def test_piecewise(record):
    env = environment(record["rows"][:-1])
    pieces = pieces_of(target(record["rows"]))
    listed = sorted((D(m["x"]), D(m["y"]), m["closed"]) for m in record["marks"])
    found = ends_of(pieces, env)
    assert len(found) == len(listed), (found, listed)
    for (fx, fy, fc), (lx, ly, lc) in zip(found, listed):
        assert fx == lx and close(fy, ly) and fc == lc, (found, listed)
    for sample in record["values"]:
        _, value = f_at(pieces, D(sample["x"]), env)
        if sample["y"] is None:
            assert value is None, sample
        else:
            assert value is not None and close(value, sample["y"]), sample
    assert drawn_pieces(pieces, env) == record["segments"]
    # Each place the fixture lists is a place where the function really is cut, and each place where
    # both sides have a value and the values differ is listed.
    cut = {b for b in jump_places(pieces, env) if VIEW["xMin"] < b < VIEW["xMax"]}
    listed_jumps = {D(j) for j in record["jumps"]}
    assert listed_jumps <= cut, (cut, listed_jumps)
    for b in cut:
        _, left = f_at(pieces, b - DELTA, env)
        _, right = f_at(pieces, b + DELTA, env)
        if left is not None and right is not None and abs(left - right) > D("1e-12"):
            assert b in listed_jumps, b


# ---------------------------------------------------------------- paths


def path_parts(row):
    """((x source, y source) or r source, range operands or None)."""
    text, _, rng = row.partition(":")
    text = text.strip()
    if text.startswith("("):
        inner = text[1:-1]
        x_source, y_source = split_top(inner, ",")
        return ("xy", x_source, y_source), (rng.strip() or None)
    return ("polar", text.split("=", 1)[1].strip(), None), (rng.strip() or None)


def read_range(text, angle, env, variable):
    if text is None:
        turn = D(360) if angle == "degrees" else 2 * PI
        return D(0), turn, True, True
    parts = COMPARISON.split(text)
    operands, ops = [p.strip() for p in parts[0::2]], parts[1::2]
    assert operands[1] == variable and len(ops) == 2, text
    return (
        value_of(operands[0], env),
        value_of(operands[2], env),
        ops[0] == "<=",
        ops[1] == "<=",
    )


def point_at(kind, parts, parameter, angle, env, variable):
    scope = {**env, variable: parameter, "__angle__": angle}
    if kind == "xy":
        return value_of(parts[0], scope), value_of(parts[1], scope), None
    radius = value_of(parts[0], scope)
    radians = parameter * PI / 180 if angle == "degrees" else parameter
    sine, cosine = sin_cos(radians)
    return radius * cosine, radius * sine, radius


def on_curve(on, x, y):
    if "circle" in on:
        return abs((x * x + y * y).sqrt() - D(on["circle"])) < D("1e-40")
    if "line" in on:
        return abs(y - (D(on["line"]["m"]) * x + D(on["line"]["b"]))) < D("1e-40")
    s = x * x + y * y
    return abs((s - x) ** 2 - s) < D("1e-40")


PATHS = [r for r in DATA["records"] if r["kind"] in ("parametric", "polar")]


@pytest.mark.parametrize("record", PATHS, ids=lambda r: f"{r['kind']}: {r['name']}")
def test_path(record):
    angle = record.get("angle", "radians")
    env = environment(record["rows"][:-1])
    (kind, *parts), range_text = path_parts(target(record["rows"]))
    variable = "theta" if record["kind"] == "polar" else "t"
    low, high, low_closed, high_closed = read_range(range_text, angle, env, variable)
    expected = record["range"]
    assert close(low, expected["from"]) and close(high, expected["to"])
    assert (low_closed, high_closed) == (expected["fromClosed"], expected["toClosed"])
    for sample in record["samples"]:
        x, y, radius = point_at(kind, parts, D(sample["parameter"]), angle, env, variable)
        assert close(x, sample["x"]) and close(y, sample["y"]), sample
        if "r" in sample:
            assert close(radius, sample["r"]), sample
    if "on" in record:
        for k in range(401):
            parameter = low + (high - low) * k / 400
            try:
                x, y, _ = point_at(kind, parts, parameter, angle, env, variable)
            except Undefined:
                continue
            assert on_curve(record["on"], x, y), parameter
    for end in record.get("ends", []):
        parameter = low if end is record["ends"][0] else high
        x, y, _ = point_at(kind, parts, parameter, angle, env, variable)
        assert close(x, end["x"]) and close(y, end["y"])
        assert end["closed"] == (low_closed if parameter == low else high_closed)
    # Where the path has no value or jumps: on a lattice of the range (an eighth of a unit apart in
    # the fixtures), a point is a break when it has no value, or when the path a hair to either side
    # of it (inside the range) is at a different place. Those are the listed gaps; the pieces are
    # the stretches of positive length between them.
    breaks = []
    for k in range(0, 8 * 4 + 1):
        parameter = low + (high - low) * k / 32
        try:
            here = point_at(kind, parts, parameter, angle, env, variable)
        except Undefined:
            breaks.append(parameter)
            continue
        for offset in (-DELTA, DELTA):
            if not low <= parameter + offset <= high:
                continue
            try:
                side = point_at(kind, parts, parameter + offset, angle, env, variable)
            except Undefined:
                continue
            if abs(side[0] - here[0]) > D("1e-12") or abs(side[1] - here[1]) > D("1e-12"):
                breaks.append(parameter)
                break
    listed = [D(g) for g in record["gaps"]]
    assert len(breaks) == len(listed), (breaks, listed)
    for gap, expected_gap in zip(breaks, listed):
        assert abs(gap - expected_gap) < D("1e-6")
    edges = [low] + [b for b in breaks if low < b < high] + [high]
    assert record["segments"] == sum(1 for a, b in zip(edges, edges[1:]) if b > a)


# ---------------------------------------------------------------- sums and sequences


@pytest.mark.parametrize(
    "case",
    [(s, r["name"]) for r in DATA["records"] if r["kind"] == "sum" for s in r["sums"]],
    ids=lambda c: c[0].get("row") or " | ".join(c[0]["rows"]),
)
def test_sum(case):
    sample, _ = case
    rows = sample.get("rows") or [sample["row"]]
    env = environment(rows[:-1])
    assert close(value_of(rows[-1], env), sample["value"], D("1e-12"))


@pytest.mark.parametrize(
    "case",
    [
        (s, r.get("angle", "radians"))
        for r in DATA["records"]
        if r["kind"] == "sequence"
        for s in r["sequences"]
    ],
    ids=lambda c: c[0]["row"],
)
def test_sequence(case):
    case, angle = case
    match = re.fullmatch(r"seq\((.*),\s*([a-z]+),\s*([^,]+),\s*([^,]+)\)", case["row"])
    term, index, low, high = match.groups()
    tree, terms, undefined = parse(term), [], []
    for n in range(int(value_of(low)), int(value_of(high)) + 1):
        try:
            terms.append((str(n), evaluate(tree, {index: D(n), "__angle__": angle})))
        except Undefined:
            undefined.append(str(n))
    assert [n for n, _ in terms] == [n for n, _ in case["terms"]]
    for (_, got), (_, want) in zip(terms, case["terms"]):
        assert close(got, want)
    assert undefined == case["undefined"]


# ---------------------------------------------------------------- refusals


def limit(name):
    return int(
        re.search(rf"{name}:\s*([\d_]+)", (ROOT / "limits.ts").read_text())
        .group(1)
        .replace("_", "")
    )


def whole(value):
    return value == value.to_integral_value()


def classify(row):
    """The (reason, code) the graph or the calculator must give for a row, by rule alone."""
    text = row.strip()
    if text.startswith(("sum(", "seq(")):
        kind = text[:3]
        args = split_top(text[4:-1], ",")
        if not re.fullmatch(r"\s*[a-z]+\s*", args[1]):
            return ("failure", "syntax")
        low, high = value_of(args[2]), value_of(args[3])
        if not (whole(low) and whole(high)):
            return ("failure", "invalidDomain")
        count = int(high - low) + 1
        if count > limit("maxSumTerms" if kind == "sum" else "maxSequenceTerms"):
            return ("failure", "limitExceeded")
        return ("ok", None)
    if text.startswith("{"):
        pieces = pieces_of(text)
        if any(operands is None for operands, _, _ in pieces[:-1]):
            return ("failure", "syntax")
        for operands, ops, _ in pieces:
            if operands is None:
                continue
            with_x = [o for o in operands if "x" in names_in(o)]
            if len(with_x) != 1 or with_x[0] != "x":
                return ("unsupported", None)
            directions = {
                "<" if op in ("<", "<=") else ">" if op in (">", ">=") else "=" for op in ops
            }
            if len(directions) != 1:
                return ("unsupported", None)
        return ("ok", None)
    if text.startswith("("):
        _, range_text = path_parts(text)
        if range_text is None:
            return ("ok", None)
        parts = COMPARISON.split(range_text)
        if len(parts) != 5:
            return ("unsupported", None)
        low, high = value_of(parts[0]), value_of(parts[4])
        if low >= high:
            return ("failure", "invalidDomain")
        if max(abs(low), abs(high)) > limit_paths():
            return ("failure", "limitExceeded")
        return ("ok", None)
    raise AssertionError(row)


def limit_paths():
    return float(
        re.search(r"maxRange:\s*([\d_.e]+)", (ROOT / "plot/paths.ts").read_text())
        .group(1)
        .replace("_", "")
    )


REJECTS = [
    (r["row"], r) for rec in DATA["records"] if rec["kind"] == "rejects" for r in rec["rejects"]
]


@pytest.mark.parametrize("row,reject", REJECTS, ids=[r for r, _ in REJECTS])
def test_rejected(row, reject):
    reason, code = classify(row)
    if reject["where"] == "calculator":
        assert (reason, code) == ("failure", reject["code"])
    else:
        assert reason == reject["reason"]
        if reject["reason"] == "failure":
            assert code == reject["code"]
    if "limit" in reject:
        assert reject["terms"] == limit(reject["limit"]) + 1


def test_every_claim_has_a_derivation():
    for record in DATA["records"]:
        if "derivation" in record:
            assert record["derivation"].strip()
        for key in ("sums", "sequences", "rejects"):
            for item in record.get(key, []):
                assert item["derivation"].strip()
