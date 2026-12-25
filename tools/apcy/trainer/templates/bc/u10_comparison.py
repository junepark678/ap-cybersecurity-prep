r"""Unit 10 comparison and limit comparison.

Every term is positive. ``t1`` is typed: the p, or the ratio, of the series to compare with (easy);
the limit of the quotient of two terms (medium); the largest or least whole p at which a series
converges or diverges (hard). ``t2`` is a choice: a verdict together with the p-series that limit
comparison uses, or which series matches a p-series (easy); which of four series of exponentials,
or of rational and root terms, converges or diverges (medium); the same with small angles, or with
factors that hardly change (hard). Arguments by the direct test are written by hand, since among
two true-looking bounds the weaker is the safer guess.

``draw`` knows how fast each term falls from the way it builds it. The solvers settle each printed
series from its terms far out (``_u10.settle``) and take limits numerically.
"""

from __future__ import annotations

import re
from fractions import Fraction
from math import gcd
from random import Random

import mpmath

from apcy.trainer import mathwrite
from apcy.trainer.template import (
    Choices,
    Draft,
    Option,
    Printed,
    Reject,
    math,
    paragraph,
    plain_text,
)
from apcy.trainer.templates.bc._shared import frac, typed, work
from apcy.trainer.templates.bc._u10 import (
    asked,
    n_to,
    named,
    read_named,
    read_series,
    real_term,
    series,
    settle,
    templates,
    when_asked,
)

SKILL = "bc-u10-comparison"

DIRECTION = "wrong-direction"
COMPARE = "wrong-compare"

P_Q = (
    r"A limit comparison with the series of \(\dfrac{1}{n^{p}}\) gives a positive, finite limit "
    r"for one number \(p\). What is it?"
)
R_Q = (
    r"A limit comparison with the geometric series of \(r^{n}\) gives a positive, finite limit for "
    r"one positive number \(r\). What is it?"
)
LIMIT_Q = r"What is the limit of \(\dfrac{a_{n}}{b_{n}}\) as \(n\) grows without bound?"
LARGEST_Q = r"Here \(p\) is a positive integer. What is the largest \(p\) for which this converges?"
SMALLEST_Q = r"Here \(p\) is a positive integer. What is the least \(p\) for which this converges?"
DIVERGING_Q = r"Here \(p\) is a positive integer. What is the least \(p\) for which this diverges?"
CONVERGES_Q = "Which of these series converges?"
DIVERGES_Q = "Which of these series diverges?"
STATEMENT_Q = "Which statement about this series is correct?"
MATCH_Q = (
    "For which of these series does a limit comparison with the series shown give a positive, "
    "finite limit?"
)


def _added(power: Fraction, constant: int) -> str:
    """Something that grows like n to this power."""
    if power == 0:
        return str(constant)
    if power.denominator == 1:
        return f"{n_to(power)} + {constant}"
    inside = f"{n_to(Fraction(power.numerator))} + {constant}"
    degree = power.denominator
    return rf"\sqrt{{{inside}}}" if degree == 2 else rf"\sqrt[{degree}]{{{inside}}}"


# -- t1 easy ----------------------------------------------------------------


def _match_power(rng: Random) -> Draft:
    top = Fraction(rng.randint(0, 6), rng.choice((1, 1, 2, 3)))
    bottom = Fraction(rng.randint(3, 17), rng.choice((1, 1, 2)))
    c, d = rng.randint(1, 9), rng.randint(1, 9)
    key = bottom - top
    if not 0 < key <= 8 or bottom > 8:
        raise Reject("out of range")
    mistakes = [
        (bottom, "The growth of the top was left out.", COMPARE),
        (bottom + top, "The growth of the top is taken from that of the bottom, not added."),
        (key + 1, "The comparison needs the same rate of fall, with nothing added.", COMPARE),
    ]
    return typed(
        [math(series(frac(_added(top, c), _added(bottom, d))), display=True), P_Q],
        key,
        [row for row in mistakes if row[0] != key],
        work(
            "Keep the fastest growing part above and below, with each root as a fraction of a "
            "power. The term falls like 1 over n to the difference.",
            rf"p = {mathwrite.number(bottom)} - {mathwrite.number(top)} = {mathwrite.number(key)}",
        ),
        identity=f"{top} {bottom}",
    )


