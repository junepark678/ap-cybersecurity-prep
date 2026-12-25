r"""Linear equations in one variable.

``t1`` solves: a two-step equation, an expression built on one, or the model of a fee (easy);
brackets, fractions, a repeated bracket, two pieces in words, a constant tied to the solution of
another equation, or three integers (medium); the constants that give a solution of one sign, or a
late start (hard).
``t2`` is about constants and the number of solutions: a constant from the solution and plain
counting (easy), counting after brackets and one constant (medium), and a constant that shows only
after collecting terms, or a pair of constants (hard).

Why the hard forms are hard, each by the first reading that fails or the two ideas it joins:

* ``_sign_of_solution``: nothing can be solved for a number. x is found in terms of the letter,
  and "positive" or "negative" then has to be turned into a bound on the letter.
* ``_catch_up``: "both travel for the same time" fails, and the head start is in minutes while the
  speeds are per hour. The delay, the unit and the closing speed are joined.
* ``_collect_first``: matching k with the x term on the right fails; k is matched only after the
  x terms of one side are collected, and then the constants decide which case it is.
* ``_two_constants``: "a is the number before the bracket" fails, and a second condition on b
  has to be met at the same time.

``draw`` starts from the solution or from the status. The solvers read the print: every side is
evaluated at chosen points to get the linear equation back, the status comes from its two
coefficients, and word problems are settled by trying whole numbers.
"""

from __future__ import annotations

import re
from fractions import Fraction
from functools import partial
from math import ceil, floor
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
)
from apcy.trainer.templates.sat_math import _common as c

SKILL = "sat-m-a-01"
AUTHOR = "sonnet-5.6"  # of the templates; a blind solver is another line

SOLVE = r"What value of \(x\) satisfies this equation?"


def _bracket(p: int, var: str = "x") -> str:
    return rf"\left({mathwrite.linear(1, p, var)}\right)"


# -- t1, easy ----------------------------------------------------------------------


def _two_step(rng: Random) -> Draft:
    a, x, b = rng.randint(2, 9), c.nonzero(rng, -9, 12), c.nonzero(rng, -15, 15)
    right = a * x + b
    if not right or abs(right) > 90 or x == b:
        raise Reject("plain numbers")
    return Draft(
        stem=[c.equation(mathwrite.linear(a, b), str(right)), paragraph(SOLVE)],
        answer=c.typed(
            x,
            [
                (
                    Fraction(right + b, a),
                    "The constant changed sides without changing its sign.",
                    "lost-sign",
                ),
                (right - b, f"This is {a}x. Divide by {a}.", "other-quantity"),
                (
                    Fraction(right, a) - b,
                    f"Only the right side was divided by {a} before the constant was moved.",
                    "partial-step",
                ),
            ],
        ),
        explanation=[
            math(f"{a}x = {right} - {c.paren(b)} = {right - b}", display=True),
            math(f"x = {x}", display=True),
        ],
    )


def _built(rng: Random) -> Draft:
    """An expression that follows from the equation without solving it."""
    a, b, right = rng.randint(2, 7), c.nonzero(rng, -12, 12), c.nonzero(rng, -30, 40)
    x = Fraction(right - b, a)
    if not x or right == b:
        raise Reject("a solution that is not zero")
    if rng.random() < 0.5:
        k = rng.choice((2, 3, 4))
        asked, key = mathwrite.linear(k * a, k * b), k * right
        slips = [
            (x, "This is x. The question asks for the value of the expression.", "other-quantity"),
            (right, f"The expression is {k} times the left side, so multiply by {k}."),
            (
                k * (right - b) + b,
                f"Only the x term was multiplied by {k}, not the constant.",
                "partial-step",
            ),
        ]
        why = [
            paragraph(f"The expression is {k} times the left side of the equation:"),
            math(rf"{asked} = {k}\left({mathwrite.linear(a, b)}\right) = {key}", display=True),
        ]
    else:
        d = c.nonzero(rng, -12, 12)
        if d == b or abs(right - b + d) > 90:
            raise Reject("another constant")
        asked, key = mathwrite.linear(a, d), right - b + d
        slips = [
            (x, "This is x. The question asks for the value of the expression.", "other-quantity"),
            (right - b, f"This is {a}x alone. The expression has a constant too."),
            (
                right + d,
                "The first constant was not taken away before the new one was added.",
                "lost-sign",
            ),
        ]
        why = [
            paragraph(f"The equation gives {a}x without finding x:"),
            math(f"{a}x = {right - b}", display=True),
            math(f"{asked} = {right - b} + {c.paren(d)} = {key}", display=True),
        ]
    return Draft(
        stem=[
            c.equation(mathwrite.linear(a, b), str(right)),
            paragraph(rf"If this equation is true, what is the value of \({asked}\)?"),
        ],
        answer=c.typed(key, slips),
        explanation=why,
    )


# (who charges, the fixed charge, the rate, what is counted, the letter, the range of the fixed
# charge, the range of the repeating one). Either number may be the larger.
FEES = (
    ("A plumber", "a visit fee", "for each hour of work", "hours of work", "h", (25, 95), (30, 90)),
    ("A music school", "a joining fee", "for each month", "months", "m", (10, 60), (15, 50)),
    ("A dog trainer", "a booking fee", "for each session", "sessions", "n", (10, 60), (25, 55)),
    ("A print shop", "a setup fee", "for each poster", "posters", "p", (5, 30), (3, 25)),
    (
        "A locksmith",
        "a call fee",
        "for each lock changed",
        "locks changed",
        "c",
        (25, 80),
        (20, 60),
    ),
)
# (who charges, the rate, what is counted, the letter, the ranges of the coupon and the rate)
COUPONS = (
    ("A photo lab", "for each print", "prints", "p", (3, 20), (2, 18)),
    ("A dry cleaner", "for each jacket", "jackets", "j", (4, 15), (5, 16)),
    ("A bowling alley", "for each game", "games", "g", (3, 12), (4, 11)),
    ("A ferry", "for each car", "cars", "c", (5, 30), (12, 28)),
)


def _fee_model(rng: Random) -> Draft:
    taken_off = rng.random() < 0.5
    if taken_off:
        who, rate, counted, v, off, repeated = rng.choice(COUPONS)
        flat = off
    else:
        who, fee, rate, counted, v, flat, repeated = rng.choice(FEES)
    fixed, each, n = rng.randint(*flat), rng.randint(*repeated), rng.randint(3, 12)
    sign = -1 if taken_off else 1
    total = sign * fixed + each * n
    if each == fixed or total <= 0 or total <= fixed:
        raise Reject("two different amounts and a total above the single one")
    # The key, then the three others: the same numbers exchanged, turned, or both.
    others = [(fixed, sign * each), (each, -sign * fixed), (fixed, -sign * each)]
    solutions = [Fraction(n)] + [Fraction(total - b, a) for a, b in others]
    if len(set(solutions)) < len(solutions):
        raise Reject("two of the equations have the same solution")

    def linear(coefficient: int, constant: int) -> str:
        return f"{mathwrite.linear(coefficient, constant, v)} = {total}"

    once = (
        f"A coupon lowers what is paid, so ${fixed} is taken off, not added."
        if taken_off
        else "The fee is part of what the customer paid, so it is added, not taken off."
    )
    moved = (
        f"Here ${fixed} is the amount that repeats. It is "
        f"{'taken off' if taken_off else 'charged'} only once."
    )
    options = [
        Option(
            c.shown(linear(each, sign * fixed)),
            "The charge that repeats multiplies the variable, and the other amount stands alone.",
            True,
        ),
        Option(c.shown(linear(others[0][0], others[0][1])), moved),
        Option(c.shown(linear(*others[1])), once, trap="lost-sign"),
        Option(
            c.shown(linear(*others[2])),
            f"{moved} {'The coupon is' if taken_off else 'The fee is'} also given the wrong sign.",
            trap="lost-sign",
        ),
    ]
    if taken_off:
        story = (
            f"{who} charges ${each} {rate}. One customer used a coupon for ${fixed} off and paid "
            f"${total} in all."
        )
        working = f"Each of the {counted} costs ${each}, and ${fixed} comes off once:"
    else:
        story = (
            f"{who} charges {fee} of ${fixed} plus ${each} {rate}. One customer paid ${total} "
            "in all."
        )
        working = f"The repeating charge is ${each}, and ${fixed} is paid once:"
    return Draft(
        stem=[
            paragraph(story),
            paragraph(rf"Let \({v}\) be the number of {counted}."),
            paragraph("Which equation represents this situation?"),
        ],
        answer=Choices(tuple(options)),
        explanation=[
            paragraph(working),
            math(linear(each, sign * fixed), display=True),
        ],
        identity=f"fee {fixed} {each} {total} {v} {taken_off}",
    )


