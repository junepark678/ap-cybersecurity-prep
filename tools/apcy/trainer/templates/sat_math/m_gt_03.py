r"""Right triangles and trigonometry.

``t1`` is about lengths: the third side of a right triangle with whole sides, and a distance in a
scene (easy); the root that a third side often is, or the area of the square on it, a side of a
45-45-90 or 30-60-90 triangle, and the height of an equilateral triangle (medium); the area of an
isosceles right triangle from its hypotenuse or perimeter, and of an equilateral triangle (hard).
``t2`` is about sine, cosine and tangent: a ratio from three sides, and a side from a ratio
(easy); one ratio from another, a ratio in a similar triangle, and the angle whose sine is a given
cosine (medium); two angles written with x, and a side of a similar triangle (hard).

``draw`` starts from the sides or the angle it chose. The solvers read the printed sentences and
measure the triangle instead: they find its angles by the arctangent or arcsine, lay off the sides
with sines and cosines, or halve an interval until the printed equation holds.
"""

from __future__ import annotations

import math as _m
import re
from fractions import Fraction
from random import Random

from apcy.trainer import distract, mathwrite
from apcy.trainer.template import (
    Draft,
    Printed,
    Reject,
    Template,
    math,
    paragraph,
    plain_text,
)
from apcy.trainer.templates.sat_math._measure import (
    SECONDS,
    asks,
    drawn,
    exact,
    exact_options,
    typed,
    walk,
)
from apcy.trainer.templates.sat_math._measure import match as _match

SKILL = "sat-m-gt-03"
AUTHOR = "sonnet-5.6"  # of the templates; a blind solver is another line

TRIPLES = (
    (3, 4, 5),
    (5, 12, 13),
    (8, 15, 17),
    (7, 24, 25),
    (20, 21, 29),
    (9, 40, 41),
    (12, 35, 37),
)


def _triple(rng: Random, most: int = 150) -> tuple[int, int, int]:
    a, b, c = rng.choice(TRIPLES)
    k = rng.randint(1, 5)
    if c * k > most:
        raise Reject("small sides")
    if rng.random() < 0.5:
        a, b = b, a
    return a * k, b * k, c * k


def _squarefree(n: int) -> bool:
    return n > 1 and all(n % (p * p) for p in range(2, int(n**0.5) + 1))


def _root(n: int) -> str:
    return rf"\sqrt{{{n}}}"


# -- t1, easy: whole sides -----------------------------------------------------------


def _sum_slips(a: int, b: int, c: int) -> list:
    return [
        (a + b, "The sides were added. Their squares add, not their lengths.", "pythagoras-slip"),
        (c * c, "This is the square of the length. Take its square root.", "pythagoras-slip"),
        (abs(a - b), "The sides were subtracted.", "pythagoras-slip"),
    ]


def _leg_slips(a: int, b: int, c: int) -> list:
    return [
        (c - a, "The sides were subtracted before squaring.", "pythagoras-slip"),
        (
            c * c - a * a,
            "This is the square of the length. Take its square root.",
            "pythagoras-slip",
        ),
        (c + a, "The sides were added. The hypotenuse is already the longest.", "pythagoras-slip"),
    ]


def _third_side(rng: Random) -> Draft:
    a, b, c = _triple(rng)
    if rng.random() < 0.5:
        story = f"A right triangle has legs of length {a} and {b}."
        question = "What is the length of its hypotenuse?"
        key, slips = c, _sum_slips(a, b, c)
        step = rf"\sqrt{{{a}^2 + {b}^2}} = \sqrt{{{c * c}}} = {c}"
    else:
        story = f"A right triangle has a hypotenuse of length {c} and a leg of length {a}."
        question = "What is the length of the other leg?"
        key, slips = b, _leg_slips(a, b, c)
        step = rf"\sqrt{{{c}^2 - {a}^2}} = \sqrt{{{b * b}}} = {b}"
    return Draft(
        stem=[paragraph(story), paragraph(question)],
        answer=typed(key, slips),
        explanation=[paragraph("Use the Pythagorean theorem:"), math(step, display=True)],
        identity=f"third {a} {b} {key}",
    )


def _scene(rng: Random) -> Draft:
    a, b, c = _triple(rng, most=130)
    kind = rng.choice(("ladder", "walk", "screen", "foot"))
    if kind == "ladder":
        if not (b > a and c <= 30):
            raise Reject("a ladder that stands")
        story = (
            f"A ladder leans against a wall. Its foot is {a} feet from the wall, and its top "
            f"reaches {b} feet up the wall."
        )
        question = "How long is the ladder, in feet?"
        key, slips = c, _sum_slips(a, b, c)
    elif kind == "foot":
        if not (b > a and c <= 30):
            raise Reject("a ladder that stands")
        story = f"A ladder {c} feet long leans against a wall. Its foot is {a} feet from the wall."
        question = "How far up the wall does the ladder reach, in feet?"
        key, slips = b, _leg_slips(a, b, c)
    elif kind == "walk":
        story = f"A hiker walks {a} kilometers due north and then {b} kilometers due east."
        question = (
            "How far is the hiker from the starting point, in a straight line, in kilometers?"
        )
        key, slips = c, _sum_slips(a, b, c)
        if c > 45:
            raise Reject("a walk")
    else:
        if not (a > b and a <= 100):
            raise Reject("a screen wider than high")
        story = f"A rectangular screen is {a} inches wide and {b} inches high."
        question = "What is the length of its diagonal, in inches?"
        key, slips = c, _sum_slips(a, b, c)
    return Draft(
        stem=[paragraph(story), paragraph(question)],
        answer=typed(key, slips),
        explanation=[
            paragraph("The two directions meet at a right angle, so the squares add:"),
            math(rf"{a}^2 + {b}^2 = {c}^2", display=True),
        ],
        identity=f"scene {kind} {a} {b}",
    )


# -- t1, medium: a root in the answer or in the question, and special triangles --------


