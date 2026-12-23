"""Exact machine checks for SAT-3 Math module 2 upper questions 6–10."""

from __future__ import annotations

import shutil
from fractions import Fraction as F
from pathlib import Path

import pytest
import sat_form_checks as c
from apcy import bc_calc_expr, bc_items, sat_figures
from apcy.yamlio import load_yaml


def check_q06() -> dict:
    i = c.load("sat-3-m2-upper-q06")
    red_points, blue_points, difference, total_points = c.inputs(
        i,
        "red_points",
        "blue_points",
        "difference",
        "total_points",
        task="How many red tokens does the player have?",
        bindings=[
            c.bound(
                "stem",
                r"At a game, a player earns \(<<red_points>>\) points for each red token "
                r"and \(<<blue_points>>\) points for each blue token. The player has "
                r"\(<<difference>>\) more red tokens than blue tokens and earns "
                r"\(<<total_points>>\) points in all.",
            )
        ],
    )
    red = F(total_points + blue_points * difference, red_points + blue_points)
    blue = red - difference
    c.need(red == 6 and blue == 3, "token counts differ")
    c.need(
        (F(total_points) + blue_points * difference) / (red_points + blue_points) == red,
        "elimination differs",
    )
    c.need(red_points * red + blue_points * blue == total_points, "weighted total differs")
    key = c.entry_checks(i, [red])
    c.need(
        [
            blue,
            F((total_points - blue_points * difference) / (red_points - blue_points)),
            F(total_points, red_points),
        ]
        == [3, 12, F(15, 2)],
        "distractors do not reproduce",
    )
    return c.record(
        "exact",
        "token-count difference and weighted score",
        ["elimination", "substitution"],
        key,
    )


def check_q07() -> dict:
    i = c.load("sat-3-m2-upper-q07")
    left_x, vertex_x, right_x, vertex, shift = c.inputs(
        i,
        "left_x",
        "vertex_x",
        "right_x",
        "vertex",
        "shift",
        task=(
            "How much greater is the absolute change in f from x = 2 to x = 6 than the "
            "absolute change from x = 0 to x = 2?"
        ),
        bindings=[
            c.bound(
                "stem",
                "How much greater is the absolute change in f from x = <<vertex_x>> to "
                "x = <<right_x>> than the absolute change from x = <<left_x>> to "
                "x = <<vertex_x>>?",
            ),
            c.bound("figure", "abs(x-<<vertex>>)+<<shift>>", "curves.f.expr"),
            c.bound("figure", "f", "curves.f.label"),
        ],
    )
    spec = load_yaml(c.ITEMS_ROOT / "sat-3" / i["figure"]["spec"])
    svg = (c.ITEMS_ROOT / "sat-3" / i["figure"]["svg"]).read_text(encoding="utf-8")
    c.need(sat_figures.check_svg(spec, svg) == [], "SVG differs from source graphic")
    c.need(
        (spec["curves"][0]["label"]["x"], spec["curves"][0]["label"]["y"]) == (5, 2),
        "curve label overlaps the graph",
    )
    expr = bc_calc_expr.compile_expr(spec["curves"][0]["expr"])
    y_left, y_vertex, y_right = expr(F(left_x)), expr(F(vertex_x)), expr(F(right_x))
    left_change, right_change = abs(y_vertex - y_left), abs(y_right - y_vertex)
    difference = right_change - left_change
    c.need((y_left, y_vertex, y_right) == (3, 1, 5), "marked points differ from source curve")
    c.need(
        (
            F(abs(left_x - vertex) + shift),
            F(abs(vertex_x - vertex) + shift),
            F(abs(right_x - vertex) + shift),
        )
        == (y_left, y_vertex, y_right),
        "absolute-distance calculation differs",
    )
    c.need((left_change, right_change, difference) == (2, 4, 2), "ordered absolute changes differ")
    c.need(
        (left_change + right_change, right_change, y_right) == (6, 4, 5),
        "distractors do not reproduce",
    )
    key = c.entry_checks(i, [difference])
    return c.record(
        "exact", "source graph and curve", ["marked-coordinate changes", "curve evaluation"], key
    )


def check_q08() -> dict:
    i = c.load("sat-3-m2-upper-q08")
    a, b, cc, d, e, upper_bound = c.inputs(
        i,
        "a",
        "b",
        "c",
        "d",
        "e",
        "upper_bound",
        task=(
            "Which interval represents the solution set of the system "
            "−3(2x − 1) ≤ 4x + 13 and 2x + 1 < 10?"
        ),
        bindings=[
            c.bound(
                "stem", "Which interval represents the solution set of the system "
                "<<a>>(<<b>>x − <<c>>) ≤ <<d>>x + <<e>> and 2x + 1 < <<upper_bound>>?"
            )
        ],
    )
    threshold = F(a * cc + e, a * b - d)
    upper = F(upper_bound - 1, 2)
    c.need(
        threshold == F(-1) and a * (b * threshold - cc) == d * threshold + e,
        "boundary differs",
    )
    c.need(F(a * (b * (threshold - 1) - cc)) > d * (threshold - 1) + e, "lower-side check differs")
    c.need(F(a * (b * (threshold + 1) - cc)) <= d * (threshold + 1) + e, "upper-side check differs")
    c.need(
        2 * threshold + 1 < upper_bound and 2 * upper + 1 == upper_bound,
        "second constraint differs",
    )
    c.need(
        {k: bc_items.plain_option(v) for k, v in i["options"].items()}
        == {"A": "[-8/5, 9/2)", "B": "(-∞, -1]", "C": "[-1, 9/2)", "D": "[1, 9/2)"},
        "options differ",
    )
    c.keyed(i, ["C"] if threshold == F(-1) else [])
    wrong_distribution = F(e - a * cc, a * b - d)
    wrong_constant_sign = F(-(a * cc + e), a * b - d)
    c.need(
        [wrong_distribution, threshold, wrong_constant_sign, upper]
        == [F(-8, 5), F(-1), F(1), F(9, 2)],
        "distractor errors do not reproduce",
    )
    return c.record(
        "exact",
        "intersected linear inequalities",
        ["negative-factor distribution", "sign reversal", "strict upper bound"],
    )


