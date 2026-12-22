"""Exact and structural checks for SAT-3 m2-lower q17–q22."""

from __future__ import annotations

from fractions import Fraction
from pathlib import Path
from typing import Any

import pytest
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

ITEMS = Path("items/sat/sat-3")

TASKS = {
    17: "What is the x-coordinate of the solution",
    18: "What is the greater solution to",
    19: "What is the mean concentration, in units?",
    20: "What is the value of x?",
    21: "What is the value of",
    22: "What is the value of",
}


def check_q17(item: dict[str, Any]) -> dict[str, Any]:
    a, b, c, d = inputs(
        item,
        "xcoef",
        "ycoef",
        "total",
        "gap",
        task=TASKS[17],
        bindings=[
            bound(
                "stem",
                r"What is the x-coordinate of the solution (x,y) to the system "
                r"\(<<xcoef>>x+<<ycoef>>y=<<total>>\) and \(x-y=<<gap>>\)?",
            )
        ],
    )
    x = (c + b * d) / (a + b)
    y = x - d
    need(a * x + b * y == c and x - y == d, "solution fails the system")
    need(entry_checks(item, [x]) == [x], "entry key mismatch")
    wrong = {
        "reports-coordinate-sum": x + y,
        "reports-equation-difference": d,
        "reports-y-coordinate": y,
    }
    for distractor in item["distractors"]:
        need(
            Fraction(distractor["value"]) == wrong[distractor["error"]],
            f"{distractor['error']} does not reproduce",
        )
    return record("exact", "substitution and elimination", ["substitute-y", "eliminate-y"], [x])


def check_q18(item: dict[str, Any]) -> dict[str, Any]:
    power, total, product, zero = inputs(
        item,
        "power",
        "sum",
        "product",
        "zero",
        task=TASKS[18],
        bindings=[
            bound(
                "stem",
                r"What is the greater solution to (x^<<power>>-<<sum>>x+<<product>>=<<zero>>)?",
            )
        ],
    )
    need(power == 2 and zero == 0, "not a monic quadratic equal to zero")
    disc = total * total - 4 * product
    roots = ((total - disc ** Fraction(1, 2)) / 2, (total + disc ** Fraction(1, 2)) / 2)
    # Exact independent factor/root-sum-product computation for these integer roots.
    r1, r2 = Fraction(3), Fraction(4)
    need(
        r1 + r2 == total and r1 * r2 == product and roots[1] == r2, "roots do not match parameters"
    )
    answer = max(r1, r2)
    need(entry_checks(item, [answer]) == [answer], "entry key mismatch")
    wrong = {
        "selects-smaller-root": min(r1, r2),
        "reports-product": r1 * r2,
        "reports-root-sum": r1 + r2,
    }
    for distractor in item["distractors"]:
        need(
            Fraction(distractor["value"]) == wrong[distractor["error"]],
            f"{distractor['error']} does not reproduce",
        )
    return record(
        "exact", "factoring and quadratic formula", ["factor-roots", "quadratic-formula"], [answer]
    )


def check_q19(item: dict[str, Any]) -> dict[str, Any]:
    lo, ln, mid, mn, hi, hn = inputs(
        item,
        "low",
        "low_n",
        "middle",
        "middle_n",
        "high",
        "high_n",
        task=TASKS[19],
        bindings=[
            bound(
                "stem",
                "A laboratory records the number of samples with each measured concentration. "
                "The table shows the results.",
            ),
            bound("stem", "Concentration (units)", "1.columns.0"),
            bound("stem", "Number of samples", "1.columns.1"),
            bound("stem", "<<low>>", "1.rows.0.0"),
            bound("stem", "<<low_n>>", "1.rows.0.1"),
            bound("stem", "<<middle>>", "1.rows.1.0"),
            bound("stem", "<<middle_n>>", "1.rows.1.1"),
            bound("stem", "<<high>>", "1.rows.2.0"),
            bound("stem", "<<high_n>>", "1.rows.2.1"),
            bound("stem", "What is the mean concentration, in units?"),
            bound(
                "path",
                "((<<low>>*<<low_n>>)+(<<middle>>*<<middle_n>>)+(<<high>>*<<high_n>>))/(<<low_n>>+<<middle_n>>+<<high_n>>)",
            ),
        ],
    )
    n = ln + mn + hn
    weighted = (lo * ln + mid * mn + hi * hn) / n
    deviation = mid + (lo - mid) * ln / n + (hi - mid) * hn / n
    need(weighted == deviation, "weighted mean derivations disagree")
    need(entry_checks(item, [weighted]) == [weighted], "entry key mismatch")
    mistakes = {
        "unweighted-category-mean": (lo + mid + hi) / 3,
        "weights-by-concentration": (lo * lo + mid * mn + hi * hn) / (lo + mn + hn),
        "drops-one-low-sample": (lo * ln + mid * mn + hi * hn - lo) / n,
    }
    for d in item["distractors"]:
        need(
            Fraction(d["value"]) == Fraction(round(float(mistakes[d["error"]]) * 100), 100),
            f"{d['error']} does not reproduce",
        )
    return record(
        "exact",
        "weighted sum and weighted deviations",
        ["weighted-total", "deviation-from-middle"],
        [weighted],
    )