def _match_geometric(rng: Random) -> Draft:
    a, b = sorted(rng.sample(range(2, 13), 2))
    c, d, k = rng.randint(2, 9), rng.randint(1, 9), rng.randint(1, 3)
    if gcd(a, b) > 1:
        raise Reject("reduces")
    body = frac(
        rf"{c} \cdot {a}^{{n}} + {n_to(Fraction(k))}", rf"{b}^{{n}} + {d if d > 1 else ''}n"
    )
    key = Fraction(a, b)
    mistakes = [
        (Fraction(b, a), "The ratio is upside down. The top's power goes above.", COMPARE),
        (Fraction(c * a, b), "A number in front does not change the ratio of the comparison."),
        (Fraction(c), "That is the number in front, which the limit takes up.", COMPARE),
    ]
    return typed(
        [math(series(body), display=True), R_Q],
        key,
        [row for row in mistakes if row[0] != key],
        work(
            "Far out each side is ruled by its exponential.",
            rf"\left(\frac{{{a}}}{{{b}}}\right)^{{n}}",
        ),
        identity=f"{a} {b}",
    )


# -- t1 medium --------------------------------------------------------------


def _quotient(
    a_n: str, b_n: str, key: Fraction, mistakes, explanation: str, identity: str
) -> Draft:
    return typed(
        [
            math(rf"a_{{n}} = {a_n}", display=True),
            math(rf"b_{{n}} = {b_n}", display=True),
            LIMIT_Q,
        ],
        key,
        [row for row in mistakes if row[0] != key],
        work(
            explanation,
            r"\lim_{n \to \infty} \frac{a_{n}}{b_{n}} = " + mathwrite.number(key),
        ),
        identity=identity,
    )


def _limit_root(rng: Random) -> Draft:
    top, bottom = rng.randint(2, 9), rng.randint(2, 9)
    p, deep = rng.randint(1, 4), rng.choice((1, 2))
    c, d = rng.randint(1, 9), rng.randint(1, 9)
    if gcd(top, bottom) > 1:
        raise Reject("reduces")
    a_n = frac(
        rf"\sqrt{{{top * top} {n_to(Fraction(2 * deep))} + {c}}}",
        rf"{bottom} {n_to(Fraction(p + deep))} + {d}",
    )
    mistakes = [
        (Fraction(bottom, top), r"That is \(b_{n}\) over \(a_{n}\).", COMPARE),
        (Fraction(top * top, bottom), "The square root applies to the leading number too."),
        (Fraction(top), "The number in front of the bottom was left out."),
    ]
    return _quotient(
        a_n,
        frac("1", n_to(Fraction(p))),
        Fraction(top, bottom),
        mistakes,
        "Far out the square root is the leading number's root times a power of n, and the added "
        "numbers no longer count.",
        f"root {top} {bottom} {p} {deep}",
    )


ANGLES = (r"\sin", r"\arctan", "log")


def _small(function: str, inside: str) -> str:
    if function == "log":
        return rf"\ln\left(1 + {inside}\right)"
    return rf"{function}\left({inside}\right)"


def _limit_angle(rng: Random) -> Draft:
    k, m = rng.randint(2, 9), rng.randint(2, 9)
    j, i, c = rng.randint(1, 3), rng.randint(1, 3), rng.randint(1, 9)
    function = rng.choice(ANGLES)
    if gcd(k, m) > 1:
        raise Reject("reduces")
    a_n = frac(_small(function, frac(str(k), n_to(Fraction(j)))), rf"{m} {n_to(Fraction(i))} + {c}")
    mistakes = [
        (Fraction(m, k), r"That is \(b_{n}\) over \(a_{n}\).", COMPARE),
        (Fraction(1, m), "The number inside the function stays in the limit.", COMPARE),
        (Fraction(k), "The number in front of the bottom was left out."),
    ]
    return _quotient(
        a_n,
        frac("1", n_to(Fraction(i + j))),
        Fraction(k, m),
        mistakes,
        r"For a small \(u\), \(\sin u\), \(\arctan u\) and \(\ln(1 + u)\) are all close to "
        r"\(u\).",
        f"angle {function} {k} {m} {j} {i}",
    )