# -- t1, medium --------------------------------------------------------------------


def _brackets(rng: Random) -> Draft:
    a, x, p = rng.randint(2, 6), c.nonzero(rng, -9, 9), c.nonzero(rng, -9, 9)
    m = c.nonzero(rng, -5, 9)
    d = a * (x + p) - m * x
    if abs(m) == a or not d or abs(d) > 60:
        raise Reject("x on both sides")
    n = a - m
    moved = d - a * p
    scaled = mathwrite.linear(a, a * p)
    steps = [
        paragraph("Multiply out the bracket, then gather x on one side and numbers on the other:"),
        math(f"{scaled} = {mathwrite.linear(m, d)}", display=True),
        math(f"{mathwrite.term(n, 'x')} = {moved}", display=True),
    ]
    if n != 1:
        steps.append(math(f"x = {x}", display=True))
    return Draft(
        stem=[
            c.equation(mathwrite.term(a, mathwrite.linear(1, p)), mathwrite.linear(m, d)),
            paragraph(SOLVE),
        ],
        answer=c.typed(
            x,
            [
                (
                    Fraction(d - p, n),
                    f"Only x was multiplied by {a}. The number in the bracket is too.",
                    "partial-step",
                ),
                (
                    Fraction(d + a * p, n),
                    "A number moved across the equals sign and kept its sign.",
                    "lost-sign",
                ),
                (
                    Fraction(moved, a + m),
                    "The x term moved across and kept its sign.",
                    "lost-sign",
                ),
            ],
        ),
        explanation=steps,
    )


def _fraction_pair(rng: Random) -> Draft:
    m, n = rng.sample((2, 3, 4, 5, 6), 2)
    x, t = c.nonzero(rng, -12, 20), c.nonzero(rng, -6, 6)
    p, q = m * t - x, n * t - x
    if not p or not q or max(abs(p), abs(q)) > 15:
        raise Reject("plain numerators")

    def over(constant: int, below: int) -> str:
        return rf"\frac{{{mathwrite.linear(1, constant)}}}{{{below}}}"

    moved = m * q - n * p
    steps = [
        paragraph(rf"Multiply both sides by \({m * n}\), which clears both denominators:"),
        math(f"{n}{_bracket(p)} = {m}{_bracket(q)}", display=True),
        math(f"{mathwrite.term(n - m, 'x')} = {moved}", display=True),
    ]
    if n - m != 1:
        steps.append(math(f"x = {x}", display=True))
    return Draft(
        stem=[c.equation(over(p, m), over(q, n)), paragraph(SOLVE)],
        answer=c.typed(
            x,
            [
                (
                    Fraction(n * q - m * p, m - n),
                    "Each numerator was multiplied by its own denominator, not the other one.",
                    "partial-step",
                ),
                (
                    Fraction(q - p, n - m),
                    "Only x in each numerator was multiplied, not the number beside it.",
                    "partial-step",
                ),
                (
                    -x,
                    "The x terms were subtracted one way round and the numbers the other way.",
                    "lost-sign",
                ),
            ],
        ),
        explanation=steps,
    )


def _repeated_bracket(rng: Random) -> Draft:
    """a(x - p) with b(x - p): the bracket itself is asked."""
    p, t = c.nonzero(rng, -9, 9), c.nonzero(rng, -12, 12)
    a, b = rng.randint(2, 9), rng.randint(2, 9)
    sign = rng.choice((1, -1))
    n = a + sign * b
    if n < 2 or a == b or not t - p or abs(n * t) > 90:
        raise Reject("two bracket terms that combine")
    bracket = _bracket(-p)
    joined = f"{a}{bracket} {'+' if sign > 0 else '-'} {b}{bracket}"
    asked = mathwrite.linear(1, -p)
    return Draft(
        stem=[
            c.equation(joined, str(n * t)),
            paragraph(rf"What is the value of \({asked}\)?"),
        ],
        answer=c.typed(
            t,
            [
                (t + p, "This is x. The question asks for the bracket.", "other-quantity"),
                (
                    Fraction(n * t, a - sign * b),
                    f"The two bracket terms were {'subtracted' if sign > 0 else 'added'}, "
                    "against the sign between them.",
                    "lost-sign",
                ),
                (
                    Fraction(n * t, a),
                    "Only the first bracket term was counted.",
                    "partial-step",
                ),
            ],
        ),
        explanation=[
            paragraph("Treat the bracket as one unknown and combine the two terms:"),
            math(f"{n}{bracket} = {n * t}", display=True),
            math(f"{asked} = {t}", display=True),
        ],
    )


# (the opening sentence with the total in it, the unit)
PIECES = (
    ("A ribbon {total} inches long is cut into two pieces.", "inches", 140),
    ("A board {total} feet long is sawed into two pieces.", "feet", 24),
    ("A hose {total} meters long is cut into two pieces.", "meters", 60),
    ("A rope {total} yards long is cut into two pieces.", "yards", 140),
)


def _pieces(rng: Random) -> Draft:
    opening, unit, longest = rng.choice(PIECES)
    k, short, extra = rng.randint(2, 4), rng.randint(3, 24), rng.randint(2, 15)
    long = k * short + extra
    if short + long > longest:
        raise Reject("a length such a thing has")
    total = short + long
    longer = rng.random() < 0.5
    key, other = (long, short) if longer else (short, long)
    slips = [
        (
            other,
            f"This is the {'shorter' if longer else 'longer'} piece.",
            "other-quantity",
        )
    ]
    once = Fraction(total - extra, 2)
    turned = Fraction(total + extra, k + 1)
    bare = Fraction(total, k + 1)
    slips += [
        (
            once + extra if longer else once,
            f"The longer piece was taken as {extra} more than the shorter, so {k} was never used.",
            "partial-step",
        ),
        (
            k * turned - extra if longer else turned,
            "The extra length went the wrong way: the longer piece has more, not less.",
            "lost-sign",
        ),
        (
            k * bare + extra if longer else bare,
            "The extra length was left out of the sum of the two pieces.",
            "partial-step",
        ),
    ]
    return Draft(
        stem=[
            paragraph(
                f"{opening.format(total=total)} The longer piece is {extra} {unit} more than "
                f"{'twice' if k == 2 else f'{k} times'} as long as the shorter piece."
            ),
            paragraph(f"How long is the {'longer' if longer else 'shorter'} piece?"),
        ],
        answer=c.typed(key, slips),
        explanation=[
            paragraph(rf"With \(s\) for the shorter piece, the longer is \({k}s + {extra}\):"),
            math(f"s + {k}s + {extra} = {total}", display=True),
            math(f"s = {short}", display=True),
            *([paragraph(f"So the longer piece is {total} - {short} = {long}.")] if longer else []),
        ],
        identity=f"pieces {total} {k} {extra} {longer}",
    )


# -- t1, hard ----------------------------------------------------------------------


def _shared(rng: Random) -> Draft:
    """The second solution stands a given distance from the first."""
    m, p, n = rng.randint(2, 7), c.nonzero(rng, -8, 9), c.nonzero(rng, -12, 12)
    more = rng.random() < 0.5
    h = rng.randint(2, 6)
    other = p + h if more else p - h
    mirrored = p - h if more else p + h
    k, b = rng.randint(2, 9), c.nonzero(rng, -12, 12)
    right = k * other + b
    if not other or not mirrored or abs(right) > 99 or abs(m * p + n) > 90:
        raise Reject("two usable solutions")
    relation = "more" if more else "less"
    return Draft(
        stem=[
            c.equation(mathwrite.linear(m, n), str(m * p + n)),
            c.equation(f"kx {'-' if b < 0 else '+'} {abs(b)}", str(right)),
            paragraph(
                rf"In the second equation, \(k\) is a constant. Its solution is {h} {relation} "
                "than the solution to the first equation."
            ),
            paragraph(r"What is the value of \(k\)?"),
        ],
        answer=c.typed(
            k,
            [
                (
                    Fraction(right - b, p),
                    "This uses the solution of the first equation itself.",
                    "other-quantity",
                ),
                (
                    Fraction(right - b, mirrored),
                    f"The solution was taken as {h} {'less' if more else 'more'}, the other way.",
                    "lost-sign",
                ),
                (
                    Fraction(right + b, other),
                    "The constant changed sides without changing its sign.",
                    "lost-sign",
                ),
            ],
        ),
        explanation=[
            paragraph(
                rf"The first equation gives \(x = {p}\), so the second has the solution "
                rf"\(x = {other}\). Put it in:"
            ),
            math(f"{mathwrite.term(other, 'k')} = {right - b}", display=True),
            math(f"k = {k}", display=True),
        ],
    )