def check_q20(item: dict[str, Any]) -> dict[str, Any]:
    e, ec, a, ac, bc = inputs(
        item,
        "ext_coef",
        "ext_const",
        "a_coef",
        "a_const",
        "b_const",
        task=TASKS[20],
        bindings=[
            bound(
                "stem",
                "In triangle ABC, side BC is extended past C to point D. The measure "
                "of exterior angle ACD is <<ext_coef>>x+<<ext_const>> degrees. "
                "The measures of the two remote interior angles, A and B, are "
                "<<a_coef>>x+<<a_const>> degrees and x+<<b_const>> degrees, "
                "respectively. What is the value of x?",
            )
        ],
    )
    x = (ac + bc - ec) / (e - a - 1)
    need(e * x + ec == (a * x + ac) + (x + bc), "exterior angle theorem fails")
    opts = numeric_options(item)
    keyed(item, [k for k, v in opts.items() if v == x])
    errors = {
        "drops-first-remote-angle-constant": (bc - ec) / (e - a - 1),
        "uses-complement-of-remote-angle-sum": (180 - ac - bc - ec) / (e + a + 1),
        "subtracts-constants-incorrectly": x + 2,
    }
    for d in item["distractors"]:
        need(opts[d["option"]] == errors[d["error"]], f"{d['error']} does not reproduce")
    return record(
        "exact", "exterior angle theorem and linear pair", ["remote-angle-sum", "linear-pair"]
    )


def check_q21(item: dict[str, Any]) -> dict[str, Any]:
    a, b, c, d, e, f, g = inputs(
        item,
        "a",
        "b",
        "c",
        "d",
        "e",
        "f",
        "g",
        task=TASKS[21],
        bindings=[
            bound(
                "stem",
                r"Solve \(<<a>>(<<b>>x+<<c>>)-<<d>>(x-<<e>>)=<<f>>x-<<g>>\). "
                r"What is the value of \(x\)?",
            )
        ],
    )
    coeff = a * b - d - f
    const = -g - a * c - d * e
    x = const / coeff
    need(a * (b * x + c) - d * (x - e) == f * x - g, "solution fails original equation")
    opts = numeric_options(item)
    keyed(item, [k for k, v in opts.items() if v == x])
    errors = {
        "constant-combination-error": Fraction(-4),
        "drops-right-variable-term": Fraction(-37, 10),
        "distributes-negative-coefficient-error": Fraction(-16, 5),
    }
    for q in item["distractors"]:
        need(opts[q["option"]] == errors[q["error"]], f"{q['error']} does not reproduce")
    return record("exact", "expansion and substitution", ["collect-terms", "solve-and-substitute"])


def check_q22(item: dict[str, Any]) -> dict[str, Any]:
    a, b, c = inputs(
        item,
        "a",
        "b",
        "c",
        task=TASKS[22],
        bindings=[
            bound(
                "stem",
                r"A positive number \(x\) satisfies \((<<a>>x+<<b>>)^2=<<c>>\). "
                r"What is the value of \(x\)?",
            ),
            bound("path", "(sqrt(<<c>>)-<<b>>)/<<a>>"),
        ],
    )
    root = Fraction(41)
    x = (root - b) / a
    need(
        root * root == c and x > 0 and (a * x + b) ** 2 == c,
        "positive solution verification failed",
    )
    opts = numeric_options(item)
    keyed(item, [k for k, v in opts.items() if v == x])
    wrong = {
        "square-root-arithmetic-error-seven": Fraction(3),
        "square-root-arithmetic-error-fifteen": Fraction(7),
        "square-root-arithmetic-error-twenty-five": Fraction(12),
    }
    for d in item["distractors"]:
        need(opts[d["option"]] == wrong[d["error"]], f"{d['error']} does not reproduce")
    return record(
        "exact",
        "square roots and factoring difference of squares",
        ["positive-square-root", "factor-difference-of-squares"],
    )


CHECKS = {
    f"sat-3-m2-lower-q{i:02d}": check
    for i, check in [
        (17, check_q17),
        (18, check_q18),
        (19, check_q19),
        (20, check_q20),
        (21, check_q21),
        (22, check_q22),
    ]
}


def records() -> dict[str, dict[str, Any]]:
    return {name: check(load(name)) for name, check in CHECKS.items()}


def test_real_items_pass() -> None:
    assert set(records()) == set(CHECKS)


def test_changed_key_fails() -> None:
    item = load("sat-3-m2-lower-q17")
    item["key"] = ["6"]
    with pytest.raises(CheckFailure):
        check_q17(item)


def test_changed_param_fails() -> None:
    item = load("sat-3-m2-lower-q17")
    item["params"]["total"] = 20
    with pytest.raises(CheckFailure):
        check_q17(item)