def _root_sides(rng: Random) -> Draft:
    """Four options in a fixed 2 by 2: the sum or the difference of the squares, with the root or
    without. The question decides both: which side is missing, and whether a length is asked for
    or the area of the square on it."""
    hyp = rng.random() < 0.5
    area = rng.random() < 0.5
    one, two = rng.sample(range(2, 15), 2)
    if hyp:
        total, gap = one * one + two * two, abs(one * one - two * two)
    else:
        one, two = max(one, two), min(one, two)
        total, gap = one * one + two * two, one * one - two * two
    if not (_squarefree(total) and _squarefree(gap)):
        raise Reject("roots that do not simplify")
    right, other = (total, gap) if hyp else (gap, total)
    if hyp:
        story = rf"A right triangle has legs of length \({one}\) and \({two}\)."
        side = "the hypotenuse"
        rule = "The squares of the legs add to the square of the hypotenuse."
        mixed = "The squares were subtracted. For the hypotenuse they add."
    else:
        story = (
            rf"A right triangle has a hypotenuse of length \({one}\) and a leg of length \({two}\)."
        )
        side = "the other leg"
        rule = "The square of the other leg is what is left of the hypotenuse squared."
        mixed = "The squares were added. For a leg, subtract from the hypotenuse squared."
    if area:
        question = f"A square is drawn with {side} as one of its sides. What is its area?"
        key, wrong = (
            str(right),
            [
                (
                    _root(right),
                    "This is the length of the side. The area of the square is that "
                    "length squared.",
                    "pythagoras-slip",
                ),
                (str(other), mixed, "pythagoras-slip"),
                (
                    _root(other),
                    "The other sum or difference was taken, and then its root: the area "
                    "needs no root.",
                    "pythagoras-slip",
                ),
            ],
        )
    else:
        question = f"What is the length of {side.replace('the hypotenuse', 'its hypotenuse')}?"
        key, wrong = (
            _root(right),
            [
                (
                    str(right),
                    "This is the square of the length. Take its square root.",
                    "pythagoras-slip",
                ),
                (_root(other), mixed, "pythagoras-slip"),
                (
                    str(other),
                    "The other sum or difference was taken, and no square root.",
                    "pythagoras-slip",
                ),
            ],
        )
    return Draft(
        stem=[paragraph(story), paragraph(question)],
        answer=distract.choices(
            math(key),
            [(math(value), note, trap) for value, note, trap in wrong],
            why=rule,
            show=lambda block: [block],
        ),
        explanation=[
            paragraph(rule),
            math(
                f"{one}^2 {'+' if hyp else '-'} {two}^2 = {one * one} {'+' if hyp else '-'} "
                f"{two * two} = {right}",
                display=True,
            ),
            paragraph(
                "That is the area of the square."
                if area
                else "The length is the square root of that:"
            ),
            *([] if area else [math(rf"\sqrt{{{right}}}", display=True)]),
        ],
        identity=f"root {one} {two} {hyp} {area}",
    )


def _forms(m: int) -> dict[str, str]:
    return {
        "one": str(m),
        "two": rf"{m}\sqrt{{2}}",
        "three": rf"{m}\sqrt{{3}}",
        "double": str(2 * m),
    }


def _four(m: int, key: str, notes: dict, why: str):
    forms = _forms(m)
    return distract.choices(
        math(forms[key]),
        [(math(forms[name]), note, trap) for name, (note, trap) in notes.items()],
        why=why,
        show=lambda block: [block],
    )


LEG = "In a 45-45-90 triangle the sides are x, x and x times the square root of 2."
THIRTY = (
    "In a 30-60-90 triangle the sides are x, x times the square root of 3, and 2x, "
    "from shortest to longest."
)
WRONG_FAMILY = "The square root of {0} belongs to the {1} triangle."


def _special(rng: Random) -> Draft:
    m = rng.randint(2, 14)
    key = rng.choice(("one", "two", "three", "double"))
    three = (WRONG_FAMILY.format(3, "30-60-90"), "special-mixed")
    two = (WRONG_FAMILY.format(2, "45-45-90"), "special-mixed")
    iso = "isosceles right triangle"
    root2, root3 = r"\sqrt{2}", r"\sqrt{3}"
    half = "right triangle with acute angles of 30° and 60°"
    forms = _forms(m)
    if key == "two":
        story = f"Each leg of an {iso} has length {m}."
        question = "What is the length of the hypotenuse?"
        work = rf"{m} \cdot {root2} = {forms[key]}"
        why = LEG
        notes = {
            "one": ("This is a leg. The hypotenuse is the longest side.", "special-mixed"),
            "three": three,
            "double": ("This adds the two legs.", "pythagoras-slip"),
        }
    elif key == "one":
        case = rng.choice(("iso", "hyp", "long"))
        why = LEG if case == "iso" else THIRTY
        if case == "iso":
            story = rf"The hypotenuse of an {iso} has length \({forms['two']}\)."
            question = "What is the length of each leg?"
            work = rf"\frac{{{forms['two']}}}{{{root2}}} = {m}"
            notes = {
                "two": ("This is the hypotenuse. A leg is shorter.", "special-mixed"),
                "three": three,
                "double": (
                    "This multiplies by the square root of 2. From hypotenuse to leg, divide.",
                    "special-mixed",
                ),
            }
        elif case == "hyp":
            story = f"A {half} has a hypotenuse of length {2 * m}."
            question = "What is the length of its shorter leg?"
            work = rf"\frac{{{2 * m}}}{{2}} = {m}"
            notes = {
                "two": two,
                "three": ("This is the longer leg.", "special-mixed"),
                "double": ("This is the hypotenuse. A leg is shorter.", "special-mixed"),
            }
        else:
            story = rf"The longer leg of a {half} has length \({forms['three']}\)."
            question = "What is the length of its shorter leg?"
            work = rf"\frac{{{forms['three']}}}{{{root3}}} = {m}"
            notes = {
                "two": two,
                "three": ("This is the longer leg itself.", "special-mixed"),
                "double": ("This is the hypotenuse, not the shorter leg.", "special-mixed"),
            }
    elif key == "three":
        case = rng.choice(("short", "hyp"))
        why = THIRTY
        if case == "short":
            story = f"The shorter leg of a {half} has length {m}."
            work = rf"{m} \cdot {root3} = {forms[key]}"
        else:
            story = f"A {half} has a hypotenuse of length {2 * m}."
            work = rf"\frac{{{2 * m}}}{{2}} \cdot {root3} = {forms[key]}"
        question = "What is the length of its longer leg?"
        notes = {
            "one": (
                "The two legs are equal only in a 45-45-90 triangle."
                if case == "short"
                else "This is the shorter leg.",
                "special-mixed",
            ),
            "two": two,
            "double": ("This is the hypotenuse, not a leg.", "special-mixed"),
        }
    else:
        case = rng.choice(("short", "long"))
        why = THIRTY
        if case == "short":
            story = f"The shorter leg of a {half} has length {m}."
            work = rf"2 \cdot {m} = {2 * m}"
        else:
            work = rf"2 \cdot \frac{{{forms['three']}}}{{{root3}}} = {2 * m}"
            story = rf"The longer leg of a {half} has length \({forms['three']}\)."
        question = "What is the length of its hypotenuse?"
        notes = {
            "one": ("This is a leg. The hypotenuse is the longest side.", "special-mixed"),
            "two": two,
            "three": ("This is the longer leg, not the hypotenuse.", "special-mixed"),
        }
    return Draft(
        stem=[paragraph(story), paragraph(question)],
        answer=_four(m, key, notes, why),
        explanation=[paragraph(why), math(work, display=True)],
        identity=f"special {m} {key} {story}",
    )


