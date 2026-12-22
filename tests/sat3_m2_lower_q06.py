"""Exact machine checks for SAT-3 Math module 2 lower questions 6–10."""

from __future__ import annotations

import re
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
        task="How many Y packages were sold?",
        bindings=[
            c.bound(
                "stem",
                r"A shop sold <<total>> packages of types X and Y. "
                r"If \(x\) and \(y\) are their counts, "
                r"then \(x+y=<<total>>\). Revenue was <<revenue>> units, "
                r"with <<cx>> units per X package "
                r"and <<cy>> per Y package: \(<<cx>>x+<<cy>>y=<<revenue>>\). "
                "How many Y packages were sold?",
            )
        ],
    )
    y = F(revenue - cx * total, cy - cx)
    x = F(total) - y
    c.need(x == 2 and y == 6, "equation solution differs")
    c.need(F(revenue) - cx * total == (cy - cx) * y, "one subtraction does not isolate y")
    key = c.entry_checks(i, [y])
    wrong = {
        "reports-second-variable": x,
        "distributes-negative-incorrectly": F(-6),
        "fails-to-scale-elimination-equation": F(7),
    }
    c.need(
        all(F(d["value"]) == wrong[d["error"]] for d in i["distractors"]),
        "distractor calculation differs",
    )
    return c.record("exact", "subtract scaled total equation", ["weighted-total subtraction"], key)


def check_q07() -> dict:
    i = c.load("sat-3-m2-lower-q07")
    lx, rx, vx, minimum, scale = c.inputs(
        i,
        "left_x",
        "right_x",
        "vertex_x",
        "minimum",
        "scale",
        task="What is the value of f(0) × f(5)?",
        bindings=[
            c.bound(
                "stem",
                (
                    "The graph shows the function f. What is the value of "
                    "f(<<left_x>>) × f(<<right_x>>)?"
                ),
            ),
            c.bound(
                "figure",
                "<<scale>>*(x-<<vertex_x>>)*(x-<<vertex_x>>)+<<minimum>>",
                "curves.f.expr",
            ),
            c.bound("figure", "f", "curves.f.label"),
        ],
    )
    spec = load_yaml(c.ITEMS_ROOT / "sat-3" / i["figure"]["spec"])
    svg = (c.ITEMS_ROOT / "sat-3" / i["figure"]["svg"]).read_text(encoding="utf-8")
    c.need(sat_figures.check_svg(spec, svg) == [], "SVG differs from source graphic")
    expr = bc_calc_expr.compile_expr(spec["curves"][0]["expr"])
    fleft, fright = expr(F(lx)), expr(F(rx))
    expected_points = [
        {"curve": "f", "x": lx, "y": 11},
        {"curve": "f", "x": rx, "y": 21},
    ]
    c.need(spec["points"] == expected_points, "marked readings differ")
    c.need(
        fleft == spec["points"][0]["y"] and fright == spec["points"][1]["y"],
        "markers disagree with curve",
    )
    dimensions = re.search(r'<svg[^>]*width="(\d+)"[^>]*height="(\d+)"', svg)
    c.need(
        dimensions is not None and max(map(int, dimensions.groups())) <= 520,
        "SVG exceeds 520px",
    )
    product = fleft * fright
    c.need(
        (F(minimum) + scale * (lx - vx) ** 2) * (F(minimum) + scale * (rx - vx) ** 2) == product,
        "vertex-distance method differs",
    )
    c.need((fleft, fright, product) == (11, 21, 231), "graph readings or product differ")
    c.need(
        [F(32), F(11), F(36)] == [fleft + fright, fleft, (lx - vx) ** 2 * (rx - vx) ** 2],
        "distractors do not reproduce",
    )
    key = c.entry_checks(i, [product])
    return c.record(
        "exact", "evaluate marked graph values", ["marked ordinate reads", "curve evaluation"], key
    )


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
    c.need(opts["A"] == -2 and opts["B"] == 0 and opts["C"] == 3, "distractors do not reproduce")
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
    h, p, r, zero = c.inputs(
        i,
        "h",
        "p",
        "r",
        "zero",
        task="What is the discriminant b² − 4c of this normalized equation?",
        bindings=[
            c.bound(
                "stem",
                (
                    r"Write \((x-<<h>>)^<<p>>=<<r>>\) in the form x² + bx + c = <<zero>>. "
                    "What is the discriminant b² − 4c of this normalized equation?"
                ),
            )
        ],
    )
    c.need(p == 2 and zero == 0, "normalization form differs")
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
        ("sat-3-m2-lower-q07.yaml", "minimum: 3", "minimum: 4"),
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
        ("sat-3-m2-lower-q06.yaml", "value: '2'", "value: '3'"),
        ("sat-3-m2-lower-q07.yaml", "- '231'", "- '232'"),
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
