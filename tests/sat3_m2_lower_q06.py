"""Exact machine checks for SAT-3 Math module 2 lower questions 6–10."""

from __future__ import annotations

import shutil
from fractions import Fraction as F
from pathlib import Path

import pytest
import sat_form_checks as c
from apcy import bc_calc_expr, bc_items, sat_figures
from apcy.yamlio import load_yaml


def check_q06() -> dict:
    i = c.load("sat-3-m2-lower-q06")
    total, cx, cy, revenue = c.inputs(
        i,
        "total",
        "cx",
        "cy",
        "revenue",
        task="How many X packages were sold?",
        bindings=[
            c.bound(
                "stem",
                r"A shop sold <<total>> packages of types X and Y. "
                r"If \(x\) and \(y\) are their counts, "
                r"then \(x+y=<<total>>\). Revenue was <<revenue>> units, "
                r"with <<cx>> units per X package "
                r"and <<cy>> per Y package: \(<<cx>>x+<<cy>>y=<<revenue>>\). "
                "How many X packages were sold?",
            )
        ],
    )
    x = F(total * cy - revenue, cy - cx)
    y = F(total) - x
    c.need(x == 2 and y == 6, "equation solution differs")
    c.need((F(revenue) - cx * total) / (cy - cx) == y and total - y == x, "elimination differs")
    key = c.entry_checks(i, [x])
    wrong = {"6": y, "-2": F(-2), "1": F(1)}
    c.need(all(F(v) == wrong[v] for v in wrong), "distractor calculation differs")
    return c.record("exact", "solve and eliminate", ["substitution", "elimination"], key)


def check_q07() -> dict:
    i = c.load("sat-3-m2-lower-q07")
    lx, rx, vx, minimum = c.inputs(
        i,
        "left_x",
        "right_x",
        "vertex_x",
        "minimum",
        task="What is the value of f(1) × f(5)?",
        bindings=[
            c.bound(
                "stem",
                (
                    "The graph shows the function f. What is the value of "
                    "f(<<left_x>>) × f(<<right_x>>)?"
                ),
            ),
            c.bound("figure", "(x-<<vertex_x>>)*(x-<<vertex_x>>)+<<minimum>>", "curves.f.expr"),
            c.bound("figure", "f", "curves.f.label"),
        ],
    )
    spec = load_yaml(c.ITEMS_ROOT / "sat-3" / i["figure"]["spec"])
    svg = (c.ITEMS_ROOT / "sat-3" / i["figure"]["svg"]).read_text(encoding="utf-8")
    c.need(sat_figures.check_svg(spec, svg) == [], "SVG differs from source graphic")
    expr = bc_calc_expr.compile_expr(spec["curves"][0]["expr"])
    f1, f5 = expr(F(lx)), expr(F(rx))
    product = f1 * f5
    c.need(
        (F(minimum) + (lx - vx) ** 2) * (F(minimum) + (rx - vx) ** 2) == product,
        "vertex method differs",
    )
    c.need(product == 25, "graph values differ")
    c.need(
        [F(10), F(5), F(16)] == [f1 + f5, f1, (lx - vx) ** 2 * (rx - vx) ** 2],
        "distractors do not reproduce",
    )
    key = c.entry_checks(i, [product])
    return c.record("exact", "evaluate source curve", ["curve evaluation", "vertex symmetry"], key)


def check_q08() -> dict:
    i = c.load("sat-3-m2-lower-q08")
    offset, minimum, upper = c.inputs(
        i,
        "offset",
        "minimum",
        "upper",
        task="Which value is the greatest integer x that satisfies both x + 3 ≥ 6 and x < 5?",
        bindings=[
            c.bound(
                "stem",
                (
                    "Which value is the greatest integer x that satisfies both "
                    "x + <<offset>> ≥ <<minimum>> and x < <<upper>>?"
                ),
            )
        ],
    )
    lo, hi = minimum - offset, upper
    answer = hi - 1
    c.need(lo <= answer < hi and answer == 4, "integer interval differs")
    c.need(answer + 1 == hi and not answer + 1 < hi, "greatest integer check failed")
    opts = c.numeric_options(i)
    c.keyed(i, [letter for letter, value in opts.items() if value == answer])
    c.need(opts["A"] == -9 and opts["B"] == -4 and opts["C"] == 1, "distractors do not reproduce")
    return c.record("exact", "intersect bounds", ["isolate inequalities", "integer-bound check"])


