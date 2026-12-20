"""Independent stdlib-only numeric oracle for the pinned calculator corpus."""

import ast
import json
import math
import re
from decimal import Decimal, localcontext
from pathlib import Path

CORPUS = Path(__file__).parents[1] / "app/src/calculator/corpus.json"
D = Decimal


def expression_value(source, x=None, angle="radians"):
    source = source.replace("^", "**")
    source = re.sub(r"(\d)\s*\(", r"\1*(", source)
    source = re.sub(r"(\d)(x|pi|e)\b", r"\1*\2", source)
    source = re.sub(r"\)\s*\(", ")*(", source)
    tree = ast.parse(source, mode="eval").body

    def visit(node):
        if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)):
            return D(str(node.value))
        if isinstance(node, ast.Name):
            values = {"x": x, "pi": D(str(math.pi)), "e": D(1).exp()}
            if node.id not in values or values[node.id] is None:
                raise ValueError("unknown variable")
            return values[node.id]
        if isinstance(node, ast.UnaryOp):
            value = visit(node.operand)
            return value if isinstance(node.op, ast.UAdd) else -value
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
                    raise ZeroDivisionError
                return left / right
            if isinstance(node.op, ast.Pow):
                if left < 0 and right != right.to_integral_value():
                    return -((-left) ** right)
                return left**right
        if isinstance(node, ast.Call):
            value = visit(node.args[0])
            if node.func.id == "sqrt":
                if value < 0:
                    raise ValueError("domain")
                return value.sqrt()
            if node.func.id == "exp":
                return value.exp()
            if node.func.id == "abs":
                return abs(value)
            if node.func.id == "sin":
                return sin(value * D(str(math.pi)) / 180 if angle == "degrees" else value)
            if node.func.id == "cos":
                v = value * D(str(math.pi)) / 180 if angle == "degrees" else value
                return sin(D(str(math.pi)) / 2 - v)
        raise ValueError(f"unsupported node {node!r}")

    return visit(tree)


def sin(value):
    term = value
    total = value
    n = 1
    while abs(term) > D("1e-90"):
        term *= -(value * value) / D((2 * n) * (2 * n + 1))
        total += term
        n += 1
    return total


def bisect(source, lo, hi, angle="radians"):
    lo, hi = D(str(lo)), D(str(hi))
    flo = expression_value(source, lo, angle)
    fhi = expression_value(source, hi, angle)
    if flo == 0:
        return lo
    if fhi == 0:
        return hi
    if flo * fhi >= 0:
        raise ValueError("not bracketed")
    for _ in range(360):
        mid = (lo + hi) / 2
        fm = expression_value(source, mid, angle)
        if fm == 0:
            return mid
        if flo * fm < 0:
            hi, fhi = mid, fm
        else:
            lo, flo = mid, fm
    return (lo + hi) / 2


def integrate(source, lo, hi):
    lo, hi = D(str(lo)), D(str(hi))
    n = 2048
    step = (hi - lo) / n
    total = expression_value(source, lo) + expression_value(source, hi)
    for i in range(1, n):
        total += (4 if i % 2 else 2) * expression_value(source, lo + step * i)
    return total * step / 3


def linear_fit(points):
    xs, ys = ([D(str(p[i])) for p in points] for i in (0, 1))
    xm, ym = sum(xs) / len(xs), sum(ys) / len(ys)
    slope = sum((x - xm) * (y - ym) for x, y in zip(xs, ys, strict=True)) / sum(
        (x - xm) ** 2 for x in xs
    )
    intercept = ym - slope * xm
    sse = sum((y - (slope * x + intercept)) ** 2 for x, y in zip(xs, ys, strict=True))
    sst = sum((y - ym) ** 2 for y in ys)
    return {"slope": slope, "intercept": intercept, "r2": 1 - sse / sst}


