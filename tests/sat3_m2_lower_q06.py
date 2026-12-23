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
    baseline = cx * total
    surplus = revenue - baseline
    y = F(surplus, cy - cx)
    x = F(total) - y
    # Independently search the finite integer counts allowed by the package total.
    feasible_y = [candidate for candidate in range(int(total) + 1)
                  if cx * (total - candidate) + cy * candidate == revenue]
    substituted_y = F(feasible_y[0]) if len(feasible_y) == 1 else F(-1)
    c.need((baseline, surplus, x, y) == (39, 6, 7, 6), "equation solution differs")
    c.need(F(revenue) - baseline == (cy - cx) * y, "one subtraction does not isolate y")
    c.need(len(feasible_y) == 1 and substituted_y == y, "finite-count method differs")
    key = c.entry_checks(i, [y])
    wrong = {
        "reports-first-variable": x,
        "reverses-right-subtraction-only": F(baseline - revenue),
        "divides-by-x-price": F(revenue - cx * total, cx),
    }
    c.need(
        all(F(d["value"]) == wrong[d["error"]] for d in i["distractors"]),
        "distractor calculation differs",
    )
    return c.record(
        "exact",
        "elimination and finite-count methods agree",
        ["weighted-total elimination", "enumerate feasible integer counts"],
        key,
    )


def check_q07() -> dict:
    i = c.load("sat-3-m2-lower-q07")
    lx, rx, vx, minimum, scale = c.inputs(
        i,
        "left_x",
        "right_x",
        "vertex_x",
        "minimum",
        "scale",
        task=(
            "A sensor records signal strength f(x), in arbitrary units, x minutes after startup. "
            "What is the product of its readings at 0 and 5 minutes after startup, "
            "in squared signal units?"
        ),
        bindings=[
            c.bound(
                "stem",
                (
                    "A sensor records signal strength f(x), in arbitrary units, "
                    "x minutes after startup. What is the product of its readings at "
                    "<<left_x>> and <<right_x>> minutes after startup, "
                    "in squared signal units?"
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
    c.need(
        [{key: point[key] for key in ("curve", "x", "y")} for point in spec["points"]]
        == expected_points,
        "marked readings differ",
    )
    c.need(
        [point.get("label", {}).get("text") for point in spec["points"]]
        == ["(0, 11)", "(5, 21)"],
        "marked coordinates are not visibly labelled",
    )
    c.need(
        [point["label"] for point in spec["points"]]
        == [
            {"text": "(0, 11)", "dx": -44, "dy": -7},
            {"text": "(5, 21)", "dx": -46, "dy": -11},
        ]
        and spec["curves"][0]["label"] == {"text": "f", "x": "3.7", "y": 28},
        "label placements differ from the reviewed positions",
    )
    c.need('(0, 11)' in svg and '(5, 21)' in svg, "visible point labels differ")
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
        [F(32), F(11), F(10)] == [fleft + fright, fleft, fright - fleft],
        "distractors do not reproduce",
    )
    c.need(
        [d["error"] for d in i["distractors"]]
        == ["adds-ordinates", "uses-one-ordinate", "subtracts-readings"],
        "distractor error codes differ",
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
    (radius,) = c.inputs(
        i,
        "radius",
        task="What is the circle's area?",
        bindings=[
            c.bound("stem", "A circle has radius <<radius>>. What is the circle's area?")
        ],
    )
    area = F(radius**2)
    # A circle's area is half its circumference times its radius.
    circumference = 2 * F(radius)
    sector_area = circumference * F(radius) / 2
    c.need(area == 25, "area differs")
    c.need(sector_area == area, "circumference-radius method differs")
    opts = {k: bc_items.plain_option(v) for k, v in i["options"].items()}
    c.need(opts == {"A": "5π", "B": "10π", "C": "25π", "D": "625π"}, "options differ")
    c.keyed(i, [k for k, v in opts.items() if v == f"{area}π"])
    c.need(
        [f"{radius}π", f"{2 * radius}π", f"{area**2}π"]
        == [opts["A"], opts["B"], opts["D"]],
        "distractors do not reproduce",
    )
    return c.record(
        "exact",
        "area and circumference-radius methods agree",
        ["square radius", "half circumference times radius"],
    )


def check_q10() -> dict:
    i = c.load("sat-3-m2-lower-q10")
    b_abs, constant, factor, zero = c.inputs(
        i,
        "b",
        "c",
        "factor",
        "zero",
        task="What is the discriminant b² − 4c?",
        bindings=[
            c.bound(
                "stem",
                "The equation x² − <<b>>x + <<c>> = <<zero>> has the form x² + bx + c = 0. "
                "What is the discriminant b² − <<factor>>c?",
            )
        ],
    )
    c.need(zero == 0, "normalized equation differs")
    b = -b_abs
    disc = F(b * b - factor * constant)
    # Complete the square: (x+b/2)^2 = (b^2-4c)/4 at a root.
    completed_square_remainder = F(b * b, 4) - constant
    completed_square_discriminant = 4 * completed_square_remainder
    c.need(disc == 17, "discriminant differs")
    c.need(completed_square_discriminant == disc, "completing-square method differs")
    opts = c.numeric_options(i)
    c.keyed(i, [letter for letter, value in opts.items() if value == disc])
    c.need(
        opts["A"] == abs(b)
        and opts["B"] == b * b - 5 * constant
        and opts["D"] == constant * constant,
        "distractors do not reproduce",
    )
    return c.record(
        "exact",
        "formula and completing-square methods agree",
        ["coefficient formula", "complete the square"],
    )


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
        ("sat-3-m2-lower-q06.yaml", "revenue: 45", "revenue: 46"),
        ("sat-3-m2-lower-q07.yaml", "minimum: 3", "minimum: 4"),
        ("sat-3-m2-lower-q08.yaml", "upper: 5", "upper: 6"),
        ("sat-3-m2-lower-q09.yaml", "radius: 5", "radius: 6"),
        ("sat-3-m2-lower-q10.yaml", "b: 7", "b: 8"),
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
        ("sat-3-m2-lower-q06.yaml", "value: '7'", "value: '8'"),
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