def _integers(rng: Random) -> Draft:
    step = rng.choice((1, 2))
    kind = "integers" if step == 1 else rng.choice(("even integers", "odd integers"))
    times = rng.randint(3, 6)
    n = rng.randint(4, 40)
    if step == 2 and n % 2 != (kind == "odd integers"):
        n += 1
    over = (times - 2) * n - 3 * step
    largest = rng.random() < 0.5
    key = n + (2 if largest else 1) * step
    place = 2 if largest else 1
    if over < 1 or over > 99:
        raise Reject("a smallest integer that is larger than the rest")
    swapped = 3 - step  # 2 for plain integers, 1 for even or odd ones
    by_swapped = Fraction(over + 3 * swapped, times - 2) + place * swapped
    turned = Fraction(3 * step - over, times - 2) + place * step
    return Draft(
        stem=[
            paragraph(
                f"Three consecutive {kind} are written from smallest to largest. When the "
                f"smallest is multiplied by {times}, the result is {over} more than the sum of the "
                "other two."
            ),
            paragraph(f"What is the {'largest' if largest else 'middle'} of the three integers?"),
        ],
        answer=c.typed(
            key,
            [
                (n, "This is the smallest of the three.", "other-quantity"),
                (
                    by_swapped,
                    f"Neighbors here differ by {step}, not by {swapped}.",
                    "partial-step",
                ),
                (
                    turned,
                    f"The {over} was put on the wrong side: the multiple of the smallest is the "
                    "larger amount.",
                    "lost-sign",
                ),
            ],
        ),
        explanation=[
            paragraph(
                rf"Call the smallest \(n\). The others are \(n + {step}\) and \(n + {2 * step}\):"
            ),
            math(f"{times}n = 2n + {3 * step} + {over}", display=True),
            math(f"n = {n}", display=True),
            paragraph(f"The {'largest' if largest else 'middle'} one is {key}."),
        ],
        identity=f"integers {kind} {times} {over} {largest}",
    )


# (the start, the slower traveler, its verb, its range, the faster traveler, its range, the unit of
# distance, the longest distance that is sensible)
CHASES = (
    ("a trailhead", "A hiker", "walks along a path", (2, 4), "a runner", (6, 9), "miles", 12),
    ("a dock", "A barge", "moves down a canal", (6, 12), "a motorboat", (18, 30), "kilometers", 30),
    (
        "a farm",
        "A tractor",
        "drives along a road",
        (12, 20),
        "a pickup truck",
        (35, 50),
        "miles",
        40,
    ),
    ("a depot", "A street sweeper", "drives a route", (8, 12), "a van", (24, 40), "kilometers", 30),
)
CHASE_QUESTIONS = {
    "far": "How far from the start, in {unit}, does the second one catch up with the first?",
    "soon": "How many minutes after the second one leaves does it catch up with the first?",
}


def _catch_up(rng: Random) -> Draft:
    start, slow, moves, slows, fast, fasts, unit, farthest = rng.choice(CHASES)
    s, f = rng.randint(*slows), rng.randint(*fasts)
    delay = rng.choice((10, 12, 15, 20, 24, 30, 36, 40, 45))
    head = Fraction(s * delay, 60)
    hours = head / (f - s)
    minutes, distance = 60 * hours, f * hours
    asked = rng.choice(("far", "soon"))
    key = distance if asked == "far" else minutes
    if (
        minutes.denominator != 1
        or distance.denominator not in (1, 2, 4, 5)
        or distance > farthest
        or distance < 1
    ):
        raise Reject("a catch-up that can be walked")
    together = head * f / (f + s)
    if asked == "far":
        slips = [
            (head, f"This is only the head start. The {slow[2:]} keeps moving while it is chased."),
            (
                together,
                "The speeds were added. Both go the same way, so the gap closes by the difference.",
                "lost-sign",
            ),
            (
                f * s * delay / Fraction(f - s),
                "The head start is in minutes; the speeds are per hour.",
            ),
            (
                minutes,
                f"This is the time in minutes. The question asks for the {unit}.",
                "other-quantity",
            ),
        ]
    else:
        slips = [
            (
                60 * head / f,
                f"This is the time to reach where the {slow[2:]} was. It has moved on since.",
                "partial-step",
            ),
            (
                60 * head / (f + s),
                "The speeds were added. Both go the same way, so the gap closes by the difference.",
                "lost-sign",
            ),
            (minutes + delay, "This counts from when the first one left.", "other-quantity"),
        ]
    return Draft(
        stem=[
            paragraph(
                f"{slow} leaves {start} and {moves} at a steady {s} {unit} per hour. "
                f"{fast[0].upper()}{fast[1:]} leaves the same {start[2:]} {delay} minutes "
                f"later and follows the same way at a steady {f} {unit} per hour."
            ),
            paragraph(CHASE_QUESTIONS[asked].format(unit=unit)),
        ],
        answer=c.typed(key, slips),
        explanation=[
            paragraph(
                rf"Let \(t\) be the hours since the second one left. The first has then been "
                rf"moving for \(t + \frac{{{delay}}}{{60}}\) hours, and both are at one place:"
            ),
            math(
                rf"{f}t = {s}\left(t + \frac{{{delay}}}{{60}}\right)",
                display=True,
            ),
            math(f"t = {mathwrite.number(hours)}", display=True),
            paragraph(
                rf"That is {mathwrite.number(minutes)} minutes, after "
                rf"\({mathwrite.number(distance)}\) {unit}."
            ),
        ],
        identity=f"chase {s} {f} {delay} {asked} {unit}",
    )


POSITIVE_FOR = (
    r"What is the greatest integer value of \(a\) for which the solution to this equation is "
    r"positive?"
)
NEGATIVE_FOR = (
    r"What is the least integer value of \(a\) for which the solution to this equation is "
    r"negative?"
)


def _sign_of_solution(rng: Random) -> Draft:
    """a(x + p) = mx + q has x = (q - ap)/(a - m). With a > m the sign of x is that of q - ap."""
    p, m, q = rng.randint(2, 9), rng.randint(2, 9), rng.randint(20, 150)
    bound = Fraction(q, p)
    if bound <= m + 2:
        raise Reject("several values of a on each side")
    line = rng.choice((POSITIVE_FOR, NEGATIVE_FOR))
    if line == POSITIVE_FOR:
        key = ceil(bound) - 1
        slips = [
            (
                key + 1,
                "For this value the solution is not positive: put it in and see.",
                "partial-step",
            ),
            (key - 1, "A greater integer still gives a positive solution.", "partial-step"),
            (m, "For this value the x terms cancel, so there is no solution.", "early-match"),
        ]
    else:
        key = floor(bound) + 1
        slips = [
            (
                key - 1,
                "For this value the solution is not negative: put it in and see.",
                "partial-step",
            ),
            (key + 1, "A smaller integer already gives a negative solution.", "partial-step"),
            (m, "For this value the x terms cancel, so there is no solution.", "early-match"),
        ]
    right = f"{mathwrite.term(m, 'x')} + {q}"
    top = rf"{q} - {p}a"
    return Draft(
        stem=[
            c.equation(rf"a{_bracket(p)}", right),
            paragraph(rf"In this equation, \(a\) is a constant greater than {m}."),
            paragraph(line),
        ],
        answer=c.typed(key, slips),
        explanation=[
            paragraph("Multiply out, gather x on one side and divide:"),
            math(rf"x = \frac{{{top}}}{{a - {m}}}", display=True),
            paragraph(
                rf"The denominator is positive, so x has the sign of \({top}\), which is positive "
                rf"for \(a < {mathwrite.number(bound)}\) and negative for "
                rf"\(a > {mathwrite.number(bound)}\)."
            ),
        ],
        identity=f"sign {p} {m} {q} {line == POSITIVE_FOR}",
    )


