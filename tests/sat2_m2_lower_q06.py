"""Independent mathematics checks for SAT-2 module 2 lower questions 6–11."""

from __future__ import annotations

from fractions import Fraction
from math import isqrt
from pathlib import Path
from typing import Any

import pytest
import sat_form_checks as checks
from apcy import sat_figures

ROOT = Path(__file__).resolve().parents[1]


def q06(item: dict[str, Any] | None = None) -> dict[str, Any]:
    item = checks.load("sat-2-m2-lower-q06") if item is None else item
    rate, miles, total = checks.inputs(
        item,
        "rate",
        "miles",
        "total",
        task="What was the fixed fee?",
        bindings=[
            checks.bound(
                "stem",
                "A delivery service charges a fixed fee plus <<rate>> dollars per mile. "
                "The total charge for a trip of <<miles>> miles was <<total>> dollars. "
                "What was the fixed fee?",
            )
        ],
    )
    answer = total - rate * miles
    checks.need(answer == 7 and answer + rate * miles == total, "fixed-fee model does not balance")
    wrong = {
        "reports-mileage-charge": rate * miles,
        "subtracts-rate-once": total - rate,
        "reports-total": total,
    }
    for d in item["distractors"]:
        checks.need(Fraction(d["value"]) == wrong[d["error"]], f"unreproduced {d['error']}")
    key = checks.entry_checks(item, [answer])
    return checks.record(
        "exact",
        f"{total} − {rate}·{miles} = {answer}",
        ["subtract the mileage charge", "verify fee + mileage charge = total"],
        key,
    )


def q07(item: dict[str, Any] | None = None) -> dict[str, Any]:
    item = checks.load("sat-2-m2-lower-q07") if item is None else item
    a, power = checks.inputs(
        item,
        "a",
        "power",
        task="What is the value of a?",
        bindings=[
            checks.bound(
                "stem",
                "For every value of x, \\((x+<<a>>)^<<power>>-(x-<<a>>)^<<power>>=ax\\). "
                "What is the value of a?",
            )
        ],
    )
    checks.need(power == 2, "identity must compare squares")
    coefficient_by_expansion = 4 * a
    coefficient_by_difference_of_squares = (2 * a) * 2
    checks.need(
        coefficient_by_expansion == coefficient_by_difference_of_squares,
        "expansion and difference-of-squares disagree",
    )
    wrong = {
        "omits-second-factor-variable": 2 * a,
        "combines-opposite-linear-terms": Fraction(0),
        "squares-first-factor": (2 * a) ** 2,
    }
    for d in item["distractors"]:
        checks.need(Fraction(d["value"]) == wrong[d["error"]], f"unreproduced {d['error']}")
    key = checks.entry_checks(item, [coefficient_by_expansion])
    return checks.record(
        "exact",
        f"x²+2({a})x+{a}²−(x²−2({a})x+{a}²)=4({a})x; coefficient {coefficient_by_expansion}",
        ["expand and collect like terms", "factor as (U−V)(U+V)"],
        key,
    )


def q08(item: dict[str, Any] | None = None) -> dict[str, Any]:
    item = checks.load("sat-2-m2-lower-q08") if item is None else item
    m, b, n, c = checks.inputs(
        item,
        "m",
        "b",
        "n",
        "c",
        task="What is the value of",
        bindings=[
            checks.bound(
                "stem",
                (
                    "The system \\(y=<<m>>x+<<b>>\\) and \\(y=<<n>>x+<<c>>\\) has solution "
                    "\\((x,y)\\). What is the value of \\(x\\)?"
                ),
            )
        ],
    )
    x = (c - b) / (m - n)
    y = m * x + b
    checks.need(
        m * x + b == n * x + c and y == n * x + c, "intersection does not satisfy both lines"
    )
    opts = checks.numeric_options(item)
    checks.keyed(item, [k for k, v in opts.items() if v == x])
    wrong = {
        "reports-before-dividing": -(c - b),
        "sign-error-isolation": -x,
        "fails-divide-coefficient": c - b,
    }
    for d in item["distractors"]:
        checks.need(opts[d["option"]] == wrong[d["error"]], f"unreproduced {d['error']}")
    return checks.record(
        "exact", f"x={x}, y={y}", ["equate and solve", "substitute intersection into each line"]
    )