def _equilateral(rng: Random) -> Draft:
    """Side to height or back, with the root on the given side or on the asked one: the four
    options stay the same four forms, and each is the key equally often."""
    m = rng.randint(2, 14)
    forms = {
        "root": rf"{m}\sqrt{{3}}",
        "two": str(2 * m),
        "three": str(3 * m),
        "both": rf"{2 * m}\sqrt{{3}}",
    }
    why = (
        "The height cuts an equilateral triangle into two 30-60-90 triangles. Half a side is the "
        "shorter leg, and the height is that times the square root of 3."
    )
    itself = "This is the height itself. A side is longer."
    half = "This is half a side."
    given, key = rng.choice(
        (("two", "root"), ("root", "two"), ("both", "three"), ("three", "both"))
    )
    if key == "root":
        notes = {
            "two": "This is the side itself. The height is shorter.",
            "three": "Half a side was multiplied by 3, not by the square root of 3.",
            "both": "The whole side was used. Only half a side is the shorter leg.",
        }
        work = rf"\frac{{{forms['two']}}}{{2}} \cdot \sqrt{{3}} = {forms['root']}"
    elif key == "two":
        notes = {
            "root": itself,
            "three": "This multiplies the height by the square root of 3. Divide to get half a "
            "side.",
            "both": "This doubles the height. Double the shorter leg, which is half a side.",
        }
        work = rf"2 \cdot \frac{{{forms['root']}}}{{\sqrt{{3}}}} = {forms['two']}"
    elif key == "three":
        notes = {
            "root": half,
            "two": "This divides the side by the square root of 3. Halve it, then multiply.",
            "both": "This is the side itself. The height is shorter.",
        }
        work = rf"\frac{{{forms['both']}}}{{2}} \cdot \sqrt{{3}} = {forms['three']}"
    else:
        notes = {
            "root": half,
            "two": "This divides the height by 3. Half a side is the height over the square root "
            "of 3.",
            "three": itself,
        }
        work = rf"2 \cdot \frac{{{forms['three']}}}{{\sqrt{{3}}}} = {forms['both']}"
    if given in ("two", "both"):
        story = f"An equilateral triangle has sides of length {_shown(forms[given])}."
        question = "What is the height of the triangle?"
    else:
        story = f"The height of an equilateral triangle is {_shown(forms[given])}."
        question = "What is the length of one of its sides?"
    return Draft(
        stem=[paragraph(story), paragraph(question)],
        answer=distract.choices(
            math(forms[key]),
            [(math(forms[name]), note, "special-mixed") for name, note in notes.items()],
            why=why,
            show=lambda block: [block],
        ),
        explanation=[paragraph(why), math(work, display=True)],
        identity=f"equilateral {m} {key}",
    )


def _shown(length: str) -> str:
    return rf"\({length}\)" if "sqrt" in length else length


# -- t1, hard: areas -----------------------------------------------------------------


def _isosceles_area(rng: Random) -> Draft:
    s = 2 * rng.randint(2, 10)
    kind = rng.choice(("hypotenuse", "whole legs", "root legs"))
    if kind == "hypotenuse":
        story = f"The hypotenuse of an isosceles right triangle has length {s}."
        area = Fraction(s * s, 4)
        slips = [
            (
                Fraction(s * s, 2),
                "The hypotenuse was used as a leg. A leg is shorter.",
                "wrong-quantity",
            ),
            (Fraction(s * s, 8), "Each leg was taken as half the hypotenuse.", "special-mixed"),
            (s * s, "The hypotenuse was squared and nothing else.", "wrong-quantity"),
        ]
        steps = [
            paragraph("Each leg is the hypotenuse divided by the square root of 2:"),
            math(rf"\frac{{1}}{{2}}\left(\frac{{{s}}}{{\sqrt{{2}}}}\right)^2 = {area}", True),
        ]
    elif kind == "whole legs":
        story = rf"The perimeter of an isosceles right triangle is \({2 * s} + {s}\sqrt{{2}}\)."
        area = Fraction(s * s, 2)
        slips = [
            (s * s, "The one half of the area was left out.", "wrong-quantity"),
            (s, "This is the length of a leg. The question asks for the area.", "wrong-quantity"),
            (Fraction(s * s, 4), "The half was taken twice.", "wrong-quantity"),
        ]
        steps = [
            paragraph(
                f"Two legs and a hypotenuse of leg times the square root of 2: a leg is {s}."
            ),
            math(rf"\frac{{1}}{{2}} \cdot {s}^2 = {area}", display=True),
        ]
    else:
        story = rf"The perimeter of an isosceles right triangle is \({2 * s} + {2 * s}\sqrt{{2}}\)."
        area = Fraction(s * s)
        slips = [
            (2 * s * s, "The one half of the area was left out.", "wrong-quantity"),
            (
                Fraction(s * s, 2),
                rf"The legs were taken as {s}. The hypotenuse is {2 * s}, so each leg is larger.",
                "special-mixed",
            ),
            (2 * s, "This is the hypotenuse. The question asks for the area.", "wrong-quantity"),
        ]
        steps = [
            paragraph(
                f"A leg x gives a perimeter of 2x plus x root 2. That matches {2 * s} plus {2 * s} "
                f"root 2 when x is {s} root 2 and the hypotenuse is {2 * s}."
            ),
            math(rf"\frac{{1}}{{2}}\left({s}\sqrt{{2}}\right)^2 = {area}", display=True),
        ]
    return Draft(
        stem=[paragraph(story), paragraph("What is the area of the triangle?")],
        answer=typed(area, slips),
        explanation=steps,
        identity=f"isosceles {s} {kind}",
    )


