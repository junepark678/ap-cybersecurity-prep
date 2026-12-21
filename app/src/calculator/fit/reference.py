"""Regenerate expected fits using 90-digit normal equations and elimination."""

import json
from decimal import Decimal as D
from decimal import localcontext

CASES = [
    ("linear exact", "linear", [(0, 5), (1, 3), (2, 1)], 4),
    ("linear noisy", "linear", [(1, 2), (2, 3), (3, 5), (4, 4), (5, 6)], 6),
    ("linear repeated x", "linear", [(0, 1), (1, 2), (1, 4), (3, 8)], 2),
    ("quadratic exact", "quadratic", [(-1, 3), (0, 2), (1, 7)], 2),
    ("quadratic noisy", "quadratic", [(-2, 10), (-1, 5), (0, 3), (1, 4), (2, 10)], 3),
    ("quadratic years", "quadratic", [(2000, 999999), (2001, 1000003), (2002, 1000010),
                                      (2003, 1000022), (2004, 1000038)], 2005),
    ("quadratic offset", "quadratic", [(100000000, 2), (100000001, 5), (100000002, 10),
                                       (100000003, 17), (100000004, 26)], 100000005),
    ("exponential exact", "exponential", [(0, 2), (1, 4), (2, 8)], 3),
    ("exponential noisy", "exponential", [(0, 2), (1, 3), (2, 8), (3, 12), (4, 32)], 5),
    ("exponential years", "exponential", [(1998, 998001), (1999, 999003), (2000, 1000000),
                                         (2001, 1001004), (2002, 1002003)], 2005),
]


def reference(name, model, points, at):
    power = 2 if model == "quadratic" else 1
    xs = [D(x) for x, _ in points]
    ys = [D(y).ln() if model == "exponential" else D(y) for _, y in points]
    # Augmented normal system XᵀX | Xᵀy, with x in its original coordinates.
    matrix = [
        [sum((x ** (row + col) if row + col else D(1)) for x in xs) for col in range(power + 1)]
        + [sum((x**row if row else D(1)) * y for x, y in zip(xs, ys, strict=True))]
        for row in range(power + 1)
    ]
    for col in range(power + 1):
        matrix[col] = [item / matrix[col][col] for item in matrix[col]]
        for row in range(power + 1):
            if row != col:
                factor = matrix[row][col]
                matrix[row] = [
                    item - factor * pivot
                    for item, pivot in zip(matrix[row], matrix[col], strict=True)
                ]
    coefficients = [row[-1] for row in matrix]

    def evaluate(x):
        powers = (D(1), x, x * x)
        return sum(value * powers[index] for index, value in enumerate(coefficients))

    total = sum((y - sum(ys) / len(ys)) ** 2 for y in ys)
    residual = sum((y - evaluate(x)) ** 2 for x, y in zip(xs, ys, strict=True))
    r2 = 1 - residual / total
    prediction = evaluate(D(at))
    if model == "quadratic":
        c, b, a = coefficients
        expected = {"a": a, "b": b, "c": c, "r2": r2}
    elif model == "exponential":
        a, b = coefficients
        expected = {"a": a.exp(), "b": b.exp(), "r2": r2}
        prediction = prediction.exp()
    else:
        b, m = coefficients
        expected = {"m": m, "b": b, "r": r2.sqrt().copy_sign(m), "r2": r2}

    return {
        "name": name, "model": model, "points": points, "at": at,
        "coefficients": {key: float(value) for key, value in expected.items()},
        "prediction": float(prediction),
    }


if __name__ == "__main__":
    with localcontext() as context:
        context.prec = 90
        print(json.dumps([reference(*case) for case in CASES], indent=2))