# -- t1 hard ----------------------------------------------------------------


def _edge_root(rng: Random) -> Draft:
    degree, m = rng.choice((2, 3, 4)), rng.randint(2, 7)
    c, d = rng.randint(1, 9), rng.randint(1, 9)
    inside = rf"n^{{p}} + {c}"
    top = rf"\sqrt{{{inside}}}" if degree == 2 else rf"\sqrt[{degree}]{{{inside}}}"
    body = frac(top, rf"n^{{{m}}} + {d}")
    bound = degree * (m - 1)
    largest = rng.random() < 0.5
    question, key = (LARGEST_Q, bound - 1) if largest else (DIVERGING_Q, bound)
    mistakes = [
        (
            bound if largest else bound - 1,
            r"At \(p = " + str(bound) + r"\) the term behaves like \(\dfrac{1}{n}\), so it "
            "diverges.",
            COMPARE,
        ),
        (degree * m - (1 if largest else 0), "The power has to beat 1, not only 0.", COMPARE),
        (m - (2 if largest else 1), "The root was left out."),
    ]
    return typed(
        [math(series(body), display=True), question],
        key,
        [row for row in mistakes if row[0] > 0 and row[0] != key],
        work(
            "The term behaves like 1 over n to the bottom's power less the root of the top's. It "
            "converges when that is above 1.",
            rf"{m} - \frac{{p}}{{{degree}}} > 1",
            rf"p < {bound}",
        ),
        identity=f"{degree} {m} {largest}",
    )


def _edge_angle(rng: Random) -> Draft:
    a, k = rng.randint(0, 4), rng.randint(1, 5)
    cosine = rng.random() < 0.6
    angle = frac("1", "n^{p}" if k == 1 else f"n^{{p/{k}}}")
    inner = (
        rf"\left(1 - \cos\left({angle}\right)\right)" if cosine else rf"\sin\left({angle}\right)"
    )
    lead = "" if not a else n_to(Fraction(a)) + " "
    bound = Fraction(k * (a + 1), 2 if cosine else 1)
    key = int(bound) + 1
    if key < 2:
        raise Reject("too easy")
    mistakes = [
        (
            key - 1,
            "At that p the term still does not fall faster than 1 over n.",
            COMPARE,
        ),
        (key + 1, "A smaller p already converges."),
        (
            k * (a + 1) + 1 if cosine else key // 2 + 1,
            r"\(1 - \cos u\) behaves like \(\dfrac{u^{2}}{2}\), not like \(u\)."
            if cosine
            else r"\(\sin u\) behaves like \(u\), not like \(u^{2}\).",
            COMPARE,
        ),
    ]
    rows, seen = [], {key}
    for row in mistakes:
        if row[0] > 0 and row[0] not in seen:
            rows.append(row)
            seen.add(row[0])
    behaves = r"\dfrac{u^{2}}{2}" if cosine else "u"
    function = r"1 - \cos u" if cosine else r"\sin u"
    fall = rf"\frac{{2p}}{{{k}}}" if cosine else rf"\frac{{p}}{{{k}}}"
    return typed(
        [math(series(lead + inner), display=True), SMALLEST_Q],
        key,
        rows,
        work(
            rf"For a small \(u\), \({function}\) behaves like \({behaves}\). The term then falls "
            "like a power of n, which must be above 1.",
            rf"{fall} - {a} > 1",
            rf"p > {mathwrite.number(bound)}",
        ),
        identity=f"{a} {k} {cosine}",
    )


# -- t2 easy ----------------------------------------------------------------

SUMMING = (Fraction(3, 2), Fraction(2), Fraction(3))
GROWING = (Fraction(1, 2), Fraction(2, 3), Fraction(1))