def q09(item: dict[str, Any] | None = None) -> dict[str, Any]:
    item = checks.load("sat-2-m2-lower-q09") if item is None else item
    a, b = checks.inputs(
        item,
        "leg1",
        "leg2",
        task="What is the length of its hypotenuse?",
        bindings=[
            checks.bound(
                "stem",
                (
                    "A right triangle has legs of lengths <<leg1>> and <<leg2>>. "
                    "What is the length of its hypotenuse?"
                ),
            )
        ],
    )
    sq = a * a + b * b
    root = Fraction(isqrt(int(sq)))
    checks.need(root * root == sq, "hypotenuse is not integral")
    checks.need((a, b, root) == (3 * 3, 4 * 3, 5 * 3), "scaled triple check failed")
    opts = checks.numeric_options(item)
    checks.keyed(item, [k for k, v in opts.items() if v == root])
    wrong = {
        "averages-legs-rounds-down": Fraction((int(a + b)) // 2),
        "adds-legs": a + b,
        "reports-squared-length": sq,
    }
    for d in item["distractors"]:
        checks.need(opts[d["option"]] == wrong[d["error"]], f"unreproduced {d['error']}")
    return checks.record(
        "exact", f"√({a}²+{b}²)={root}", ["Pythagorean theorem", "scaled 3-4-5 triple"]
    )


def q10(item: dict[str, Any] | None = None) -> dict[str, Any]:
    item = checks.load("sat-2-m2-lower-q10") if item is None else item
    power, total, product = checks.inputs(
        item,
        "power",
        "sum",
        "product",
        task="What is the smaller zero of the function?",
        bindings=[
            checks.bound(
                "stem", "The graph shows the function \\(f(x)=x^<<power>>-<<sum>>x+<<product>>\\)."
            ),
            checks.bound("figure", "x^2-23*x+120", "curves.f.expr"),
            checks.bound("figure", "f", "curves.f.label"),
        ],
    )
    base = ROOT / "items/sat/sat-2"
    spec = checks.load_yaml(base / item["figure"]["spec"])
    svg = (base / item["figure"]["svg"]).read_text(encoding="utf-8")
    checks.need(not sat_figures.check_svg(spec, svg), "SVG differs from its spec")
    checks.need(
        spec["curves"][0]["expr"] == f"x^{power}-{total}*x+{product}",
        "graph curve source differs from bound coefficients",
    )
    left, right = (Fraction(p["x"]) for p in spec["points"])
    checks.need([left, right] == [8, 15], "marked zero source data differs")
    checks.need(
        spec["window"]["x"] == [6, 18] and spec["window"]["y"] == [-16, 20]
        and int(svg.split('height="')[1].split('"')[0]) <= 520
        and int(svg.split('width="')[1].split('"')[0]) <= 520,
        "graph exceeds compact dimensions",
    )
    checks.need(
        (left + right) == total and left * right == product,
        "zero sum/product do not match polynomial",
    )
    checks.need(
        spec["window"]["x"][1] - right >= 3
        and 143 + len("(15, 0)") * 6 < int(svg.split('width="')[1].split('"')[0]),
        "right intercept label is too close to or beyond the canvas edge",
    )
    checks.need(
        (left - left) * (left - right) == 0 and (right - left) * (right - right) == 0,
        "factor roots do not evaluate to zero",
    )
    opts = checks.numeric_options(item)
    checks.keyed(item, [k for k, v in opts.items() if v == min(left, right)])
    wrong = {
        "reports-y-coordinate": Fraction(0),
        "confuses-window-bound-with-zero": Fraction(6),
        "chooses-larger-zero": max(left, right),
    }
    for d in item["distractors"]:
        checks.need(opts[d["option"]] == wrong[d["error"]], f"unreproduced {d['error']}")
    return checks.record(
        "exact",
        f"(x−{left})(x−{right})=0; smaller zero {min(left, right)}",
        ["factor polynomial", "verify both graph source points in polynomial"],
    )


def q11(item: dict[str, Any] | None = None) -> dict[str, Any]:
    item = checks.load("sat-2-m2-lower-q11") if item is None else item
    students, weeks = checks.inputs(
        item,
        "students",
        "weeks",
        task="What is the value of pairing?",
        bindings=[
            checks.bound(
                "stem",
                (
                    "A center pairs <<students>> adult volunteers by initial balance scores and "
                    "randomly assigns one in each pair to coaching. After <<weeks>> weeks, "
                    "coaching "
                    "wins ten pairs, self-guided wins six, and eight tie. "
                    "What is the value of pairing?"
                ),
            )
        ],
    )
    checks.need(
        students == 48 and weeks == 5,
        "pair counts and time period differ from study",
    )
    checks.need(item["key"] == "B", "paired design purpose is keyed incorrectly")
    checks.need(
        "starting scores" in item["options"]["B"], "key does not identify baseline balance",
    )
    checks.need(
        "every other difference" in item["options"]["A"]
        and "larger average score increase" in item["options"]["C"]
        and "randomly sampled" in item["options"]["D"],
        "distractors do not express distinct pairing errors",
    )
    return checks.record(
        "structural",
        (
            "pairing controls baseline score differences; random assignment within pairs"
        ),
        [
            "compare participants with similar initial scores",
            "separate pairing from random sampling and win counts from mean changes",
        ],
    )


def records() -> dict[str, dict[str, Any]]:
    return {
        "sat-2-m2-lower-q06": q06(),
        "sat-2-m2-lower-q07": q07(),
        "sat-2-m2-lower-q08": q08(),
        "sat-2-m2-lower-q09": q09(),
        "sat-2-m2-lower-q10": q10(),
        "sat-2-m2-lower-q11": q11(),
    }


def test_real_items() -> None:
    assert len(records()) == 6


def test_changed_key_is_rejected() -> None:
    item = checks.load("sat-2-m2-lower-q06")
    item["key"] = ["8"]
    with pytest.raises(checks.CheckFailure):
        q06(item)
    item = checks.load("sat-2-m2-lower-q07")
    item["key"] = ["21"]
    with pytest.raises(checks.CheckFailure):
        q07(item)


def test_changed_param_is_rejected() -> None:
    item = checks.load("sat-2-m2-lower-q06")
    item["params"]["rate"] = 4
    with pytest.raises(checks.CheckFailure):
        q06(item)
    item = checks.load("sat-2-m2-lower-q07")
    item["params"]["a"] = 6
    with pytest.raises(checks.CheckFailure):
        q07(item)
    item = checks.load("sat-2-m2-lower-q10")
    item["params"]["sum"] = 24
    with pytest.raises(checks.CheckFailure):
        q10(item)


def test_q10_changed_key_is_rejected() -> None:
    item = checks.load("sat-2-m2-lower-q10")
    item["key"] = "A"
    with pytest.raises(checks.CheckFailure):
        q10(item)


def test_q11_changed_key_and_param_are_rejected() -> None:
    item = checks.load("sat-2-m2-lower-q11")
    item["key"] = "A"
    with pytest.raises(checks.CheckFailure):
        q11(item)
    item = checks.load("sat-2-m2-lower-q11")
    item["params"]["students"] = 50
    with pytest.raises(checks.CheckFailure):
        q11(item)
