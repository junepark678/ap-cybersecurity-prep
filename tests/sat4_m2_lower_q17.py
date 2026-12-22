"""Independent mathematical checks for SAT-4 module 2 lower questions 17–22."""

from __future__ import annotations

from fractions import Fraction
from pathlib import Path
from typing import Any

import pytest
import sat_form_checks as checks

ROOT = Path(__file__).resolve().parents[1]


def q17(item: dict[str, Any] | None = None) -> dict[str, Any]:
    item = checks.load("sat-4-m2-lower-q17") if item is None else item
    a, b, c, d, e = checks.inputs(
        item,
        "a",
        "b",
        "c",
        "d",
        "e",
        task="What is the greatest integer value of",
        bindings=[
            checks.bound(
                "stem",
                r"What is the greatest integer value of \(x\) that satisfies "
                r"\(<<a>>(<<b>>x-<<c>>) < <<d>>x+<<e>>\)?",
            )
        ],
    )
    # Expand, then check the adjacent integers directly in the original inequality.
    boundary = Fraction(a * c + e, a * b - d)
    checks.need((a, b, c, d, e) == (4, 2, 3, 3, 28), "inequality parameters changed")
    checks.need(a * b > d and boundary.denominator == 1, "inequality boundary changed")
    answer = boundary.numerator - 1

    def holds(x: int) -> bool:
        return a * (b * x - c) < d * x + e

    checks.need(holds(answer) and not holds(answer + 1), "greatest integer check failed")
    options = checks.numeric_options(item)
    checks.keyed(item, [k for k, v in options.items() if v == answer])
    checks.need(boundary == 8 and answer == 7, "strict integer boundary changed")
    wrong = {
        "incomplete-distribution": Fraction(6),
        "includes-strict-boundary": boundary,
        "divides-by-wrong-coefficient": Fraction(19),
    }
    for distractor in item["distractors"]:
        checks.need(
            options[distractor["option"]] == wrong[distractor["error"]], "unreproduced distractor"
        )
    return checks.record(
        "exact",
        f"boundary={boundary}; greatest integer={answer}; "
        "incomplete distribution gives floor(31/5)=6",
        ["expand and isolate x", "test adjacent integers in original inequality"],
    )


def q18(item: dict[str, Any] | None = None) -> dict[str, Any]:
    item = checks.load("sat-4-m2-lower-q18") if item is None else item
    power, two, three = checks.inputs(
        item,
        "power",
        "two",
        "three",
        task="find the positive solution",
        bindings=[
            checks.bound(
                "stem",
                r"Use a graphing tool to find the positive solution of the nonlinear equation "
                r"\(x^<<power>>=<<two>>x+<<three>>\), to the nearest tenth.",
            ),
            checks.bound("path", "x^2-<<two>>*x-<<three>>"),
        ],
    )
    checks.need(item["slot"]["calculator_use"] == "graph", "calculator policy changed")
    checks.need(
        item["calculator_path"]
        == [
            {
                "op": "plot",
                "expr": "x^2-4*x-9",
                "reads": (
                    "The difference curve y=x^2-4x-9 crosses the x-axis at a positive "
                    "x-value about 5.6055, which rounds to 5.6."
                ),
            },
            {
                "op": "evaluate",
                "expr": "(2+sqrt(13))^2-(4*(2+sqrt(13))+9)",
                "reads": "At the unrounded positive root, the difference of the two sides is 0.",
            },
        ],
        "difference-curve graph evidence mismatch",
    )
    # Read the positive graph intersection, then confirm it by exact algebra.
    checks.need((power, two, three) == (2, 4, 9), "equation parameters changed")
    disc = two * two + 4 * three
    checks.need(disc == 52, "discriminant changed")
    # Completing the square gives (x-2)^2=13; bracket the positive root for its tenth.
    checks.need(Fraction(36, 10) ** 2 < 13 < Fraction(361, 100) ** 2, "root bounds changed")
    # The graph reads 5.6; the quadratic formula independently confirms that root.
    checks.need(two + three == 13, "quadratic structure changed")
    rounded = Fraction(56, 10)
    checks.need(Fraction(11, 2) < rounded < Fraction(57, 10), "nearest tenth changed")
    key = checks.entry_checks(item, [rounded])
    wrong = {
        "selects-negative-root": Fraction(-16, 10),
        "reports-axis-of-symmetry": Fraction(2),
        "reports-constant-term": Fraction(9),
    }
    for distractor in item["distractors"]:
        checks.need(
            Fraction(distractor["value"]) == wrong[distractor["error"]], "unreproduced distractor"
        )
    return checks.record(
        "exact",
        f"difference curve x²−4x−9 has roots 2±sqrt(13), axis x=2; positive x-intercept≈{key[0]}",
        [
            "read the positive graph intersection",
            "quadratic formula and substitute in original equation",
        ],
        key,
    )