def _equilateral_area(rng: Random) -> Draft:
    m = rng.randint(2, 12)
    if rng.random() < 0.5:
        story = f"An equilateral triangle has a perimeter of {6 * m}."
        slips = [
            (
                2 * m * m,
                "This multiplies a side by the height. The area is half of that.",
                "wrong-quantity",
            ),
            (9 * m * m, "The perimeter was used as a side.", "wrong-quantity"),
            (Fraction(m * m, 2), "Half a side was used as the base.", "wrong-quantity"),
        ]
        steps = [
            paragraph(f"Each side is {2 * m}, so the height is {m} times the square root of 3.")
        ]
    else:
        story = rf"The height of an equilateral triangle is \({m}\sqrt{{3}}\)."
        slips = [
            (
                2 * m * m,
                "This multiplies a side by the height. The area is half of that.",
                "wrong-quantity",
            ),
            (
                Fraction(m * m, 2),
                "Half a side was used as the base. The base is a whole side.",
                "wrong-quantity",
            ),
            (4 * m * m, "This is the square of a side.", "wrong-quantity"),
        ]
        steps = [paragraph(f"The height is half a side times the square root of 3: each side is "
                           f"{2 * m}.")]  # fmt: skip
    steps.append(
        math(rf"\frac{{1}}{{2}} \cdot {2 * m} \cdot {m}\sqrt{{3}} = {m * m}\sqrt{{3}}", True)
    )
    return Draft(
        stem=[
            paragraph(story),
            paragraph(r"Its area is \(k\sqrt{3}\). What is the value of \(k\)?"),
        ],
        answer=typed(m * m, slips),
        explanation=steps,
        identity=f"area {m} {story[:10]}",
    )


T1 = {
    "easy": (_third_side, _scene),
    "medium": (_root_sides, _special, _equilateral),
    "hard": (_isosceles_area, _equilateral_area),
}


def draw_lengths(rng: Random, level: str) -> Draft:
    return drawn(T1[level], rng)


# -- t2: ratios ----------------------------------------------------------------------


def _ratios(opposite: int, adjacent: int, hyp: int) -> dict[str, Fraction]:
    return {
        "sin": Fraction(opposite, hyp),
        "cos": Fraction(adjacent, hyp),
        "tan": Fraction(opposite, adjacent),
    }


NAMES = {"sin": "sine", "cos": "cosine", "tan": "tangent"}
MIXED = "This is {0}. Name the sides from angle {1}: opposite, adjacent and hypotenuse."


def _fits(value: Fraction) -> None:
    if len(str(value)) > 5:
        raise Reject("an answer the box holds")


def _from_sides(rng: Random) -> Draft:
    a, b, c = _triple(rng, most=60)
    angle = rng.choice("AB")
    name = rng.choice(("sin", "cos", "tan"))
    opposite, adjacent = (a, b) if angle == "A" else (b, a)
    values = _ratios(opposite, adjacent, c)
    key = values[name]
    _fits(key)
    story = (
        rf"In triangle \(ABC\), angle \(C\) is a right angle, \(BC = {a}\), \(AC = {b}\), and "
        rf"\(AB = {c}\)."
    )
    question = rf"What is the value of \(\{name} {angle}\)?"
    slips = [
        (values[other], MIXED.format(f"the {NAMES[other]} of the angle", angle), "ratio-mixed")
        for other in values
        if other != name
    ]
    slips.append((1 / key, "The fraction is upside down.", "ratio-mixed"))
    return Draft(
        stem=[paragraph(story), paragraph(question)],
        answer=typed(key, slips),
        explanation=[
            paragraph(
                f"Seen from angle {angle}, the opposite side is {opposite} and the adjacent "
                f"side is {adjacent}:"
            ),  # fmt: skip
            math(rf"\{name} {angle} = {mathwrite.number(key)}", display=True),
        ],
        identity=f"sides {a} {b} {angle} {name}",
    )


def _side_from_ratio(rng: Random) -> Draft:
    a, b, c = rng.choice(TRIPLES[:4])
    if rng.random() < 0.5:
        a, b = b, a
    k = rng.randint(2, 9)
    name = rng.choice(("sin", "cos", "tan"))
    values = _ratios(a, b, c)
    given, asked, key, other = {
        "sin": ("AB", "BC", a * k, b * k),
        "cos": ("AB", "AC", b * k, a * k),
        "tan": ("AC", "BC", a * k, c * k),
    }[name]
    known = {"AB": c * k, "AC": b * k}[given]
    ratio = mathwrite.number(values[name])
    story = (
        rf"In triangle \(ABC\), angle \(C\) is a right angle, \(\{name} A = {ratio}\), and "
        rf"\({given} = {known}\)."
    )
    question = rf"What is the length of \({asked}\)?"
    slips = [
        (
            known / values[name],
            "This divides by the ratio. The side asked for is the ratio times the known side.",
            "ratio-mixed",
        ),
        (other, f"This is another side of the triangle, not {asked}.", "wrong-quantity"),
        (
            known * values["cos" if name != "cos" else "sin"],
            "This uses another ratio of the angle.",
            "ratio-mixed",
        ),
    ]
    return Draft(
        stem=[paragraph(story), paragraph(question)],
        answer=typed(key, slips),
        explanation=[math(rf"{asked} = {ratio} \cdot {known} = {key}", display=True)],
        identity=f"from {a} {b} {k} {name}",
    )


