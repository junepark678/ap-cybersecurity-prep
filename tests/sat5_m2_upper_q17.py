"""Independent mathematical checks for SAT-5 module 2 upper questions 17–22."""

from __future__ import annotations

from copy import deepcopy
from fractions import Fraction
from typing import Any

import pytest
import sat_form_checks as checks


def _base(n: int) -> dict[str, Any]:
    return checks.load(f"sat-5-m2-upper-q{n}")


def q17(item: dict[str, Any] | None = None) -> dict[str, Any]:
    item = _base(17) if item is None else item
    ln, ld, a, off, den, count = checks.inputs(
        item, "lower_num", "lower_den", "coef", "offset", "den", "count",
        task=(
            r"What is the least integer \(k\) for which "
            r"\(-\frac{5}{2}<\frac{3x-1}{5}\leq\frac{k}{5}\) "
            r"holds for exactly 19 integer values of \(x\)?"
        ),
        bindings=[checks.bound(
            "stem",
            r"What is the least integer \(k\) for which \(-\frac{<<lower_num>>}{<<lower_den>>}<\frac{<<coef>>x-<<offset>>}{<<den>>}\leq\frac{k}{<<den>>}\) holds for exactly <<count>> integer values of \(x\)?",  # noqa: E501
        )],
    )
    checks.need(item["slot"]["calculator_use"] == "none", "calculator policy changed")
    lo = (1 - den * ln / ld) / a
    first = lo.numerator // lo.denominator + 1
    last = first + count - 1
    ans = a * last - off
    checks.need((lo, first, last, ans) == (Fraction(-23, 6), -3, 15, 44), "least bound disagrees")
    opts = checks.numeric_options(item)
    checks.keyed(item, [k for k, v in opts.items() if v == ans])
    rounded_first = lo.numerator // lo.denominator
    rounded_last = rounded_first + count - 1
    wrong = {
        "rounds-lower-bound-down": a * rounded_last - off,
        "treats-inclusive-upper-bound-as-strict": ans + 1,
        "counts-one-extra-integer": a * (last + 1) - off,
    }
    for d in item["distractors"]:
        checks.need(opts[d["option"]] == wrong[d["error"]], f"unreproduced {d['error']}")
    return checks.record(
        "exact", "First integer −3; 19 values end at 15, so k=44",
        ["count consecutive integers", "test the upper endpoint"], [Fraction(ans)],
    )


def q18(item: dict[str, Any] | None = None) -> dict[str, Any]:
    item = _base(18) if item is None else item
    c, d, e, f, g, h = checks.inputs(
        item,
        "c",
        "d",
        "e",
        "f",
        "g",
        "h",
        task="What is the value of 2a+3b?",
        bindings=[
            checks.bound(
                "stem",
                "The identity (x+a)(x−<<c>>)+(bx+<<d>>)(x+<<e>>)="
                "<<f>>x²+<<g>>x−<<h>> holds for every value of x, where a and b are constants. "
                "What is the value of 2a+3b?",
            )
        ],
    )
    # Infer the two unknown constants from the displayed identity.
    inferred_b = f - 1
    inferred_a = (d * e + h) / c
    quad = 1 + inferred_b
    linear = inferred_a - c + inferred_b * e + d
    const = -inferred_a * c + d * e
    ans = 2 * inferred_a + 3 * inferred_b
    checks.need(
        (quad, linear, const, inferred_a, inferred_b, ans) == (4, 13, -7, 5, 3, 19),
        "coefficient identity disagrees",
    )
    checks.need(linear == g, "linear coefficient does not confirm the identity")
    key = checks.entry_checks(item, [ans])
    wrong = {
        "reverses-constant-sign": Fraction(5),
        "omits-b-factor-in-linear-coefficient": Fraction(31),
        "uses-leading-coefficient-as-b": Fraction(22),
    }
    for dstr in item["distractors"]:
        checks.need(Fraction(dstr["value"]) == wrong[dstr["error"]], "unreproduced distractor")
    return checks.record(
        "exact",
        "x² and constant matches give b=3, a=5; then 2a+3b=19",
        ["expand and match coefficients", "solve leading and constant coefficient equations"],
        key,
    )


