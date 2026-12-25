r"""Unit 10 alternating series.

``t1`` is typed: the least n from which the sizes b_n fall, for a rational term (easy) or a term
with a power of n over an exponential, or an exponential over a factorial (medium); the largest or
least whole p at which an alternating series converges (hard). ``t2`` is a choice: which of four
alternating series converges, or diverges (easy); the same where the alternation is hidden in a
sine or cosine, or is not there at all (medium); the least or greatest of four values of p, and
which of four series converges or diverges where the limit of b_n takes work (hard). Which
condition fails and what then follows is written by hand, since there are few honest examples.

``draw`` knows the answer from the way it builds each term. The solvers compare the sizes exactly,
or settle each printed series from its terms far out (``_u10.settle``).
"""

from __future__ import annotations

import re
from fractions import Fraction
from math import gcd
from random import Random

import mpmath

from apcy.trainer import mathread, mathwrite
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
    exact_term,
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

SKILL = "bc-u10-alternating"

MISSED = "condition-missed"
NOT_DECREASING = "not-decreasing"
PROVES = "proves-divergence"

FROM_Q = (
    r"What is the least positive integer \(N\) for which \(b_{n+1} < b_{n}\) for every "
    r"\(n \ge N\)?"
)
LARGEST_Q = r"Here \(p\) is a positive integer. What is the largest \(p\) for which this converges?"
SMALLEST_Q = r"Here \(p\) is a positive integer. What is the least \(p\) for which this converges?"
CONVERGES_Q = "Which of these series converges?"
DIVERGES_Q = "Which of these series diverges?"
FOR_P_Q = {
    True: r"Which is the least of these values of \(p\) for which this series converges?",
    False: r"Which is the greatest of these values of \(p\) for which this series diverges?",
}


def _first_fall(term) -> int:
    """The least n from which each term is less than the one before it, seen up to 300."""
    last = 0
    for n in range(1, 300):
        if term(n + 1) >= term(n):
            last = n
    return last + 1


def _sizes(b_n: str, key: int, mistakes: list[tuple], explanation, identity: str) -> Draft:
    rows, seen = [], {key}
    for row in mistakes:
        if row[0] > 0 and row[0] not in seen:
            rows.append(row)
            seen.add(row[0])
    return typed(
        [math(rf"b_{{n}} = {b_n}", display=True), FROM_Q],
        key,
        rows,
        explanation,
        identity=identity,
    )


# -- t1 easy ----------------------------------------------------------------


def _from_rational(rng: Random) -> Draft:
    power, c = rng.choice((1, 2)), rng.randint(3, 400)
    top = n_to(Fraction(power))
    bottom = f"{n_to(Fraction(power + 1))} + {c}"

    def term(n: int) -> Fraction:
        return Fraction(n**power, n ** (power + 1) + c)

    key = _first_fall(term)
    if not 3 <= key <= 20 or term(key) == term(key - 1):
        raise Reject("too early, too late, or a tie")
    peak = c ** (1 / (power + 1)) * power ** (1 / (power + 1))
    mistakes = [
        (key - 1, "At that n the next term is still larger.", NOT_DECREASING),
        (key + 1, "The terms already fall one step sooner.", NOT_DECREASING),
        (int(peak) + 2, "The turning point of the function is not where the question counts from."),
        (c, "The constant is not the place where the sizes turn."),
    ]
    return _sizes(
        frac(top, bottom),
        key,
        mistakes,
        [
            paragraph(
                "The function with the same formula rises and then falls, turning where its "
                "derivative is 0."
            ),
            paragraph(rf"Compare the terms on each side of that point: the first \(N\) is {key}."),
        ],
        f"{power} {c}",
    )


def _from_shifted(rng: Random) -> Draft:
    a, c = rng.randint(2, 30), rng.randint(3, 300)
    if a * a >= c:
        raise Reject("falls at once")

    def term(n: int) -> Fraction:
        return Fraction(n + a, n * n + c)

    key = _first_fall(term)
    if not 3 <= key <= 25 or term(key) == term(key - 1):
        raise Reject("too early, too late, or a tie")
    mistakes = [
        (key - 1, "At that n the next term is still larger.", NOT_DECREASING),
        (key + 1, "The terms already fall one step sooner.", NOT_DECREASING),
        (int(c**0.5) + 1, "The added number in the top moves the turning point."),
    ]
    return _sizes(
        frac(f"n + {a}", f"n^{{2}} + {c}"),
        key,
        mistakes,
        [
            paragraph(
                "Set the next term below this one, or find where the derivative of the same "
                "formula turns negative."
            ),
            paragraph(rf"The first \(N\) is {key}."),
        ],
        f"{a} {c}",
    )