def _other_ratio(rng: Random) -> Draft:
    a, b, c = rng.choice(TRIPLES)
    if rng.random() < 0.5:
        a, b = b, a
    values = _ratios(a, b, c)
    given, name = rng.sample(("sin", "cos", "tan"), 2)
    key = values[name]
    story = (
        rf"In triangle \(ABC\), angle \(C\) is a right angle, and "
        rf"\(\{given} A = {mathwrite.number(values[given])}\)."
    )
    question = rf"What is the value of \(\{name} A\)?"
    slips = [
        (values[given], "This is the ratio that was given.", "ratio-mixed"),
        (1 / key, "The fraction is upside down.", "ratio-mixed"),
    ]
    if values[given] < 1:
        slips.append((1 - values[given], "The ratio was taken from 1. The sides are not found "
                      "that way: use the Pythagorean theorem.", "pythagoras-slip"))  # fmt: skip
    third = next(v for n, v in values.items() if n not in (given, name))
    slips.append((third, MIXED.format("the third ratio", "A"), "ratio-mixed"))
    return Draft(
        stem=[paragraph(story), paragraph(question)],
        answer=typed(key, slips),
        explanation=[
            paragraph(
                f"Take a triangle with opposite side {a}, adjacent side {b} and hypotenuse {c}:"
            ),  # fmt: skip
            math(rf"\{name} A = {mathwrite.number(key)}", display=True),
        ],
        identity=f"other {a} {b} {given} {name}",
    )


def _similar_ratio(rng: Random) -> Draft:
    a, b, c = rng.choice(TRIPLES)
    if rng.random() < 0.5:
        a, b = b, a
    values = _ratios(a, b, c)
    given, name = rng.choice((("sin", "cos"), ("cos", "sin"), ("sin", "tan"), ("tan", "cos")))
    k = rng.randint(2, 5)
    key = values[name]
    story = (
        rf"Triangle \(ABC\) is similar to triangle \(DEF\), where \(A\), \(B\) and \(C\) match "
        rf"\(D\), \(E\) and \(F\). Angle \(C\) is a right angle, each side of \(DEF\) is {k} "
        rf"times the matching side of \(ABC\), and "
        rf"\(\{given} A = {mathwrite.number(values[given])}\)."
    )
    question = rf"What is the value of \(\{name} D\)?"
    scaled = k * key
    slips = [
        (
            scaled,
            f"The ratio was multiplied by {k}. Both sides of a ratio grow together.",
            "ratio-mixed",
        ),
        (values[given], f"This is the {NAMES[given]} of angle D.", "ratio-mixed"),
        (1 / key, "The fraction is upside down.", "ratio-mixed"),
    ]
    return Draft(
        stem=[paragraph(story), paragraph(question)],
        answer=typed(key, slips),
        explanation=[
            paragraph(
                "Angle D equals angle A, so its ratios are the same however large the triangle is:"
            ),  # fmt: skip
            math(rf"\{name} D = \{name} A = {mathwrite.number(key)}", display=True),
        ],
        identity=f"similar {a} {b} {given} {name} {k}",
    )


def _complement(rng: Random) -> Draft:
    angle = rng.randint(11, 79)
    if angle == 45:
        raise Reject("two different angles")
    first, second = rng.sample(("sin", "cos"), 2)
    story = (
        rf"In the equation \(\{first}(x^\circ) = \{second}({angle}^\circ)\), \(x\) is between 0 "
        "and 90."
    )
    key = 90 - angle
    slips = [
        (
            angle,
            "Sine and cosine of the same angle are not equal unless it is 45 degrees.",
            "ratio-mixed",
        ),
        (180 - angle, "The two angles add to 90 degrees, not 180.", "ratio-mixed"),
    ]
    return Draft(
        stem=[paragraph(story), paragraph("What is the value of \\(x\\)?")],
        answer=typed(key, slips),
        explanation=[
            paragraph("The sine of an angle equals the cosine of its complement:"),
            math(rf"x = 90 - {angle} = {key}", display=True),
        ],
        identity=f"complement {first} {angle}",
    )


def _linear(a: int, b: int) -> str:
    sign = "+" if b > 0 else "-"
    return rf"{a}x {sign} {abs(b)}"


def _complement_expression(rng: Random) -> Draft:
    x = rng.randint(4, 20)
    a, c = rng.sample(range(2, 8), 2)
    b = rng.choice((-1, 1)) * rng.randint(1, 20)
    d = 90 - (a * x + b) - c * x
    one, two = a * x + b, c * x + d
    if not (d != 0 and abs(d) <= 40 and 0 < one < 90 and 0 < two < 90):
        raise Reject("acute angles")
    equal = Fraction(d - b, a - c)
    if equal <= 0 or equal.denominator != 1 or equal == x:
        raise Reject("the tempting slip is a number")
    first, second = rng.sample(("sin", "cos"), 2)
    story = (
        rf"In the equation \(\{first}({_linear(a, b)})^\circ = \{second}({_linear(c, d)})^\circ\), "
        "both angle measures are between 0 and 90 degrees."
    )
    slips = [
        (
            equal,
            "The two angles were set equal. A sine and a cosine agree when the angles add to "
            "90 degrees.",
            "ratio-mixed",
        ),
        (
            Fraction(180 - b - d, a + c),
            "The angles were made to add to 180 degrees, not 90.",
            "ratio-mixed",
        ),
        (one, "This is one of the angles, not x.", "wrong-quantity"),
    ]
    return Draft(
        stem=[paragraph(story), paragraph("What is the value of \\(x\\)?")],
        answer=typed(x, slips),
        explanation=[
            paragraph("A sine and a cosine are equal when the two angles add to 90 degrees:"),
            math(rf"({_linear(a, b)}) + ({_linear(c, d)}) = 90", display=True),
            math(rf"x = {x}", display=True),
        ],
        identity=f"expression {a} {b} {c} {d} {first}",
    )


def _similar_side(rng: Random) -> Draft:
    a, b, c = rng.choice(TRIPLES[:5])
    if rng.random() < 0.5:
        a, b = b, a
    values = _ratios(a, b, c)
    given = rng.choice(("sin", "cos", "tan"))
    k = rng.randint(2, 6)
    side, key = rng.choice((("EF", a * k), ("DF", b * k)))
    story = (
        rf"Triangle \(ABC\) is similar to triangle \(DEF\), where \(A\), \(B\) and \(C\) match "
        rf"\(D\), \(E\) and \(F\). Angle \(C\) is a right angle, "
        rf"\(\{given} A = {mathwrite.number(values[given])}\), and \(DE = {c * k}\)."
    )
    question = rf"What is the length of \({side}\)?"
    across = b * k if side == "EF" else a * k
    slips = [
        (
            across,
            f"This is the other leg, not {side}. Check which leg faces angle D.",
            "ratio-mixed",
        ),
        (
            values[given] * c * k,
            f"This multiplies the hypotenuse by the {NAMES[given]} of angle A, "
            "which does not give this side.",
            "ratio-mixed",
        ),
        (
            a if side == "EF" else b,
            "This is the side in a smaller triangle. Scale it up to hypotenuse DE.",
            "wrong-quantity",
        ),
    ]
    return Draft(
        stem=[paragraph(story), paragraph(question)],
        answer=typed(key, slips),
        explanation=[
            paragraph(
                f"Angle D equals angle A. A triangle with that angle has sides {a}, {b} and "
                f"{c}, and DE is {k} times {c}."
            ),  # fmt: skip
            math(rf"{side} = {k} \cdot {a if side == 'EF' else b} = {key}", display=True),
        ],
        identity=f"side {a} {b} {given} {k} {side}",
    )