def _falling(rng: Random, exponent: Fraction) -> str:
    """A term that falls like 1 over n to this power."""
    top = Fraction(rng.choice(("0", "1/2", "1", "3/2", "2", "3")))
    c, d = rng.randint(1, 9), rng.randint(1, 9)
    if exponent.denominator == 3 and top.denominator == 2:
        raise Reject("a sixth root")
    return frac(_added(top, c), _added(top + exponent, d))


def _statement(converges: bool, exponent: Fraction) -> str:
    verdict = "converges" if converges else "diverges"
    return (
        rf"It {verdict}: its limit comparison with the series of "
        rf"\(\dfrac{{1}}{{{n_to(exponent)}}}\) has a positive, finite limit."
    )


def _which_statement(rng: Random) -> Draft:
    # Two verdicts of each sort, so that each of the four statements argues soundly from its own
    # series and only the growth of the term decides.
    summing, growing = rng.sample(SUMMING, 2), rng.sample(GROWING, 2)
    side = rng.random() < 0.5
    exponent = (summing if side else growing)[0]
    body = _falling(rng, exponent)
    options = []
    for converges, values in ((True, summing), (False, growing)):
        for value in values:
            right = value == exponent
            options.append(
                Option(
                    paragraph(_statement(converges, value)),
                    "The term falls at that rate, and the p-series decides."
                    if right
                    else "The term does not fall at that rate: the quotient goes to 0 or grows "
                    "without bound.",
                    right,
                    None if right else COMPARE,
                )
            )
    return Draft(
        stem=[math(series(body), display=True), paragraph(STATEMENT_Q)],
        answer=Choices(tuple(options)),
        explanation=work(
            "Keep the fastest growing part above and below.",
            rf"a_{{n}} \approx \frac{{1}}{{{n_to(exponent)}}}",
        ),
        identity=f"{body} {sorted(summing)} {sorted(growing)}",
    )


# No cube roots: this is the easy level, and the difference of two powers is the whole work.
MATCH = tuple(Fraction(x) for x in "1/2 1 3/2 2 3".split())


def _which_matches(rng: Random) -> Draft:
    exponents = rng.sample(MATCH, 4)
    bodies = [_falling(rng, exponent) for exponent in exponents]
    options = [
        Option(
            named(body),
            rf"Its term falls like 1 over \({n_to(exponent)}\)"
            + (", the same rate as asked." if not place else ", which is another rate."),
            not place,
            None if not place else COMPARE,
        )
        for place, (body, exponent) in enumerate(zip(bodies, exponents))
    ]
    wanted = frac("1", n_to(exponents[0]))
    return Draft(
        stem=[math(series(wanted), display=True), paragraph(MATCH_Q)],
        answer=Choices(tuple(options)),
        explanation=work(
            "In each series keep the fastest growing part above and below, then take the "
            "difference of the powers.",
            rf"\text{{wanted: }} {wanted}",
        ),
        identity=wanted + "".join(sorted(bodies)),
    )


# -- t2 medium --------------------------------------------------------------


def _which_exponential(rng: Random) -> Draft:
    converge = rng.random() < 0.5
    kinds = [converge, not converge, not converge, not converge]
    bodies, bases = [], []
    for kind in kinds:
        low, mid, high, top = sorted(rng.sample(range(2, 10), 4))
        if gcd(low, mid, high, top) > 1:
            raise Reject("reduces")
        rest = [low, mid, high]
        rng.shuffle(rest)
        # The largest of the four bases stands below exactly when the series has a sum.
        above, below = [rest[0], rest[1]], [rest[2], top]
        if not kind:
            above, below = below, above
        rng.shuffle(above)
        rng.shuffle(below)
        bodies.append(
            frac(rf"{above[0]}^{{n}} + {above[1]}^{{n}}", rf"{below[0]}^{{n}} + {below[1]}^{{n}}")
        )
        bases.append((max(above), max(below)))
    if len(set(bodies)) != 4:
        raise Reject("a term twice")
    options = [
        Option(
            named(body),
            rf"Far out it behaves like \(\left(\dfrac{{{up}}}{{{down}}}\right)^{{n}}\).",
            not place,
            None if not place else COMPARE,
        )
        for place, (body, (up, down)) in enumerate(zip(bodies, bases))
    ]
    question = CONVERGES_Q if converge else DIVERGES_Q
    return Draft(
        stem=[paragraph(question)],
        answer=Choices(tuple(options)),
        explanation=[
            paragraph(
                "Keep the largest power above and below. The series compares with a geometric "
                "series, and has a sum exactly when that ratio is below 1."
            )
        ],
        identity=question + "".join(sorted(bodies)),
    )


