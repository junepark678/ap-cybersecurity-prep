from __future__ import annotations

from copy import deepcopy
from fractions import Fraction
from math import isqrt
from typing import Any

from sat_form_checks import (
    CheckFailure,
    bound,
    entry_checks,
    inputs,
    keyed,
    load,
    need,
    numeric_options,
    record,
)


def check_q05(item: dict[str, Any] | None = None) -> dict[str, Any]:
    item = load("sat-2-m1-q05") if item is None else item
    a, b, total, x = inputs(
        item,
        "coefx",
        "coefy",
        "total",
        "xval",
        task="what is the value of y",
        bindings=[
            bound(
                "stem",
                "A technician asks: what is the value of y if the linear equation "
                "(<<coefx>>x + <<coefy>>y = <<total>>) holds and (x = <<xval>>)?",
            )
        ],
    )
    need(b != 0, "the coefficient of y must be nonzero")
    # Substitute x, then isolate y.
    y = (total - a * x) / b
    # Rearrange the equation first, then evaluate the resulting linear function.
    by_rearrangement = total / b - (a / b) * x
    need(y == by_rearrangement, "substitution and rearrangement disagree")
    key = entry_checks(item, [y])
    wrong = {distractor["error"]: distractor["value"] for distractor in item["distractors"]}
    need(
        Fraction(wrong["forgets-divide-by-coefficient"]) == total - a * x,
        "missing-division distractor is not reproduced",
    )
    need(
        Fraction(wrong["adds-x-term"]) == (total + a * x) / b,
        "wrong-sign distractor is not reproduced",
    )
    need(
        Fraction(wrong["uses-coefficient-as-value"]) == (total - a * x) / a,
        "coefficient distractor is not reproduced",
    )
    need(y == 2, f"the frozen item should produce 2, got {y}")
    return record(
        "exact",
        f"4(3)+3y=18 gives y={y}",
        ["substitute x and isolate y", "evaluate y=(total-coefx*x)/coefy"],
        key,
    )


def check_q06(item: dict[str, Any] | None = None) -> dict[str, Any]:
    item = load("sat-2-m1-q06") if item is None else item
    (b, zero) = inputs(
        item,
        "b",
        "zero",
        task="At which positive value of x does this graph intersect the line y = 0?",
        bindings=[
            bound(
                "stem",
                "A machine setting x and its output y satisfy y = x² − <<b>>. "
                "At which positive value of x does this graph intersect the line y = <<zero>>?",
            ),
            bound("path", "x^2-<<b>>"),
        ],
    )
    # Equate the outputs and solve; independently take the positive x-intercept of the quadratic.
    radicand = b + zero
    root = isqrt(radicand.numerator)
    need(
        radicand.denominator == 1 and root * root == radicand,
        "the positive root must be integral",
    )
    x = Fraction(root)
    # Independently search positive integer inputs that make the two outputs equal.
    by_intersection = next(
        (candidate for candidate in range(1, root + 2) if candidate * candidate - b == zero),
        None,
    )
    need(x == by_intersection, "intersection and positive x-intercept disagree")
    need(
        item.get("calculator_path")
        == [
            {
                "op": "plot",
                "expr": "x^2-4",
                "reads": (
                    "The graphs intersect at (2, 0), so the submitted positive x-coordinate is 2."
                ),
            }
        ],
        "calculator plot path does not match the quadratic and constant outputs",
    )
    wrong = {
        distractor["error"]: Fraction(distractor["value"])
        for distractor in item["distractors"]
    }
    need(wrong["reports-zero-output"] == zero, "zero-output distractor is not reproduced")
    need(wrong["omits-square-root"] == radicand, "omitted-root distractor is not reproduced")
    need(wrong["ignores-positive-condition"] == -x, "negative-root distractor is not reproduced")
    need(x == 2, f"the frozen graphs should intersect at positive x=2, got {x}")
    key = entry_checks(item, [x])
    return record(
        "exact",
        f"x²-b=zero gives positive x={x}; the plotted positive root agrees",
        ["equate quadratic and constant outputs", "find the positive quadratic x-intercept"],
        key,
    )