T2 = {
    "easy": (_from_sides, _side_from_ratio),
    "medium": (_other_ratio, _similar_ratio, _complement),
    "hard": (_complement_expression, _similar_side),
}


def draw_ratios(rng: Random, level: str) -> Draft:
    return drawn(T2[level], rng)


# -- solvers ------------------------------------------------------------------------


def _value(tex: str) -> float:
    """What a length in an option or a sentence stands for: 7, a root, or a number of roots."""
    found = re.fullmatch(r"(\d+)?(?:\\sqrt\{(\d+)\})?", tex)
    if not found or not tex:
        raise ValueError(f"unknown length: {tex!r}")
    return int(found[1] or 1) * _m.sqrt(int(found[2] or 1))


def _close(q: Printed, target: float) -> list[str]:
    return exact_options(q, lambda tex: abs(_value(tex) - target) < 1e-9)


LENGTH = r"(\d+|\d*\\sqrt\{\d+\})"


def _hypotenuse(one: float, two: float) -> float:
    return _m.hypot(one, two)


def _other_leg(hyp: float, leg: float) -> float:
    if leg >= hyp:
        raise ValueError("a leg is shorter than the hypotenuse")
    return walk(lambda x: _m.hypot(leg, x) - hyp, 0.0, hyp)


def _asked_power(question: str, side: str, plain: str) -> int:
    """1 for the length of the side, 2 for the area of the square drawn on it."""
    if question == f"What is the length of {plain}?":
        return 1
    if question == f"A square is drawn with {side} as one of its sides. What is its area?":
        return 2
    raise ValueError("another question")


def _solve_third(q: Printed, story: str, question: str):
    if found := re.fullmatch(
        rf"A right triangle has legs of length (?:\\\()?{LENGTH}(?:\\\))? and "
        rf"(?:\\\()?{LENGTH}(?:\\\))?\.",
        story,
    ):
        power = _asked_power(question, "the hypotenuse", "its hypotenuse")
        target = _hypotenuse(_value(found[1]), _value(found[2])) ** power
    else:
        found = _match(
            rf"A right triangle has a hypotenuse of length (?:\\\()?{LENGTH}(?:\\\))? and a leg of "
            rf"length (?:\\\()?{LENGTH}(?:\\\))?\.",
            story,
        )
        power = _asked_power(question, "the other leg", "the other leg")
        target = _other_leg(_value(found[1]), _value(found[2])) ** power
    return _close(q, target) if q.options else exact(target)


def _solve_scene(story: str, question: str) -> Fraction:
    pairs = (
        (
            r"A ladder leans against a wall\. Its foot is N feet from the wall, and its top "
            r"reaches "
            r"N feet up the wall\.",
            "How long is the ladder, in feet?",
            _hypotenuse,
        ),
        (
            r"A ladder N feet long leans against a wall\. Its foot is N feet from the wall\.",
            "How far up the wall does the ladder reach, in feet?",
            _other_leg,
        ),
        (
            r"A hiker walks N kilometers due north and then N kilometers due east\.",
            "How far is the hiker from the starting point, in a straight line, in kilometers?",
            _hypotenuse,
        ),
        (
            r"A rectangular screen is N inches wide and N inches high\.",
            "What is the length of its diagonal, in inches?",
            _hypotenuse,
        ),
    )
    for pattern, wanted, find in pairs:
        if question == wanted:
            one, two = _match(pattern, story).groups()
            return exact(find(float(one), float(two)))
    raise ValueError("another question")


def _solve_special(q: Printed, story: str, question: str) -> list[str]:
    iso = r"an isosceles right triangle"
    half = r"a right triangle with acute angles of 30° and 60°"
    wrapped = rf"(?:\\\()?{LENGTH}(?:\\\))?"
    thirty = _m.radians(30)
    # each row: the sentence, then the side it gives as a fraction of the hypotenuse
    sentences = (
        (rf"Each leg of {iso} has length {wrapped}\.", _m.cos(_m.radians(45)), "iso"),
        (rf"The hypotenuse of {iso} has length {wrapped}\.", 1.0, "iso"),
        (rf"The shorter leg of {half} has length {wrapped}\.", _m.sin(thirty), "half"),
        (rf"The longer leg of {half} has length {wrapped}\.", _m.cos(thirty), "half"),
        (
            rf"A right triangle with acute angles of 30° and 60° has a hypotenuse of length "
            rf"{wrapped}\.",
            1.0,
            "half",
        ),
    )
    asked = {
        "What is the length of the hypotenuse?": ("iso", 1.0),
        "What is the length of its hypotenuse?": ("half", 1.0),
        "What is the length of each leg?": ("iso", _m.cos(_m.radians(45))),
        "What is the length of its shorter leg?": ("half", _m.sin(thirty)),
        "What is the length of its longer leg?": ("half", _m.cos(thirty)),
    }
    kind, wanted = asked[question]
    for pattern, share, family in sentences:
        found = re.fullmatch(pattern, story[0].upper() + story[1:])
        if found and family == kind:
            return _close(q, _value(found[1]) / share * wanted)
    raise ValueError(f"unknown triangle: {story!r}")


def _solve_equilateral(q: Printed, story: str, question: str):
    steep = _m.sin(_m.radians(60))
    wrapped = rf"(?:\\\()?{LENGTH}(?:\\\))?"
    if found := re.fullmatch(rf"An equilateral triangle has sides of length {wrapped}\.", story):
        if question != "What is the height of the triangle?":
            raise ValueError("another question")
        return _close(q, _value(found[1]) * steep)
    if found := re.fullmatch(r"An equilateral triangle has a perimeter of (\d+)\.", story):
        side = int(found[1]) / 3
        return _area_over_root(side, question)
    found = _match(rf"The height of an equilateral triangle is {wrapped}\.", story)
    side = _value(found[1]) / steep
    if question == "What is the length of one of its sides?":
        return _close(q, side)
    return _area_over_root(side, question)


