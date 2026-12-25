r"""Nonlinear equations in one variable.

``t1`` solves printed equations: a factored product, a square and equal bases (easy); a quadratic
by factoring, an absolute value and the number of solutions of a quadratic (medium); a radical and a
rational equation in which a root found by algebra may not be a solution (hard). ``t2`` writes and
uses equations: an equation for an area and a plain rational equation (easy); a side of a rectangle,
the time a thrown object lands and the number under the root of the quadratic formula (medium); and
a constant that leaves one solution, or the constants that leave none (hard).

Why the hard forms are hard, each by the first reading that fails or the two ideas it joins:

* ``_radical``: squaring is the first move and gives two roots, of which one may not satisfy the
  equation; which one, if either, has to be tested.
* ``_excluded``: clearing the denominator gives two roots, of which one may make it zero.
* ``_one_solution``: nothing is to be solved for x; "exactly one solution" has to be read as a
  discriminant of zero, with the constant in a changing place.
* ``_no_solution``: a condition on the discriminant, turned into all values of the constant, with
  the direction and the sign depending on where the constant stands.

``draw`` starts from the roots. The solvers go the other way: they try rationals in the printed
equation, so that a root that does not satisfy it cannot be counted, and count the solutions of a
quadratic by its discriminant.
"""

from __future__ import annotations

import re
from fractions import Fraction
from functools import partial
from random import Random

from apcy.trainer import mathread, mathwrite
from apcy.trainer.template import (
    Choices,
    Draft,
    Option,
    Printed,
    Reject,
    Template,
    formulas,
    math,
    paragraph,
    plain_text,
)
from apcy.trainer.templates.sat_math import _common as c

SKILL = "sat-m-am-02"
AUTHOR = "sonnet-5.6"  # of the templates; a blind solver is another line
TURNS: dict = {}


def _quadratic(a: int, b: int, constant: int) -> str:
    return mathwrite.polynomial({2: a, 1: b, 0: constant})


def _bracket(a: int, b: int) -> str:
    """(ax + b), or x alone."""
    return "x" if a == 1 and not b else rf"\left({mathwrite.linear(a, b)}\right)"


def _equation(left: str, right: str):
    return math(f"{left} = {right}", display=True)


def _set(*values) -> str:
    return r"\{" + ", ".join(mathwrite.number(v) for v in sorted(values)) + r"\}"


# -- t1, easy ----------------------------------------------------------------------

SUM = "What is the sum of the solutions to this equation?"
POSITIVE = "What is the positive solution to this equation?"


def _factored(rng: Random) -> Draft:
    r, s = c.nonzero(rng, -12, 12), c.nonzero(rng, -12, 12)
    a = rng.choice((1, 1, 2, 3))
    # (a x - a r)(x - s) has the roots r and s; with a > 1 the first root is r / a.
    p = c.nonzero(rng, -15, 15)
    first = Fraction(p, a)
    if a > 1 and first.denominator == 1:
        raise Reject("a root that shows the leading coefficient")
    if a == 1:
        first = Fraction(r)
        p = r
    key = first + s
    if first == s or not key or abs(r) == abs(s):
        raise Reject("two different roots")
    slips = [
        (-key, "Each solution makes a bracket zero, so its sign is turned.", "sign"),
        (first * s, "This is the product of the solutions.", "asked"),
        (s, "This is one of the two solutions.", "asked"),
    ]
    return Draft(
        stem=[
            _equation(f"{_bracket(a, -p)}{_bracket(1, -s)}", "0"),
            paragraph(SUM),
        ],
        answer=c.typed(key, slips),
        explanation=[
            paragraph("A product is zero when one of its factors is zero:"),
            math(rf"x = {mathwrite.number(first)} \quad \text{{or}} \quad x = {s}", display=True),
            math(rf"{mathwrite.number(first)} + {c.paren(s)} = {mathwrite.number(key)}", True),
        ],
        identity=f"factored {a} {p} {s}",
    )


def _square(rng: Random) -> Draft:
    n = rng.randint(3, 12)
    h = c.nonzero(rng, -(n - 1), n - 1)
    key = h + n
    slips = [
        (n, f"{n} is the square root of {n * n}; the bracket still has to be undone.", "step"),
        (
            n - h,
            "The number in the bracket moves to the other side with the opposite sign.",
            "sign",
        ),
        (h + n * n, "Take the square root of both sides first.", "step"),
    ]
    return Draft(
        stem=[
            _equation(rf"\left({mathwrite.shift('x', h)}\right)^{{2}}", str(n * n)),
            paragraph(POSITIVE),
        ],
        answer=c.typed(key, slips),
        explanation=[
            paragraph("Take both square roots:"),
            math(rf"{mathwrite.shift('x', h)} = \pm {n}", display=True),
            math(rf"x = {key} \quad \text{{or}} \quad x = {h - n}", display=True),
        ],
        identity=f"square {h} {n}",
    )


VALUE = r"What value of \(x\) satisfies this equation?"