def q19(item: dict[str, Any] | None = None) -> dict[str, Any]:
    item = _base(19) if item is None else item
    v1, n1, v2, n2, v3, n3, high, n4, corr, observed_mean = checks.inputs(
        item,
        "v1",
        "n1",
        "v2",
        "n2",
        "v3",
        "n3",
        "high",
        "n4",
        "corrected",
        "observed_mean",
        task="What fraction of measurements originally listed as 23 are still listed as 23?",
        bindings=[
            checks.bound(
                "stem",
                (
                    "A technician records measurements using the frequency table. An audit "
                    "finds that some values "
                    "listed as <<high>> should be <<corrected>>. After correction, the mean is "
                    "<<observed_mean>>."
                ),
                "0",
            ),
            checks.bound("stem", "Measurement value", "1.columns.0"),
            checks.bound("stem", "Number of measurements", "1.columns.1"),
            checks.bound(
                "stem",
                (
                    "What fraction of measurements originally listed as <<high>> are "
                    "still listed as "
                    "<<high>>?"
                ),
                "2",
            ),
            *[
                checks.bound("stem", f"<<{name}>>", f"1.rows.{row}.{col}")
                for row, pair in enumerate(
                    (("v1", "n1"), ("v2", "n2"), ("v3", "n3"), ("high", "n4"))
                )
                for col, name in enumerate(pair)
            ],
        ],
    )
    total = n1 + n2 + n3 + n4
    original = v1 * n1 + v2 * n2 + v3 * n3 + high * n4
    mean = Fraction(observed_mean)
    changed = Fraction(original) - mean * total
    count_changed = changed / (high - corr)
    remaining = n4 - count_changed
    ans = remaining / n4
    checks.need(
        (total, original, changed, count_changed, ans) == (12, 189, 12, 2, Fraction(1, 3)),
        "inferred correction count disagrees",
    )
    key = checks.entry_checks(item, [ans])
    wrong = {
        "reports-changed-fraction": count_changed / n4,
        "divides-remaining-count-by-total": remaining / total,
        "divides-remaining-count-by-all": remaining / len({v1, v2, v3, high}),
    }
    for d in item["distractors"]:
        checks.need(Fraction(d["value"]) == wrong[d["error"]], "unreproduced distractor")
    return checks.record(
        "exact",
        "189−14.75·12=12; 12/(23−17)=2 changed; (3−2)/3=1/3",
        ["infer total correction and changed count", "find remaining share of original 23s"],
        key,
    )


def q20(item: dict[str, Any] | None = None) -> dict[str, Any]:
    item = _base(20) if item is None else item
    a, b, x1, y1, x2, y2 = checks.inputs(
        item,
        "a",
        "b",
        "x1",
        "y1",
        "x2",
        "y2",
        task="What is the center of the circle?",
        bindings=[
            checks.bound(
                "stem",
                (
                    r"The center of a circle lies on the line \(y=<<a>>x+<<b>>\), and the circle "
                    r"contains \((<<x1>>,<<y1>>)\) and \((<<x2>>,<<y2>>)\). "
                    r"What is the center of the circle?"
                ),
            )
        ],
    )
    # Equal squared distances give a linear perpendicular-bisector equation.
    slope = -(x2 - x1) / (y2 - y1)
    intercept = Fraction(x2 * x2 + y2 * y2 - x1 * x1 - y1 * y1, 2 * (y2 - y1))
    cx = (intercept - b) / (a - slope)
    cy = a * cx + b
    checks.need(
        (slope, intercept, cx, cy) == (1, 5, -2, 3),
        "equal-distance locus or intersection disagrees",
    )
    opts = {}
    for label, value in item["options"].items():
        left, right = value.strip("()").split(",")
        opts[label] = (Fraction(left), Fraction(right))
    keyed = [label for label, point in opts.items() if point == (cx, cy)]
    checks.keyed(item, keyed)
    on_line = {label for label, (x, y) in opts.items() if y == a * x + b}
    equidistant = {
        label
        for label, (x, y) in opts.items()
        if (x - x1) ** 2 + (y - y1) ** 2 == (x - x2) ** 2 + (y - y2) ** 2
    }
    checks.need(len(on_line) >= 2 and len(equidistant) >= 2, "options do not distinguish both loci")
    checks.need(set(keyed) == on_line & equidistant, "only the key should satisfy both conditions")
    wrong_intercept_x = (intercept - 3) / (a - slope)
    wrong_intercept_point = (wrong_intercept_x, a * wrong_intercept_x + 3)
    sign_error_x = Fraction(2)  # sign error in 2x+7=x+5
    sign_error_point = (sign_error_x, a * sign_error_x + b)
    midpoint = (Fraction(x1 + x2, 2), Fraction(y1 + y2, 2))
    derived_wrong = {
        "substitutes-point-coordinate-for-intercept": wrong_intercept_point,
        "uses-midpoint-only": midpoint,
        "sign-error-solving-intersection": sign_error_point,
    }
    for d in item["distractors"]:
        checks.need(opts[d["option"]] == derived_wrong[d["error"]], "unreproduced distractor")
    return checks.record(
        "exact",
        "equal distances give y=x+5; intersect y=2x+7 at (−2,3)",
        ["derive equal-distance locus", "intersect the two lines"],
        [cx, cy],
    )