def check_q09() -> dict:
    i = c.load("sat-3-m2-lower-q09")
    (circumference,) = c.inputs(
        i,
        "circumference",
        task="What is its area?",
        bindings=[
            c.bound("stem", "A circle has circumference <<circumference>>π. What is its area?")
        ],
    )
    radius = F(circumference, 2)
    area = radius**2
    c.need(F(circumference**2, 4) == area == 25, "area derivations differ")
    opts = {k: bc_items.plain_option(v) for k, v in i["options"].items()}
    c.need(opts == {"A": "5π", "B": "10π", "C": "25π", "D": "100π"}, "options differ")
    c.keyed(i, [k for k, v in opts.items() if v == f"{area}π"])
    c.need(
        [f"{radius}π", f"{circumference}π", f"{circumference**2}π"]
        == [opts["A"], opts["B"], opts["D"]],
        "distractors do not reproduce",
    )
    return c.record("exact", "circumference to area", ["solve radius", "eliminate radius"])


def check_q10() -> dict:
    i = c.load("sat-3-m2-lower-q10")
    h, p, r = c.inputs(
        i,
        "h",
        "p",
        "r",
        task="what is the discriminant of the equivalent quadratic equation?",
        bindings=[
            c.bound(
                "stem",
                (
                    r"For the equation \((x-<<h>>)^<<p>>=<<r>>\), what is the discriminant "
                    "of the equivalent quadratic equation?"
                ),
            )
        ],
    )
    # p=2; expand to x²-2hx+h²-r.
    a, b, d = F(1), F(-2 * h), F(h * h - r)
    disc = b * b - 4 * a * d
    roots = F(h) - F(r) ** FractionHalf, F(h) + F(r) ** FractionHalf
    c.need(disc == (roots[1] - roots[0]) ** 2 == 16, "discriminant derivations differ")
    opts = c.numeric_options(i)
    c.keyed(i, [letter for letter, value in opts.items() if value == disc])
    c.need(
        opts["A"] == abs(b) and opts["B"] == b * b - 5 * a * d and opts["D"] == d * d,
        "distractors do not reproduce",
    )
    return c.record("exact", "expand quadratic", ["coefficient formula", "root difference"])


FractionHalf = F(1, 2)


def records() -> dict[str, dict]:
    return {
        f"sat-3-m2-lower-q{n:02d}": fn()
        for n, fn in [
            (6, check_q06),
            (7, check_q07),
            (8, check_q08),
            (9, check_q09),
            (10, check_q10),
        ]
    }


@pytest.fixture
def copied_items(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    target = tmp_path / "sat"
    shutil.copytree(c.ITEMS_ROOT, target)
    monkeypatch.setattr(c, "ITEMS_ROOT", target)
    return target


def test_all_five_assigned_items_pass() -> None:
    assert len(records()) == 5


@pytest.mark.parametrize(
    ("item", "old", "new"),
    [
        ("sat-3-m2-lower-q06.yaml", "revenue: 22", "revenue: 23"),
        ("sat-3-m2-lower-q07.yaml", "minimum: 1", "minimum: 2"),
        ("sat-3-m2-lower-q08.yaml", "upper: 5", "upper: 6"),
        ("sat-3-m2-lower-q09.yaml", "circumference: 10", "circumference: 11"),
        ("sat-3-m2-lower-q10.yaml", "h: 3", "h: 4"),
    ],
)
def test_changed_param_fails(copied_items: Path, item: str, old: str, new: str) -> None:
    path = copied_items / "sat-3" / item
    path.write_text(path.read_text(encoding="utf-8").replace(old, new, 1), encoding="utf-8")
    with pytest.raises(c.CheckFailure):
        records()


@pytest.mark.parametrize(
    ("item", "old", "new"),
    [
        ("sat-3-m2-lower-q06.yaml", "- '2'", "- '3'"),
        ("sat-3-m2-lower-q07.yaml", "- '25'", "- '26'"),
        ("sat-3-m2-lower-q08.yaml", "key: D", "key: C"),
        ("sat-3-m2-lower-q09.yaml", "key: C", "key: D"),
        ("sat-3-m2-lower-q10.yaml", "key: C", "key: B"),
    ],
)
def test_changed_key_fails(copied_items: Path, item: str, old: str, new: str) -> None:
    path = copied_items / "sat-3" / item
    path.write_text(path.read_text(encoding="utf-8").replace(old, new, 1), encoding="utf-8")
    with pytest.raises(c.CheckFailure):
        records()