def _power(rng: Random) -> Draft:
    base = rng.choice((2, 3, 5))
    top = rng.randint(3, {2: 7, 3: 5, 5: 4}[base])
    shift = c.nonzero(rng, -5, 5)
    key = top - shift
    if not key or abs(shift) == top or top == base:
        raise Reject("plain numbers")
    slips = [
        (top, f"{top} is the whole exponent, not x.", "step"),
        (top + shift, "The number in the exponent moves over with the opposite sign.", "sign"),
        (Fraction(base**top, base) - shift, f"Write the right side as a power of {base}.", "step"),
    ]
    exponent = mathwrite.linear(1, shift)
    return Draft(
        stem=[_equation(f"{base}^{{{exponent}}}", str(base**top)), paragraph(VALUE)],
        answer=c.typed(key, slips),
        explanation=[
            paragraph(f"Both sides are powers of {base}, so the exponents are equal:"),
            math(rf"{exponent} = {top}, \quad x = {key}", display=True),
        ],
        identity=f"power {base} {top} {shift}",
    )


# -- t1, medium --------------------------------------------------------------------

SOLUTION_SET = "Which of these is the set of all solutions to this equation?"


def _factor_set(rng: Random) -> Draft:
    r, s = c.nonzero(rng, -12, 12), c.nonzero(rng, -12, 12)
    if abs(r) == abs(s):
        raise Reject("two different sizes")
    b, constant = -(r + s), r * s
    turned = "These have the signs of the numbers in the factors, not of the solutions."
    one = f"One sign is turned: these two numbers multiply to {-constant}, not {constant}."

    def option(x: int, y: int, feedback: str, correct=False, trap=None) -> Option:
        return Option(c.shown(_set(x, y)), feedback, correct, trap)

    return Draft(
        stem=[_equation(_quadratic(1, b, constant), "0"), paragraph(SOLUTION_SET)],
        answer=Choices(
            (
                option(r, s, "Each number makes the left side zero.", True),
                option(-r, -s, turned, trap="sign"),
                option(r, -s, one, trap="sign"),
                option(-r, s, one, trap="sign"),
            )
        ),
        explanation=[
            paragraph(f"Two numbers that add to {-b} and multiply to {constant} are {r} and {s}:"),
            _equation(
                rf"\left({mathwrite.shift('x', r)}\right)\left({mathwrite.shift('x', s)}\right)",
                "0",
            ),
        ],
        identity=f"set {r} {s}",
    )


def _absolute(rng: Random) -> Draft:
    a = rng.choice((1, 2, 3, 4))
    b = c.nonzero(rng, -12, 12)
    size = rng.randint(1, 15)
    low, high = sorted((Fraction(-size - b, a), Fraction(size - b, a)))
    asked = rng.choice(("sum", "greater"))
    if asked == "sum":
        key, line = low + high, SUM
        if not key:
            raise Reject("plain numbers")
        slips = [
            (high, "An absolute value gives two cases. This is only one solution.", "check"),
            (-key, "The sign of the constant is turned when it crosses over.", "sign"),
            (Fraction(2 * size, a), "This adds the sizes; one solution can be negative.", "step"),
        ]
    else:
        key, line = high, "What is the greater of the two solutions to this equation?"
        slips = [
            (low, "This is the smaller solution.", "asked"),
            (Fraction(size + b, a), "The constant crosses over with the opposite sign.", "sign"),
            (size - b, f"Divide by {a} at the end.", "step"),
        ]
    if key.denominator > 4 or abs(b) == size:
        raise Reject("plain numbers")
    return Draft(
        stem=[
            _equation(rf"\left|{mathwrite.linear(a, b)}\right|", str(size)),
            paragraph(line),
        ],
        answer=c.typed(key, slips),
        explanation=[
            paragraph("The expression inside is the number or its opposite:"),
            math(
                rf"{mathwrite.linear(a, b)} = {size} \quad \text{{or}} \quad "
                rf"{mathwrite.linear(a, b)} = {-size}",
                display=True,
            ),
            math(
                rf"x = {mathwrite.number(high)} \quad \text{{or}} "
                rf"\quad x = {mathwrite.number(low)}",
                display=True,
            ),
        ],
        identity=f"absolute {a} {b} {size} {asked}",
    )


HOW_MANY = "How many distinct real solutions does this equation have?"


def _count(status: str, rng: Random) -> Draft:
    a = rng.choice((1, 2, 3, 4, 5))
    if status == "one":
        p = c.nonzero(rng, -7, 7)
        q = rng.choice((1, 2, 3))
        a, b, constant = q * q, 2 * p * q, p * p
    else:
        b, constant = c.nonzero(rng, -12, 12), c.nonzero(rng, -12, 12)
    under = b * b - 4 * a * constant
    if (under > 0) != (status == "two") or (under == 0) != (status == "one"):
        raise Reject("another number of solutions")
    if abs(constant) > 60 or abs(under) > 150:
        raise Reject("plain numbers")
    meaning = {"none": "negative", "one": "zero", "two": "positive"}[status]
    said = {
        "none": "The number under the root in the formula is negative here.",
        "one": "One solution means the number under the root is zero.",
        "two": "Two solutions need a positive number under the root.",
        "many": "A quadratic equation has two solutions at most.",
    }
    return Draft(
        stem=[_equation(_quadratic(a, b, constant), "0"), paragraph(HOW_MANY)],
        answer=Choices(
            tuple(
                Option(
                    words,
                    said[name] if name != status else f"b² − 4ac = {under}, which is {meaning}.",
                    name == status,
                    None if name == status else "step",
                )
                for name, words in c.COUNTS.items()
            ),
            "fixed",
        ),
        explanation=[
            paragraph("The sign of b² − 4ac gives the number of real solutions:"),
            math(rf"{c.paren(b)}^{{2}} - 4({a})({constant}) = {under}", display=True),
        ],
        identity=f"count {a} {b} {constant}",
    )


