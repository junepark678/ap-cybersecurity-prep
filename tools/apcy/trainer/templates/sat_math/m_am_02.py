r"""Nonlinear equations in one variable.

``t1`` solves printed equations: a factored product, a square and equal bases (easy); a quadratic
by factoring, an absolute value, a rational equation in which both roots are solutions and the
number of solutions of a quadratic (medium); a radical and a rational equation in which a root
found by algebra may not be a solution (hard). ``t2`` writes and uses equations: an equation for an
area and a plain rational equation (easy); a side of a rectangle, the time a thrown object lands and
the width of a border of which the total area is given (medium); and a constant that leaves one
solution, or the constants that leave none (hard).

Why the hard forms are hard, each by the first reading that fails or the two ideas it joins:

* ``_radical``: squaring is the first move and gives two roots, of which one may not satisfy the
  equation; which one, if either, has to be tested.
* ``_excluded``: clearing the denominator gives two roots, of which one may make it zero.
* ``_one_solution``: nothing is to be solved for x; "exactly one solution" has to be read as a
  discriminant of zero, with the constant in a changing place.
* ``_no_solution``: the least or greatest value of one side, turned into all values of the constant,
  with the direction following the leading coefficient and the sign following the numbers.

``draw`` starts from the roots. The solvers go the other way: they try rationals in the printed
equation, so that a root that does not satisfy it cannot be counted, and count the solutions of a
quadratic by its discriminant.
"""

from __future__ import annotations

import re
from fractions import Fraction
from functools import cache, partial
from math import isqrt
from random import Random