# -- t1 medium --------------------------------------------------------------


def _from_exponential(rng: Random) -> Draft:
    k = rng.randint(1, 5)
    low, high = rng.choice(
        ((1, 2), (2, 3), (3, 4), (4, 5), (5, 6), (7, 8), (9, 10), (10, 11), (3, 5), (1, 3))
    )

    def term(n: int) -> Fraction:
        return n**k * Fraction(low, high) ** n

    key = _first_fall(term)
    if not 3 <= key <= 60 or term(key) == term(key - 1):
        raise Reject("too early, too late, or a tie")
    base = frac(str(low), str(high))
    mistakes = [
        (key - 1, "At that n the next term is still larger.", NOT_DECREASING),
        (key + 1, "The terms already fall one step sooner.", NOT_DECREASING),
        (k + 1, "The power of the fraction, not only the power of n, sets the turning point."),
        (1, "The sizes rise at first, while the power of n grows faster.", MISSED),
    ]
    return _sizes(
        rf"{n_to(Fraction(k))} \left({base}\right)^{{n}}",
        key,
        mistakes,
        [
            paragraph("The next term is smaller exactly when the quotient of the two is below 1."),
            math(rf"\left(\frac{{n+1}}{{n}}\right)^{{{k}}} \cdot {base} < 1", display=True),
            paragraph(rf"That first holds at \(n = {key}\)."),
        ],
        f"{k} {low} {high}",
    )


def _from_factorial(rng: Random) -> Draft:
    c, d = rng.randint(3, 40), rng.choice((1, 1, 2, 3))
    shift = rng.randint(0, 2)
    if d > 1 and gcd(c, d) > 1:
        raise Reject("reduces")
    ratio = Fraction(c, d)
    base = str(c) if d == 1 else rf"\left({frac(str(c), str(d))}\right)"
    below = "n!" if not shift else rf"(n + {shift})!"

    def term(n: int) -> Fraction:
        value = ratio**n
        for i in range(2, n + shift + 1):
            value /= i
        return value

    key = _first_fall(term)
    if not 3 <= key <= 40:
        raise Reject("too early or too late")
    mistakes = [
        (key - 1, "At that n the next term is not smaller yet.", NOT_DECREASING),
        (key + 1, "The terms already fall one step sooner.", NOT_DECREASING),
        (1, "The sizes rise while the factor is still above 1.", MISSED),
    ]
    return _sizes(
        frac(f"{base}^{{n}}", below),
        key,
        mistakes,
        [
            paragraph("Divide the next term by this one."),
            math(
                rf"\frac{{b_{{n+1}}}}{{b_{{n}}}} = \frac{{{mathwrite.number(ratio)}}}"
                rf"{{n + {shift + 1}}}",
                display=True,
            ),
            paragraph(rf"It is below 1 from \(n = {key}\) on."),
        ],
        f"{c} {d} {shift}",
    )


# -- t1 hard ----------------------------------------------------------------


def _root_text(inside: str, degree: int) -> str:
    return rf"\sqrt{{{inside}}}" if degree == 2 else rf"\sqrt[{degree}]{{{inside}}}"


def _largest_power(rng: Random) -> Draft:
    degree, m, c = rng.choice((2, 3, 4)), rng.randint(3, 17), rng.randint(1, 9)
    body = r"(-1)^{n} " + frac("n^{p}", _root_text(f"n^{{{m}}} + {c}", degree))
    bound = Fraction(m, degree)
    key = int(bound) - (1 if bound.denominator == 1 else 0)
    if key < 1:
        raise Reject("no such p")
    mistakes = [
        (key + 1, "At that p the sizes of the terms do not go to 0.", MISSED),
        (key - 1, "A larger p still lets the terms go to 0."),
        (m - 1, "The root on the bottom was left out."),
    ]
    return typed(
        [math(series(body), display=True), LARGEST_Q],
        key,
        [row for row in mistakes if row[0] > 0 and row[0] != key],
        work(
            "The sizes must go to 0, which needs the bottom to grow faster than the top. They "
            "then fall from some point on.",
            rf"p < \frac{{{m}}}{{{degree}}}",
        ),
        identity=f"{degree} {m} {c}",
    )


