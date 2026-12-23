"""Independent machine checks for SAT-5 m2-upper questions 06–10."""

from __future__ import annotations

import re
import shutil
from fractions import Fraction
from math import sqrt
from pathlib import Path

import pytest
from apcy import sat_figures
from apcy.yamlio import load_yaml
from sat_form_checks import CheckFailure, bound, inputs, keyed, load, need, numeric_options, record

ITEMS = Path("items/sat/sat-5")
U = "sat-5-m2-upper-q{:02d}"


def check_q06():
    item = load(U.format(6))
    m, n, p, q, r, s = inputs(
        item,
        "m",
        "n",
        "p",
        "q",
        "r",
        "s",
        task="sensor's calculated reading and its target reading are equal",
        bindings=[
            bound(
                "stem",
                r"A sensor's calculated reading and its target reading are equal when "
                r"\(<<m>>(<<n>>x−<<p>>) + <<q>> = <<r>>x + <<s>>\). What is the value of \(x\)?",
            )
        ],
    )
    # Expand and collect, then solve; independently evaluate both sides at the result.
    coef, rhs = m * n - r, s + m * p - q
    value = rhs / coef
    need(value == Fraction(27, 5), f"linear solve gives {value}")

    def left(x):
        return m * (n * x - p) + q

    def right(x):
        return r * x + s

    need(
        left(value) == right(value) and left(value + 1) != right(value + 1),
        "substitution does not uniquely verify the solution",
    )
    opts = numeric_options(item)
    keyed(item, [k for k, v in opts.items() if v == value])
    need(
        opts
        == {
            "A": Fraction(3),
            "B": Fraction(18, 5),
            "C": Fraction(27, 5),
            "D": Fraction(32, 5),
        },
        "listed equation-error distractors do not reproduce",
    )
    need("sensor's calculated reading" in item["stem"][0]["text"], "context missing")
    return record(
        "exact",
        "linear equation: expansion and substitution",
        ["collect coefficients and constants", "substitute and check both sides"],
    )


def check_q07():
    item = load(U.format(7))
    power, coef, constant, lslope, lint = inputs(
        item,
        "power",
        "coef",
        "constant",
        "line_slope",
        "line_intercept",
        task="the sum of the",
        bindings=[
            bound(
                "stem",
                (
                    r"Consider the system of equations \(y=x^{<<power>>}-<<coef>>x+<<constant>>\) "
                    r"and \(y=<<line_slope>>x<<line_intercept>>\). What is the sum of the "
                    r"\(x\)-coordinates "
                    "of the points where the graphs intersect?"
                ),
            ),
            bound("path", "x^<<power>>-<<coef>>*x+<<constant>>"),
            bound("path", "<<line_slope>>*x<<line_intercept>>"),
        ],
    )
    need(power == 2, "expected quadratic")
    # Equate the equations, then independently verify the two roots and Vieta sum.
    bcoef, cterm = coef + lslope, constant - lint
    disc = bcoef * bcoef - 4 * cterm
    need(disc == 41, f"unexpected discriminant {disc}")
    need(bcoef == 9 and cterm == 10, "rearranged quadratic differs")
    roots = ((bcoef - sqrt(disc)) / 2, (bcoef + sqrt(disc)) / 2)
    need(
        disc == 41 and abs(roots[0] - 1.29844) < 0.00001 and abs(roots[1] - 7.70156) < 0.00001,
        "approximate intersection readings disagree",
    )
    need(abs(sum(roots) - bcoef) < 1e-12, "quadratic formula and root sum disagree")
    value = bcoef
    need(value == 9 and item["key"] == ["9"], "incorrect intersection sum")
    need(
        [Fraction(d["value"]) for d in item["distractors"]] == [Fraction(9, 2), 6, 10],
        "wrong paths do not match",
    )
    return record(
        "exact",
        "quadratic and line intersections",
        ["equate and rearrange", "quadratic formula and root sum"],
        [value],
    )


def check_q08():
    item = load(U.format(8))
    rx, ry, increase, slope, intercept = inputs(
        item,
        "reference_x",
        "reference_y",
        "increase",
        "slope",
        "intercept",
        task="At what horizontal position is the vertical position 4 inches greater?",
        bindings=[
            bound(
                "stem",
                "The graph is a straight line segment. At horizontal position <<reference_x>>, "
                "vertical position is <<reference_y>> inches. At what horizontal position "
                "is the vertical position <<increase>> "
                "inches greater? Negative vertical positions are below the reference line.",
            ),
            bound("figure", "<<intercept>>-<<slope>>*x", "curves.f.expr"),
        ],
    )
    spec = load_yaml(ITEMS / item["figure"]["spec"])
    svg = (ITEMS / item["figure"]["svg"]).read_text(encoding="utf-8")
    need(sat_figures.check_svg(spec, svg) == [], "SVG disagrees with graph spec")
    need((rx, ry, increase, slope, intercept) == (-2, 10, 4, 2, 6), "linear data changed")
    pts = [(Fraction(p["x"]), Fraction(p["y"])) for p in spec["points"]]
    need(
        len(pts) == 3 and all(y == intercept - slope * x for x, y in pts), "point readings disagree"
    )
    label = next(p["label"] for p in spec["points"] if (p["x"], p["y"]) == (rx, ry))
    need((label["dx"], label["dy"]) == (-45, 42), "reference point label placement changed")
    target = ry + increase
    change = -increase / slope
    answer = rx + change
    need(
        target == 14 and answer == -4 and intercept - slope * answer == target,
        "inverse reading fails",
    )
    need(item["key"] == ["-4"], "incorrect SPR key")
    wrong = {
        "reports-output-change": increase,
        "reports-signed-input-change": change,
        "moves-in-wrong-direction": rx - change,
    }
    need(
        [Fraction(d["value"]) for d in item["distractors"]]
        == [wrong[d["error"]] for d in item["distractors"]],
        "distractor errors do not reproduce",
    )
    return record(
        "exact",
        "vertical position 14 is 4 above 10; input −4",
        ["compare signed output values", "read inverse input"],
        [answer],
    )