from apcy.trainer import mathread, mathwrite
from apcy.trainer.template import (
    COUNT,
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
T2_VERSION = 2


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
# per status: how often the end terms are squares, a multiple of squares, or neither
SHAPES = {"none": (58, 35, 7), "one": (60, 40, 0), "two": (58, 35, 7)}


def _count(status: str, rng: Random) -> Draft:
    # The stem must not tell the status, so each status comes with square end terms, with a
    # multiple of them and, unless there is one solution, with neither.
    shape = rng.choices(("square", "multiple", "neither"), SHAPES[status])[0]
    times = rng.choice((2, 3, 5)) if shape == "multiple" else 1
    if shape == "neither":
        a, constant = rng.choice((1, 2, 3, 5)), rng.randint(2, 30)
        if isqrt(a * constant) ** 2 == a * constant:
            raise Reject("square end terms")
        b = c.nonzero(rng, -20, 20)
    else:
        first, last = rng.choice((1, 1, 2, 3)), rng.randint(1, 7)
        a, constant = first * first, last * last
        if status == "one":
            b = 2 * first * last * rng.choice((1, -1))
        else:
            # mostly even, since the middle term of a perfect square is even
            b = 2 * c.nonzero(rng, -10, 10) if rng.random() < 0.85 else c.nonzero(rng, -20, 20)
    if status == "two" and rng.random() < 0.06:
        constant = -constant
    a, b, constant = times * a, times * b, times * constant
    under = b * b - 4 * a * constant
    if (under > 0) != (status == "two") or (under == 0) != (status == "one"):
        raise Reject("another number of solutions")
    if abs(constant) > 80 or abs(b) > 45 or abs(under) > 150 * times * times:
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
            (
                -key,
                f"With every term on one side the x term is {mathwrite.term(-(r + s), 'x')}, and "
                "the solutions add to the opposite of that number.",
                "sign",
            ),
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
            (
                -key,
                f"The factor {mathwrite.shift('x', key)} moves {abs(key)} to the other side of "
                f"the equals sign, which gives x = {key}.",
                "sign",
            ),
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


def _over(left: str, right: str, p: int):
    bottom = mathwrite.shift("x", p)
    return _equation(rf"\frac{{{left}}}{{{bottom}}}", rf"\frac{{{right}}}{{{bottom}}}")


def _allowed(rng: Random) -> Draft:
    """(x^2 + ux) / (x - p) = (vx + m) / (x - p), where neither root is p. The sum of the roots is
    v - u, which the question does not print."""
    r, s = c.nonzero(rng, -9, 12), c.nonzero(rng, -9, 12)
    p, u = c.nonzero(rng, -9, 9), c.nonzero(rng, -9, 9)
    v, m = u + r + s, -r * s
    if r == s or p in (r, s, -u) or not v * p + m or not r + s:
        raise Reject("two solutions")
    key = r + s
    if not v or abs(v) > 15 or abs(m) > 60 or abs(key) in (abs(u), abs(v), abs(m), abs(p)):
        raise Reject("plain numbers")
    quadratic = _quadratic(1, -key, -m)
    slips = [
        (max(r, s), "Both roots are allowed here; add them.", "check"),
        (min(r, s), "Both roots are allowed here; add them.", "check"),
        (
            -key,
            f"With every term on the left the x term is {mathwrite.term(-key, 'x')}, and the "
            "solutions add to the opposite of that number.",
            "sign",
        ),
    ]
    return Draft(
        stem=[
            _over(_quadratic(1, u, 0), mathwrite.linear(v, m), p),
            paragraph(ALL_SUM),
        ],
        answer=c.typed(key, slips),
        explanation=[
            paragraph(
                f"For x other than {p} the numerators are equal. Move every term to the left:"
            ),
            math(rf"{quadratic} = 0", display=True),
            paragraph(
                f"The roots are {r} and {s}. Neither makes the denominator zero, so the sum of the "
                f"solutions is {key}."
            ),
        ],
        identity=f"allowed {r} {s} {p} {u}",
    )


def _excluded(rng: Random) -> Draft:
    """x^2 / (x - s) = (kx + m) / (x - s). The root s makes the denominator zero."""
    r, s = c.nonzero(rng, -9, 12), c.nonzero(rng, -9, 12)
    if r == s:
        raise Reject("the wanted number of solutions")
    k, m = r + s, -r * s
    if not k or abs(k) > 15 or abs(m) > 60 or abs(r) in (abs(k), abs(m), abs(s)):
        raise Reject("plain numbers")
    slips = [
        (r + s, f"x = {s} makes the denominator zero, so it is not a solution.", "check"),
        (s, f"x = {s} makes the denominator zero.", "check"),
        (
            -r,
            f"The factor {mathwrite.shift('x', r)} moves {abs(r)} to the other side of the equals "
            f"sign, which gives x = {r}.",
            "sign",
        ),
    ]
    return Draft(
        stem=[
            _over("x^{2}", mathwrite.linear(k, m), s),
            paragraph(ALL_SUM),
        ],
        answer=c.typed(r, slips),
        explanation=[
            paragraph(f"For x other than {s} the numerators are equal:"),
            math(rf"{_quadratic(1, -k, -m)} = 0", display=True),
            paragraph(
                f"The roots are {r} and {s}. x = {s} makes the denominator zero, so the sum of the "
                f"solutions is {r}."
            ),
        ],
        identity=f"excluded {r} {s}",
    )


def draw_solve(rng: Random, level: str) -> Draft:
    if level == "easy":
        return c.drawn((_factored, _square, _power), rng)
    if level == "medium":
        which = rng.randrange(4)
        if which == 3:
            status = c.in_turn(TURNS, "count", ("none", "one", "two"))
            return c.drawn((partial(_count, status),), rng)
        return c.drawn(((_factor_set, _absolute, _allowed)[which],), rng)
    if rng.random() < 0.5:
        both = c.in_turn(TURNS, "radical", (True, False))
        return c.drawn((partial(_radical, both),), rng)
    return c.drawn((_excluded,), rng)


# -- t2, easy ----------------------------------------------------------------------

# (the thing, the unit, the first side, the second side, the longest the second side may be)
RECTANGLES = (
    ("A rectangular garden", "meters", "width", "length", 60),
    ("A rectangular poster", "inches", "width", "height", 60),
    ("A rectangular rug", "feet", "width", "length", 24),
    ("A rectangular patio", "feet", "width", "length", 40),
)
MODEL = r"Which equation can be used to find \(x\)?"


def _area_model(rng: Random) -> Draft:
    """The second side is a multiple of the first and then shifted, or a shift and then a
    multiple: the sentence decides which, and the sign."""
    thing, unit, first, second, longest = rng.choice(RECTANGLES)
    d, x, k = rng.randint(2, 12), rng.randint(3, 15), rng.choice((2, 3))
    more, grouped = rng.random() < 0.5, rng.random() < 0.5
    if not more and (x <= d if grouped else k * x <= d):
        raise Reject("a positive side")
    signed = d if more else -d
    if (k * (x + signed) if grouped else k * x + signed) > longest:
        raise Reject("a side that can be")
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
    thing, unit, first, second, longest = rng.choice(RECTANGLES)
    d, x = rng.randint(2, 11), rng.randint(3, 14)
    if x + d > longest:
        raise Reject("a side that can be")
    area = x * (x + d)
    # Where half the difference is not whole, the first side has one near value only.
    asked = second if (area - d) % 2 else rng.choice((first, second))
    key = x if asked == first else x + d
    other = x + d if asked == first else x
    slips = [(other, f"This is the {second if asked == first else first}.", "asked")]
    if asked == second:
        turned = f"The signs in the factors are turned: the {first} is {x}, not {x + d}."
        slips.append((x + 2 * d, turned, "sign"))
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


# (how the object leaves, its name). Each leaves from 60 m or less.
LAUNCHES = (
    ("A toy rocket is launched upward from the top of a tower.", "the rocket"),
    ("A flare is fired upward from the top of a cliff above the sea.", "the flare"),
    ("A firework shell is shot upward from a rooftop and falls unexploded.", "the shell"),
    ("A stone is launched upward from the edge of a cliff.", "the stone"),
)


def _lands(rng: Random) -> Draft:
    story, thing = rng.choice(LAUNCHES)
    land, back = rng.randint(2, 8), rng.randint(1, 5)
    if back >= land or land * back > 12:
        raise Reject("an upward launch from no higher than 60 m")
    if (land, back) == (7, 1):
        raise Reject("the zeros 7 and -1")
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


# (the rectangle, what lies around it, its shorter side, its longer side, the border's width), in
# feet, each number as (low, high)
BORDERS = (
    ("A rectangular mural", "A painted border", (5, 10), (8, 18), (2, 4)),
    ("A rectangular flower bed", "A gravel border", (4, 12), (7, 20), (2, 5)),
    ("A rectangular patio", "A brick border", (8, 14), (10, 22), (2, 5)),
    ("A rectangular pool", "A tile border", (10, 16), (18, 30), (3, 7)),
)
WIDE = r"What is the width of the border, in feet?"


def _border(rng: Random) -> Draft:
    """A border of one width on all four sides. It lengthens each side at both ends."""
    thing, around, short, long, widths = rng.choice(BORDERS)
    w, length, x = rng.randint(*short), rng.randint(*long), rng.randint(*widths)
    if length - w < 2:
        raise Reject("a rectangle that is not nearly square")
    wide, tall = w + 2 * x, length + 2 * x
    total, inside = wide * tall, w * length
    # What one operation on two printed numbers gives must not be the key.
    pairs = ((w, length), (total, w), (total, length))
    if x in {w, length} or any(
        x in (abs(a - b), a + b, a * b, Fraction(max(a, b), min(a, b))) for a, b in pairs
    ):
        raise Reject("a width that can be told")
    corners = Fraction(total - inside, 2 * (w + length))
    slips = [
        (
            2 * x,
            "This adds the width once to each side. The border lies at both ends of a side, so "
            "each side grows by twice its width.",
        ),
        (wide, "This is a side of the whole rectangle, border and all.", "asked"),
        (
            corners,
            "This leaves out the four square corners of the border, which belong to its area.",
            "step",
        ),
    ]
    return Draft(
        stem=[
            paragraph(
                f"{thing} is {w} feet wide and {length} feet long. {around} of the same width "
                "runs along all four of its sides. The rectangle and the border together cover "
                f"{total} square feet."
            ),
            paragraph(WIDE),
        ],
        answer=c.typed(x, slips),
        explanation=[
            paragraph(r"With a width of \(x\), each side grows by \(2x\):"),
            math(rf"\left({w} + 2x\right)\left({length} + 2x\right) = {total}", display=True),
            paragraph(
                f"The two brackets differ by {length - w}, and the two numbers that differ by "
                f"{length - w} and multiply to {total} are {wide} and {tall}."
            ),
            math(rf"{w} + 2x = {wide}, \quad x = {x}", display=True),
        ],
        identity=f"border {w} {length} {x}",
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


def _no_solution(lead: int, side: int, rng: Random) -> Draft:
    """x^2 + bx + m = k or -x^2 + bx + m = k. The left side has its least or greatest value
    ``side * size``: ``lead`` decides the direction of the answer and ``side`` its sign."""
    half, size = rng.randint(2, 9), rng.randint(1, 60)
    b = 2 * half * rng.choice((1, -1))
    if size >= half * half:
        raise Reject("a constant with the sign of the leading coefficient")
    edge = side * size
    constant = edge + lead * half * half
    if abs(constant) > 99:
        raise Reject("plain numbers")
    relation = "<" if lead == 1 else ">"
    left = mathwrite.polynomial({2: lead, 1: b, 0: constant})

    def option(sign: str, number: int, feedback: str, correct=False, trap=None) -> Option:
        return Option(c.shown(f"k {sign} {number}"), feedback, correct, trap)

    turned = "The direction is the wrong way round: test a large and a small k."
    signed = (
        "The sign of the number is turned: find the value of the left side at its turning point."
    )
    rows = []
    for sign in (">", "<"):
        for number in (size, -size):
            right = (sign, number) == (relation, edge)
            notes = []
            if sign != relation:
                notes.append(turned)
            if number != edge:
                notes.append(signed)
            rows.append(
                option(
                    sign,
                    number,
                    "The left side never takes these values." if right else " ".join(notes),
                    right,
                    None if right else "sign",
                )
            )
    turn = -b // (2 * lead)
    extreme, beyond = ("least", "below") if lead == 1 else ("greatest", "above")
    return Draft(
        stem=[
            _equation(left, "k"),
            paragraph(r"In this equation, \(k\) is a constant."),
            paragraph(NONE),
        ],
        answer=Choices(tuple(rows)),
        explanation=[
            paragraph(f"The left side has its {extreme} value at x = {turn}, where it is {edge}."),
            paragraph(rf"No real x gives a value {beyond} that, so \(k {relation} {edge}\)."),
        ],
        identity=f"none {lead} {b} {constant}",
    )


# (the leading coefficient, the sign of the least or greatest value): the four answers
CELLS = ((1, 1), (1, -1), (-1, 1), (-1, -1))


T2 = {
    "easy": (_area_model, _simple_rational),
    "medium": (_side, _lands, _border),
}


@cache
def _starts(level: str) -> dict:
    """The states in which the build hands t2 its variants, each with the variant's number."""
    seeds = (f"{SKILL}/t2{level}/{T2_VERSION}/{n}" for n in range(1, COUNT + 1))
    return {Random(seed).getstate(): number for number, seed in enumerate(seeds, 1)}


def _first_stream(level: str, rng: Random) -> None:
    """The build seeds a variant with the template's version. Seed it as version 1 did, so that
    the forms that did not change since then print as they did."""
    if number := _starts(level).get(rng.getstate()):
        rng.seed(f"{SKILL}/t2{level}/1/{number}")


def draw_words(rng: Random, level: str) -> Draft:
    _first_stream(level, rng)
    if level != "hard":
        return c.drawn(T2[level], rng)
    if rng.random() < 0.5:
        return c.drawn((_one_solution,), rng)
    cell = c.in_turn(TURNS, "none", CELLS)
    return c.drawn((partial(_no_solution, *cell),), rng)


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


def _solve_border(q: Printed) -> Fraction:
    """The two outer sides differ as the inner ones do and have the printed area as their product,
    which gives them without any equation in the width."""
    things = "|".join(re.escape(row[0]) for row in BORDERS)
    borders = "|".join(re.escape(row[1]) for row in BORDERS)
    _expect(q, r".+", re.escape(WIDE))
    w, length, total = map(
        int,
        re.fullmatch(
            rf"(?:{things}) is (\d+) feet wide and (\d+) feet long\. (?:{borders}) of the same "
            r"width runs along all four of its sides\. The rectangle and the border together "
            r"cover (\d+) square feet\.",
            q.stem[0]["text"],
        ).groups(),
    )
    apart = length - w
    under = apart * apart + 4 * total
    if isqrt(under) ** 2 != under or total <= w * length:
        raise ValueError("no border of a whole area")
    shorter = Fraction(isqrt(under) - apart, 2)
    return (shorter - w) / 2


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
    if line == WIDE:
        return _solve_border(q)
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
        T2_VERSION,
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


def _solved_for(q) -> str:
    """s11: the option whose value for v makes the printed formula true. The other letters are
    chosen so that v is whole."""
    _asked(q, r"Which equation gives \(v\) in terms of \(E\), \(m\) and \(u\)?")
    left, right = mathread.read_equation(_equation_of(q))
    # (m, u, v) with E worked out from the formula itself
    cases = [
        (m, u, v, c.value(right, m=Fraction(m), u=Fraction(u), v=Fraction(v)))
        for m, u, v in ((2, 3, 5), (4, 6, 10), (8, 5, 13), (2, 15, 17))
    ]

    def gives(content) -> bool:
        name, expression = mathread.read_equation(formulas(content)[0])
        if tuple(name.variables) != ("v",) or tuple(left.variables) != ("E",):
            raise ValueError("another letter is solved for")
        try:
            return all(
                c.value(expression, E=e, m=Fraction(m), u=Fraction(u)) == v for m, u, v, e in cases
            )
        except mathread.ReadError:  # a root that is not exact is not the whole v
            return False

    return _one(q, gives)


_HALVES = [Fraction(n, 2) for n in range(-200, 201)]


def _solutions(tex: str, candidates=_HALVES) -> list[Fraction]:
    left, right = mathread.read_equation(tex)
    return [x for x in candidates if c.value(left, x=x) == c.value(right, x=x)]


def _words(q) -> str:
    (figure,) = [block for block in q.stem if block["type"] == "figure"]
    return figure["long_description"].replace("\u2212", "-")


def _coefficients(function) -> tuple[Fraction, Fraction, Fraction]:
    """a, b and c of a quadratic, from three of its values."""
    low, mid, high = (function(Fraction(x)) for x in (-1, 0, 1))
    return (high + low) / 2 - mid, (high - low) / 2, mid


def _drawn(q) -> tuple[Fraction, Fraction, Fraction]:
    """The parabola through the points the description names."""
    points = c.drawn_points(q)
    (a, p), (b, r), (d, s) = points[:3]

    def through(x: Fraction) -> Fraction:
        return (
            p * (x - b) * (x - d) / ((a - b) * (a - d))
            + r * (x - a) * (x - d) / ((b - a) * (b - d))
            + s * (x - a) * (x - b) / ((d - a) * (d - b))
        )

    if any(through(x) != y for x, y in points):
        raise ValueError("the points named are not on one parabola")
    return _coefficients(through)


def _positive_of_two(q) -> Fraction:
    """s12: every half is tried in the printed equation."""
    (asked,) = c.page(q, r"What is the positive solution to the equation \\\((.+?)\\\)\?")
    return c.only({x for x in _solutions(asked[1]) if x > 0})


def _inverted_root(q) -> str:
    """s13: each rule for x must give back the squares the printed equation starts from."""
    (asked,) = c.page(
        q, r"Which equation gives \\\(x\\\) in terms of \\\(y\\\), if \\\(y = (.+?)\\\)\?"
    )
    rise = int(re.fullmatch(r"\\sqrt\{x\} \+ (\d+)", asked[1])[1])

    def gives_back(content) -> bool:
        expression = mathread.read_expr(formulas(content)[0].removeprefix("x = "))
        return all(c.value(expression, y=Fraction(root + rise)) == root**2 for root in range(8))

    return _one(q, gives_back)


def _side_under_root(q) -> Fraction:
    """s14: every square number is tried as the x under the root."""
    (given, _) = c.page(
        q,
        r"The perimeter of the square is (\d+) centimeters\.",
        r"What is the value of \\\(x\\\)\?",
    )
    if "labeled √x" not in _words(q):
        raise ValueError("another figure than the one this check reads")
    return c.only({Fraction(n * n) for n in range(1, 1000) if 4 * n == int(given[1])})


def _level_count(q) -> str:
    """s15: the discriminant of the drawn parabola less the printed height."""
    (asked,) = c.page(q, r"How many solutions does the equation \\\(f\(x\) = (-?\d+)\\\) have\?")
    a, b, k = _drawn(q)
    under = b * b - 4 * a * (k - int(asked[1]))
    count = "Zero" if under < 0 else "Two" if under else "One"
    return _one(q, lambda content: plain_text(content) == count)


def _equal_columns(q) -> str:
    """s16: the rows in which the two columns hold the same number."""
    c.page(
        q,
        r"The table gives values of \\\(x\^\{2\}\\\) and of \\\(x \+ 6\\\)\.",
        r"Which values of \\\(x\\\) in the table are solutions to \\\(x\^\{2\} = x \+ 6\\\)\?",
    )
    rows = [[int(cell) for cell in row] for row in c.cells(q)]
    if any(square != x * x or other != x + 6 for x, square, other in rows):
        raise ValueError("the table is wrong")
    found = [x for x, square, other in rows if square == other]

    def names(content) -> bool:
        words = plain_text(content)
        numbers = sorted(int(n) for n in re.findall(r"-?\d+", words))
        return numbers == sorted(found) and "only" not in words

    return _one(q, names)


def _negative_power(q) -> Fraction:
    """s17: the rule is worked out from the table, then exponents are tried in turn."""
    (_, asked) = c.page(
        q,
        r"The table gives some values of the exponential function \\\(g\\\)\.",
        r"For what value of \\\(x\\\) is \\\(g\(x\) = \\frac\{(\d+)\}\{(\d+)\}\\\)\?",
    )
    rows = sorted((int(x), Fraction(int(y))) for x, y in c.cells(q))
    if [x for x, _ in rows] != list(range(len(rows))):
        raise ValueError("the table does not start at 0 and go by 1")
    start, base = rows[0][1], rows[1][1] / rows[0][1]
    if any(y != start * base**x for x, y in rows):
        raise ValueError("the values are not exponential")
    target = Fraction(int(asked[1]), int(asked[2]))
    return c.only({Fraction(x) for x in range(-30, 31) if start * base**x == target})


def _square_form(q) -> Fraction:
    """s18: h and k from the parabola through the described points."""
    c.page(
        q,
        r"The equation \\\(f\(x\) = 0\\\) has the same solutions as \\\(\(x - h\)\^\{2\} = k\\\), "
        r"where \\\(h\\\) and \\\(k\\\) are constants\.",
        r"What is the value of \\\(h \+ k\\\)\?",
    )
    a, b, constant = _drawn(q)
    h = -b / (2 * a)
    return h + h * h - constant / a


def _surd_root(q) -> str:
    """s19: each option is put into the printed equation in floating point."""
    (asked,) = c.page(q, r"Which of these is a solution to \\\((.+?) = 0\\\)\?")
    expression = mathread.read_expr(asked[1])
    a, b, k = _coefficients(lambda x: c.value(expression, x=x))

    def solves(content) -> bool:
        whole, under = re.fullmatch(r"(-?\d+) \+ \\sqrt\{(\d+)\}", formulas(content)[0]).groups()
        x = int(whole) + int(under) ** 0.5
        return abs(float(a) * x * x + float(b) * x + float(k)) < 1e-9

    return _one(q, solves)


def _both_roots_product(q) -> Fraction:
    """s20: both roots are found by trial and multiplied."""
    (asked,) = c.page(q, r"What is the product of the solutions to the equation \\\((.+?)\\\)\?")
    quarters = [Fraction(n, 4) for n in range(-200, 201)]
    one, two = _solutions(asked[1], quarters)
    return one * two


def _pendulum_length(q) -> str:
    """s21: a length and a g are chosen, the time worked out, and each rule must give them
    back."""
    c.page(
        q,
        r"The time \\\(T\\\) of one swing of a pendulum of length \\\(L\\\) is given by "
        r"\\\(T = 2\\pi\\sqrt\{\\frac\{L\}\{g\}\}\\\), where \\\(g\\\) is a positive constant\.",
        r"Which equation gives \\\(L\\\) in terms of \\\(T\\\) and \\\(g\\\)\?",
    )
    pi = 3.141592653589793
    trials = [(length, g, 2 * pi * (length / g) ** 0.5) for length, g in ((2, 5), (7, 3))]

    def gives_back(content) -> bool:
        above, below = re.fullmatch(r"L = \\frac\{(.+)\}\{(.+)\}", formulas(content)[0]).groups()

        def product(text: str, g: float, time: float) -> float:
            values = {r"\pi^{2}": pi**2, r"\pi": pi, "T^{2}": time**2, "g": g}
            total = 1.0
            for part in re.findall(r"\\pi\^\{2\}|\\pi|T\^\{2\}|g|\d", text):
                total *= values.get(part) or float(part)
            return total

        return all(
            abs(product(above, g, time) / product(below, g, time) - length) < 1e-9
            for length, g, time in trials
        )

    return _one(q, gives_back)


def _two_roots(q) -> Fraction:
    """s22: the radicands are compared at every sixth."""
    (asked,) = c.page(
        q,
        r"What value of \\\(x\\\) satisfies the equation \\\(\\sqrt\{(.+?)\} = "
        r"\\sqrt\{(.+?)\}\\\)\?",
    )
    first, second = (mathread.read_expr(asked[i]) for i in (1, 2))
    sixths = [Fraction(n, 6) for n in range(-600, 601)]
    return c.only({x for x in sixths if c.value(first, x=x) == c.value(second, x=x) >= 0})


def _legs(q) -> Fraction:
    """s23: every whole leg is squared with the other against the hypotenuse."""
    c.page(q, r"What is the value of \\\(x\\\)\?")
    words = _words(q)
    more = int(re.search(r"bottom leg is labeled x \+ (\d+)", words)[1])
    long = int(re.search(r"slanted side is labeled (\d+)", words)[1])
    if (
        "upright leg is labeled x," not in words
        or "right angle is between the two legs" not in words
    ):
        raise ValueError("another figure than the one this check reads")
    return c.only({Fraction(x) for x in range(1, long) if x**2 + (x + more) ** 2 == long**2})


def _fourth_power(q) -> Fraction:
    """s24: the positive halves that satisfy the printed equation."""
    (asked,) = c.page(
        q, r"What is the sum of the positive solutions to the equation \\\((.+?)\\\)\?"
    )
    return Fraction(sum(x for x in _solutions(asked[1]) if x > 0))


def _product_given(q) -> Fraction:
    """s25: every whole k, with its two roots multiplied in floating point."""
    (given, _) = c.page(
        q,
        r"In the equation \\\(\(x - (\d+)\)\^\{2\} = k\\\), \\\(k\\\) is a positive constant\. "
        r"The product of the two solutions is (-?\d+)\.",
        r"What is the value of \\\(k\\\)\?",
    )
    h, product = int(given[1]), int(given[2])
    return c.only(
        {Fraction(k) for k in range(1, 200) if abs((h + k**0.5) * (h - k**0.5) - product) < 1e-9}
    )


def _sum_of_squares(q) -> Fraction:
    """s26: both roots by the formula, squared and added."""
    (asked, _) = c.page(
        q,
        r"The solutions to the equation \\\((.+?) = 0\\\) are \\\(r\\\) and \\\(s\\\)\.",
        r"What is the value of \\\(r\^\{2\} \+ s\^\{2\}\\\)\?",
    )
    expression = mathread.read_expr(asked[1])
    a, b, k = (float(n) for n in _coefficients(lambda x: c.value(expression, x=x)))
    under = (b * b - 4 * a * k) ** 0.5
    total = sum(((-b + sign * under) / (2 * a)) ** 2 for sign in (1, -1))
    return Fraction(total).limit_denominator(1000)


def _both_cases(q) -> Fraction:
    """s27: every half is tried in the absolute value equation."""
    (asked,) = c.page(
        q,
        r"What is the sum of all solutions to the equation "
        r"\\\(\\left\|(.+?)\\right\| = (.+?)\\\)\?",
    )
    inside, other = (mathread.read_expr(asked[i]) for i in (1, 2))
    return Fraction(sum(x for x in _HALVES if abs(c.value(inside, x=x)) == c.value(other, x=x)))


def _shared_work(q) -> Fraction:
    """s28: every time in halves against the part of the field cut in an hour."""
    c.page(
        q,
        r"Two mowers cut a field\. The table shows the time each takes alone and the time the "
        r"two take together\.",
        r"What is the value of \\\(x\\\)\?",
    )
    (table,) = [block for block in q.stem if block["type"] == "table"]
    first, second, both = (row[1][2:-2] for row in table["rows"])
    if first != "x":
        raise ValueError("another table")
    more = int(re.fullmatch(r"x \+ (\d+)", second)[1])
    halves = [x for x in _HALVES if x > 0]
    return c.only({x for x in halves if 1 / x + 1 / (x + more) == Fraction(1, int(both))})


def _two_negative(q) -> Fraction:
    """s29: every whole c whose two roots are different and below zero."""
    (given, _) = c.page(
        q,
        r"In the equation \\\(x\^\{2\} \+ (\d+)x \+ c = 0\\\), \\\(c\\\) is an integer\. The "
        r"equation has two different solutions, and both are negative\.",
        r"How many values can \\\(c\\\) have\?",
    )
    b = int(given[1])

    def fits(k: int) -> bool:
        under = b * b - 4 * k
        return under > 0 and (-b + under**0.5) / 2 < 0

    return Fraction(sum(fits(k) for k in range(-500, 501)))


def _power_exponent(q) -> Fraction:
    """s30: every whole x whose exponent gives the printed power."""
    (asked,) = c.page(
        q,
        r"What is the product of the solutions to the equation "
        r"\\\((\d+)\^\{(.+?)\} = (\d+)\\\)\?",
    )
    base, target = int(asked[1]), int(asked[3])
    exponent = mathread.read_expr(asked[2])
    (power,) = [n for n in range(40) if base**n == target]
    one, two = (x for x in range(-50, 51) if c.value(exponent, x=Fraction(x)) == power)
    return Fraction(one * two)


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
    "s11": _solved_for,
    "s12": _positive_of_two,
    "s13": _inverted_root,
    "s14": _side_under_root,
    "s15": _level_count,
    "s16": _equal_columns,
    "s17": _negative_power,
    "s18": _square_form,
    "s19": _surd_root,
    "s20": _both_roots_product,
    "s21": _pendulum_length,
    "s22": _two_roots,
    "s23": _legs,
    "s24": _fourth_power,
    "s25": _product_given,
    "s26": _sum_of_squares,
    "s27": _both_cases,
    "s28": _shared_work,
    "s29": _two_negative,
    "s30": _power_exponent,
}