def q21(item: dict[str, Any] | None = None) -> dict[str, Any]:
    item = _base(21) if item is None else item
    a, b, d, m, g, old, new = checks.inputs(
        item,
        "a",
        "b",
        "d",
        "m",
        "given",
        "old_c",
        "new_c",
        task="what is the solution to the equation?",
        bindings=[
            checks.bound(
                "stem",
                r"For the equation \(k(<<a>>x−<<b>>)+<<d>>=<<m>>x+c\), where \(k\) is a constant, the solution is \(x=<<given>>\) when \(c=<<old_c>>\). If \(c=<<new_c>>\), what is the solution to the equation?",  # noqa: E501
            )
        ],
    )
    k = Fraction(m * g + old - d, a * g - b)
    ans = (k * b - d + new) / (k * a - m)
    checks.need(
        (k, ans, (k * a * ans - k * b + d), (m * ans + new)) == (5, -2, -42, -42),
        "hidden multiplier or new solution disagrees",
    )
    checks.need(
        (m * g + old - d) / (a * g - b) == k and (m * g + old - d + 1) / (a * g - b) != k,
        "given condition is not needed to identify multiplier",
    )
    opts = {
        label: Fraction(checks.bc_items.plain_option(v)) for label, v in item["options"].items()
    }
    checks.keyed(item, [label for label, v in opts.items() if v == ans])
    wrong = {
        "omits-added-constant": Fraction(-3, 2),
        "reuses-old-solution": 4,
        "reverses-constant-sign": Fraction(28, 3),
    }
    for dstr in item["distractors"]:
        checks.need(opts[dstr["option"]] == wrong[dstr["error"]], "unreproduced distractor")
    return checks.record(
        "exact",
        "known solution gives k=5; changed equation gives x=−2",
        ["infer then isolate", "substitute in both conditions"],
        [ans],
    )


def q22(item: dict[str, Any] | None = None) -> dict[str, Any]:
    item = _base(22) if item is None else item
    x0, y0, x1, y1, x2, y2, target = checks.inputs(
        item, "x_zero", "y_zero", "x_one", "y_one", "x_two", "y_two", "x_target",
        task=r"what is \(f(3)\)?",
        bindings=[checks.bound(
            "stem",
            r"A function is defined by \(f(x)=a b^x+c\), where \(a\), \(b\), and \(c\) are positive constants. If \(f(<<x_zero>>)=<<y_zero>>\), \(f(<<x_one>>)=<<y_one>>\), and \(f(<<x_two>>)=<<y_two>>\), what is \(f(<<x_target>>)\)?",  # noqa: E501
        )],
    )
    d1, d2 = y1 - y0, y2 - y1
    b = d2 / d1
    a = d1 / (b - 1)
    c = y0 - a
    ans = a * b**target + c
    checks.need((d1, d2, b, a, c, ans) == (6, 18, 3, 3, 4, 85), "exponential evaluations disagree")
    opts = checks.numeric_options(item)
    checks.keyed(item, [label for label, v in opts.items() if v == ans])
    wrong = {
        "adds-latest-difference": y2 + d2,
        "omits-offset-after-multiplying-function-value": b * y2,
        "multiplies-whole-output-and-adds-offset": b * y2 + c,
    }
    for d in item["distractors"]:
        checks.need(opts[d["option"]] == wrong[d["error"]], "unreproduced distractor")
    checks.need(x1 - x0 == x2 - x1, "inputs are not equally spaced")
    return checks.record(
        "exact", "Differences 6 and 18 give b=3; then a=3,c=4 and f(3)=85",
        ["use successive differences", "solve for a and c"], [ans],
    )


def records() -> dict[str, dict[str, Any]]:
    return {
        f"sat-5-m2-upper-q{n}": fn()
        for n, fn in ((17, q17), (18, q18), (19, q19), (20, q20), (21, q21), (22, q22))
    }


def test_real_items() -> None:
    assert len(records()) == 6


@pytest.mark.parametrize("fn,n", [(q17, 17), (q18, 18), (q19, 19), (q20, 20), (q21, 21), (q22, 22)])
def test_changed_key_rejected(fn: Any, n: int) -> None:
    item = deepcopy(_base(n))
    item["key"] = ["0"] if isinstance(item["key"], list) else ("A" if item["key"] != "A" else "B")
    with pytest.raises(checks.CheckFailure):
        fn(item)


@pytest.mark.parametrize(
    "fn,n,param",
    [
        (q17, 17, "coef"),
        (q18, 18, "c"),
        (q19, 19, "n4"),
        (q20, 20, "x1"),
        (q21, 21, "new_c"),
        (q22, 22, "y_two"),
    ],
)
def test_changed_param_rejected(fn: Any, n: int, param: str) -> None:
    item = deepcopy(_base(n))
    item["params"][param] += 1
    with pytest.raises(checks.CheckFailure):
        fn(item)