# -- t1, hard ----------------------------------------------------------------------

ALL_SUM = "What is the sum of all solutions to this equation?"


def _radical(both: bool, rng: Random) -> Draft:
    """sqrt(ax + b) = ±(x - h). Squaring gives two roots; one or both satisfy the equation."""
    sign = rng.choice((1, -1))  # the right side is x - h or h - x
    r, s = c.nonzero(rng, -9, 12), c.nonzero(rng, -9, 12)
    h = rng.randint(-6, 8)
    # (x - h)^2 - (ax + b) has the roots r and s when a = r + s - 2h and b = h^2 - rs.
    fits = [root for root in (r, s) if sign * (root - h) >= 0]
    if r == s or h in (r, s) or len(fits) != (2 if both else 1):
        raise Reject("the wanted number of solutions")
    a_under, b_under = r + s - 2 * h, h * h - r * s
    if abs(a_under) < 1 or abs(a_under) > 15 or not b_under or abs(b_under) > 60:
        raise Reject("plain numbers")
    key = sum(fits)
    if not key:
        raise Reject("a sum that can be told")
    right = mathwrite.shift("x", h) if sign == 1 else (f"{h} - x" if h else "-x")
    if both:
        slips = [
            (max(fits), "Both roots satisfy the equation here; add them.", "check"),
            (min(fits), "Both roots satisfy the equation here; add them.", "check"),
            (-key, "Watch the sign when the terms are collected.", "sign"),
        ]
    else:
        other = r + s - key
        slips = [
            (
                r + s,
                f"x = {other} makes the right side negative, so it is not a solution.",
                "check",
            ),
            (other, "This root does not satisfy the equation.", "check"),
            (-key, "Watch the sign when the terms are collected.", "sign"),
        ]
    under = mathwrite.linear(a_under, b_under)
    return Draft(
        stem=[_equation(rf"\sqrt{{{under}}}", right), paragraph(ALL_SUM)],
        answer=c.typed(key, slips),
        explanation=[
            paragraph("Square both sides and collect:"),
            math(rf"{_quadratic(1, -(r + s), r * s)} = 0", display=True),
            paragraph(
                f"The roots are {r} and {s}. A square root is not negative, so the right side "
                "must not be. "
                + ("Both roots pass, " if both else f"Only {fits[0]} passes, ")
                + f"and the sum is {key}."
            ),
        ],
        identity=f"radical {r} {s} {h} {sign}",
    )


def _excluded(both: bool, rng: Random) -> Draft:
    """x^2 / (x - p) = (kx + m) / (x - p). One root may be p, which is not allowed."""
    r, s = c.nonzero(rng, -9, 12), c.nonzero(rng, -9, 12)
    p = c.nonzero(rng, -9, 9) if both else s
    if r == s or p == r or (both and p == s):
        raise Reject("the wanted number of solutions")
    k, m = r + s, -r * s
    if not k or abs(k) > 15 or abs(m) > 60 or (k == 1 and m == -p):
        raise Reject("plain numbers")
    key = r + s if both else r
    if not key:
        raise Reject("a sum that can be told")
    bottom = mathwrite.shift("x", p)
    if both:
        slips = [
            (max(r, s), "Both roots are allowed here; add them.", "check"),
            (min(r, s), "Both roots are allowed here; add them.", "check"),
            (-key, "Watch the sign when the terms are collected.", "sign"),
        ]
    else:
        slips = [
            (r + s, f"x = {s} makes the denominator zero, so it is not a solution.", "check"),
            (s, f"x = {s} makes the denominator zero.", "check"),
            (-key, "Watch the sign when the terms are collected.", "sign"),
        ]
    return Draft(
        stem=[
            _equation(
                rf"\frac{{x^{{2}}}}{{{bottom}}}",
                rf"\frac{{{mathwrite.linear(k, m)}}}{{{bottom}}}",
            ),
            paragraph(ALL_SUM),
        ],
        answer=c.typed(key, slips),
        explanation=[
            paragraph(f"For x other than {p} the numerators are equal:"),
            math(rf"{_quadratic(1, -k, -m)} = 0", display=True),
            paragraph(
                f"The roots are {r} and {s}. "
                + (
                    "Neither makes the denominator zero, "
                    if both
                    else f"x = {s} makes the denominator zero, "
                )
                + f"so the sum of the solutions is {key}."
            ),
        ],
        identity=f"excluded {r} {s} {p}",
    )


def draw_solve(rng: Random, level: str) -> Draft:
    if level == "easy":
        return c.drawn((_factored, _square, _power), rng)
    if level == "medium":
        which = rng.randrange(3)
        if which == 2:
            status = c.in_turn(TURNS, "count", ("none", "one", "two"))
            return c.drawn((partial(_count, status),), rng)
        return c.drawn(((_factor_set, _absolute)[which],), rng)
    family = rng.choice((_radical, _excluded))
    both = c.in_turn(TURNS, family.__name__, (True, False))
    return c.drawn((partial(family, both),), rng)


# -- t2, easy ----------------------------------------------------------------------