FAMILIES = {
    "easy": (_two_step, _built, _fee_model),
    "medium": (_brackets, _fraction_pair, _repeated_bracket, _pieces, _shared, _integers),
    "hard": (_sign_of_solution, _catch_up),
}


def draw_solve(rng: Random, level: str) -> Draft:
    return c.drawn(FAMILIES[level], rng)


# -- t2: constants and the number of solutions --------------------------------------

HOW_MANY = "How many solutions does this equation have?"
ASKED = {
    "none": r"If the equation has no solution, what is the value of \(k\)?",
    "many": r"If the equation has infinitely many solutions, what is the value of \(k\)?",
}


def _given_solution(rng: Random) -> Draft:
    s = c.nonzero(rng, -9, 9)
    k = c.nonzero(rng, -9, 9)
    if abs(s) == 1 or abs(k) == 1 or abs(s) == abs(k):
        raise Reject("numbers that stay apart")
    if rng.random() < 0.5:  # the constant multiplies x
        b = c.nonzero(rng, -20, 20)
        right = k * s + b
        if k < 0 or abs(right) > 99 or right == b:
            raise Reject("plain numbers")
        stem = c.equation(f"kx {'-' if b < 0 else '+'} {abs(b)}", str(right))
        slips = [
            (
                Fraction(right + b, s),
                "The constant changed sides without changing its sign.",
                "lost-sign",
            ),
            ((right - b) * s, f"k times {s} is {right - b}, so divide by {s}, not multiply."),
            (right - b, f"This is k times {s}. Divide by {s}.", "partial-step"),
        ]
        why = [math(f"{mathwrite.term(s, 'k')} = {right - b}", display=True)]
    else:  # the constant is added
        a, m = rng.randint(2, 9), c.nonzero(rng, -9, 9)
        d = a * s + k - m * s
        if a == m or not d or abs(d) > 60:
            raise Reject("x on both sides")
        stem = c.equation(f"{a}x + k", mathwrite.linear(m, d))
        slips = [
            (
                m * s + d + a * s,
                f"The {a * s} changed sides without changing its sign.",
                "lost-sign",
            ),
            (m * s + d, f"This is the right side. k is what {a * s} still needs to reach it."),
            (
                d - a * s,
                f"The {mathwrite.term(m, 'x')} on the right was left out.",
                "partial-step",
            ),
        ]
        why = [math(f"{a * s} + k = {m * s + d}", display=True)]
    return Draft(
        stem=[
            stem,
            paragraph(
                rf"In this equation, \(k\) is a constant and the solution is \(x = {s}\). "
                r"What is the value of \(k\)?"
            ),
        ],
        answer=c.typed(k, slips),
        explanation=[
            paragraph("A solution makes the equation true, so put it in for x:"),
            *why,
            math(f"k = {k}", display=True),
        ],
    )


VERDICT = {
    "none": "The x terms match and the numbers differ, so there is no solution.",
    "one": "The x terms differ, so there is exactly one solution.",
    "many": "Both sides are the same, so every value of x works.",
}


def _count_feedback(status: str) -> dict[str, str]:
    return {
        "none": {
            "none": "The x terms cancel and the two numbers differ, so nothing fits.",
            "one": "Exactly one value needs different amounts of x on the two sides.",
            "many": "The x terms match, but the numbers do not.",
        },
        "one": {
            "none": "The sides have different amounts of x, so they can be made equal.",
            "one": "The sides have different amounts of x, so one value makes them equal.",
            "many": "Only some value of x balances the sides, not every value.",
        },
        "many": {
            "none": "Both sides are the same, so every value of x works.",
            "one": "The x terms cancel completely, so no single value is picked out.",
            "many": "Both sides are the same expression.",
        },
    }[status]


def _plain_count(status: str, rng: Random) -> Draft:
    """px + b + qx against one x term and a number, in either order."""
    p, q, b = c.nonzero(rng, -7, 9), c.nonzero(rng, -7, 9), c.nonzero(rng, -12, 12)
    a = p + q
    if abs(a) < 2:
        raise Reject("a coefficient that shows")
    coefficient, number = a, b
    if status == "none":
        number = rng.choice((-b, b + c.nonzero(rng, -6, 6)))
    elif status == "one":
        coefficient = rng.choice((p, q, -a, a + rng.choice((-1, 1))))
        number = rng.choice((b, -b))
    if not coefficient or not number or (status == "none" and number == b):
        raise Reject("a right side with both terms")
    if status == "one" and coefficient == a:
        raise Reject("a different coefficient")
    left = f"{mathwrite.linear(p, b)} {'-' if q < 0 else '+'} {mathwrite.term(abs(q), 'x')}"
    if rng.random() < 0.5:
        right = mathwrite.linear(coefficient, number)
    else:
        right = (
            f"{number} {'-' if coefficient < 0 else '+'} {mathwrite.term(abs(coefficient), 'x')}"
        )
    return Draft(
        stem=[c.equation(left, right), paragraph(HOW_MANY)],
        answer=c.how_many(status, _count_feedback(status), "early-match"),
        explanation=[
            paragraph("Combine the x terms on the left, then compare the two sides:"),
            math(f"{mathwrite.linear(a, b)} = {right}", display=True),
            paragraph(VERDICT[status]),
        ],
    )


def _bracket_count(status: str, rng: Random) -> Draft:
    a, p, q = rng.randint(2, 7), c.nonzero(rng, -7, 7), c.nonzero(rng, -9, 9)
    m = rng.choice((1, 2, 3, -1, -2))
    total = a + m
    constant = a * p + q
    if total in (0, 1) or not constant:
        raise Reject("terms that combine")
    left = (
        f"{a}{_bracket(p)} {'-' if m < 0 else '+'} {mathwrite.term(abs(m), 'x')} "
        f"{'-' if q < 0 else '+'} {abs(q)}"
    )
    if status == "many":
        coefficient, number = total, constant
    elif status == "none":
        coefficient = total
        number = rng.choice((p + q, constant + c.nonzero(rng, -6, 6)))
    else:
        coefficient, number = rng.choice((a, a - m, -total)), rng.choice((constant, p + q))
    if not coefficient or not number or (status == "none" and number == constant):
        raise Reject("a right side with both terms")
    if status == "one" and coefficient == total:
        raise Reject("a different coefficient")
    reduced = mathwrite.linear(total, constant)
    return Draft(
        stem=[c.equation(left, mathwrite.linear(coefficient, number)), paragraph(HOW_MANY)],
        answer=c.how_many(status, _count_feedback(status), "early-match"),
        explanation=[
            paragraph("Multiply out the left side and combine like terms:"),
            math(f"{reduced} = {mathwrite.linear(coefficient, number)}", display=True),
            paragraph(VERDICT[status]),
        ],
    )


def _one_constant(asked: str, rng: Random) -> Draft:
    """One step before the match, so that k is not a number that stands in the question."""
    a, p = rng.randint(2, 7), c.nonzero(rng, -7, 7)
    extra = c.nonzero(rng, -9, 9)
    if abs(p) == 1 or abs(p) == a or abs(extra) == 1:
        raise Reject("numbers that stay apart")
    bracket = f"{a}{_bracket(p)}"
    sign = "-" if extra < 0 else "+"
    if asked == "many" and rng.random() < 0.5:  # the constant stands for the number
        key = a * p + extra
        left = f"{bracket} {sign} {abs(extra)}"
        right = f"{a}x + k"
        slips = [
            (
                p + extra,
                f"The {a} multiplies the number in the bracket too.",
                "partial-step",
            ),
            (a * p, f"The {extra} on the left was dropped.", "partial-step"),
            (
                a * p - extra,
                f"The {abs(extra)} keeps the sign it has on the left side.",
                "lost-sign",
            ),
        ]
        why = [
            paragraph("Infinitely many solutions means the two sides are the same:"),
            math(f"{mathwrite.linear(a, key)} = {a}x + k", display=True),
            math(f"k = {key}", display=True),
        ]
    else:  # the constant stands for the coefficient of x
        if extra + a in (0, 1) or abs(extra) == a:
            raise Reject("an x term that stays")
        key = a + extra
        number = a * p if asked == "many" else a * p + c.nonzero(rng, -9, 9)
        if not number or abs(number) == abs(key):
            raise Reject("a number on the right")
        left = f"{bracket} {sign} {mathwrite.term(abs(extra), 'x')}"
        right = f"kx {'-' if number < 0 else '+'} {abs(number)}"
        slips = [
            (
                a,
                f"The {mathwrite.term(extra, 'x')} outside the bracket is an x term too.",
                "partial-step",
            ),
            (
                a - extra,
                f"The {mathwrite.term(extra, 'x')} keeps its sign on its own side.",
                "lost-sign",
            ),
            (number, "This is the number on the right. k must match the x terms.", "early-match"),
        ]
        why = [
            paragraph(f"Multiply out and combine the left side: {mathwrite.linear(key, a * p)}."),
            paragraph(
                rf"The x terms on both sides must be equal, so \(k = {key}\). "
                + (
                    "The numbers are equal too, so every x works."
                    if asked == "many"
                    else f"The numbers {a * p} and {number} differ, so no x works."
                )
            ),
        ]
    return Draft(
        stem=[
            c.equation(left, right),
            paragraph(r"In this equation, \(k\) is a constant."),
            paragraph(ASKED[asked]),
        ],
        answer=c.typed(key, slips),
        explanation=why,
    )


