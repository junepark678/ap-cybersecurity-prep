"""Independent machine checks for SAT-5 m2-upper questions 06–10."""

from __future__ import annotations

import re
import shutil
from fractions import Fraction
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
    power, coef, constant, level = inputs(
        item,
        "power",
        "coef",
        "constant",
        "level",
        task="the sum of the",
        bindings=[
            bound(
                "stem",
                r"Consider the system of equations "
                r"\(y=x^{<<power>>}-<<coef>>x+<<constant>>\) and \(y=<<level>>\). What is "
                r"the sum of the \(x\)-coordinates of the points where the graphs intersect?",
            ),
            bound("path", "x^<<power>>-<<coef>>*x+<<constant>>"),
            bound("path", "<<level>>"),
        ],
    )
    need(power == 2, "expected quadratic")
    # Factor roots; independently use Vieta's sum.
    disc = coef * coef - 4 * (constant - level)
    need(
        disc.denominator == 1 and int(disc) >= 0 and int(int(disc) ** 0.5) ** 2 == int(disc),
        "discriminant is not a square",
    )
    rootdisc = Fraction(int(int(disc) ** 0.5))
    root1, root2 = (coef - rootdisc) / 2, (coef + rootdisc) / 2
    # This assigned item has an exact square discriminant.
    need(disc == 4, f"discriminant is {disc}, expected two real crossings")
    value = root1 + root2
    need(value == coef and root1 * root2 == constant - level, "root sum/product disagree")
    need(item["key"] == [str(value.numerator)], "SPR key differs from the crossing sum")
    need(
        item["calculator_path"]
        == [
            {"op": "plot", "expr": "x^2-4*x+3", "reads": "The parabola."},
            {
                "op": "plot",
                "expr": "0",
                "reads": "The horizontal line; their intersections are read from the graph.",
            },
        ],
        "calculator graph paths changed",
    )
    need(
        [Fraction(d["value"]) for d in item["distractors"]] == [value / 2, root2, root1],
        "intersection distractors do not reproduce",
    )
    return record(
        "exact",
        "quadratic crossings: roots and Vieta",
        ["solve the factored intersections", "use the sum and product of roots"],
        [value],
    )


def check_q08():
    item = load(U.format(8))
    x, intercept, slope = inputs(
        item,
        "input",
        "intercept",
        "slope",
        task="What is the value of",
        bindings=[
            bound(
                "stem",
                "The graph shows a straight line for the function \\(f\\). What is the "
                "value of \\(f(<<input>>)\\)?",
            ),
            bound("figure", "<<intercept>>+<<slope>>*x", "curves.f.expr"),
        ],
    )
    spec = load_yaml(ITEMS / item["figure"]["spec"])
    svg = (ITEMS / item["figure"]["svg"]).read_text(encoding="utf-8")
    need(sat_figures.check_svg(spec, svg) == [], "SVG disagrees with graph spec")
    pts = [(Fraction(p["x"]), Fraction(p["y"])) for p in spec["points"] if p["curve"] == "f"]
    need(
        len(pts) == 2 and all(y == intercept + slope * xx for xx, y in pts),
        "labeled graph points do not match params",
    )
    # Slope/intercept from graph points; independent interpolation between labeled points.
    (x1, y1), (x2, y2) = pts
    m = (y2 - y1) / (x2 - x1)
    value1 = intercept + slope * x
    value2 = y1 + (x - x1) * (y2 - y1) / (x2 - x1)
    need(m == slope and value1 == value2, "two graph readings disagree")
    need(item["key"] == [str(value1.numerator)], "SPR key differs from graph value")
    need(
        [Fraction(d["value"]) for d in item["distractors"]]
        == [x, intercept + slope * (x + 1), pts[-1][1]],
        "graph-reading distractors do not reproduce",
    )
    return record(
        "structural",
        "line through labeled points (−2,−3) and (4,9)",
        ["slope-intercept rule", "interpolate between labeled points"],
        [value1],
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
    outer, power, inner, constant, linear = inputs(
        item,
        "outer",
        "power",
        "inner",
        "constant",
        "linear",
        task="Which expression is equivalent",
        bindings=[
            bound(
                "stem",
                r"Which expression is equivalent to "
                r"\(<<outer>>x^{<<power>>}(<<inner>>x-<<constant>>) + "
                r"<<linear>>x^{<<power>>}\)?",
            )
        ],
    )
    need(power == 1, "this check expects the assigned linear monomial power")
    a, b = outer * inner, linear - outer * constant
    opts = item["options"]

    # Compare coefficients; independently evaluate at two inputs.
    def coeff(text):
        m = re.fullmatch(r"(\d+)x² ([+−-]) (\d*)x", text)
        need(m is not None, f"unexpected option format: {text}")
        return Fraction(m.group(1)), Fraction(m.group(3) or 1) * (1 if m.group(2) == "+" else -1)

    matching = [k for k, t in opts.items() if coeff(t) == (a, b)]
    keyed(item, matching)

    def orig(x):
        return outer * x**power * (inner * x - constant) + linear * x**power

    def simplified(x):
        return a * x * x + b * x

    need(
        all(orig(Fraction(x)) == simplified(Fraction(x)) for x in (1, 2)),
        "expanded expression fails substitution",
    )
    built = {
        "A": (a, outer * constant + linear),
        "C": (outer + inner, -outer * constant),
        "D": (a, -outer * constant),
    }
    for letter, pair in built.items():
        need(
            coeff(opts[letter]) == pair, f"distractor {letter} does not reproduce its stated error"
        )
    return record(
        "exact",
        "distribute monomial and combine coefficients",
        ["coefficient collection", "evaluate original and simplified at 1 and 2"],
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
        (7, "- '4'", "- '5'"),
        (8, "- '5'", "- '6'"),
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
        (7, "coef: 4", "coef: 5"),
        (8, "slope: 2", "slope: 3"),
        (9, "a: 15", "a: 16"),
        (10, "inner: 4", "inner: 5"),
    ],
)
def test_changed_param_fails(copied_items, number, old, new):
    path = copied_items / f"{U.format(number)}.yaml"
    text = path.read_text()
    assert old in text
    path.write_text(text.replace(old, new, 1))
    with pytest.raises(CheckFailure):
        CHECKS[U.format(number)]()