def _least_power(rng: Random) -> Draft:
    degree, a = rng.choice((2, 3, 4)), rng.randint(1, 5)
    c, d = rng.randint(1, 9), rng.randint(1, 9)
    body = r"(-1)^{n} " + frac(f"{n_to(Fraction(a))} + {c}", _root_text(f"n^{{p}} + {d}", degree))
    key = degree * a + 1
    mistakes = [
        (key - 1, "At that p the sizes go to 1, not to 0.", MISSED),
        (key + 1, "A smaller p already lets the terms go to 0."),
        (a + 1, "The root on the bottom was left out."),
        (degree * (a + 1) + 1, "Alternating signs need the sizes only to go to 0."),
    ]
    return typed(
        [math(series(body), display=True), SMALLEST_Q],
        key,
        [row for row in mistakes if row[0] != key],
        work(
            "The sizes must go to 0, which needs the bottom to grow faster than the top.",
            rf"\frac{{p}}{{{degree}}} > {a}",
        ),
        identity=f"{degree} {a} {c} {d}",
    )


# -- t2 easy ----------------------------------------------------------------

DEGREES = tuple(Fraction(x) for x in "0 1/2 1 3/2 2".split())


def _grown(rng: Random, degree: Fraction) -> tuple[str, tuple[int, ...]]:
    """Something that grows like n to this power, written one of several ways, so that no number
    keeps the same place; and its coefficients."""
    constant, lead = rng.randint(2, 9), rng.choice(("", "", "2", "3", "5"))
    if not degree:
        return str(constant), (constant,)
    rooted = degree.denominator == 2 or rng.random() < 0.25
    power = f"{lead}{n_to(degree * 2 if rooted else degree)}"
    inside = f"{constant} + {power}" if rng.random() < 0.4 else f"{power} + {constant}"
    text = rf"\sqrt{{{inside}}}" if rooted else inside
    return text, (int(lead or 1), constant)


def _quotient_series(rng: Random, falls: bool) -> str:
    if falls:
        top, bottom = sorted(rng.sample(DEGREES, 2))
    elif rng.random() < 0.5:
        bottom, top = sorted(rng.sample(DEGREES, 2))
    else:
        top = bottom = rng.choice(DEGREES[1:])
    (above, over), (below, under) = _grown(rng, top), _grown(rng, bottom)
    if above == below or gcd(*over, *under) > 1:
        raise Reject("reduces")
    return r"(-1)^{n} " + frac(above, below)


def _which_quotient(rng: Random, question: str) -> Draft:
    converge = question == CONVERGES_Q
    kinds = [converge, not converge, not converge, not converge]
    bodies = [_quotient_series(rng, kind) for kind in kinds]
    if len(set(bodies)) != 4:
        raise Reject("a term twice")
    options = [
        Option(
            named(body),
            "The sizes of its terms fall to 0, so the alternating series test applies."
            if kind
            else "The sizes of its terms do not go to 0, so it diverges by the nth term test.",
            not place,
            None if not place else MISSED,
        )
        for place, (body, kind) in enumerate(zip(bodies, kinds))
    ]
    return Draft(
        stem=[paragraph(question)],
        answer=Choices(tuple(options)),
        explanation=[
            paragraph(
                "Look at the sizes of the terms. They go to 0 only when the bottom grows faster "
                "than the top."
            )
        ],
        identity=question + "".join(sorted(bodies)),
    )


def _quotient_converges(rng: Random) -> Draft:
    return _which_quotient(rng, CONVERGES_Q)


def _quotient_diverges(rng: Random) -> Draft:
    return _which_quotient(rng, DIVERGES_Q)


# -- t2 medium --------------------------------------------------------------

FLIPPING = (r"\cos(n \pi)", r"\cos((n+1) \pi)", r"\sin\left(\frac{(2n+1) \pi}{2}\right)")
STEADY = (r"\cos(2n \pi)", r"(-1)^{2n}", r"(-1)^{n} \cos(n \pi)")


def _sizes_of(rng: Random, kind: str) -> str:
    """b_n that falls slowly (no sum of its own), fast (a sum), or not to 0."""
    c, k = rng.randint(2, 9), rng.randint(2, 5)
    if kind == "slow":
        return rng.choice(
            (frac("1", r"\sqrt{n}"), frac(str(k), f"n + {c}"), frac("n", f"n^{{2}} + {c}"))
        )
    if kind == "fast":
        return rng.choice(
            (frac(str(k), f"n^{{2}} + {c}"), frac("1", "n^{3/2}"), frac("n", f"n^{{3}} + {c}"))
        )
    return rng.choice(
        (
            frac("n", f"n + {c}"),
            frac(f"n + {c}", f"{k}n + 1"),
            frac(f"{k}n^{{2}}", f"n^{{2}} + {c}"),
            frac(r"\sqrt{n}", rf"\sqrt{{n + {c}}}"),
        )
    )


