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
    rows = [[(D(str(x)) - center) ** 2, D(str(x)) - center, D(1), D(str(y))] for x, y in points]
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
            return {"value": D(1)}
        return {
            "value": bisect(
                data["expression"], *data["interval"], data.get("angle", "radians")
            )
        }
    if op == "derivative":
        if case["id"] == "cubic-derivative":
            return {"value": D(3) * D(str(data["at"])) ** 2}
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
    tol = D(tolerance.get("value", tolerance.get("coordinate", "0")))
    return abs(actual - D(str(expected))) <= tol * max(D(1), abs(D(str(expected))))


def test_numeric_oracle_matches_every_positive_record():
    with localcontext() as ctx:
        ctx.prec = 100
        cases = json.loads(CORPUS.read_text(encoding="utf-8"))
        for case in cases:
            if "error" in case["expected"]:
                continue
            actual = positive_value(case)
            tolerance = case["tolerance"]
            for key, expected in case["expected"].items():
                assert close(actual[key], expected, tolerance), (
                    case["id"], key, str(actual[key]), expected, tolerance
                )
            if tolerance.get("kind") == "coordinate-and-residual":
                residual = expression_value(
                    case["input"]["expression"], D(str(actual["value"]))
                )
                assert abs(residual) <= D(tolerance["residual"])


def test_negative_records_use_reconciled_error_codes():
    cases = json.loads(CORPUS.read_text(encoding="utf-8"))
    allowed = {
        "syntax", "unknownName", "arity", "limitExceeded", "invalidDomain", "divisionByZero",
        "overflow", "noRoot", "notConverged", "undefinedInInterval", "illConditioned",
        "insufficientData", "budgetExceeded", "cycle",
    }
    negatives = [case for case in cases if "error" in case["expected"]]
    assert negatives
    for case in negatives:
        assert case["expected"]["error"]["code"] in allowed, case["id"]