def check_q07(item: dict[str, Any] | None = None) -> dict[str, Any]:
    item = load("sat-2-m1-q07") if item is None else item
    s, d = inputs(
        item,
        "sum",
        "diff",
        task="Which value of x satisfies both equations",
        bindings=[
            bound(
                "stem",
                "Which value of x satisfies both equations: x + y = <<sum>> and x − y = <<diff>>?",
            )
        ],
    )
    x = (s + d) / 2
    y = (s - d) / 2
    # Solve the pair independently by substitution y=s-x into x-y=d.
    by_substitution = d + y
    need(x == by_substitution and x + y == s and x - y == d, "the two equation methods disagree")
    options = numeric_options(item)
    keyed(item, [letter for letter, value in options.items() if value == x])
    need(x == 19 and y == 11, f"the frozen solution should be (19,11), got ({x},{y})")
    wrong = {distractor["error"]: distractor["option"] for distractor in item["distractors"]}
    need(options[wrong["reports-difference"]] == d, "difference distractor is not reproduced")
    need(
        options[wrong["assumes-equal-shares"]] == s / 2,
        "equal-shares distractor is not reproduced",
    )
    need(
        options[wrong["reports-twice-y"]] == s - d,
        "twice-y distractor is not reproduced",
    )
    return record(
        "exact",
        f"elimination and substitution give x={x}, y={y}",
        ["add equations to eliminate y", "substitute y=sum-x into the difference equation"],
    )


def check_q08(item: dict[str, Any] | None = None) -> dict[str, Any]:
    item = load("sat-2-m1-q08") if item is None else item
    outer, inner, offset, tail = inputs(
        item,
        "outer",
        "inner",
        "offset",
        "tail",
        task="Which expression is equivalent to",
        bindings=[
            bound(
                "stem",
                "Which expression is equivalent to "
                "(<<outer>>(<<inner>>x - <<offset>>) - x - <<tail>>)?",
            )
        ],
    )
    a = outer * inner - 1
    c = -outer * offset - tail
    # Distribute and collect coefficients.
    expanded = (outer * inner - 1, -outer * offset - tail)
    # Evaluate both forms at two inputs, then recover slope and intercept.
    f0 = outer * (inner * 0 - offset) - 0 - tail
    f1 = outer * (inner * 1 - offset) - 1 - tail
    by_values = (f1 - f0, f0)
    need(expanded == by_values == (a, c), "expansion and value-difference methods disagree")
    options = item["options"]
    numeric = {letter: text.replace(" ", "") for letter, text in options.items()}
    expected = f"({int(a)}x{int(c):+d})"
    keyed(item, [letter for letter, expression in numeric.items() if expression == expected])
    need((a, c) == (5, -6), f"the frozen expression should be 5x-6, got {a}x+({c})")
    wrong = {distractor["error"]: distractor["option"] for distractor in item["distractors"]}
    need(
        numeric[wrong["drops-constants"]] == "(5x)", "drops-constants distractor is not reproduced"
    )
    need(
        numeric[wrong["does-not-distribute-negative-x"]] == "(7x-6)",
        "sign distractor is not reproduced",
    )
    need(
        numeric[wrong["omits-subtracted-variable"]] == "(6x-6)",
        "omitted-variable distractor is not reproduced",
    )
    return record(
        "exact",
        f"coefficient and constant are {a} and {c}",
        ["distribute and collect terms", "recover slope and intercept from f(0), f(1)"],
    )


def records() -> dict[str, dict[str, Any]]:
    return {
        f"sat-2-m1-q{n:02d}": check()
        for n, check in [(5, check_q05), (6, check_q06), (7, check_q07), (8, check_q08)]
    }


def test_real_items() -> None:
    assert len(records()) == 4


def test_changed_key_fails() -> None:
    item = deepcopy(load("sat-2-m1-q05"))
    item["key"] = ["3"]
    try:
        check_q05(item)
    except CheckFailure:
        return
    raise AssertionError("changed key passed")


def test_changed_param_fails() -> None:
    item = deepcopy(load("sat-2-m1-q05"))
    item["params"]["total"] = 21
    try:
        check_q05(item)
    except CheckFailure:
        return
    raise AssertionError("changed parameter passed")


def test_q06_changed_key_fails() -> None:
    item = deepcopy(load("sat-2-m1-q06"))
    item["key"] = ["3"]
    try:
        check_q06(item)
    except CheckFailure:
        return
    raise AssertionError("changed q06 key passed")


def test_q07_q08_changed_keys_fail() -> None:
    for item_id, checker in (("sat-2-m1-q07", check_q07), ("sat-2-m1-q08", check_q08)):
        item = deepcopy(load(item_id))
        item["key"] = "A" if item["key"] != "A" else "B"
        try:
            checker(item)
        except CheckFailure:
            continue
        raise AssertionError(f"changed key passed for {item_id}")


def test_q06_read_and_param_mutations_fail() -> None:
    item = deepcopy(load("sat-2-m1-q06"))
    item["calculator_path"][0]["reads"] = "x=2"
    try:
        check_q06(item)
    except CheckFailure:
        pass
    else:
        raise AssertionError("changed graph read passed")

    item = deepcopy(load("sat-2-m1-q06"))
    item["params"]["b"] = 9
    try:
        check_q06(item)
    except CheckFailure:
        pass
    else:
        raise AssertionError("changed graph parameter passed")