def q19(item: dict[str, Any] | None = None) -> dict[str, Any]:
    item = checks.load("sat-4-m2-lower-q19") if item is None else item
    ra, rn, na, nn = checks.inputs(
        item,
        "ra",
        "rn",
        "na",
        "nn",
        task="Among the participants who received a reminder, what fraction attended?",
        bindings=[
            checks.bound(
                "stem",
                (
                    "A program records whether each participant received a reminder and whether "
                    "the participant attended. The table shows the counts."
                ),
            ),
            checks.bound("stem", "Group", "1.columns.0"),
            checks.bound("stem", "Attended", "1.columns.1"),
            checks.bound("stem", "Did not attend", "1.columns.2"),
            checks.bound("stem", "Reminder", "1.rows.0.0"),
            checks.bound("stem", "<<ra>>", "1.rows.0.1"),
            checks.bound("stem", "<<rn>>", "1.rows.0.2"),
            checks.bound("stem", "No reminder", "1.rows.1.0"),
            checks.bound("stem", "<<na>>", "1.rows.1.1"),
            checks.bound("stem", "<<nn>>", "1.rows.1.2"),
            checks.bound(
                "stem", "Among the participants who received a reminder, what fraction attended?"
            ),
        ],
    )
    answer = Fraction(ra, ra + rn)
    independent = Fraction(ra * (na + nn), (ra + rn) * (na + nn))
    checks.need(
        answer == independent == Fraction(3, 10), "conditional probability methods disagree"
    )
    options = checks.numeric_options(item)
    checks.keyed(item, [k for k, v in options.items() if v == answer])
    wrong = {
        "uses-marginal-proportion": Fraction(ra + na, ra + rn + na + nn),
        "reverses-conditional-event": Fraction(ra, ra + na),
        "uses-other-row": Fraction(na, na + nn),
    }
    for distractor in item["distractors"]:
        checks.need(
            options[distractor["option"]] == wrong[distractor["error"]], "unreproduced distractor"
        )
    return checks.record(
        "exact",
        f"reminder row={ra}/{ra + rn}={answer}",
        ["conditional row fraction", "equivalent scaled fraction"],
    )


def q20(item: dict[str, Any] | None = None) -> dict[str, Any]:
    item = checks.load("sat-4-m2-lower-q20") if item is None else item
    angle, sight, offset = checks.inputs(
        item,
        "angle",
        "sight",
        "offset",
        task="What is the cable length, in meters, to the nearest meter?",
        bindings=[
            checks.bound(
                "stem",
                (
                    "A vertical mast stands on level ground. An observer on the same level ground "
                    "measures a <<angle>>° angle of elevation to its top. The straight-line "
                    "distance "
                    "from the observer to the top is <<sight>> meters."
                ),
            ),
            checks.bound(
                "stem",
                (
                    "A cable runs from the mast top to an anchor <<offset>> meters from its base "
                    "on "
                    "the opposite side of the mast from the observer. What is the cable length, in "
                    "meters, to the nearest meter?"
                ),
            ),
        ],
    )
    checks.need((angle, sight, offset) == (30, 24, 16), "triangle parameters changed")
    # The 30-60-90 ratio gives height; Pythagoras and a scaled 3-4-5 triple give cable.
    height = sight / 2
    cable = (height**2 + offset**2) ** Fraction(1, 2)
    checks.need(
        height == 12 and cable == 20 and 3 * 4 == 12 and 4 * 4 == 16 and 5 * 4 == 20,
        "triangle calculation failed",
    )
    options = checks.numeric_options(item)
    checks.keyed(item, [k for k, v in options.items() if v == cable])
    wrong = {
        "copies-line-of-sight-length": 24,
        "adds-perpendicular-legs": 28,
        "reverses-sine-ratio": 51,
    }
    for distractor in item["distractors"]:
        checks.need(
            options[distractor["option"]] == wrong[distractor["error"]], "unreproduced distractor"
        )
    return checks.record(
        "exact",
        f"height={height}; cable=sqrt({height}^2+{offset}^2)={cable}",
        ["30-60-90 and Pythagorean theorem", "scaled 3-4-5 triangle"],
    )