def _collect_first(asked: str, rng: Random) -> Draft:
    """k(x - p) + mx = nx + q: k is matched only after the x terms are collected."""
    m, n = c.nonzero(rng, -8, 8), c.nonzero(rng, -9, 9)
    p = c.nonzero(rng, -7, 7)
    k = n - m
    if not k or abs(k) == abs(n) or abs(p) == 1 or abs(k) == 1:
        raise Reject("a constant that is not on show")
    matched = -p * k
    q = matched if asked == "many" else matched + c.nonzero(rng, -12, 12)
    if not q or abs(q) > 60:
        raise Reject("plain numbers")
    left = f"k{_bracket(-p)} {'-' if m < 0 else '+'} {mathwrite.term(abs(m), 'x')}"
    collected = mathwrite.linear(1, m, "k")
    paren_m = c.paren(m)
    slips = [
        (
            n,
            "This matches k with the other x term before the left side is collected.",
            "early-match",
        ),
        (n + m, f"The {mathwrite.term(m, 'x')} changed sides without its sign.", "lost-sign"),
        (
            -k,
            f"k plus {paren_m} equals {n}: take {paren_m} from {n}, not {n} from {paren_m}.",
            "lost-sign",
        ),
    ]
    return Draft(
        stem=[
            c.equation(left, mathwrite.linear(n, q)),
            paragraph(r"In this equation, \(k\) is a constant."),
            paragraph(ASKED[asked]),
        ],
        answer=c.typed(k, slips),
        explanation=[
            paragraph(
                rf"On the left the x terms add up to \(\left({collected}\right)x\). "
                "For no solution or for infinitely many, that must match the right side:"
            ),
            math(f"{collected} = {n}", display=True),
            math(f"k = {k}", display=True),
            paragraph(
                f"The numbers then agree, {matched} on each side, so every x works."
                if asked == "many"
                else f"The numbers then differ, {matched} and {q}, so no x works."
            ),
        ],
    )


def _two_constants(asked: str, rng: Random) -> Draft:
    """ax + q = m(x + b) + tx: which pair (a, b) gives the status."""
    m, t = rng.randint(3, 7), rng.choice((1, 2, -1, -2))
    b = c.nonzero(rng, -7, 7)
    a = m + t
    if a < 2 or abs(b) == 1:
        raise Reject("plain constants")
    q = m * b
    fitting, other = b, b + c.nonzero(rng, -4, 4)
    wrong = m  # the x term outside the bracket left out
    if not other or wrong == a:
        raise Reject("four different pairs")
    left = f"ax {'-' if q < 0 else '+'} {abs(q)}"
    right = rf"{m}\left(x + b\right) {'-' if t < 0 else '+'} {mathwrite.term(abs(t), 'x')}"

    def pair(first: int, second: int) -> str:
        return rf"\(a = {first}\) and \(b = {second}\)"

    keyed = fitting if asked == "many" else other
    unkeyed = other if asked == "many" else fitting
    numbers = (
        f"The x terms match, but {m}b then equals {q}: every x works."
        if asked == "none"
        else f"The x terms match, but {m}b then differs from {q}: no x works."
    )
    missed = "The x term outside the bracket was left out, so the x terms do not match."
    return Draft(
        stem=[
            c.equation(left, right),
            paragraph(r"In this equation, \(a\) and \(b\) are constants."),
            paragraph(
                r"Which values of \(a\) and \(b\) give the equation "
                + ("no solution?" if asked == "none" else "infinitely many solutions?")
            ),
        ],
        answer=Choices(
            (
                Option(
                    pair(a, keyed), "The x terms match, and the numbers do what is asked.", True
                ),
                Option(pair(a, unkeyed), numbers, trap="early-match"),
                Option(pair(wrong, keyed), missed, trap="partial-step"),
                Option(pair(wrong, unkeyed), missed, trap="partial-step"),
            )
        ),
        explanation=[
            paragraph("Multiply out the right side and combine its x terms:"),
            math(f"{left} = {mathwrite.term(a, 'x')} + {m}b", display=True),
            paragraph(
                rf"Different x terms would give exactly one solution, so \(a = {a}\). "
                rf"Then every x works when "
                rf"\({m}b = {q}\), that is \(b = {b}\). "
                r"Any other \(b\) leaves no solution."
            ),
        ],
        identity=f"pair {m} {t} {q} {asked}",
    )


SPECIAL = {
    "easy": (_given_solution,),
    "medium": (partial(_one_constant, "none"), partial(_one_constant, "many")),
    "hard": tuple(
        partial(family, asked) for family in (_collect_first, _two_constants) for asked in ASKED
    ),
}


TURNS: dict = {}
STATUSES = ("none", "one", "many")
COUNTING = {"easy": _plain_count, "medium": _bracket_count}


def draw_special(rng: Random, level: str) -> Draft:
    # Half the easy level and three fifths of the medium one count solutions.
    if level in COUNTING and rng.random() < {"easy": 0.5, "medium": 0.6}[level]:
        status = c.in_turn(TURNS, level, STATUSES)
        return c.drawn((partial(COUNTING[level], status),), rng)
    return c.drawn(SPECIAL[level], rng)


# -- solvers ----------------------------------------------------------------------


def _status(tex: str, **fixed) -> str:
    found = c.solve_one(tex, **fixed)
    return found if isinstance(found, str) else "one"


def _expression(tex: str, x: Fraction) -> Fraction:
    return c.value(mathread.read_expr(tex), x=x)


def _judge_fee(q: Printed) -> list[str]:
    story = q.stem[0]["text"]
    added = re.fullmatch(
        r"A [a-z ]+ charges a [a-z ]+ of \$(\d+) plus \$(\d+) for [a-z ]+\. "
        r"One customer paid \$(\d+) in all\.",
        story,
    )
    off = re.fullmatch(
        r"A [a-z ]+ charges \$(\d+) for [a-z ]+\. One customer used a coupon for \$(\d+) off and "
        r"paid \$(\d+) in all\.",
        story,
    )
    if added:
        fixed, each, total = map(int, added.groups())
    else:
        each, coupon, total = map(int, off.groups())
        fixed = -coupon
    (count,) = [n for n in range(1000) if fixed + each * n == total]
    right = []
    for ident, content in q.options:
        ((left, side),) = [mathread.read_equation(tex) for tex in formulas(content)]
        (name,) = left.variables
        a, b = c.linear_form(left, side, (name,))
        # The same equation up to a multiple, which a mere common solution is not.
        if a * (fixed - total) == b * each and a * count + b == 0:
            right.append(ident)
    return right


def _solve_chase(q: Printed) -> Fraction:
    found = c.words(
        q,
        0,
        r"A [a-z ]+ leaves a ([a-z]+) and [a-z ]+ at a steady (\d+) (miles|kilometers) per hour\. "
        r"A [a-z ]+ leaves the same \1 (\d+) minutes later and follows the same way at a steady "
        r"(\d+) \3 per hour\.",
    )
    _, s, unit, delay, f = found
    s, f, delay = int(s), int(f), int(delay)
    # The gap between the two, a linear function of the minutes after the second one leaves.
    minutes = c.root(lambda m: Fraction(s, 60) * (m + delay) - Fraction(f, 60) * m)
    asked = c.question(q)
    if asked == CHASE_QUESTIONS["soon"]:
        return minutes
    if asked == CHASE_QUESTIONS["far"].format(unit=unit):
        return Fraction(f, 60) * minutes
    raise ValueError(f"unknown question: {asked}")