def _which_rational(rng: Random) -> Draft:
    converge = rng.random() < 0.5
    summing, growing = (Fraction(5, 4), *SUMMING), (Fraction(3, 4), *GROWING)
    right = rng.choice(summing if converge else growing)
    others = rng.sample(growing if converge else summing, 3)
    exponents = [right, *others]
    bodies = [_falling(rng, exponent) for exponent in exponents]
    if len(set(bodies)) != 4:
        raise Reject("a term twice")
    options = [
        Option(
            named(body),
            rf"Its term falls like 1 over \({n_to(exponent)}\).",
            not place,
            None if not place else COMPARE,
        )
        for place, (body, exponent) in enumerate(zip(bodies, exponents))
    ]
    question = CONVERGES_Q if converge else DIVERGES_Q
    return Draft(
        stem=[paragraph(question)],
        answer=Choices(tuple(options)),
        explanation=[
            paragraph(
                "Compare each with the p-series that its fastest growing parts give. It has a sum "
                "exactly when that power is above 1."
            )
        ],
        identity=question + "".join(sorted(bodies)),
    )


# -- t2 hard ----------------------------------------------------------------

SHAPES = ("sin", "arctan", "cos", "log", "times")


def _angle_term(rng: Random, shape: str, converges: bool) -> str:
    c = rng.randint(1, 5)
    if shape == "cos":
        # 1 - cos u is u^2 / 2, so the power of n is doubled.
        q = Fraction(rng.choice(("1", "3/4", "2/3") if converges else ("1/2", "1/3", "1/4")))
        inside = frac(str(c), n_to(q))
        return rf"\left(1 - \cos\left({inside}\right)\right)"
    q = Fraction(rng.choice(("2", "3", "3/2") if converges else ("1", "1/2", "2/3")))
    if shape == "times":
        return rf"n \sin\left({frac(str(c), n_to(q + 1))}\right)"
    return _small(
        {"sin": r"\sin", "arctan": r"\arctan", "log": "log"}[shape], frac(str(c), n_to(q))
    )


def _which_angle(rng: Random) -> Draft:
    converge = rng.random() < 0.5
    kinds = [converge, not converge, not converge, not converge]
    shapes = rng.sample(SHAPES, 4)
    bodies = [_angle_term(rng, shape, kind) for shape, kind in zip(shapes, kinds)]
    options = [
        Option(
            named(body),
            "Its term behaves like a power of 1 over n that is above 1."
            if kind
            else "Its term behaves like a power of 1 over n that is at most 1.",
            not place,
            None if not place else COMPARE,
        )
        for place, (body, kind) in enumerate(zip(bodies, kinds))
    ]
    question = CONVERGES_Q if converge else DIVERGES_Q
    return Draft(
        stem=[paragraph(question)],
        answer=Choices(tuple(options)),
        explanation=[
            paragraph(
                r"For a small \(u\), \(\sin u\), \(\arctan u\) and \(\ln(1 + u)\) behave like "
                r"\(u\), and \(1 - \cos u\) like \(\dfrac{u^{2}}{2}\). Then compare with a "
                "p-series. A few early terms may be negative. From some point on all are positive, "
                "which is enough."
            )
        ],
        identity=question + "".join(sorted(bodies)),
    )


FACTORS = ("log-top", "log-under", "arctan", "exp", "cosine")


# The same digits on both sides, so that no sort of exponent stands apart by how it is written.
ABOVE = ("5/4", "3/2", "4/3", "6/5", "7/4", "5/3")
BELOW = ("4/5", "2/3", "3/4", "5/6", "4/7", "3/5")