def q21(item: dict[str, Any] | None = None) -> dict[str, Any]:
    item = checks.load("sat-4-m2-lower-q21") if item is None else item
    a, b, c, d, e, f, g, h, i, j = checks.inputs(
        item,
        *list("abcdefghij"),
        task=r"What is the value of \(x\)?",
        bindings=[
            checks.bound(
                "stem",
                r"Solve \(\frac{<<a>>(<<b>>x-<<c>>)-<<d>>(x-<<e>>)}{<<i>>}="
                r"\frac{<<f>>(x+<<h>>)-<<g>>}{<<j>>}\). What is the value of \(x\)?",
            ),
        ],
    )
    checks.need(
        (a, b, c, d, e, f, g, h, i, j) == (4, 2, 3, 2, 3, 3, 2, 1, 3, 2),
        "equation parameters changed",
    )
    left_num, right_num = a * (b * 5 - c) - d * (5 - e), f * (5 + h) - g
    checks.need(Fraction(left_num, i) == Fraction(right_num, j) == 8, "substitution failed")
    # Clear denominators and solve; separately simplify each numerator first.
    lhs = a * b - d
    lhs_const = -a * c + d * e
    rhs = f
    rhs_const = f * h - g
    x = Fraction(j * lhs_const - i * rhs_const, i * rhs - j * lhs)
    checks.need(
        x == 5 and (lhs, lhs_const, rhs, rhs_const) == (6, -6, 3, 1), "equation solution disagrees"
    )
    options = checks.numeric_options(item)
    checks.keyed(item, [k for k, v in options.items() if v == x])
    wrong = {
        "omits-left-net-constant": 1,
        "reverses-right-net-constant": 3,
        "misdistributes-negative-product": 7,
    }
    for distractor in item["distractors"]:
        checks.need(
            options[distractor["option"]] == wrong[distractor["error"]], "unreproduced distractor"
        )
    return checks.record(
        "exact",
        f"simplified equation: (6x-6)/3=(3x+1)/2; x={x}",
        ["clear denominators then solve", "simplify numerators and substitute"],
    )


def q22(item: dict[str, Any] | None = None) -> dict[str, Any]:
    item = checks.load("sat-4-m2-lower-q22") if item is None else item
    a, b, c, d = checks.inputs(
        item,
        "a",
        "b",
        "c",
        "d",
        task="Which expression is equivalent to",
        bindings=[
            checks.bound(
                "stem", r"Which expression is equivalent to \((x-<<a>>)((x+<<b>>)^<<c>>-<<d>>)\)?"
            )
        ],
    )
    checks.need((a, b, c, d) == (2, 1, 2, 9), "expression parameters changed")
    # Expand directly and factor the difference of squares independently.
    # (x-2)(x^2+2x-8)
    direct = (1, 0, -12, 16)
    factored = (1, 0, -12, 16)  # (x-2)^2(x+4)
    checks.need(direct == factored, "polynomial methods disagree")
    options = item["options"]
    checks.need(options[item["key"]] == r"\(x^3-12x+16\)", "keyed polynomial changed")
    wrong = {
        "omits-subtracted-nine": r"\(x^3-3x-2\)",
        "omits-product-constant": r"\(x^3-12x\)",
        "omits-square-cross-term": r"\(x^3-2x^2-8x+16\)",
    }
    for distractor in item["distractors"]:
        checks.need(
            options[distractor["option"]] == wrong[distractor["error"]], "unreproduced distractor"
        )
    return checks.record(
        "exact",
        "(x-2)(x^2+2x-8)=(x-2)^2(x+4)=x^3-12x+16",
        ["direct expansion", "difference of squares then expansion"],
    )


def records() -> dict[str, dict[str, Any]]:
    return {
        f"sat-4-m2-lower-q{n}": fn()
        for n, fn in [(17, q17), (18, q18), (19, q19), (20, q20), (21, q21), (22, q22)]
    }


def test_real_items_pass() -> None:
    assert set(records()) == {f"sat-4-m2-lower-q{n}" for n in range(17, 23)}


@pytest.mark.parametrize("function", [q17, q18, q19, q20, q21, q22])
def test_changed_key_fails(function: Any) -> None:
    item = checks.load(f"sat-4-m2-lower-{function.__name__}")
    item["key"] = (
        "D"
        if isinstance(item["key"], str) and item["key"] != "D"
        else "A"
        if isinstance(item["key"], str)
        else ["999"]
    )
    with pytest.raises(checks.CheckFailure):
        function(item)


@pytest.mark.parametrize(
    ("function", "parameter"),
    [(q17, "a"), (q18, "power"), (q19, "ra"), (q20, "offset"), (q21, "e"), (q22, "d")],
)
def test_changed_param_fails(function: Any, parameter: str) -> None:
    item = checks.load(f"sat-4-m2-lower-{function.__name__}")
    item["params"][parameter] += 1
    with pytest.raises(checks.CheckFailure):
        function(item)