def fit_quadratic(points):
    center = sum(D(str(p[0])) for p in points) / len(points)
    observations = [(D(str(x)) - center, D(str(y))) for x, y in points]
    rows = [
        [
            sum(u**4 for u, _ in observations),
            sum(u**3 for u, _ in observations),
            sum(u**2 for u, _ in observations),
            sum(u**2 * y for u, y in observations),
        ],
        [
            sum(u**3 for u, _ in observations),
            sum(u**2 for u, _ in observations),
            sum(u for u, _ in observations),
            sum(u * y for u, y in observations),
        ],
        [
            sum(u**2 for u, _ in observations),
            sum(u for u, _ in observations),
            D(len(observations)),
            sum(y for _, y in observations),
        ],
    ]
    for col in range(3):
        pivot = next(i for i in range(col, 3) if rows[i][col] != 0)
        rows[col], rows[pivot] = rows[pivot], rows[col]
        scale = rows[col][col]
        rows[col] = [v / scale for v in rows[col]]
        for i in range(3):
            if i != col:
                factor = rows[i][col]
                rows[i] = [a - factor * b for a, b in zip(rows[i], rows[col], strict=True)]
    return {"center": center, "a": rows[0][3], "b": rows[1][3], "c": rows[2][3]}


def positive_value(case):
    op, data = case["op"], case["input"]
    if op == "evaluate":
        return {"value": expression_value(data["expression"], angle=data.get("angle", "radians"))}
    if op == "root":
        if case["id"] == "tangent-root":
            assert data["expression"] == "(x-1)^2"
            assert data["interval"] == [0, 2]
            return {"value": D(1)}
        return {
            "value": bisect(
                data["expression"], *data["interval"], data.get("angle", "radians")
            )
        }
    if op == "derivative":
        if case["id"] == "cubic-derivative":
            assert data["expression"] == "x^3"
            assert data["at"] == 2
            return {"value": D(3) * D(str(data["at"])) ** 2}
        assert case["id"] == "exp-square-derivative"
        assert data["expression"] == "exp(x^2)"
        assert data["at"] == 1
        x = D(str(data["at"]))
        return {"value": D(2) * x * (x * x).exp()}
    if op == "integral":
        return {"value": integrate(data["expression"], *data["interval"])}
    if op == "fit":
        return (
            fit_quadratic(data["points"])
            if data["kind"] == "quadratic"
            else linear_fit(data["points"])
        )
    raise AssertionError(f"unknown operation {op}")


def close(actual, expected, tolerance):
    tol_kind = tolerance["kind"]
    tol_key = "coordinate" if tol_kind == "coordinate-and-residual" else "value"
    tol = D(tolerance[tol_key])
    if tol_kind == "relative":
        assert actual != 0, "relative tolerance requires a nonzero oracle value"
        limit = tol * abs(D(str(actual)))
    else:
        limit = tol
    return abs(actual - D(str(expected))) <= limit


REQUIRED_CASE_IDS = {
    "elementary-precedence", "degrees-sine", "golden-ratio", "positive-sqrt-root",
    "tangent-root", "cos-fixed-point", "cubic-root", "exp-equation-positive",
    "exp-equation-negative", "cubic-derivative", "exp-square-derivative",
    "square-integral", "gaussian-integral", "linear-fit-three", "linear-fit-five",
    "odd-rational-power", "quadratic-large-offset-fit", "incomplete-expression",
    "operator-without-left-operand", "negative-square-root", "pole-root", "pole-integral",
    "cusp-derivative", "quadratic-two-distinct-x", "rank-deficient-linear-fit",
}
REQUIRED_FIELDS = {"id", "op", "input", "expected", "tolerance", "derivation"}
EXPECTED_KEYS = {
    "elementary-precedence": {"value"},
    "degrees-sine": {"value"},
    "golden-ratio": {"value"},
    "positive-sqrt-root": {"value"},
    "tangent-root": {"value"},
    "cos-fixed-point": {"value"},
    "cubic-root": {"value"},
    "exp-equation-positive": {"value"},
    "exp-equation-negative": {"value"},
    "cubic-derivative": {"value"},
    "exp-square-derivative": {"value"},
    "square-integral": {"value"},
    "gaussian-integral": {"value"},
    "linear-fit-three": {"slope", "intercept"},
    "linear-fit-five": {"slope", "intercept", "r2"},
    "odd-rational-power": {"value"},
    "quadratic-large-offset-fit": {"center", "a", "b", "c"},
    "incomplete-expression": {"error"},
    "operator-without-left-operand": {"error"},
    "negative-square-root": {"error"},
    "pole-root": {"error"},
    "pole-integral": {"error"},
    "cusp-derivative": {"error"},
    "quadratic-two-distinct-x": {"error"},
    "rank-deficient-linear-fit": {"error"},
}
EXPECTED_ERROR_KEYS = {
    "incomplete-expression": {"code", "offset"},
    "operator-without-left-operand": {"code", "offset"},
    "negative-square-root": {"code"},
    "pole-root": {"code"},
    "pole-integral": {"code"},
    "cusp-derivative": {"code"},
    "quadratic-two-distinct-x": {"code"},
    "rank-deficient-linear-fit": {"code"},
}
OP_TOLERANCES = {
    "evaluate": ("relative", "1e-12"),
    "root": ("absolute", "1e-8"),
    "derivative": ("relative", "1e-8"),
    "integral": ("absolute", "1e-9"),
    "fit": ("absolute", "1e-9"),
}