def _factor_term(rng: Random, shape: str, converges: bool) -> str:
    """A term with a factor or an addend that does not change, or barely changes, the verdict."""
    c = rng.randint(1, 9)
    q = Fraction(rng.choice(ABOVE if converges else BELOW))
    if shape == "cosine":
        # cos(1/n) tends to 1, not to 0, so the power below is what counts.
        if not converges and rng.random() < 0.5:
            q = Fraction(1)
        wave = r"\cos\left(\frac{1}{n}\right)"
        return frac(wave if c == 1 else rf"{c} {wave}", n_to(q))
    if shape == "log-top":
        return frac(r"\ln n", f"{n_to(q)} + {c}")
    if shape == "log-under":
        return frac(str(c), rf"{n_to(q)} + \ln n")
    if shape == "arctan":
        return frac(r"\arctan n", f"{n_to(q)} + {c}")
    return frac(rf"e^{{\frac{{{c}}}{{n}}}}", n_to(q))


def _which_factor(rng: Random) -> Draft:
    converge = rng.random() < 0.5
    kinds = [converge, not converge, not converge, not converge]
    shapes = rng.sample(FACTORS, 4)
    bodies = [_factor_term(rng, shape, kind) for shape, kind in zip(shapes, kinds)]
    options = [
        Option(
            named(body),
            "It has a sum: the power of n that rules the term is above 1."
            if kind
            else "It has no sum: the power of n that rules the term is at most 1.",
            not place,
            None if not place else COMPARE,
        )
        for place, (body, kind) in enumerate(zip(bodies, kinds))
    ]
    question = CONVERGES_Q if converge else DIVERGES_Q
    return Draft(
        stem=[paragraph(question)],
        answer=Choices(tuple(options)),
        explanation=[
            paragraph(
                r"\(\arctan n\), \(e^{c/n}\) and \(\cos(1/n)\) tend to fixed positive numbers, "
                r"and \(\ln n\) grows more slowly than any power of n."
            )
        ],
        identity=question + "".join(sorted(bodies)),
    )


# -- solvers ------------------------------------------------------------------


def _displayed(q: Printed) -> list[str]:
    return [block["tex"] for block in q.stem if block["type"] == "math-display"]


def _holding(body: str, first: int = 1, **constants) -> bool:
    return settle(real_term(body, **constants), first) != "diverges"


def _quotient_limit(top: str, bottom: str) -> Fraction:
    """The limit of one printed term over another, as a fraction with a small denominator."""
    with mpmath.workdps(120):
        upper, lower = real_term(top), real_term(bottom)
        values = [upper(n) / lower(n) for n in (10**25, 10**28)]
        found = Fraction(mpmath.nstr(values[1], 40)).limit_denominator(1000)
        for value in values:
            if abs(value - mpmath.mpf(found.numerator) / found.denominator) > mpmath.mpf("1e-18"):
                raise ValueError("no limit is seen")
        return found


def _matched(body: str, comparison: str) -> bool:
    """Whether the quotient of the two terms tends to a positive number."""
    with mpmath.workdps(120):
        upper, lower = real_term(body), real_term(comparison)
        near, far = (upper(n) / lower(n) for n in (10**20, 10**24))
        return near > 0 and abs(far / near - 1) < mpmath.mpf("1e-6")


def _solve_typed(q: Printed) -> Fraction:
    q = asked(q)
    question = plain_text([q.stem[-1]])
    if question == LIMIT_Q:
        top, bottom = (tex.split(" = ", 1)[1] for tex in _displayed(q))
        return _quotient_limit(top, bottom)
    first, body = read_series(*_displayed(q))
    if question == P_Q:
        choices = sorted({Fraction(top, bottom) for bottom in (1, 2, 3, 6) for top in range(1, 61)})
        with mpmath.workdps(120):
            term = real_term(body)
            estimate = mpmath.log(term(10**20) / term(10**24)) / mpmath.log(10**4)
        found = min(choices, key=lambda p: abs(float(p) - float(estimate)))
        if not _matched(
            body, rf"\frac{{1}}{{n^{{\frac{{{found.numerator}}}{{{found.denominator}}}}}}}"
        ):
            raise ValueError("no power matches")
        return found
    if question == R_Q:
        with mpmath.workdps(120):
            term = real_term(body)
            estimate = term(10**4 + 1) / term(10**4)
        found = Fraction(mpmath.nstr(estimate, 30)).limit_denominator(50)
        if not _matched_at(body, found):
            raise ValueError("no ratio matches")
        return found
    if question == LARGEST_Q:
        last = 0
        for p in range(1, 80):
            if not _holding(body, first, p=p):
                return Fraction(last)
            last = p
        raise ValueError("it never diverges")
    if question in (SMALLEST_Q, DIVERGING_Q):
        wanted = question == SMALLEST_Q
        return Fraction(next(p for p in range(1, 80) if _holding(body, first, p=p) == wanted))
    raise ValueError("a question this does not know")


