"""Source-driven checks for SAT-3 Math Module 2 upper questions 1–3."""

from __future__ import annotations

import shutil
from fractions import Fraction as F
from math import isqrt
from pathlib import Path

import pytest
import sat_form_checks as c
from apcy import sat_figures
from apcy.yamlio import load_yaml


def check_q01() -> dict:
    i = c.load("sat-3-m2-upper-q01")
    m, b = c.inputs(
        i,
        "m",
        "b",
        task=r"What is the positive \(x\)-coordinate of an intersection?",
        bindings=[
            c.bound(
                "stem",
                r"The graphs of \(y=x^2\) and \(y=<<m>>x+<<b>>\) intersect at two points. "
                r"What is the positive \(x\)-coordinate of an intersection?",
            )
        ],
    )
    c.need((m, b) == (2, 3), "nonlinear system parameters differ")
    # Solve x²=mx+b by factoring and by the quadratic formula.
    disc = m * m + 4 * b
    root_disc = isqrt(int(disc))
    roots = (F(m - root_disc, 2), F(m + root_disc, 2))
    c.need(disc == root_disc * root_disc and roots == (-1, 3), "intersection inputs differ")
    c.need((roots[0] + roots[1] == m) and roots[0] * roots[1] == -b, "factored roots differ")
    outputs = (roots[0] ** 2, m * roots[1] + b)
    c.need(outputs == (1, 9), "intersection outputs differ")
    opts = c.numeric_options(i)
    c.need(opts == {"A": F(-1), "B": F(3), "C": F(5), "D": F(9)}, "options differ")
    c.keyed(i, [k for k, v in opts.items() if v == roots[1]])
    c.need(
        (roots[0], roots[1] + b - 1, outputs[1]) == (opts["A"], opts["C"], opts["D"]),
        "wrong answers differ",
    )
    c.need(
        ("x^2", "2*x+3") == tuple(x["expr"] for x in i["calculator_path"][:2]),
        "calculator plots differ",
    )
    return c.record(
        "exact", "quadratic-line intersection", ["factored system", "quadratic formula"], [roots[1]]
    )


def check_q02() -> dict:
    i = c.load("sat-3-m2-upper-q02")
    y, a, b, total = c.inputs(
        i,
        "y",
        "a",
        "b",
        "total",
        task=r"What is \(x\)?",
        bindings=[
            c.bound(
                "stem",
                r"A value \(x\) and the known value \(y=<<y>>\) satisfy "
                r"\(<<a>>x+<<b>>y=<<total>>\). What is \(x\)?",
            )
        ],
    )
    remainder = F(total - b * y, a)
    x = remainder
    c.need((y, a, b, total, x) == (3, 5, 3, 49, 8), "substitution result differs")
    c.need(a * x + b * y == total and (total - b * y) == 40, "equation check differs")
    opts = c.numeric_options(i)
    c.need(opts == {"A": F(-8), "B": F(40), "C": F(5), "D": F(8)}, "options differ")
    c.keyed(i, [k for k, v in opts.items() if v == x])
    c.need(
        (F((b * y - total) / a), total - b * y, F(a), x)
        == (opts["A"], opts["B"], opts["C"], opts["D"]),
        "wrong answers differ",
    )
    return c.record(
        "exact", "substitution and isolation", ["substitution", "equation verification"], [x]
    )


def check_q03() -> dict:
    i = c.load("sat-3-m2-upper-q03")
    hyp, num, den = c.inputs(
        i,
        "hyp",
        "num",
        "den",
        task="what is the length, in units, of the side opposite angle \\(A\\)?",
        bindings=[
            c.bound(
                "stem",
                r"In the figure, triangle \(ABC\) is right at \(C\), and its hypotenuse is "
                r"<<hyp>> units. If \(\sin A=<<num>>/<<den>>\), what is the length, "
                r"in units, of the side opposite angle \(A\)?",
            ),
            c.bound("figure", "Right triangle ABC", "title"),
            c.bound("figure", "<<hyp>>", "segments.ab.label"),
        ],
    )
    spec = load_yaml(c.ITEMS_ROOT / "sat-3" / i["figure"]["spec"])
    svg = (c.ITEMS_ROOT / "sat-3" / i["figure"]["svg"]).read_text(encoding="utf-8")
    c.need(sat_figures.check_svg(spec, svg) == [], "SVG differs from figure specification")
    pts = {p["id"]: (F(p["x"]), F(p["y"])) for p in spec["points"]}
    ab2 = sum((pts["B"][j] - pts["A"][j]) ** 2 for j in (0, 1))
    ac2 = sum((pts["C"][j] - pts["A"][j]) ** 2 for j in (0, 1))
    bc2 = sum((pts["B"][j] - pts["C"][j]) ** 2 for j in (0, 1))
    c.need((ab2, ac2, bc2) == (100, 36, 64) and ac2 + bc2 == ab2, "graphic is not 6-8-10")
    opposite = F(hyp * num, den)
    c.need((hyp, num, den, opposite) == (10, 4, 5, 8), "sine calculation differs")
    c.need(F(2) == hyp / den and F(14) == hyp + num and F(5) == den, "wrong answers differ")
    opts = c.numeric_options(i)
    c.need(opts == {"A": F(2), "B": F(5), "C": F(8), "D": F(14)}, "options differ")
    c.keyed(i, [k for k, v in opts.items() if v == opposite])
    return c.record(
        "exact",
        "sine ratio and source triangle",
        ["ratio scaling", "Pythagorean sides"],
        [opposite],
    )


def records() -> dict[str, dict]:
    return {
        "sat-3-m2-upper-q01": check_q01(),
        "sat-3-m2-upper-q02": check_q02(),
        "sat-3-m2-upper-q03": check_q03(),
    }


@pytest.fixture
def copied_items(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    target = tmp_path / "sat"
    shutil.copytree(c.ITEMS_ROOT, target)
    monkeypatch.setattr(c, "ITEMS_ROOT", target)
    return target


def test_assigned_items_pass() -> None:
    assert len(records()) == 3


@pytest.mark.parametrize(
    "filename,old,new",
    [
        ("sat-3-m2-upper-q01.yaml", "m: 2", "m: 4"),
        ("sat-3-m2-upper-q02.yaml", "total: 49", "total: 50"),
        ("sat-3-m2-upper-q03.yaml", "hyp: 10", "hyp: 11"),
    ],
)
def test_changed_parameter_fails(copied_items: Path, filename: str, old: str, new: str) -> None:
    path = copied_items / "sat-3" / filename
    path.write_text(path.read_text(encoding="utf-8").replace(old, new, 1), encoding="utf-8")
    with pytest.raises(c.CheckFailure):
        records()


@pytest.mark.parametrize(
    "filename,old,new",
    [
        ("sat-3-m2-upper-q01.yaml", "key: B", "key: A"),
        ("sat-3-m2-upper-q02.yaml", "key: D", "key: A"),
        ("sat-3-m2-upper-q03.yaml", "key: C", "key: B"),
    ],
)
def test_changed_key_fails(copied_items: Path, filename: str, old: str, new: str) -> None:
    path = copied_items / "sat-3" / filename
    path.write_text(path.read_text(encoding="utf-8").replace(old, new, 1), encoding="utf-8")
    with pytest.raises(c.CheckFailure):
        records()