def check_q09():
    item = load(U.format(9))
    a, b, c, d, e = inputs(
        item,
        "a",
        "b",
        "c",
        "d",
        "e",
        task="What is the measure of the third angle?",
        bindings=[
            bound(
                "stem",
                r"A triangle has angle measures \((x+<<a>>)°\), \((<<b>>x+<<c>>)°\), and "
                r"\((<<d>>x+<<e>>)°\). What is the measure of the third angle?",
            )
        ],
    )
    x = (180 - a - c - e) / (1 + b + d)
    value = d * x + e
    need((a + x) + (b * x + c) + value == 180, "angles do not sum to 180")
    value2 = 180 - (a + x) - (b * x + c)
    need(value == value2, "direct evaluation and subtraction disagree")
    opts = numeric_options(item)
    keyed(item, [k for k, v in opts.items() if v == value])
    need(
        opts == {"A": Fraction(58), "B": Fraction(67), "C": Fraction(78), "D": Fraction(81)},
        "angle distractors do not reproduce",
    )
    return record(
        "exact",
        "triangle angle sum and remainder",
        ["solve angle sum then evaluate third", "subtract first two from 180"],
    )


def check_q10():
    item = load(U.format(10))
    outer, inner, constant, linear, extra = inputs(
        item,
        "outer",
        "inner",
        "constant",
        "linear",
        "extra",
        task="Which expression is equivalent",
        bindings=[
            bound(
                "stem",
                (
                    r"Which expression is equivalent to \(<<outer>>x(<<inner>>x-<<constant>>) + "
                    r"<<linear>>x(<<extra>>-x)\)?"
                ),
            )
        ],
    )
    a = outer * inner - linear
    b = linear * extra - outer * constant
    opts = item["options"]

    def coeff(t):
        m = re.fullmatch(r"(−|-)?(\d+)x² ([+−-]) (\d*)x", t)
        need(m is not None, f"unexpected option format: {t}")
        return Fraction(-1 if m.group(1) else 1) * int(m.group(2)), Fraction(m.group(4) or 1) * (
            1 if m.group(3) == "+" else -1
        )

    keyed(item, [k for k, t in opts.items() if coeff(t) == (a, b)])

    def original(x):
        return outer * x * (inner * x - constant) + linear * x * (extra - x)

    need(
        all(original(Fraction(x)) == a * x * x + b * x for x in (1, 2)),
        "expanded form fails substitution",
    )
    need(original(Fraction(1)) == -1 and original(Fraction(2)) == 8, "substitution checks differ")
    need(
        coeff(opts["A"]) == (5, -34)
        and coeff(opts["C"]) == (7, -20)
        and coeff(opts["D"]) == (12, -20),
        "wrong-answer paths fail",
    )
    return record(
        "exact",
        "two distributed products and collection",
        ["expand each product", "compare coefficients and substitute at 1 and 2"],
    )


def records():
    return {
        U.format(n): f()
        for n, f in [
            (6, check_q06),
            (7, check_q07),
            (8, check_q08),
            (9, check_q09),
            (10, check_q10),
        ]
    }


CHECKS = dict(zip(records(), [check_q06, check_q07, check_q08, check_q09, check_q10], strict=True))


@pytest.fixture
def copied_items(tmp_path: Path, monkeypatch: pytest.MonkeyPatch):
    target = tmp_path / "sat-5"
    shutil.copytree(ITEMS, target)
    monkeypatch.setattr("sat_form_checks.ITEMS_ROOT", target.parent)
    return target


def test_real_items_pass():
    assert len(records()) == 5


@pytest.mark.parametrize(
    ("number", "old", "new"),
    [
        (6, "key: C", "key: A"),
        (7, "key:\n- '9'", "key:\n- '8'"),
        (8, "key:\n- '-4'", "key:\n- '8'"),
        (9, "key: D", "key: A"),
        (10, "key: B", "key: A"),
    ],
)
def test_changed_key_fails(copied_items, number, old, new):
    path = copied_items / f"{U.format(number)}.yaml"
    text = path.read_text()
    assert old in text
    path.write_text(text.replace(old, new, 1))
    with pytest.raises(CheckFailure):
        CHECKS[U.format(number)]()


@pytest.mark.parametrize(
    ("number", "old", "new"),
    [
        (6, "m: 4", "m: 5"),
        (7, "coef: 6", "coef: 5"),
        (8, "slope: 2", "slope: 3"),
        (9, "a: 15", "a: 16"),
        (10, "inner: 3", "inner: 5"),
    ],
)
def test_changed_param_fails(copied_items, number, old, new):
    path = copied_items / f"{U.format(number)}.yaml"
    text = path.read_text()
    assert old in text
    path.write_text(text.replace(old, new, 1))
    with pytest.raises(CheckFailure):
        CHECKS[U.format(number)]()
