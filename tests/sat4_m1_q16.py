"""Independent mathematical checks for SAT-4 module 1 questions 16–19."""

from fractions import Fraction
from math import isclose
from pathlib import Path
from typing import Any

import pytest
import sat_form_checks as checks
from apcy import sat_figures

ROOT = Path(__file__).resolve().parents[1]


def q16(item: dict[str, Any] | None = None) -> dict[str, Any]:
    item = checks.load("sat-4-m1-q16") if item is None else item
    a, b, c, d, e, f = checks.inputs(
        item,
        "a",
        "b",
        "c",
        "d",
        "e",
        "f",
        task=r"What is the value of \(3x+y\)?",
        bindings=[
            checks.bound(
                "stem",
                r"Solve the system \(<<a>>x+<<b>>y=<<c>>\) and "
                r"\(x-<<f>>y=<<d>>\). What is the value of \(<<e>>x+y\)?",
            )
        ],
    )
    y = (c - a * d) / (f * a + b)
    x = f * y + d
    answer = e * x + y
    determinant = -f * a - b
    y2 = (d * a - c) / determinant
    x2 = (c - b * y2) / a
    checks.need(
        (x, y) == (x2, y2) and (a * x + b * y, x - f * y) == (c, d),
        "substitution and elimination disagree",
    )
    checks.need(answer == e * x2 + y2 == 18, "requested expression differs")
    checks.need(item["key"] == [str(answer)], "SPR key differs")
    wrong = {
        "reports-x-only": x,
        "uses-sum-in-expression": x + y,
        "uses-wrong-coefficient": 2 * x + y,
    }
    for distractor in item["distractors"]:
        checks.need(
            Fraction(distractor["value"]) == wrong[distractor["error"]],
            f"unreproduced {distractor['error']}",
        )
    return checks.record(
        "exact",
        f"solution ({x},{y}); requested value {answer}",
        ["substitution into the first equation", "determinant elimination and back substitution"],
        [answer],
    )


def q17(item: dict[str, Any] | None = None) -> dict[str, Any]:
    item = checks.load("sat-4-m1-q17") if item is None else item
    a, b, c, d, zero = checks.inputs(
        item,
        "a",
        "b",
        "c",
        "d",
        "zero",
        task=r"What is the value of \(f(t-2)\)?",
        bindings=[
            checks.bound(
                "stem",
                r"The function \(f\) is defined by \(f(x)=x^2-<<a>>x+<<b>>\). "
                r"A number \(t\) greater than \(<<c>>\) satisfies \(f(t)=<<zero>>\). "
                r"What is the value of \(f(t-<<d>>)\)?",
            )
        ],
    )
    disc = a * a - 4 * b
    # With the frozen square discriminant, integer square root is exact.
    from math import isqrt

    checks.need(
        isqrt(disc.numerator) ** 2 == disc.numerator and disc.denominator == 1,
        "discriminant is not a square",
    )
    root_hi = (a + isqrt(disc.numerator)) / 2
    root_lo = (a - isqrt(disc.numerator)) / 2
    checks.need(root_hi > c and root_lo <= c, "condition does not select exactly one root")
    shifted = root_hi - d
    answer = shifted**2 - a * shifted + b
    # Vertex form gives an independent evaluation at the same selected root.
    vertex_form = (shifted - a / 2) ** 2 + b - a * a / 4
    checks.need(answer == vertex_form == -8, "factored and vertex-form evaluation disagree")
    checks.need(item["key"] == [str(answer)], "SPR key differs")
    wrong = {
        "evaluates-at-original-root": zero,
        "reports-root": root_hi,
        "chooses-disallowed-root": (root_lo - d) ** 2 - a * (root_lo - d) + b,
    }
    for distractor in item["distractors"]:
        checks.need(
            Fraction(distractor["value"]) == wrong[distractor["error"]],
            f"unreproduced {distractor['error']}",
        )
    return checks.record(
        "exact",
        f"selected root t={root_hi}; f(t−{d})={answer}",
        ["factor and evaluate shifted input", "complete the square and evaluate"],
        [answer],
    )