def _disguised(rng: Random, converges: bool) -> str:
    # As often alternating as not, both among those with a sum and among those without.
    sorts = (
        (("flip", "slow"), ("flip", "fast"), ("steady", "fast"), ("steady", "fast"))
        if converges
        else (
            ("flip", "none"),
            ("flip", "none"),
            ("steady", "slow"),
            ("steady", "slow"),
            ("steady", "none"),
        )
    )
    sign, size = rng.choice(sorts)
    factor = rng.choice(FLIPPING if sign == "flip" else STEADY)
    return rf"{factor} \cdot {_sizes_of(rng, size)}"


def _which_disguised(rng: Random, question: str) -> Draft:
    converge = question == CONVERGES_Q
    kinds = [converge, not converge, not converge, not converge]
    bodies = [_disguised(rng, kind) for kind in kinds]
    if len(set(bodies)) != 4:
        raise Reject("a term twice")
    options = [
        Option(
            named(body),
            "Work out the first few signs, then look at the sizes: it has a sum."
            if kind
            else "Work out the first few signs, then look at the sizes: it has no sum.",
            not place,
            None if not place else MISSED,
        )
        for place, (body, kind) in enumerate(zip(bodies, kinds))
    ]
    return Draft(
        stem=[paragraph(question)],
        answer=Choices(tuple(options)),
        explanation=[
            paragraph(
                "Put n = 1, 2, 3 into each sign factor. Signs that alternate need sizes that fall "
                "to 0. Signs that stay the same need sizes with a sum of their own."
            )
        ],
        identity=question + "".join(sorted(bodies)),
    )


def _disguised_converges(rng: Random) -> Draft:
    return _which_disguised(rng, CONVERGES_Q)


def _disguised_diverges(rng: Random) -> Draft:
    return _which_disguised(rng, DIVERGES_Q)


# -- t2 hard ----------------------------------------------------------------


def _values_of_p(rng: Random) -> Draft:
    j, m, c = rng.randint(2, 11), rng.randint(2, 7), rng.randint(1, 9)
    if gcd(j, m) > 1:
        raise Reject("an end that reduces")
    converge = rng.random() < 0.5
    body = r"(-1)^{n} " + frac(n_to(Fraction(j)), rf"\left(n^{{{m}}} + {c}\right)^{{p}}")
    bound = Fraction(j, m)
    step = Fraction(1, m)
    # The listed values run in steps of 1/m, and the key may stand at any place among them.
    if converge:
        below = rng.choice((1, 2, 3))
        key = bound + step
        values = [bound - step * i for i in range(below)]
        values += [key + step * i for i in range(4 - below)]
    else:
        below = rng.choice((0, 1, 2))
        key = bound
        values = [bound - step * i for i in range(below + 1)]
        values += [bound + step * i for i in range(1, 4 - below)]
    if min(values) <= 0:
        raise Reject("not positive")
    options = []
    for value in values:
        if value > bound:
            why = "The bottom grows faster than the top there, so the sizes fall to 0."
        elif value == bound:
            why = "There the sizes go to 1, so the series diverges."
        else:
            why = "There the sizes grow without bound."
        options.append(
            Option(
                math(mathwrite.number(value)),
                why,
                value == key,
                None if value == key else MISSED,
            )
        )
    return Draft(
        stem=[math(series(body), display=True), paragraph(FOR_P_Q[converge])],
        answer=Choices(tuple(options)),
        explanation=work(
            "With alternating signs the series converges exactly when the sizes go to 0 here, "
            "that is when the bottom's power is above the top's.",
            rf"{m}p > {j}",
            rf"p > {mathwrite.number(bound)}",
        ),
        identity=f"{j} {m} {c} {converge}",
    )


# Pairs of one look: the first has sizes that fall to 0, the second does not.
LOOKS = {
    "sine": (r"\sin\left(\frac{C}{n}\right)", r"n \sin\left(\frac{C}{n}\right)"),
    "cosine": (r"\left(1 - \cos\left(\frac{C}{n}\right)\right)", r"\cos\left(\frac{C}{n}\right)"),
    "power": (r"\left(e^{\frac{C}{n}} - 1\right)", r"e^{\frac{C}{n}}"),
    "roots": (
        r"\left(\sqrt{n + C} - \sqrt{n}\right)",
        r"\left(\sqrt{n^{2} + Cn} - n\right)",
    ),
    "angle": (r"\frac{\arctan n}{n + C}", r"\frac{n \arctan n}{n + C}"),
    "log": (r"\frac{\ln n}{n + C}", r"\frac{n}{C + \ln n}"),
}