def _matched_at(body: str, ratio: Fraction) -> bool:
    """Whether the term over ratio^n settles at a positive number."""
    with mpmath.workdps(120):
        term = real_term(body)
        base = mpmath.mpf(ratio.numerator) / ratio.denominator
        near, far = (term(n) / base**n for n in (2000, 4000))
        return near > 0 and abs(far / near - 1) < mpmath.mpf("1e-6")


def _solve_choice(q: Printed) -> list[str]:
    q = asked(q)
    question = plain_text([q.stem[-1]])
    if question in (CONVERGES_Q, DIVERGES_Q):
        found = []
        for identifier, content in q.options:
            first, body = read_named(content)
            if _holding(body, first) == (question == CONVERGES_Q):
                found.append(identifier)
        return found
    if question == MATCH_Q:
        first, wanted = read_series(*_displayed(q))
        return [
            identifier
            for identifier, content in q.options
            if _matched(read_named(content)[1], wanted)
        ]
    if question == STATEMENT_Q:
        first, body = read_series(*_displayed(q))
        verdict = "converges" if _holding(body, first) else "diverges"
        found = []
        for identifier, content in q.options:
            said = plain_text(content)
            comparison = said[said.index(r"\(") + 2 : said.rindex(r"\)")]
            if said.startswith(f"It {verdict}:") and _matched(body, comparison):
                found.append(identifier)
        return found
    raise ValueError("a question this does not know")


TYPED = {
    "easy": (_match_power, _match_geometric),
    "medium": (_limit_root, _limit_angle),
    "hard": (_edge_root, _edge_angle),
}
CHOICE = {
    "easy": (_which_statement, _which_matches),
    "medium": (_which_exponential, _which_rational),
    "hard": (_which_angle, _which_factor),
}

TEMPLATES = templates(
    TYPED,
    CHOICE,
    _solve_typed,
    _solve_choice,
    {"easy": 50, "medium": 70, "hard": 110},
)


# -- the hand-written questions ------------------------------------------------

NUMERALS = ("I", "II", "III")


def _which_of_three(q) -> str:
    """The option that names just the series the judge finds convergent."""
    holding = []
    for numeral, block in zip(NUMERALS, q.stem[1:], strict=True):
        said = re.fullmatch(rf"{numeral}\. \\\((.*)\\\)", plain_text([block]))
        if _holding(*reversed(read_series(said[1].replace(r"\dfrac", r"\frac")))):
            holding.append(numeral)
    if not holding:
        raise ValueError("none of the three converges")
    if len(holding) == 3:
        wanted = "I, II, and III"
    else:
        wanted = " and ".join(holding) + " only"
    (only,) = [i for i, content in q.options.items() if plain_text(content) == wanted]
    return only


def _s03(q) -> str:
    """The statement that two series below a divergent one both bear out."""
    # 1/n^2 and 1/(2n) both lie below 1/n, whose sum diverges.
    summed = [_holding(r"\frac{1}{n^{2}}"), _holding(r"\frac{1}{2n}")]
    if _holding(r"\frac{1}{n}"):
        raise ValueError("the harmonic series has no sum")
    stated = {
        "may converge or may diverge.": any(summed) and not all(summed),
        "diverges.": not any(summed),
        "converges.": all(summed),
        "converges exactly when a_n \\to 0.": all(summed),
    }
    right = []
    for identifier, content in q.options.items():
        said = plain_text(content).replace("\\(a_{n}\\)", "a_n")
        claim = said.removeprefix("The sum of the a_n ").replace("\\(a_{n} \\to 0\\)", "a_n \\to 0")
        if stated[claim]:
            right.append(identifier)
    (only,) = right
    return only