def q18(item: dict[str, Any] | None = None) -> dict[str, Any]:
    item = checks.load("sat-4-m1-q18") if item is None else item
    a, b, c, d, e, f, g = checks.inputs(
        item,
        "a",
        "b",
        "c",
        "d",
        "e",
        "f",
        "g",
        task=r"How many integer values of \(x\) satisfy both inequalities?",
        bindings=[
            checks.bound(
                "stem",
                r"A number \(x\) satisfies both \(<<a>>x-<<b>><<<c>>x+<<d>>\) and "
                r"\(<<e>>x+<<f>>\geq <<g>>\). How many integer values of \(x\) "
                r"satisfy both inequalities?",
            )
        ],
    )
    upper = (b + d) / (a - c)
    lower = (g - f) / e
    first_integer = -((-lower.numerator) // lower.denominator)
    last_integer = (upper.numerator - 1) // upper.denominator
    answer = max(0, last_integer - first_integer + 1)
    opts = checks.numeric_options(item)
    checks.keyed(item, [k for k, v in opts.items() if v == answer])
    checks.need(
        lower <= first_integer <= last_integer < upper,
        "count endpoints do not satisfy both inequalities",
    )
    checks.need(
        (a * first_integer - b < c * first_integer + d)
        and (a * last_integer - b < c * last_integer + d)
        and (e * first_integer + f >= g)
        and (e * last_integer + f >= g),
        "count endpoints fail original inequalities",
    )
    checks.need(answer == 14 and lower == Fraction(-5, 2) and upper == 12, "count or bounds differ")
    wrong = {
        "counts-nonnegative-only": max(0, (upper.numerator - 1) // upper.denominator + 1),
        "omits-included-lower-endpoint": last_integer - first_integer,
        "includes-excluded-upper-endpoint": (
            upper.numerator // upper.denominator - first_integer + 1
        ),
    }
    for distractor in item["distractors"]:
        checks.need(
            opts[distractor["option"]] == wrong[distractor["error"]],
            f"unreproduced {distractor['error']}",
        )
    return checks.record(
        "exact",
        f"{lower} ≤ x < {upper}; integers {first_integer} through {last_integer}, count {answer}",
        [
            "solve and intersect both bounds",
            "count integers from ceil(lower) through ceil(upper)−1",
        ],
    )


def q19(item: dict[str, Any] | None = None) -> dict[str, Any]:
    item = checks.load("sat-4-m1-q19") if item is None else item
    chord, distance = checks.inputs(
        item,
        "chord",
        "distance",
        task=r"What is the diameter of the circle?",
        bindings=[
            checks.bound(
                "stem",
                r"In the figure, \(O\) is the center of the circle, \(A\) and \(C\) "
                r"lie on the circle, "
                r"so \(OA\) and \(OC\) are radii, and \(D\) lies between \(A\) and \(C\) "
                r"on chord \(AC\). The segment \(OD\) meets \(AC\) at a right angle at \(D\). "
                r"The chord has length <<chord>>, and \(OD\) has length <<distance>>.",
            ),
            checks.bound("figure", "Circle with chord AC and center O", "title"),
            checks.bound("figure", "7", "segments.od.label"),
        ],
    )
    base = ROOT / "items/sat/sat-4"
    spec = checks.load_yaml(base / item["figure"]["spec"])
    svg = (base / item["figure"]["svg"]).read_text(encoding="utf-8")
    checks.need(sat_figures.check_svg(spec, svg) == [], "SVG disagrees with figure specification")
    points = {p["id"]: (p["x"], p["y"]) for p in spec["points"]}
    ox, oy = points["O"]
    ax, ay = points["A"]
    cx, cy = points["C"]
    dx, dy = points["D"]
    checks.need(
        (cx - ax) ** 2 + (cy - ay) ** 2 == chord**2 and dx == ox and (dy - oy) ** 2 == distance**2,
        "figure coordinates disagree with bound lengths",
    )
    checks.need(ay == cy == dy and ax < dx < cx, "D is not where OD meets chord AC")
    radius2 = (chord / 2) ** 2 + distance**2
    checks.need(
        spec["circles"][0]["center"] == "O"
        and isclose(float(spec["circles"][0]["radius"]) ** 2, radius2),
        "plotted radius disagrees with the two legs",
    )
    # Completing a diameter through C gives a right triangle whose
    # other leg is twice OD. Check the squared diameter independently.
    checks.need(4 * radius2 == chord**2 + (2 * distance) ** 2 == 296, "diameter mismatch")
    answer = rf"\(2\sqrt{{{radius2}}}\)"
    opts = item["options"]
    checks.keyed(item, [k for k, v in opts.items() if v == answer])
    wrong = {
        "uses-full-chord": rf"\(\sqrt{{{chord**2 + distance**2}}}\)",
        "reports-radius": rf"\(\sqrt{{{radius2}}}\)",
        "adds-perpendicular-lengths": rf"\({chord + 2 * distance}\)",
    }
    for distractor in item["distractors"]:
        checks.need(
            opts[distractor["option"]] == wrong[distractor["error"]],
            f"unreproduced {distractor['error']}",
        )
    return checks.record(
        "exact",
        f"radius squared {radius2}, diameter {answer}",
        [
            "bisect chord and apply the Pythagorean theorem",
            "compute the squared diameter in a larger right triangle",
        ],
    )


def records():
    return {f"sat-4-m1-q{i:02d}": fn() for i, fn in zip(range(16, 20), (q16, q17, q18, q19))}


def test_real_items():
    assert len(records()) == 4


def test_q16_changed_key_is_rejected():
    item = checks.load("sat-4-m1-q16")
    item["key"] = ["17"]
    with pytest.raises(checks.CheckFailure):
        q16(item)


def test_changed_q18_parameter_is_rejected():
    item = checks.load("sat-4-m1-q18")
    item["params"]["f"] += 1
    with pytest.raises(checks.CheckFailure):
        q18(item)


def test_changed_parameter_is_rejected():
    item = checks.load("sat-4-m1-q16")
    item["params"]["c"] += 1
    with pytest.raises(checks.CheckFailure):
        q16(item)


@pytest.mark.parametrize("field", ["chord", "distance"])
def test_q19_changed_input_fails(field: str) -> None:
    item = checks.load("sat-4-m1-q19")
    item["params"][field] += 1
    with pytest.raises(checks.CheckFailure):
        q19(item)


@pytest.mark.parametrize("letter", "ABCD")
def test_q19_changed_option_fails(letter: str) -> None:
    item = checks.load("sat-4-m1-q19")
    item["options"][letter] = "42"
    with pytest.raises(checks.CheckFailure):
        q19(item)