# (the thing, the unit, the first side, the second side)
RECTANGLES = (
    ("A rectangular garden", "meters", "width", "length"),
    ("A rectangular poster", "inches", "width", "height"),
    ("A rectangular rug", "feet", "width", "length"),
    ("A rectangular patio", "feet", "width", "length"),
)
MODEL = r"Which equation can be used to find \(x\)?"


def _area_model(rng: Random) -> Draft:
    """The second side is a multiple of the first and then shifted, or a shift and then a
    multiple: the sentence decides which, and the sign."""
    thing, unit, first, second = rng.choice(RECTANGLES)
    d, x, k = rng.randint(2, 12), rng.randint(3, 15), rng.choice((2, 3))
    more, grouped = rng.random() < 0.5, rng.random() < 0.5
    if not more and (x <= d if grouped else k * x <= d):
        raise Reject("a positive side")
    signed = d if more else -d
    area = x * k * (x + signed) if grouped else x * (k * x + signed)
    times = {2: "twice", 3: "3 times"}[k]
    if grouped:
        relation = (
            f"the sum of its {first} and {d} {unit}"
            if more
            else f"the amount by which its {first} is greater than {d} {unit}"
        )
        sentence = f"Its {second} is {times} {relation}."
    else:
        word = "more" if more else "less"
        sentence = f"Its {second} is {d} {unit} {word} than {times} its {first}."

    def option(bracket: bool, sign: int) -> Option:
        inner = "+" if sign > 0 else "-"
        tex = rf"{k}x\left(x {inner} {d}\right)" if bracket else rf"x\left({k}x {inner} {d}\right)"
        notes = []
        if bracket != grouped:
            notes.append(
                f"The sentence multiplies the {first} by {k} before the {d} comes in."
                if bracket
                else f"The sentence multiplies the {first} and the {d} together by {k}."
            )
        if (sign > 0) != more:
            notes.append(f"The {d} has the wrong sign for this sentence.")
        fits = not notes
        return Option(
            c.shown(f"{tex} = {area}"),
            "The area is the product of the two sides." if fits else " ".join(notes),
            fits,
            None if fits else "sign" if bracket == grouped else "step",
        )

    side = (
        rf"{k}\left({mathwrite.linear(1, signed)}\right)"
        if grouped
        else mathwrite.linear(k, signed)
    )
    return Draft(
        stem=[
            paragraph(f"{thing} has an area of {area} square {unit}. {sentence}"),
            paragraph(rf"Let \(x\) be its {first}, in {unit}."),
            paragraph(MODEL),
        ],
        answer=Choices((option(False, 1), option(False, -1), option(True, 1), option(True, -1))),
        explanation=[
            paragraph(
                rf"The {second} is \({side}\), and the area is the {first} times the {second}."
            ),
        ],
        identity=f"area {thing} {d} {x} {k} {more} {grouped}",
    )


def _simple_rational(rng: Random) -> Draft:
    value, shift = c.nonzero(rng, -9, 9), c.nonzero(rng, -9, 9)
    key = c.nonzero(rng, -12, 12)
    top = value * (key + shift)
    if abs(value) == 1 or not top or abs(top) > 90 or abs(shift) == abs(value):
        raise Reject("plain numbers")
    slips = [
        (Fraction(top, value) + shift, "The constant moves over with the opposite sign.", "sign"),
        (Fraction(top - shift, value), "Multiply the whole denominator by the number.", "step"),
        (top * value - shift, "Divide by the number on the right, do not multiply.", "step"),
    ]
    bottom = mathwrite.linear(1, shift)
    return Draft(
        stem=[_equation(rf"\frac{{{top}}}{{{bottom}}}", str(value)), paragraph(VALUE)],
        answer=c.typed(key, slips),
        explanation=[
            paragraph("Multiply by the denominator, then divide:"),
            math(rf"{bottom} = \frac{{{top}}}{{{value}}} = {key + shift}", display=True),
            math(f"x = {key}", display=True),
        ],
        identity=f"rational {value} {shift} {key}",
    )


# -- t2, medium --------------------------------------------------------------------