def _solve_shared(q: Printed) -> Fraction:
    first, second = formulas(q.stem[:2])
    p = c.only([c.solve_one(first)])
    (h, relation) = c.words(
        q,
        2,
        r"In the second equation, \\\(k\\\) is a constant\. Its solution is (\d+) (more|less) than "
        r"the solution to the first equation\.",
    )
    x = p + (int(h) if relation == "more" else -int(h))
    left, right = mathread.read_equation(second)
    k = c.root(lambda k: c.value(left, x=x, k=k) - c.value(right, x=x, k=k))
    return c.only([k])


def _solve_pieces(q: Printed) -> Fraction:
    found = c.words(
        q,
        0,
        r"A [a-z]+ (\d+) ([a-z]+) long is [a-z]+ into two pieces\. "
        r"The longer piece is (\d+) \2 more than (twice|\d+ times) as long as the shorter piece\.",
    )
    total, extra = int(found[0]), int(found[2])
    times = 2 if found[3] == "twice" else int(found[3].split()[0])
    ((short, long),) = [(s, total - s) for s in range(1, total) if total - s == times * s + extra]
    asked = re.fullmatch(r"How long is the (longer|shorter) piece\?", c.question(q))[1]
    return Fraction(long if asked == "longer" else short)


def _solve_integers(q: Printed) -> Fraction:
    kind, times, over = c.words(
        q,
        0,
        r"Three consecutive (integers|even integers|odd integers) are written from smallest to "
        r"largest\. When the smallest is multiplied by (\d+), "
        r"the result is (\d+) more than the sum of the other two\.",
    )
    step = 1 if kind == "integers" else 2
    fits = [
        n
        for n in range(-200, 201)
        if (kind == "integers" or n % 2 == (kind == "odd integers"))
        and int(times) * n == (n + step) + (n + 2 * step) + int(over)
    ]
    (n,) = fits
    asked = re.fullmatch(r"What is the (largest|middle) of the three integers\?", c.question(q))[1]
    return Fraction(n + (2 if asked == "largest" else 1) * step)


def _solve_sign(q: Printed) -> Fraction:
    """Whole values of a are tried in the printed equation."""
    (equation,) = formulas(q.stem[:1])
    (above,) = c.words(q, 1, r"In this equation, \\\(a\\\) is a constant greater than (\d+)\.")
    wanted = q.stem[-1]["text"]
    values = range(int(above) + 1, 400)
    solved = {a: c.solve_one(equation, a=a) for a in values}
    if wanted == POSITIVE_FOR:
        return Fraction(max(a for a in values if solved[a] > 0))
    return Fraction(min(a for a in values if solved[a] < 0))


SOLVE_LINES = (
    r"How far from the start, in kilometers, does the second one catch up with the first?",
    r"How far from the start, in miles, does the second one catch up with the first?",
    r"How long is the longer piece?",
    r"How long is the shorter piece?",
    r"How many minutes after the second one leaves does it catch up with the first?",
    r"If this equation is true, what is the value of \(~x + #\)?",
    r"If this equation is true, what is the value of \(~x - #\)?",
    r"What is the largest of the three integers?",
    r"What is the middle of the three integers?",
    r"What is the value of \(k\)?",
    r"What is the value of \(x + #\)?",
    r"What is the value of \(x - #\)?",
    r"What value of \(x\) satisfies this equation?",
    r"Which equation represents this situation?",
    POSITIVE_FOR,
    NEGATIVE_FOR,
)


def solve_solve(q: Printed):
    c.whole_question(q, SOLVE_LINES)
    asked = c.question(q)
    equations = formulas(q.stem[:1])
    if asked == SOLVE:
        return c.only([c.solve_one(equations[0])])
    if found := re.fullmatch(
        r"If this equation is true, what is the value of \\\((.+)\\\)\?", asked
    ):
        return _expression(found[1], c.only([c.solve_one(equations[0])]))
    if asked == "Which equation represents this situation?":
        return _judge_fee(q)
    if found := re.fullmatch(r"What is the value of \\\((x [+-] \d+)\\\)\?", asked):
        return _expression(found[1], c.only([c.solve_one(equations[0])]))
    if asked == CHASE_QUESTIONS["soon"] or asked.startswith("How far from the start"):
        return _solve_chase(q)
    if asked.startswith("How long"):
        return _solve_pieces(q)
    if asked == r"What is the value of \(k\)?":
        return _solve_shared(q)
    if asked.endswith("of the three integers?"):
        return _solve_integers(q)
    if asked in (POSITIVE_FOR, NEGATIVE_FOR):
        return _solve_sign(q)
    raise ValueError(f"unknown question: {asked}")


def _solve_constant(tex: str, status: str) -> Fraction:
    """The k that gives the status: tried at each root of the x coefficient and the number."""
    left, right = mathread.read_equation(tex)

    def part(index: int):
        return lambda k: c.linear_form(left, right, ("x",), k=k)[index]

    roots = {c.root(part(0)), c.root(part(1))} - {None}
    return c.only([k for k in roots if _status(tex, k=k) == status])


def _judge_pairs(q: Printed, tex: str, status: str) -> list[str]:
    right = []
    for ident, content in q.options:
        values = {}
        for span in formulas(content):
            name, number = span.split(" = ")
            values[name] = Fraction(number)
        if _status(tex, **values) == status:
            right.append(ident)
    return right


SPECIAL_LINES = (
    r"How many solutions does this equation have?",
    r"If the equation has infinitely many solutions, what is the value of \(k\)?",
    r"If the equation has no solution, what is the value of \(k\)?",
    r"In this equation, \(k\) is a constant and the solution is \(x = #\). What is the value "
    r"of \(k\)?",
    r"Which values of \(a\) and \(b\) give the equation infinitely many solutions?",
    r"Which values of \(a\) and \(b\) give the equation no solution?",
)


def solve_special(q: Printed):
    c.whole_question(q, SPECIAL_LINES)
    asked = c.question(q)
    (tex,) = formulas(q.stem[:1])
    given = (
        r"In this equation, \\\(k\\\) is a constant and the solution is \\\(x = (-?\d+)\\\)\. "
        r"What is the value of \\\(k\\\)\?"
    )
    if found := re.fullmatch(given, asked):
        left, right = mathread.read_equation(tex)
        x = Fraction(found[1])
        return c.only([c.root(lambda k: c.value(left, x=x, k=k) - c.value(right, x=x, k=k))])
    if asked == HOW_MANY:
        words = c.COUNTS[_status(tex)]
        return [ident for ident, content in q.options if content[0]["text"] == words]
    for status, line in ASKED.items():
        if asked == line:
            return _solve_constant(tex, status)
    wanted = {"no solution?": "none", "infinitely many solutions?": "many"}
    found = re.fullmatch(r"Which values of \\\(a\\\) and \\\(b\\\) give the equation (.+)", asked)
    return _judge_pairs(q, tex, wanted[found[1]])


TEMPLATES = [
    Template(
        "t1",
        1,
        ("easy", "medium", "hard"),
        draw_solve,
        solve_solve,
        est_seconds={"easy": 45, "medium": 75, "hard": 105},
        author=AUTHOR,
    ),
    Template(
        "t2",
        1,
        ("easy", "medium", "hard"),
        draw_special,
        solve_special,
        est_seconds={"easy": 45, "medium": 75, "hard": 105},
        author=AUTHOR,
    ),
]


# -- machine checks of the hand-written questions ------------------------------------


def _guests(q) -> Fraction:
    if q.stem[-1]["text"] != "How many guests did Priya pay for?":
        raise ValueError("another quantity is asked")
    fee, each, off, paid = map(int, re.findall(r"\$(\d+)", q.stem[0]["text"]))
    (guests,) = [n for n in range(1000) if fee + each * n - off == paid]
    return Fraction(guests)


def _none_of_four(q) -> str:
    if q.stem[-1]["text"] != "Which equation has no solution?":
        raise ValueError("another question is asked")
    options = q.options.items()
    (found,) = [ident for ident, content in options if _status(*formulas(content)) == "none"]
    return found