def _area_over_root(side: float, question: str) -> Fraction:
    if question != r"Its area is \(k\sqrt{3}\). What is the value of \(k\)?":
        raise ValueError("another question")
    area = side * side * _m.sin(_m.radians(60)) / 2
    return exact(area / _m.sqrt(3))


def _solve_isosceles(story: str, question: str) -> Fraction:
    if question != "What is the area of the triangle?":
        raise ValueError("another question")
    half = _m.cos(_m.radians(45))
    if found := re.fullmatch(
        r"The hypotenuse of an isosceles right triangle has length (\d+)\.", story
    ):
        leg = int(found[1]) * half
    else:
        whole, root = map(
            int,
            _match(
                r"The perimeter of an isosceles right triangle is "
                r"\\\((\d+) \+ (\d+)\\sqrt\{2\}\\\)\.",
                story,
            ).groups(),
        )
        total = whole + root * _m.sqrt(2)
        leg = walk(lambda x: x + x + x / half - total, 0.0, total)
    return exact(leg * leg / 2)


def solve_lengths(q: Printed):
    story, question = q.stem[0]["text"], plain_text(q.stem[-1:])
    if "equilateral" in story:
        return _solve_equilateral(q, story, question)
    if question == "What is the area of the triangle?":
        return _solve_isosceles(story, question)
    if "isosceles right" in story or "acute angles" in story:
        return _solve_special(q, story, question)
    if story.startswith("A right triangle has"):
        return _solve_third(q, story, question)
    return _solve_scene(story, question)


FRACTION = r"(\d+|\\frac\{\d+\}\{\d+\})"
TRIANGLE = r"In triangle \\\(ABC\\\), angle \\\(C\\\) is a right angle"
SIMILAR = (
    r"Triangle \\\(ABC\\\) is similar to triangle \\\(DEF\\\), where \\\(A\\\), \\\(B\\\) and "
    r"\\\(C\\\) match \\\(D\\\), \\\(E\\\) and \\\(F\\\)\. Angle \\\(C\\\) is a right angle, "
)


def _ratio(tex: str) -> float:
    found = re.fullmatch(r"(\d+)|\\frac\{(\d+)\}\{(\d+)\}", tex)
    return float(found[1]) if found[1] else int(found[2]) / int(found[3])


def _angle(name: str, value: float) -> float:
    """The acute angle that has this ratio."""
    return {"sin": _m.asin, "cos": _m.acos, "tan": _m.atan}[name](value)


def _of(name: str, angle: float) -> float:
    return {"sin": _m.sin, "cos": _m.cos, "tan": _m.tan}[name](angle)


def _solve_sides(story: str, question: str) -> Fraction:
    a, b, c = map(
        int,
        _match(
            TRIANGLE + r", \\\(BC = (\d+)\\\), \\\(AC = (\d+)\\\), and \\\(AB = (\d+)\\\)\.", story
        ).groups(),
    )
    name, vertex = _match(
        r"What is the value of \\\(\\(sin|cos|tan) ([AB])\\\)\?", question
    ).groups()
    if abs(_m.hypot(a, b) - c) > 1e-9:
        raise ValueError("not a right triangle")
    angle = _m.atan2(a, b) if vertex == "A" else _m.atan2(b, a)
    return exact(_of(name, angle))


def _solve_side(story: str, question: str) -> Fraction:
    name, value, given, length = _match(
        TRIANGLE + rf", \\\(\\(sin|cos|tan) A = {FRACTION}\\\), and \\\((AB|AC) = (\d+)\\\)\.",
        story,
    ).groups()
    asked = _match(r"What is the length of \\\((BC|AC|AB)\\\)\?", question)[1]
    angle = _angle(name, _ratio(value))
    share = {"AB": 1.0, "AC": _m.cos(angle), "BC": _m.sin(angle)}
    return exact(int(length) / share[given] * share[asked])


def _solve_other(story: str, question: str) -> Fraction:
    name, value = _match(
        TRIANGLE + rf", and \\\(\\(sin|cos|tan) A = {FRACTION}\\\)\.", story
    ).groups()
    asked = _match(r"What is the value of \\\(\\(sin|cos|tan) A\\\)\?", question)[1]
    return exact(_of(asked, _angle(name, _ratio(value))))


def _solve_similar_ratio(story: str, question: str) -> Fraction:
    k, name, value = _match(
        SIMILAR + r"each side of \\\(DEF\\\) is (\d+) times the matching side of \\\(ABC\\\), and "
        rf"\\\(\\(sin|cos|tan) A = {FRACTION}\\\)\.",
        story,
    ).groups()
    asked = _match(r"What is the value of \\\(\\(sin|cos|tan) D\\\)\?", question)[1]
    angle = _angle(name, _ratio(value))
    big = (int(k) * _m.cos(angle), int(k) * _m.sin(angle))
    again = _m.atan2(big[1], big[0])
    return exact(_of(asked, again))


def _solve_similar_side(story: str, question: str) -> Fraction:
    name, value, length = _match(
        SIMILAR + rf"\\\(\\(sin|cos|tan) A = {FRACTION}\\\), and \\\(DE = (\d+)\\\)\.", story
    ).groups()
    asked = _match(r"What is the length of \\\((EF|DF)\\\)\?", question)[1]
    angle = _angle(name, _ratio(value))
    return exact(int(length) * (_m.sin(angle) if asked == "EF" else _m.cos(angle)))