def _which_limit(rng: Random) -> Draft:
    converge = rng.random() < 0.5
    kinds = [converge, not converge, not converge, not converge]
    names = rng.sample(sorted(LOOKS), 4)
    bodies = []
    for name, kind in zip(names, kinds):
        look = LOOKS[name][0 if kind else 1]
        bodies.append(r"(-1)^{n} " + look.replace("C", str(rng.randint(2, 9))))
    options = [
        Option(
            named(body),
            "The sizes of its terms go to 0 and in the end fall."
            if kind
            else "The sizes of its terms do not go to 0.",
            not place,
            None if not place else MISSED,
        )
        for place, (body, kind) in enumerate(zip(bodies, kinds))
    ]
    question = CONVERGES_Q if converge else DIVERGES_Q
    return Draft(
        stem=[paragraph(question)],
        answer=Choices(tuple(options)),
        explanation=[
            paragraph(
                "Find the limit of the size of each term. Alternating signs give a sum only when "
                "that limit is 0 and the sizes fall."
            )
        ],
        identity=question + "".join(sorted(bodies)),
    )


# -- solvers ------------------------------------------------------------------


def _displayed(q: Printed) -> str:
    (tex,) = [block["tex"] for block in q.stem if block["type"] == "math-display"]
    return tex


def _holding(body: str, first: int = 1, **constants) -> bool:
    return settle(real_term(body, **constants), first) != "diverges"


def _solve_typed(q: Printed) -> Fraction:
    q = asked(q)
    question = plain_text([q.stem[-1]])
    if question == FROM_Q:
        return Fraction(_first_fall(exact_term(_displayed(q).removeprefix("b_{n} = "))))
    first, body = read_series(_displayed(q))
    if question == LARGEST_Q:
        last = 0
        for p in range(1, 60):
            if not _holding(body, first, p=p):
                return Fraction(last)
            last = p
        raise ValueError("it never diverges")
    if question == SMALLEST_Q:
        return Fraction(next(p for p in range(1, 60) if _holding(body, first, p=p)))
    raise ValueError("a question this does not know")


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
    converge = next((k for k, line in FOR_P_Q.items() if line == question), None)
    if converge is None:
        raise ValueError("a question this does not know")
    first, body = read_series(_displayed(q))
    values = {
        identifier: mathread.read_expr(block["tex"]).exact() for identifier, (block,) in q.options
    }
    wanted = [i for i, p in values.items() if _holding(body, first, p=p) == converge]
    return [(min if converge else max)(wanted, key=values.get)]


TYPED = {
    "easy": (_from_rational, _from_shifted),
    "medium": (_from_exponential, _from_factorial),
    "hard": (_largest_power, _least_power),
}
CHOICE = {
    "easy": (_quotient_converges, _quotient_diverges),
    "medium": (_disguised_converges, _disguised_diverges),
    "hard": (_values_of_p, _which_limit),
}

TEMPLATES = templates(
    TYPED,
    CHOICE,
    _solve_typed,
    _solve_choice,
    {"easy": 60, "medium": 80, "hard": 100},
)


# -- the hand-written questions ------------------------------------------------


def _sizes_sampled(term) -> tuple[bool, bool]:
    """Whether the sizes of the terms go to 0, and whether they keep decreasing."""
    with mpmath.workdps(60):
        to_zero = all(abs(term(n)) < mpmath.mpf("1e-5") for n in (10**8, 10**8 + 1, 10**9 + 1))
        falls = all(abs(term(n + 1)) <= abs(term(n)) for n in range(50, 90))
    return to_zero, falls


def _picked(q, true: dict[str, bool]) -> str:
    """The one option whose statement holds, each option found by its own words."""
    stated = {identifier: plain_text(content) for identifier, content in q.options.items()}
    if set(stated.values()) != set(true):
        raise ValueError("options this check does not know")
    (only,) = [identifier for identifier, said in stated.items() if true[said]]
    return only


def _shown(q) -> list[str]:
    return [block["tex"] for block in q.stem if block["type"] == "math-display"]