def _always(q) -> str:
    """Each statement about ax - 3a = 4x - 12, tried over many values of a."""
    (tex,) = formulas(q.stem[:1])
    if not q.stem[-1]["text"].endswith("Which statement must be true?"):
        raise ValueError("another question is asked")
    left, right = mathread.read_equation(tex)
    constants = range(-20, 21)

    def holds(x: int) -> bool:
        return all(c.value(left, a=a, x=x) == c.value(right, a=a, x=x) for a in constants)

    def true(text: str) -> bool:
        if found := re.fullmatch(r"\\\(x = (-?\d+)\\\) is a solution for every .+", text):
            if not text.endswith(r"for every value of \(a\)."):
                raise ValueError(f"unknown statement: {text}")
            return holds(int(found[1]))
        if text == r"There is exactly one solution for every value of \(a\).":
            return all(_status(tex, a=a) == "one" for a in constants)
        if found := re.fullmatch(r"There is no solution when \\\(a = (-?\d+)\\\)\.", text):
            return _status(tex, a=int(found[1])) == "none"
        raise ValueError(f"unknown statement: {text}")

    (found,) = [ident for ident, content in q.options.items() if true(content[0]["text"])]
    return found


def _twice(q) -> Fraction:
    """A number described in words: tried over the whole numbers."""
    top, bottom, less, result = map(
        int,
        re.fullmatch(
            r"When \\\(\\frac\{(\d+)\}\{(\d+)\}\\\) of a number is decreased by (\d+), "
            r"the result is (\d+)\.",
            q.stem[0]["text"],
        ).groups(),
    )
    if q.stem[-1]["text"] != "What is twice the number?":
        raise ValueError("another quantity is asked")
    (number,) = [n for n in range(-500, 500) if Fraction(top, bottom) * n - less == result]
    return Fraction(2 * number)


def _solution(tex: str, name: str = "x", **fixed) -> Fraction:
    """The number that makes the two sides of a printed equation equal."""
    left, right = mathread.read_equation(tex)
    return c.only(
        [
            c.root(
                lambda x: c.value(left, **{name: x}, **fixed) - c.value(right, **{name: x}, **fixed)
            )
        ]
    )


def _displayed(q) -> str:
    (tex,) = [block["tex"] for block in q.stem if block["type"] == "math-display"]
    return tex


def _figure_words(q) -> str:
    (figure,) = [block for block in q.stem if block["type"] == "figure"]
    return figure["long_description"].replace("−", "-")


def _labelled(words: str, name: str) -> str:
    """The label the figure's description gives to a side or an angle."""
    (label,) = re.findall(rf"{name} is labelled \(?([^()°]+?)\)?°?(?:, |\.| and )", words)
    return label


def _rows(q) -> list[list[str]]:
    (rows,) = [block["rows"] for block in q.stem if block["type"] == "table"]
    return rows


def _first_step(low: int, high: int, holds) -> Fraction:
    """The one number among the quarters from low to high that fits."""
    (found,) = [Fraction(n, 4) for n in range(4 * low, 4 * high + 1) if holds(Fraction(n, 4))]
    return found


def _right_option(q, fits) -> str:
    (found,) = [ident for ident, content in q.options.items() if fits(formulas(content)[0])]
    return found


def _stall(q) -> Fraction:
    said, _ = c.page(
        q,
        r"Dana buys (\d+) wraps and some bottles of juice from a food stall with these prices, and "
        r"pays \$(\d+) in all\.",
        r"How many bottles of juice does Dana buy\?",
    )
    wraps, total = map(int, said.groups())
    price = {name: int(cost.lstrip("$")) for name, cost in _rows(q)}
    return _first_step(
        0, 100, lambda n: wraps * price["Wrap"] + n * price["Bottle of juice"] == total
    )


def _which_has(q) -> str:
    (asked,) = c.page(q, r"Which equation has \\\(x = (-?\d+)\\\) as its solution\?")
    return _right_option(q, lambda tex: _solution(tex) == int(asked[1]))


def _rectangle(q) -> Fraction:
    c.page(
        q,
        r"Opposite sides of a rectangle have the same length\.",
        r"What is the length of side AB\?",
    )
    words = _figure_words(q)
    one, other = (mathread.read_expr(_labelled(words, side)) for side in ("Side AB", "Side CD"))
    x = c.only([c.root(lambda x: c.value(one, x=x) - c.value(other, x=x))])
    return c.value(one, x=x)


def _same_solution(q) -> str:
    (asked,) = c.page(q, r"Which equation has the same solution as \\\((.+)\\\)\?")
    target = _solution(asked[1])
    return _right_option(q, lambda tex: _solution(tex) == target)


def _translated(q) -> str:
    """The sentence is tried on every whole number, and an option must agree with it on each."""
    said, _ = c.page(
        q,
        r"(\d+) less than (\d+) times a number is equal to the number increased by (\d+)\.",
        r"Which equation gives the number, \\\(n\\\)\?",
    )
    less, times, more = map(int, said.groups())

    def fits(tex: str) -> bool:
        left, right = mathread.read_equation(tex)
        return all(
            (c.value(left, n=n) == c.value(right, n=n)) == (times * n - less == n + more)
            for n in range(-60, 61)
        )

    return _right_option(q, fits)


def _segment(q) -> Fraction:
    said, asked = c.page(
        q,
        r"The length of segment AB is (\d+)\.",
        r"What is the length of segment (PQ)\?",
    )
    words = _figure_words(q)
    parts = {}
    for name in ("AP", "PQ", "QB"):
        (label,) = re.findall(rf"{name} is labelled (x(?: \+ \d+)?|\d+)", words)
        parts[name] = mathread.read_expr(label)

    def length(part, x: Fraction) -> Fraction:
        return c.value(part, x=x)

    x = c.only([c.root(lambda x: sum(length(p, x) for p in parts.values()) - int(said[1]))])
    return length(parts[asked[1]], x)


def _straight_angle(q) -> Fraction:
    said, _ = c.page(
        q,
        r"Angles that together make a straight line add to (\d+) degrees\.",
        r"What is the value of \\\(x\\\)\?",
    )
    labels = re.findall(r"is labelled \(?([^()°]+)\)?°", _figure_words(q))
    if len(labels) != 3:
        raise ValueError("three angles were expected")
    angles = [mathread.read_expr(label) for label in labels]
    return c.only(
        [
            c.root(
                lambda x: (
                    sum(c.value(a, **{n: x for n in a.variables}) for a in angles) - int(said[1])
                )
            )
        ]
    )


def _shifted_expression(q) -> Fraction:
    (asked,) = c.page(q, r"If \\\((.+)\\\), what is the value of \\\((.+)\\\)\?")
    return c.value(mathread.read_expr(asked[2]), x=_solution(asked[1]))


def _sitters(q) -> Fraction:
    c.page(
        q,
        r"Two dog sitters each charge a booking fee and then their price for each day\.",
        r"For how many days of sitting is the total charge the same for the two sitters\?",
    )
    first, second = (
        (int(start.lstrip("$")), int(daily.lstrip("$"))) for _, start, daily in _rows(q)
    )
    return _first_step(0, 100, lambda d: first[0] + first[1] * d == second[0] + second[1] * d)


def _strips(q) -> Fraction:
    said, _ = c.page(
        q,
        r"One strip of metal is bent into the square and another into the triangle\. The two "
        r"strips are equally long, and lengths are in centimeters\.",
        r"How long, in centimeters, is each strip\?",
    )
    words = _figure_words(q)
    extra = int(re.search(r"its side labelled s \+ (\d+)", words)[1])
    side = _first_step(0, 200, lambda s: 4 * s == 3 * (s + extra))
    return 4 * side


def _raffle(q) -> Fraction:
    said, _ = c.page(
        q,
        r"The club sold the same number of tickets on Thursday as on Friday, and (\d+) tickets in "
        r"the five days\.",
        r"How many tickets did it sell on Friday\?",
    )
    shown = [int(n) for n in re.findall(r"(?:Mon|Tue|Wed): (\d+)", _figure_words(q))]
    if len(shown) != 3:
        raise ValueError("three days were expected")
    return _first_step(0, 500, lambda n: sum(shown) + 2 * n == int(said[1]))


def _in_terms_of(q) -> str:
    said, _ = c.page(
        q,
        r"In the equation \\\((.+)\\\), \\\(k\\\) is a constant\.",
        r"Which expression gives \\\(x\\\) in terms of \\\(k\\\)\?",
    )

    def fits(tex: str) -> bool:
        option = mathread.read_expr(tex)
        return all(c.value(option, k=k) == _solution(said[1], k=Fraction(k)) for k in range(-6, 7))

    return _right_option(q, fits)