def _side(rng: Random) -> Draft:
    thing, unit, first, second = rng.choice(RECTANGLES)
    d, x = rng.randint(2, 11), rng.randint(3, 14)
    area = x * (x + d)
    asked = rng.choice((first, second))
    key = x if asked == first else x + d
    other = x + d if asked == first else x
    slips = [
        (other, f"This is the {second if asked == first else first}.", "asked"),
        (
            x + 2 * d,
            f"The signs in the factors are turned: the {first} is {x}, not {x + d}."
            if asked == second
            else "The number is added to one side only.",
            "sign" if asked == second else "step",
        ),
    ]
    if (area - d) % 2 == 0:  # a slip that leaves a half is not one a student would enter
        slips.append(
            ((area - d) // 2, "The area is a product of the sides, not their sum.", "step")
        )
    return Draft(
        stem=[
            paragraph(
                f"{thing} has an area of {area} square {unit}. Its {second} is {d} {unit} more "
                f"than its {first}."
            ),
            paragraph(f"What is its {asked}, in {unit}?"),
        ],
        answer=c.typed(key, slips),
        explanation=[
            paragraph(rf"With \(x\) for the {first}:"),
            math(rf"x\left(x + {d}\right) = {area}", display=True),
            paragraph(
                f"The positive root is x = {x}, so the {first} is {x} and the {second} is {x + d}."
            ),
        ],
        identity=f"side {d} {x} {asked} {thing}",
    )


# (how the object leaves, its name)
LAUNCHES = (
    ("A toy rocket is launched upward from a platform.", "the rocket"),
    ("A diver leaps upward from a high board into a pool.", "the diver"),
    ("A flare is fired upward from the deck of a ship toward the sea.", "the flare"),
    ("A firework shell is shot upward from a rooftop and falls unexploded.", "the shell"),
)


def _lands(rng: Random) -> Draft:
    story, thing = rng.choice(LAUNCHES)
    land, back = rng.randint(2, 8), rng.randint(1, 5)
    if back >= land:
        raise Reject("an upward launch")
    speed, start = 5 * (land - back), 5 * land * back
    slips = [
        (back, "A time before the launch does not count.", "check"),
        (Fraction(land - back, 2), "This is the time of the greatest height.", "asked"),
        (land - back, "This is when the height is back at its start, not at zero.", "asked"),
    ]
    return Draft(
        stem=[
            paragraph(
                rf"{story} Its height in meters, \(t\) seconds later, is given by the equation "
                "below."
            ),
            math(rf"h = -5t^{{2}} + {speed}t + {start}", display=True),
            paragraph(rf"After how many seconds does {thing} reach height zero?"),
        ],
        answer=c.typed(land, slips),
        explanation=[
            paragraph("Set the height to zero and divide by −5:"),
            math(
                rf"{mathwrite.polynomial({2: 1, 1: back - land, 0: -land * back}, 't')} = 0", True
            ),
            paragraph(f"The positive root is t = {land}."),
        ],
        identity=f"lands {land} {back} {story}",
    )


ROOT = r"What is the value of \(k\)?"


def _root_form(rng: Random) -> Draft:
    b, constant = c.nonzero(rng, -11, 11), c.nonzero(rng, -12, 12)
    under = b * b - 4 * constant
    if under <= 0 or int(under**0.5) ** 2 == under or under > 200 or abs(b) == 1:
        raise Reject("two irrational roots")
    slips = [
        (b * b + 4 * constant, "The sign of 4ac is turned.", "sign"),
        (b * b - constant, "The formula has 4ac, not ac, under the root.", "step"),
        (Fraction(under, 4), "The 2 below the fraction stays outside the root.", "step"),
    ]
    top = f"{-b} "
    return Draft(
        stem=[
            _equation(_quadratic(1, b, constant), "0"),
            paragraph(
                rf"The solutions to this equation are \(\frac{{{top}\pm \sqrt{{k}}}}{{2}}\), where "
                rf"\(k\) is a constant."
            ),
            paragraph(ROOT),
        ],
        answer=c.typed(under, slips),
        explanation=[
            paragraph("By the quadratic formula the number under the root is b² − 4ac:"),
            math(rf"{c.paren(b)}^{{2}} - 4({constant}) = {under}", display=True),
        ],
        identity=f"root {b} {constant}",
    )


# -- t2, hard ----------------------------------------------------------------------


CONSTANT = r"In this equation, \(k\) is a constant."
NONZERO = r"In this equation, \(k\) is a nonzero constant."
ONE = r"For what value of \(k\) does the equation have exactly one solution?"
ONE_POSITIVE = (
    r"What is the positive value of \(k\) for which the equation has exactly one solution?"
)


def _one_solution(rng: Random) -> Draft:
    """Where k stands changes from form to form."""
    place = rng.choice(("constant", "leading", "middle"))
    if place == "constant":
        a, half = rng.choice((2, 3, 4, 5)), c.nonzero(rng, -12, 12)
        b = 2 * half
        key = Fraction(half * half, a)
        tex = f"{mathwrite.polynomial({2: a, 1: b})} + k"
        slips = [
            (Fraction(b * b, a), "The discriminant has 4ac: divide by 4 as well.", "step"),
            (-key, "b² − 4ac = 0 gives k the sign of b² over a.", "sign"),
            (Fraction(-half, a), "This is the solution x, not k.", "asked"),
        ]
    elif place == "leading":
        constant, half = rng.choice((2, 3, 4, 5, -2, -3, -4)), c.nonzero(rng, -12, 12)
        b = 2 * half
        key = Fraction(half * half, constant)
        ends = f"{'+' if b > 0 else '-'} {abs(b)}x {'+' if constant > 0 else '-'} {abs(constant)}"
        tex = f"kx^{{2}} {ends}"
        slips = [
            (Fraction(b * b, constant), "The discriminant has 4kc: divide by 4 as well.", "step"),
            (-key, "Keep the sign of the constant term when you divide.", "sign"),
            (Fraction(half, constant), "Square b before dividing.", "step"),
        ]
    else:
        root = rng.randint(2, 12)
        a = rng.choice((1, 2, 3, 4))
        constant = a * root * root
        key = 2 * a * root
        tex = f"{mathwrite.term(a, 'x^{2}')} + kx + {constant}"
        slips = [
            (key // 2, "b² = 4ac, so b is twice the root of ac.", "step"),
            (4 * a * constant, "This is k². Take the square root.", "step"),
            (-key, "The question asks for the positive value.", "asked"),
        ]
    part = Fraction(key)
    if part.denominator > 4 or abs(key) > 60 or (part.denominator > 1 and abs(part) > 20):
        raise Reject("a plain constant")
    line = ONE_POSITIVE if place == "middle" else ONE
    return Draft(
        stem=[
            _equation(tex, "0"),
            # With k = 0 the leading place leaves a linear equation, which has one solution too.
            paragraph(NONZERO if place == "leading" else CONSTANT),
            paragraph(line),
        ],
        answer=c.typed(key, slips),
        explanation=[
            paragraph("Exactly one solution means b² − 4ac = 0:"),
            math(
                rf"{c.paren(b)}^{{2}} - 4({a})k = 0"
                if place == "constant"
                else rf"{c.paren(b)}^{{2}} - 4k({constant}) = 0"
                if place == "leading"
                else rf"k^{{2}} - 4({a})({constant}) = 0",
                display=True,
            ),
            math(f"k = {mathwrite.number(key)}", display=True),
        ],
        identity=f"one {place} {tex}",
    )


NONE = r"Which of these describes all values of \(k\) for which the equation has no real solution?"


def _no_solution(rng: Random) -> Draft:
    half = rng.randint(1, 9)
    b = 2 * half * rng.choice((1, -1))
    edge = half * half
    moved = rng.random() < 0.5  # x^2 + bx = k, else x^2 + bx + k = 0
    left = mathwrite.polynomial({2: 1, 1: b}) + ("" if moved else " + k")
    relation, value = ("<", -edge) if moved else (">", edge)

    def option(sign: str, number: int, feedback: str, correct=False, trap=None) -> Option:
        return Option(c.shown(f"k {sign} {number}"), feedback, correct, trap)

    turned = "The direction is the wrong way round: test a large and a small k."
    signed = "The sign of the number is turned: check which k gives zero under the root."
    rows = []
    for sign in (">", "<"):
        for number in (edge, -edge):
            right = (sign, number) == (relation, value)
            notes = []
            if sign != relation:
                notes.append(turned)
            if number != value:
                notes.append(signed)
            rows.append(
                option(
                    sign,
                    number,
                    "Then the number under the root is negative." if right else " ".join(notes),
                    right,
                    None if right else "sign",
                )
            )
    return Draft(
        stem=[
            _equation(left, "k" if moved else "0"),
            paragraph(r"In this equation, \(k\) is a constant."),
            paragraph(NONE),
        ],
        answer=Choices(tuple(rows)),
        explanation=[
            paragraph("There is no real solution when b² − 4ac is negative:"),
            math(
                rf"{c.paren(b)}^{{2}} {'+' if moved else '-'} 4k < 0, \quad k {relation} {value}",
                display=True,
            ),
        ],
        identity=f"none {b} {moved}",
    )


T2 = {
    "easy": (_area_model, _simple_rational),
    "medium": (_side, _lands, _root_form),
    "hard": (_one_solution, _no_solution),
}


def draw_words(rng: Random, level: str) -> Draft:
    return c.drawn(T2[level], rng)


# -- solvers ----------------------------------------------------------------------

# Every rational a key or a slip of these forms can be.
CANDIDATES = sorted({Fraction(n, d) for d in (1, 2, 3, 4) for n in range(-60 * d, 60 * d + 1)})


def _expect(q: Printed, *patterns: str) -> None:
    """Every paragraph of the question, in order, or the solver does not know the question."""
    texts = [block["text"] for block in q.stem if block["type"] == "paragraph"]
    if len(texts) != len(patterns) or not all(map(re.fullmatch, patterns, texts)):
        raise ValueError(f"unknown question: {texts}")


def _roots(tex: str) -> list[Fraction]:
    """The candidates that satisfy the printed equation. A candidate at which a side is not
    defined, or is not a fraction, does not satisfy it."""
    left, right = mathread.read_equation(tex)

    def satisfies(x: Fraction) -> bool:
        try:
            return c.value(left, x=x) == c.value(right, x=x)
        except (mathread.ReadError, ZeroDivisionError):
            return False

    return [x for x in CANDIDATES if satisfies(x)]


def _fit(tex: str, **fixed) -> tuple[Fraction, Fraction, Fraction]:
    """(a, b, c) of left - right for a quadratic equation in x, checked at two more points."""
    left, right = mathread.read_equation(tex)

    def gap(x: int) -> Fraction:
        return c.value(left, x=x, **fixed) - c.value(right, x=x, **fixed)

    low, mid, high = gap(-1), gap(0), gap(1)
    a, b = (high + low) / 2 - mid, (high - low) / 2
    if any(gap(x) != a * x * x + b * x + mid for x in (3, -5)):
        raise ValueError("not a quadratic")
    return a, b, mid


def _discriminant(tex: str, **fixed) -> Fraction:
    a, b, constant = _fit(tex, **fixed)
    return b * b - 4 * a * constant


def _solve_printed(q: Printed, line: str) -> Fraction | list[str]:
    tex = q.stem[0]["tex"]
    if line == HOW_MANY:
        _expect(q, re.escape(line))
        under = _discriminant(tex)
        words = c.COUNTS["two" if under > 0 else "one" if under == 0 else "none"]
        return [ident for ident, content in q.options if plain_text(content) == words]
    roots = _roots(tex)
    _expect(q, re.escape(line))
    if line == SOLUTION_SET:
        right = []
        for ident, content in q.options:
            listed = re.fullmatch(r"\\\{(-?\d+), (-?\d+)\\\}", formulas(content)[0])
            if sorted(map(Fraction, listed.groups())) == roots:
                right.append(ident)
        return right
    if line in (SUM, ALL_SUM):
        return sum(roots, Fraction(0))
    if line == POSITIVE:
        (found,) = [x for x in roots if x > 0]
        return found
    if line == VALUE:
        (found,) = roots
        return found
    if line == "What is the greater of the two solutions to this equation?":
        low, high = roots
        return high
    raise ValueError(f"unknown question: {line}")


def solve_solve(q: Printed):
    return _solve_printed(q, q.stem[-1]["text"])


def _rectangle(story: str) -> tuple[int, int]:
    """(area, how much longer the second side is than the first)."""
    names = "|".join(re.escape(row[0]) for row in RECTANGLES)
    area, d = re.fullmatch(
        rf"(?:{names}) has an area of (\d+) square [a-z]+\. Its [a-z]+ is (\d+) [a-z]+ more "
        r"than its width\.",
        story,
    ).groups()
    return int(area), int(d)


def _solve_area_model(q: Printed) -> list[str]:
    _expect(q, r".+", r"Let \\\(x\\\) be its width, in [a-z]+\.", re.escape(MODEL))
    story = q.stem[0]["text"]
    names = "|".join(re.escape(row[0]) for row in RECTANGLES)
    area, sentence = re.fullmatch(
        rf"(?:{names}) has an area of (\d+) square [a-z]+\. (Its .+\.)", story
    ).groups()
    words = {"twice": 2, "3 times": 3}
    if found := re.fullmatch(
        r"Its [a-z]+ is (twice|3 times) (the sum of its width and|the amount by which its width "
        r"is greater than) (\d+) [a-z]+\.",
        sentence,
    ):
        k, d = words[found[1]], int(found[3]) if "sum" in found[2] else -int(found[3])

        def second(x: Fraction) -> Fraction:
            return k * (x + d)

    else:
        found = re.fullmatch(
            r"Its [a-z]+ is (\d+) [a-z]+ (more|less) than (twice|3 times) its width\.", sentence
        )
        k, d = words[found[3]], int(found[1]) if found[2] == "more" else -int(found[1])

        def second(x: Fraction) -> Fraction:
            return k * x + d

    right = []
    for ident, content in q.options:
        left, total = mathread.read_equation(formulas(content)[0])
        if c.value(total) == int(area) and all(
            c.value(left, x=x) == x * second(x) for x in (Fraction(2), Fraction(5), Fraction(11))
        ):
            right.append(ident)
    return right


def _solve_side(q: Printed) -> Fraction:
    _expect(q, r".+", r"What is its [a-z]+, in [a-z]+\?")
    area, d = _rectangle(q.stem[0]["text"])
    (width,) = [x for x in range(1, 100) if x * (x + d) == area]
    asked = re.match(r"What is its ([a-z]+),", q.stem[-1]["text"])[1]
    return Fraction(width if asked == "width" else width + d)


def _solve_lands(q: Printed) -> Fraction:
    lead = "|".join(re.escape(story) for story, _ in LAUNCHES)
    _expect(
        q,
        rf"({lead}) Its height in meters, \\\(t\\\) seconds later, is given by the equation "
        r"below\.",
        r"After how many seconds does the [a-z]+ reach height zero\?",
    )
    _, side = mathread.read_equation(q.stem[1]["tex"])
    (found,) = [t for t in CANDIDATES if t > 0 and c.value(side, t=t) == 0]
    return found


def _solve_root_form(q: Printed) -> Fraction:
    printed = re.fullmatch(
        r"The solutions to this equation are \\\(\\frac\{(-?\d+) \\pm \\sqrt\{k\}\}\{2\}\\\), "
        r"where \\\(k\\\) is a constant\.",
        q.stem[1]["text"],
    )
    a, b, constant = _fit(q.stem[0]["tex"])
    if a != 1 or int(printed[1]) != -b:
        raise ValueError("the printed form does not fit the equation")
    _expect(q, r".+", re.escape(ROOT))
    return b * b - 4 * constant


def _solve_one(q: Printed) -> Fraction:
    """k is tried among the candidates. A quadratic needs the discriminant to be zero; where k
    leaves a linear equation, that has one solution too, unless the question rules k = 0 out."""
    _expect(q, rf"{re.escape(CONSTANT)}|{re.escape(NONZERO)}", r".+")
    tex = q.stem[0]["tex"]
    nonzero = q.stem[1]["text"] == NONZERO

    def one(k: Fraction) -> bool:
        if nonzero and k == 0:
            return False
        a, b, constant = _fit(tex, k=k)
        return b != 0 if a == 0 else b * b == 4 * a * constant

    found = [k for k in CANDIDATES if one(k)]
    line = q.stem[-1]["text"]
    if line == ONE_POSITIVE:
        found = [k for k in found if k > 0]
    elif line != ONE:
        raise ValueError(f"unknown question: {line}")
    (k,) = found
    return k


def _solve_none(q: Printed) -> list[str]:
    _expect(q, re.escape(r"In this equation, \(k\) is a constant."), re.escape(NONE))
    tex = q.stem[0]["tex"]
    values = [Fraction(n, 2) for n in range(-200, 201)]
    empty = {k: _discriminant(tex, k=k) < 0 for k in values}
    return [
        ident
        for ident, content in q.options
        if all(c.holds(formulas(content)[0], k=k) == empty[k] for k in values)
    ]


def solve_words(q: Printed):
    line = q.stem[-1]["text"]
    if line == MODEL:
        return _solve_area_model(q)
    if line == VALUE:
        return _solve_printed(q, VALUE)
    if line == NONE:
        return _solve_none(q)
    if line in (ONE, ONE_POSITIVE):
        return _solve_one(q)
    if line == ROOT:
        return _solve_root_form(q)
    if line.startswith("What is its "):
        return _solve_side(q)
    if line.startswith("After how many seconds"):
        return _solve_lands(q)
    raise ValueError(f"unknown question: {line}")


TEMPLATES = [
    Template(
        "t1",
        1,
        ("easy", "medium", "hard"),
        draw_solve,
        solve_solve,
        est_seconds={"easy": 45, "medium": 70, "hard": 110},
        author=AUTHOR,
    ),
    Template(
        "t2",
        1,
        ("easy", "medium", "hard"),
        draw_words,
        solve_words,
        est_seconds={"easy": 55, "medium": 80, "hard": 100},
        author=AUTHOR,
    ),
]


# -- machine checks of the hand-written questions ------------------------------------


def _asked(q, line: str) -> None:
    if plain_text(q.stem[-1:]) != line:
        raise ValueError("another question than the one this check answers")


def _one(q, fits) -> str:
    (found,) = [ident for ident, content in q.options.items() if fits(content)]
    return found


def _equation_of(q) -> str:
    (tex,) = [block["tex"] for block in q.stem if block["type"] == "math-display"]
    return tex


def _sets(q) -> str:
    """s01 and s08: the set that is exactly the values that satisfy the printed equation."""
    _asked(q, SOLUTION_SET)
    roots = _roots(_equation_of(q))

    def listed(content) -> bool:
        if content[0]["type"] != "math-inline":
            return not roots and "no solution" in plain_text(content)
        inside = re.fullmatch(r"\\\{(.+)\\\}", formulas(content)[0])[1]
        return sorted(Fraction(part) for part in inside.split(", ")) == roots

    return _one(q, listed)


def _none_real(q) -> str:
    """s02: the one quadratic with a negative discriminant."""
    _asked(q, "Which of these equations has no real solution?")
    return _one(q, lambda content: _discriminant(formulas(content)[0]) < 0)


def _distinct_count(q) -> Fraction:
    _asked(q, "How many distinct solutions does this equation have?")
    return Fraction(len(_roots(_equation_of(q))))


def _other_solution(q) -> Fraction:
    """s04: k is tried until 3 satisfies the equation; then the other root is looked for."""
    _asked(q, "What is the other solution?")
    tex, given = re.findall(r"\\\((.+?)\\\)", q.stem[0]["text"])[0::2]
    known = Fraction(given.removeprefix("x = "))
    left, _ = mathread.read_equation(tex)
    (k,) = [k for k in range(-50, 51) if c.value(left, x=known, k=k) == 0]
    (other,) = [x for x in CANDIDATES if x != known and c.value(left, x=x, k=k) == 0]
    return other


def _only_root(q) -> Fraction:
    """s05: the single value that satisfies the printed equation."""
    _asked(q, r"What value of \(x\) satisfies this equation?")
    (found,) = _roots(_equation_of(q))
    return found


def _level_sum(q) -> Fraction:
    """s06: the description's points at the named height."""
    asked = r"What is the sum of all solutions to the equation \(f(x) = (\d+)\)?"
    found = re.fullmatch(
        re.escape(asked).replace(re.escape(r"(\d+)"), r"(\d+)"), plain_text(q.stem[-1:])
    )
    if not found:
        raise ValueError("another question than the one this check answers")
    (figure,) = [block for block in q.stem if block["type"] == "figure"]
    words = figure["long_description"].replace("−", "-")
    points = [(int(x), int(y)) for x, y in re.findall(r"\((-?\d+), (-?\d+)\)", words)]
    at = [x for x, y in points if y == int(found[1])]
    if len(at) != 2 or "parabola" not in words:
        raise ValueError("a parabola meets a level line twice at most, and both are needed")
    return Fraction(sum(at))


def _product_of_apart(q) -> Fraction:
    """s07: c is tried until the two roots are as far apart as the story says."""
    _asked(q, r"What is the value of \(c\)?")
    story = q.stem[0]["text"]
    tex = re.search(r"\\\((.+? = 0)\\\)", story)[1]
    apart = int(re.search(r"one solution is (\d+) greater than the other", story)[1])
    left, _ = mathread.read_equation(tex)
    fits = []
    for constant in range(-100, 101):
        roots = [x for x in CANDIDATES if c.value(left, x=x, c=constant) == 0]
        if len(roots) == 2 and roots[1] - roots[0] == apart:
            fits.append(constant)
    (constant,) = fits
    return Fraction(constant)


def _positive_root(q) -> Fraction:
    """s09 and s10."""
    _asked(q, POSITIVE)
    (found,) = [x for x in _roots(_equation_of(q)) if x > 0]
    return found


CHECKS = {
    "s01": _sets,
    "s02": _none_real,
    "s03": _distinct_count,
    "s04": _other_solution,
    "s05": _only_root,
    "s06": _level_sum,
    "s07": _product_of_apart,
    "s08": _sets,
    "s09": _positive_root,
    "s10": _positive_root,
}