def check_q09() -> dict:
    i = c.load("sat-3-m2-upper-q09")
    x1, y1, px, py = c.inputs(
        i,
        "x1",
        "y1",
        "px",
        "py",
        task="What is the area of the circle?",
        bindings=[
            c.bound(
                "stem",
                "The endpoints of a circle's diameter are (<<x1>>, <<y1>>) and "
                "(<<px>>, <<py>>). What is the area of the circle?",
            )
        ],
    )
    dx, dy = px - x1, py - y1
    diameter_squared = dx * dx + dy * dy
    radius_squared = F(diameter_squared, 4)
    area = radius_squared
    c.need(
        (dx, dy, diameter_squared, radius_squared, area) == (8, 12, 208, 52, 52),
        "distance or area differs",
    )
    opts = {letter: bc_items.plain_option(value) for letter, value in i["options"].items()}
    c.need(opts == {"A": "16π", "B": "36π", "C": "52π", "D": "100π"}, "options differ")
    c.keyed(i, [letter for letter, value in opts.items() if value == f"{area}π"])
    c.need(
        [F((dx / 2) ** 2), F((dy / 2) ** 2), F(((dx + dy) / 2) ** 2)] == [16, 36, 100],
        "distractors do not reproduce",
    )
    return c.record(
        "exact", "circle center and point", ["distance from coordinates", "area from radius"]
    )


def check_q10() -> dict:
    i = c.load("sat-3-m2-upper-q10")
    power, total, product, zero, shift = c.inputs(
        i,
        "power",
        "sum",
        "product",
        "zero",
        "shift",
        task="What is the greater solution?",
        bindings=[
            c.bound(
                "stem",
                r"The equation \((x - <<shift>>)^<<power>> - <<sum>>(x - <<shift>>) + "
                r"<<product>> = <<zero>>\) has two real solutions. What is the greater solution?",
            )
        ],
    )
    c.need(power == 2 and zero == 0 and shift == 5, "quadratic form differs")
    disc = total * total - 4 * product
    roots = (F(total) - F(disc) ** F(1, 2)) / 2, (F(total) + F(disc) ** F(1, 2)) / 2
    solutions = tuple(root + shift for root in roots)
    c.need(disc == 64 and roots == (9, 17), "quadratic formula differs")
    c.need((F(9 * 17), F(9 + 17)) == (product, total), "factored roots differ")
    c.need(solutions == (14, 22), "shifted solutions differ")
    opts = c.numeric_options(i)
    c.keyed(i, [letter for letter, value in opts.items() if value == solutions[1]])
    c.need(opts == {"A": F(14), "B": F(17), "C": F(18), "D": F(22)}, "options differ")
    c.need(
        (roots[0] + shift, roots[1], (solutions[0] + solutions[1]) / 2)
        == (opts["A"], opts["B"], opts["C"]),
        "distractor errors do not reproduce",
    )
    return c.record("exact", "shifted quadratic roots", ["factorization", "variable shift"])


def records() -> dict[str, dict]:
    return {
        f"sat-3-m2-upper-q{n:02d}": fn()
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
    "item,old,new",
    [
        ("sat-3-m2-upper-q06.yaml", "total_points: 30", "total_points: 31"),
        ("sat-3-m2-upper-q07.yaml", "vertex_x: 2", "vertex_x: 3"),
        ("sat-3-m2-upper-q08.yaml", "e: 13", "e: 14"),
        ("sat-3-m2-upper-q09.yaml", "px: 6", "px: 7"),
        ("sat-3-m2-upper-q10.yaml", "product: 153", "product: 154"),
        ("sat-3-m2-upper-q10.yaml", "shift: 5", "shift: 6"),
    ],
)
def test_changed_param_fails(copied_items: Path, item: str, old: str, new: str) -> None:
    path = copied_items / "sat-3" / item
    path.write_text(path.read_text(encoding="utf-8").replace(old, new, 1), encoding="utf-8")
    with pytest.raises(c.CheckFailure):
        records()


@pytest.mark.parametrize(
    "item,old,new",
    [
        ("sat-3-m2-upper-q06.yaml", "- '6'", "- '7'"),
        ("sat-3-m2-upper-q07.yaml", "- '2'", "- '3'"),
        ("sat-3-m2-upper-q08.yaml", "key: C", "key: B"),
        ("sat-3-m2-upper-q09.yaml", "key: C", "key: B"),
        ("sat-3-m2-upper-q10.yaml", "key: D", "key: A"),
    ],
)
def test_changed_key_fails(copied_items: Path, item: str, old: str, new: str) -> None:
    path = copied_items / "sat-3" / item
    path.write_text(path.read_text(encoding="utf-8").replace(old, new, 1), encoding="utf-8")
    with pytest.raises(c.CheckFailure):
        records()