def _first_mistake(q) -> str:
    """The first written line whose solution is not the solution of the line above it."""
    texts = [block["text"] for block in q.stem if block["type"] == "paragraph"]
    given = re.fullmatch(r"A student solves \\\((.+)\\\) and writes these steps\.", texts[0])
    if texts[-1] != "In which step does the first mistake appear?" or given is None:
        raise ValueError("another question")
    before = _solution(given[1])
    for number, text in enumerate(texts[1:-1], 1):
        step = re.fullmatch(rf"Step {number}: \\\((.+)\\\)", text)
        if _solution(step[1]) != before:
            (found,) = [
                ident
                for ident, content in q.options.items()
                if content[0]["text"] == f"Step {number}"
            ]
            return found
    raise ValueError("no step is wrong")


def _ages(q) -> Fraction:
    said, _ = c.page(
        q,
        r"Today Omar is (\d+) years older than his daughter\. In (\d+) years Omar will be (\d+) "
        r"times as old as she will be then\.",
        r"How old is the daughter today\?",
    )
    older, later, times = map(int, said.groups())
    return _first_step(0, 120, lambda d: d + older + later == times * (d + later))


def _marbles(q) -> Fraction:
    said, _ = c.page(
        q,
        r"A red marble weighs (\d+) grams and a blue marble weighs (\d+) grams\. A bag has (\d+) "
        r"more blue marbles than red ones, and its marbles weigh (\d+) grams in all\.",
        r"How many marbles are in the bag\?",
    )
    red, blue, extra, total = map(int, said.groups())
    reds = _first_step(0, 500, lambda r: red * r + blue * (r + extra) == total)
    return 2 * reds + extra


def _two_expressions(q) -> Fraction:
    c.page(
        q,
        r"\\\(P\\\) and \\\(Q\\\) are linear expressions in \\\(x\\\), and the table gives their "
        r"values at two values of \\\(x\\\)\.",
        r"For what value of \\\(x\\\) is \\\(P\\\) equal to \\\(Q\\\)\?",
    )
    (a, p, q_), (b, r, s) = [[int(cell[2:-2]) for cell in row] for row in _rows(q)]

    def gap(x: Fraction) -> Fraction:
        return (p - q_) + Fraction((r - s) - (p - q_), b - a) * (x - a)

    return c.only([c.root(gap)])


def _minus_before_fraction(q) -> Fraction:
    c.page(q, r"What value of \\\(x\\\) satisfies this equation\?")
    return _solution(_displayed(q))


def _seats(q) -> Fraction:
    said, _ = c.page(
        q,
        r"At first \\\(\\frac\{(\d+)\}\{(\d+)\}\\\) of the spaces in a parking garage were "
        r"filled\. After "
        r"(\d+) more cars came in, \\\(\\frac\{(\d+)\}\{(\d+)\}\\\) of the spaces were filled\.",
        r"How many spaces does the garage have\?",
    )
    a, b, joined, p, r = map(int, said.groups())
    return _first_step(1, 2000, lambda s: Fraction(a, b) * s + joined == Fraction(p, r) * s)


def _deck(q) -> Fraction:
    said, _ = c.page(
        q,
        r"The deck has the same width, \\\(x\\\) feet, on every side of the sandbox, and the "
        r"outer edge of the deck is (\d+) feet long in all\.",
        r"What is the value of \\\(x\\\)\?",
    )
    long, wide = map(
        int, re.search(r"(\d+) feet long and (\d+) feet wide", _figure_words(q)).groups()
    )

    def around(x: Fraction) -> Fraction:
        corners = [(0, 0), (long + 2 * x, 0), (long + 2 * x, wide + 2 * x), (0, wide + 2 * x)]
        return sum(
            abs(u - p) + abs(v - r) for (p, r), (u, v) in zip(corners, corners[1:] + corners[:1])
        )

    return _first_step(0, 100, lambda x: around(x) == int(said[1]))


def _apart(q) -> Fraction:
    said, _ = c.page(
        q,
        r"The solution of \\\((.+) = p\\\) is (\d+) more than the solution of \\\((.+) = q\\\), "
        r"where \\\(p\\\) and \\\(q\\\) are constants\.",
        r"What is the value of \\\(p - q\\\)\?",
    )
    one, apart, other = mathread.read_expr(said[1]), int(said[2]), mathread.read_expr(said[3])
    found = {
        c.value(one, x=Fraction(x + apart)) - c.value(other, x=Fraction(x)) for x in (0, 3, -8)
    }
    (difference,) = found
    return difference


def _library(q) -> Fraction:
    said, _ = c.page(
        q,
        r"Nia rides a bicycle from home to a library at (\d+) miles per hour and walks back along "
        r"the same road at (\d+) miles per hour\. The two trips take (\d+) minutes in all\.",
        r"How far, in miles, is the library from Nia's home\?",
    )
    ride, walk, minutes = map(int, said.groups())
    return _first_step(0, 100, lambda d: (d / ride + d / walk) * 60 == minutes)


def _clubs(q) -> Fraction:
    said, _ = c.page(
        q,
        r"Some students leave the chess club and join the art club, and then the art club has "
        r"(twice) as many students as the chess club\.",
        r"How many students move\?",
    )
    words = _figure_words(q)
    chess, art = (int(re.search(rf"{name}: (\d+)", words)[1]) for name in ("Chess", "Art"))
    return _first_step(0, chess, lambda n: art + n == 2 * (chess - n))


def _messages(q) -> Fraction:
    """The charge is built up message by message, in cents, until it reaches the order."""
    said, _ = c.page(
        q,
        r"A phone company charges these prices for text messages\. One month's charge was "
        r"\$(\d+)\.",
        r"How many messages were sent that month\?",
    )
    (first_name, first), (later_name, after) = _rows(q)
    full = int(re.fullmatch(r"The first (\d+)", first_name)[1])
    if later_name != f"Each one after the first {full}":
        raise ValueError("another second price")
    high, low = (round(Fraction(price.lstrip("$")) * 100) for price in (first, after))
    paid, count = 0, 0
    while paid < 100 * int(said[1]):
        paid += high if count < full else low
        count += 1
    if paid != 100 * int(said[1]):
        raise ValueError("no whole number of messages costs that")
    return Fraction(count)


def _own_multiple(q) -> Fraction:
    said, asked = c.page(
        q,
        r"In the equation \\\((.+)\\\), \\\(c\\\) is a constant\.",
        r"The solution of the equation is (\d+) times \\\(c\\\)\. What is the value of \\\(c\\\)\?",
    )
    return c.only([c.root(lambda k: _solution(said[1], c=k) - int(asked[1]) * k)])


def _factor_out(q) -> str:
    said, _ = c.page(
        q,
        r"The equation \\\((.+)\\\), where \\\(a\\\) is a constant, has exactly one solution\.",
        r"Which expression gives that solution in terms of \\\(a\\\)\?",
    )

    def fits(tex: str) -> bool:
        option = mathread.read_expr(tex)
        return all(
            c.value(option, a=a) == _solution(said[1], a=Fraction(a)) for a in (3, 5, 7, -5, -9)
        )

    return _right_option(q, fits)


def _drive(q) -> Fraction:
    said, asked = c.page(
        q,
        r"A driver covers (\d+) miles in (\d+) hours, and that time includes one stop of (\d+) "
        r"minutes\. The driver goes (\d+) miles per hour before the stop and (\d+) miles per hour "
        r"after it\.",
        r"For how many hours does the driver go (\d+) miles per hour\?",
    )
    miles, hours, stop, before, after = map(int, said.groups())
    if int(asked[1]) != before:
        raise ValueError("the other speed is asked")
    moving = hours - Fraction(stop, 60)
    return _first_step(0, hours, lambda t: before * t + after * (moving - t) == miles)


CHECKS = {
    "s02": _guests,
    "s03": _none_of_four,
    "s04": _always,
    "s05": _twice,
    "s06": _stall,
    "s07": _which_has,
    "s08": _rectangle,
    "s09": _same_solution,
    "s10": _translated,
    "s11": _segment,
    "s12": _straight_angle,
    "s13": _shifted_expression,
    "s14": _sitters,
    "s15": _strips,
    "s16": _raffle,
    "s17": _in_terms_of,
    "s18": _first_mistake,
    "s19": _ages,
    "s20": _marbles,
    "s21": _two_expressions,
    "s22": _minus_before_fraction,
    "s23": _seats,
    "s24": _deck,
    "s25": _apart,
    "s26": _library,
    "s27": _clubs,
    "s28": _messages,
    "s29": _own_multiple,
    "s30": _factor_out,
    "s31": _drive,
}