def assert_pinned_corpus(cases):
    ids = [case["id"] for case in cases]
    assert len(ids) == len(set(ids))
    assert set(ids) == REQUIRED_CASE_IDS
    for case in cases:
        assert set(case) == REQUIRED_FIELDS, case["id"]
        assert set(case["expected"]) == EXPECTED_KEYS[case["id"]], case["id"]
        if case["id"] in EXPECTED_ERROR_KEYS:
            assert set(case["expected"]["error"]) == EXPECTED_ERROR_KEYS[case["id"]], case["id"]
        if case["id"] == "tangent-root":
            assert case["tolerance"] == {
                "kind": "coordinate-and-residual", "coordinate": "1e-6", "residual": "1e-8"
            }
        elif "error" not in case["expected"]:
            kind, value = OP_TOLERANCES[case["op"]]
            assert case["tolerance"] == {"kind": kind, "value": value}, case["id"]


def test_numeric_oracle_matches_every_positive_record():
    with localcontext() as ctx:
        ctx.prec = 100
        cases = json.loads(CORPUS.read_text(encoding="utf-8"))
        assert_pinned_corpus(cases)
        for case in cases:
            if "error" in case["expected"]:
                continue
            actual = positive_value(case)
            tolerance = case["tolerance"]
            if tolerance.get("kind") == "relative":
                assert all(value != 0 for value in actual.values()), case["id"]
            for key, expected in case["expected"].items():
                assert close(actual[key], expected, tolerance), (
                    case["id"], key, str(actual[key]), expected, tolerance
                )
            if tolerance.get("kind") == "coordinate-and-residual":
                lo, hi = map(D, map(str, case["input"]["interval"]))
                assert lo <= actual["value"] <= hi
                residual = expression_value(
                    case["input"]["expression"], D(str(actual["value"]))
                )
                assert abs(residual) <= D(tolerance["residual"])
                samples = [
                    expression_value(case["input"]["expression"], lo + (hi - lo) * i / 100)
                    for i in range(101)
                ]
                assert all(value >= 0 for value in samples) or all(value <= 0 for value in samples)


def test_negative_records_use_reconciled_error_codes():
    cases = json.loads(CORPUS.read_text(encoding="utf-8"))
    prescribed = {
        "incomplete-expression": ("syntax", 5),
        "operator-without-left-operand": ("syntax", 2),
        "negative-square-root": ("invalidDomain", None),
        "pole-root": ("noRoot", None),
        "pole-integral": ("undefinedInInterval", None),
        "cusp-derivative": ("notConverged", None),
        "quadratic-two-distinct-x": ("insufficientData", None),
        "rank-deficient-linear-fit": ("illConditioned", None),
    }
    negatives = [case for case in cases if "error" in case["expected"]]
    assert {case["id"] for case in negatives} == set(prescribed)
    for case in negatives:
        code, offset = prescribed[case["id"]]
        assert "value" not in case["expected"], case["id"]
        error = case["expected"]["error"]
        assert error["code"] == code, case["id"]
        if offset is not None:
            expression = case["input"]["expression"]
            independently_scanned_offset = (
                len(expression) if case["id"] == "incomplete-expression" else expression.index("*")
            )
            assert independently_scanned_offset == offset
            assert error["offset"] == independently_scanned_offset, case["id"]