def _s01(q) -> str:
    first, body = read_series(*_shown(q))
    term = real_term(body)
    to_zero, _ = _sizes_sampled(term)
    holds = _holding(body, first)
    with mpmath.workdps(60):
        bounded = all(abs(term(n)) < 0.5 for n in (1, 10, 1000, 10**6))
    return _picked(
        q,
        {
            "It diverges, since its terms do not go to 0.": not holds and not to_zero,
            "It converges, since its signs alternate.": holds,
            # Whatever the series does, a test for convergence does not show divergence.
            "It diverges, since the alternating series test fails.": False,
            r"It converges, since its sizes stay below \(\dfrac{1}{2}\).": holds and bounded,
        },
    )


def _s02(q) -> str:
    found = re.search(
        r"\\\(a_\{n\} = (.*?)\\\) when \\\(n\\\) is odd and \\\(a_\{n\} = (.*?)\\\) when "
        r"\\\(n\\\) is even",
        plain_text(q.stem),
    )
    odd, even = (real_term(part.replace(r"\dfrac", r"\frac")) for part in found.groups())

    def term(n: int):
        return odd(n) if n % 2 else even(n)

    # The terms two at a time: what grows like the harmonic series has no sum.
    pairs = settle(lambda k: odd(2 * k - 1) + even(2 * k), 1)
    to_zero, falls = _sizes_sampled(term)
    alternate = all(term(n) * term(n + 1) < 0 for n in range(1, 40))
    holds = pairs != "diverges" and to_zero
    return _picked(
        q,
        {
            "It diverges, although its signs alternate and its terms go to 0.": not holds
            and alternate
            and to_zero,
            "It converges, by the alternating series test.": holds and falls,
            "It diverges, because its terms do not go to 0.": not holds and not to_zero,
            "It converges, since the sizes of its terms go to 0.": holds,
        },
    )


def _s03(q) -> str:
    first, body = read_series(*_shown(q))
    holds = _holding(body, first)
    to_zero, falls = _sizes_sampled(real_term(body))
    test = to_zero and falls
    return _picked(
        q,
        {
            "It converges, but the alternating series test does not show it.": holds and not test,
            "It diverges, since its sizes do not keep decreasing.": not holds and not falls,
            "It converges, by the alternating series test.": holds and test,
            "It diverges, since its terms do not go to 0.": not holds and not to_zero,
        },
    )


def _s04(q) -> str:
    # One series of each sort with sizes that go to 0 and do not keep decreasing.
    summed = _holding(r"(-1)^{n} \frac{2 + (-1)^{n}}{n^{2}}")
    unsummed = settle(lambda k: mpmath.mpf(1) / (2 * k - 1) - mpmath.mpf(1) / (4 * k * k), 1)
    both = summed and unsummed == "diverges"
    return _picked(
        q,
        {
            "Nothing: the series may converge or diverge.": both,
            "The series diverges.": not summed,
            "The series converges.": unsummed != "diverges",
            "The series converges, but only conditionally.": unsummed != "diverges",
        },
    )


def _s05(q) -> int:
    (tex,) = _shown(q)
    term = real_term(tex.removeprefix("b_{n} = "))
    with mpmath.workdps(40):
        return _first_fall(term)


def _s06(q) -> int:
    shown = _shown(q)
    if len(shown) != 5:
        raise ValueError("five series were printed")
    return sum(_holding(body, first) for first, body in map(read_series, shown))


CHECKS = {
    "s01": when_asked(r"Which statement about the series below is correct\?", _s01),
    "s02": when_asked(
        r"In the series of the \\\(a_\{n\}\\\) from \\\(n = 1\\\), \\\(a_\{n\} = .*?\\\) when "
        r"\\\(n\\\) is odd and \\\(a_\{n\} = .*?\\\) when \\\(n\\\) is even\. Which statement "
        r"is correct\?",
        _s02,
    ),
    "s03": when_asked(r"Which statement about the series below is correct\?", _s03),
    "s04": when_asked(
        r"The sizes \\\(b_\{n\}\\\) of the terms of an alternating series go to 0, but they do "
        r"not keep decreasing\. What does the alternating series test say\?",
        _s04,
    ),
    "s05": when_asked(
        r"What is the least positive integer \\\(N\\\) for which \\\(b_\{n\+1\} < b_\{n\}\\\) "
        r"for every \\\(n \\ge N\\\)\?",
        _s05,
    ),
    "s06": when_asked(r"How many of the five series below converge\?", _s06),
}