def _s04(q) -> Fraction:
    """The limit of the first printed term over the second."""
    top, bottom = (tex.split(" = ", 1)[1] for tex in _displayed(q))
    return _quotient_limit(top, bottom)


def _s05(q) -> int:
    """The last whole p at which the judge finds a sum."""
    first, body = read_series(*_displayed(q))
    last = 0
    for p in range(1, 30):
        if not _holding(body, first, p=p):
            return last
        last = p
    raise ValueError("it never diverges")


def _s06(q) -> str:
    """The argument whose bound is true and points the way that settles the printed series."""
    first, body = read_series(*_displayed(q))
    right = []
    for identifier, content in q.options.items():
        said = re.fullmatch(
            r"It (converges|diverges), since its terms are at (most|least) \\\((.*)\\\), whose sum "
            r"(converges|diverges)\.",
            plain_text(content),
        )
        verdict, side, bound, claimed = said.groups()
        with mpmath.workdps(60):
            term = real_term(body)
            other = real_term(bound.replace(r"\dfrac", r"\frac"))
            true = all(
                (term(n) <= other(n)) if side == "most" else (term(n) >= other(n))
                for n in (1, 2, 3, 4, 10, 100, 10**6)
            )
        bound_sums = _holding(bound.replace(r"\dfrac", r"\frac"))
        sound = (side == "most" and bound_sums) or (side == "least" and not bound_sums)
        said_right = bound_sums == (claimed == "converges")
        if true and sound and said_right and (verdict == "converges") == _holding(body, first):
            right.append(identifier)
    (only,) = right
    return only


THREE = r"Which of the series below converge\?\nI\. \\\(.*\\\)\nII\. \\\(.*\\\)\nIII\. \\\(.*\\\)"
CHECKS = {
    "s01": when_asked(THREE, _which_of_three),
    "s02": when_asked(THREE, _which_of_three),
    "s03": when_asked(
        r"For every \\\(n \\ge 1\\\), \\\(0 < a_\{n\} \\le b_\{n\}\\\), and the sum of the "
        r"\\\(b_\{n\}\\\) diverges\. Which statement must be true\?",
        _s03,
    ),
    "s04": when_asked(
        r"Let \\\(a_\{n\}\\\) and \\\(b_\{n\}\\\) be as below\. What is the limit of "
        r"\\\(\\dfrac\{a_\{n\}\}\{b_\{n\}\}\\\) as \\\(n\\\) grows without bound\?",
        _s04,
    ),
    "s05": when_asked(
        r"Here \\\(p\\\) is a positive integer\. What is the largest \\\(p\\\) for which the "
        r"series below converges\?",
        _s05,
    ),
    "s06": when_asked(r"Which argument is correct for the series below\?", _s06),
}


def _s07(q) -> str:
    """The inequality that holds term by term and puts the terms under a series with a sum."""
    (tex,) = [b["tex"] for b in q.stem if b["type"] == "math-display"]
    first, body = read_series(tex)
    term = real_term(body)
    found = []
    for identifier, content in q.options.items():
        inner = plain_text(content)[2:-2]
        sign = "<" if " < " in inner else ">"
        left, bound = (real_term(side) for side in inner.split(f" {sign} "))
        holds = all(term(n) < bound(n) if sign == "<" else term(n) > bound(n) for n in range(1, 60))
        same = all(abs(left(n) - term(n)) < mpmath.mpf("1e-12") for n in range(1, 8))
        if same and holds and sign == "<" and settle(bound, first) == "absolute":
            found.append(identifier)
    (one,) = found
    return one


CHECKS["s07"] = when_asked(
    r"Which inequality, true for every \\\(n \\ge 1\\\), lets direct comparison show that the "
    r"series below converges\?",
    _s07,
)