def _solve_complement(story: str, question: str) -> Fraction:
    if question != "What is the value of \\(x\\)?":
        raise ValueError("another question")
    if found := re.fullmatch(
        r"In the equation \\\(\\(sin|cos)\(x\^\\circ\) = \\(sin|cos)\((\d+)\^\\circ\)\\\), "
        r"\\\(x\\\) is between 0 and 90\.",
        story,
    ):
        first, second, angle = found[1], found[2], int(found[3])
        target = _of(second, _m.radians(angle))
        return exact(walk(lambda x: _of(first, _m.radians(x)) - target, 0.0, 90.0))
    first, a, sign1, b, second, c, sign2, d = _match(
        r"In the equation \\\(\\(sin|cos)\((\d+)x ([+-]) (\d+)\)\^\\circ = \\(sin|cos)\((\d+)x "
        r"([+-]) (\d+)\)\^\\circ\\\), both angle measures are between 0 and 90 degrees\.",
        story,
    ).groups()
    a, c = int(a), int(c)
    b, d = int(sign1 + b), int(sign2 + d)
    low = max(-b / a, -d / c, 0.0)
    high = min((90 - b) / a, (90 - d) / c)

    def gap(x: float) -> float:
        return _of(first, _m.radians(a * x + b)) - _of(second, _m.radians(c * x + d))

    return exact(walk(gap, low, high))


def solve_ratios(q: Printed):
    story, question = q.stem[0]["text"], plain_text(q.stem[-1:])
    if story.startswith("In the equation"):
        return _solve_complement(story, question)
    if " is similar to " in story:
        if "times the matching side" in story:
            return _solve_similar_ratio(story, question)
        return _solve_similar_side(story, question)
    if r"\(BC = " in story:
        return _solve_sides(story, question)
    if question.startswith("What is the length"):
        return _solve_side(story, question)
    return _solve_other(story, question)


# -- hand-written items -------------------------------------------------------------


def _labels(q: Printed) -> list[float]:
    return [float(x) for x in re.findall(r"labeled (\d+(?:\.\d+)?)", q.stem[0]["long_description"])]


def _asked(q: Printed, ending: str) -> str:
    text = q.stem[-1]["text"]
    if not text.endswith(ending):
        raise ValueError("another question")
    return text


def _print(q: Printed) -> str:
    return plain_text(q.stem)


def _sine_of_p(q: Printed) -> str:
    base, rise, slant = _labels(q)
    _asked(q, "what is the value of \\(\\sin P\\)?")
    return str(exact(_m.sin(_m.atan2(rise, base))))


def _altitude(q: Printed) -> str:
    near, far = _labels(q)
    _asked(q, "what is the length of \\(AC\\)?")
    # C is above D on the circle on diameter AB, and AC is the distance from A to it
    half = (near + far) / 2
    height = _m.sqrt(half * half - (half - near) ** 2)
    return str(exact(_m.hypot(near, height)))


def _facing(q: Printed) -> str:
    (base,) = _labels(q)
    _asked(q, "is equal to the length of side \\(BC\\) in the figure?")
    x = 0.7
    c = (base * _m.cos(x) ** 2, base * _m.cos(x) * _m.sin(x))
    target = _m.dist(c, (base, 0.0))

    def holds(tex: str) -> bool:
        parts = re.fullmatch(
            r"(?:(\d+)\\(sin|cos) x\^\\circ|\\frac\{(\d+)\}\{\\(sin|cos) x\^\\circ\})", tex
        )
        top, name, over, under = parts.groups()
        value = int(top) * _of(name, x) if top else int(over) / _of(under, x)
        return abs(value - target) < 1e-9

    (found,) = exact_options(q, holds)
    return found


def _wire(q: Printed) -> str:
    tall, out, extra = re.search(
        r"pole (\d+) meters tall to a point on level ground (\d+) meters from the foot of the "
        r"pole\. "
        r"Another ([\d.]+) meters",
        _print(q),
    ).groups()
    return str(exact(_m.hypot(int(tall), int(out)) + float(extra)))


def _rod(q: Printed) -> str:
    sides = re.search(r"is (\d+) inches wide, (\d+) inches deep, and (\d+) inches tall", _print(q))
    corner = tuple(map(int, sides.groups()))
    return str(exact(_m.dist((0, 0, 0), corner)))


def _isosceles_hand(q: Printed) -> str:
    leg, base = map(
        int,
        re.search(
            r"two sides of length (\d+) and a third side of length (\d+)", _print(q)
        ).groups(),
    )
    half = (2 * leg + base) / 2
    return str(exact(_m.sqrt(half * (half - leg) ** 2 * (half - base))))


def _ramp(q: Printed) -> str:
    rise, top, bottom = map(
        int,
        re.search(r"rises (\d+) feet\. .*\\frac\{(\d+)\}\{(\d+)\}", _print(q), re.S).groups(),
    )
    return str(exact(rise / _m.sin(_m.atan(top / bottom))))


def _around(q: Printed) -> str:
    one, two = map(
        int, re.search(r"legs of a right triangle have lengths (\d+) and (\d+)", _print(q)).groups()
    )
    return str(exact(one + two + _m.dist((one, 0), (0, two))))


def _cos_of_other(q: Printed) -> str:
    if r"\(\sin A = k\)" not in _print(q):
        raise ValueError("another ratio")
    _asked(q, "is equal to \\(\\cos B\\)?")
    a = _m.radians(25)
    k, target = _m.sin(a), _m.cos(_m.pi / 2 - a)
    values = {
        "k": k,
        r"\sqrt{1 - k^2}": _m.sqrt(1 - k * k),
        r"\frac{1}{k}": 1 / k,
        r"\frac{1}{\sqrt{1 - k^2}}": 1 / _m.sqrt(1 - k * k),
    }
    (found,) = exact_options(q, lambda tex: abs(values[tex] - target) < 1e-9)
    return found


CHECKS = {
    "s01": _sine_of_p,
    "s02": _altitude,
    "s03": _facing,
    "s04": asks(
        "How many meters of wire are used in all?",
        _wire,
    ),
    "s05": asks(
        "What is the length, in inches, of the longest straight rod that fits inside the box?",
        _rod,
    ),
    "s06": asks(
        "What is the area of the triangle?",
        _isosceles_hand,
    ),
    "s07": asks(
        "What is the length of the ramp, in feet?",
        _ramp,
    ),
    "s08": asks(
        "What is the perimeter of the triangle?",
        _around,
    ),
    "s09": _cos_of_other,
}


TEMPLATES = [
    Template(
        "t1",
        1,
        ("easy", "medium", "hard"),
        draw_lengths,
        solve_lengths,
        est_seconds=SECONDS,
        author=AUTHOR,
    ),
    Template(
        "t2",
        1,
        ("easy", "medium", "hard"),
        draw_ratios,
        solve_ratios,
        est_seconds=SECONDS,
        author=AUTHOR,
    ),
]
