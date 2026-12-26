r"""Unit 10 alternating series.

``t1`` is typed: the least n from which the sizes b_n fall, for a rational term or an exponential
over a factorial (easy); the same for a shifted rational term, or the constant that lets the sizes
of a series go to 0 (medium); the largest or least whole p at which an alternating series
converges (hard). ``t2`` is a choice: which of four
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
from math import isqrt as math_isqrt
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
    LOOKS,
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

LEVEL_Q = r"For which value of the constant \(k\) does this series converge?"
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
    mistakes = [
        (key - 1, "At that n the next term is still larger.", NOT_DECREASING),
        (key + 1, "The terms already fall one step sooner.", NOT_DECREASING),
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


def _by(a: int, body: str) -> str:
    """a times a power of n, or a times 2 to the n."""
    if a == 1:
        return body
    return rf"{a} \cdot {body}" if body.startswith("2") else f"{a}{body}"


def _level_to(rng: Random) -> Draft:
    """The other half of the test: the constant that lets the sizes go to 0."""
    shape = rng.choice(("linear", "root", "power", "square"))
    a, b, d = rng.randint(1, 9), rng.randint(1, 9), rng.randint(1, 9)
    c = rng.choice((4, 9, 16, 25)) if shape == "root" else rng.randint(2, 9)
    lead = math_isqrt(c) if shape == "root" else c
    key = Fraction(a, lead)
    # A bare 2^n over another reads as if the 2 were a factor that could be taken out.
    shown = 2 if shape == "power" and a == 1 else a
    if (
        gcd(a, b, c, d) > 1
        or gcd(shown, b, c, d) > 1
        or b * lead == a * d
        or key in (1, a, b, c, d)
    ):
        raise Reject("nothing to take away, or the answer is printed")
    if shape == "power":
        top, bottom = f"{_by(a, '2^{n}')} + {b}", f"{_by(c, '2^{n}')} + {d}"
        start = Fraction(2 * a + b, 2 * c + d)
    elif shape == "root":
        top, bottom = f"{_by(a, 'n')} + {b}", rf"\sqrt{{{c}n^{{2}} + {d}}}"
        start = None
    else:
        n = "n" if shape == "linear" else "n^{2}"
        top, bottom = f"{_by(a, n)} + {b}", f"{_by(c, n)} + {d}"
        start = Fraction(a + b, c + d)
    body = r"(-1)^{n} \left(" + frac(top, bottom) + r" - k\right)"
    constants = "The constant terms matter only for small n. Compare the parts that grow."
    mistakes = [
        (Fraction(0), r"With \(k = 0\) the sizes do not go to 0, so the terms do not either.",
         MISSED),
        (Fraction(b, d), constants),
        (1 / key, "That quotient is upside down."),
    ]  # fmt: skip
    if start is not None:
        mistakes.append(
            (start, r"That makes the first term 0. It is the terms far out that must go to 0.",
             MISSED)
        )  # fmt: skip
    rows, seen = [], {key}
    for row in mistakes:
        if row[0] not in seen:
            rows.append(row)
            seen.add(row[0])
    return typed(
        [math(series(body), display=True), LEVEL_Q],
        key,
        rows,
        work(
            r"The terms must go to 0, so \(k\) has to be the limit of the quotient. With that "
            r"\(k\) the sizes fall to 0, and the alternating series test applies.",
            rf"k = \lim_{{n \to \infty}} {frac(top, bottom)} = {mathwrite.number(key)}",
        ),
        identity=f"{shape} {a} {c}",
    )


# -- t1 hard ----------------------------------------------------------------


def _root_text(inside: str, degree: int) -> str:
    return rf"\sqrt{{{inside}}}" if degree == 2 else rf"\sqrt[{degree}]{{{inside}}}"


def _largest_power(rng: Random) -> Draft:
    degree, m, c = rng.choice((2, 3, 4)), rng.randint(3, 23), rng.randint(1, 9)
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
        identity=f"{degree} {m}",
    )


def _least_power(rng: Random) -> Draft:
    degree, a = rng.choice((2, 3, 4)), rng.randint(1, 8)
    c, d = rng.randint(1, 9), rng.randint(1, 9)
    body = r"(-1)^{n} " + frac(f"{n_to(Fraction(a))} + {c}", _root_text(f"n^{{p}} + {d}", degree))
    key = degree * a + 1
    mistakes = [
        (key - 1, "At that p the sizes go to 1, not to 0.", MISSED),
        (key + 1, "A smaller p already lets the terms go to 0."),
        (a + 1, "The root on the bottom was left out."),
        (
            degree * (a + 1) + 1,
            "That asks the sizes to have a sum of their own. With alternating signs it is enough "
            "that they fall to 0.",
        ),
    ]
    return typed(
        [math(series(body), display=True), SMALLEST_Q],
        key,
        [row for row in mistakes if row[0] != key],
        work(
            "The sizes must go to 0, which needs the bottom to grow faster than the top. They "
            "then fall from some point on.",
            rf"\frac{{p}}{{{degree}}} > {a}",
        ),
        identity=f"{degree} {a}",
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


DISGUISED = {
    ("flip", "slow"): "Its signs alternate and its sizes fall to 0, so it converges.",
    ("flip", "fast"): "Its sizes have a sum of their own, so it converges.",
    ("flip", "none"): "Its signs alternate, but its sizes do not go to 0, so it diverges.",
    ("steady", "slow"): "Its signs do not alternate and its sizes fall too slowly, so it diverges.",
    ("steady", "fast"): "Its signs do not alternate, but its sizes have a sum, so it converges.",
    ("steady", "none"): "Its signs do not alternate and its sizes do not go to 0: it diverges.",
}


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


def _disguised(rng: Random, converges: bool) -> tuple[str, str]:
    """The term, and what settles it."""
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
    return rf"{factor} \cdot {_sizes_of(rng, size)}", DISGUISED[sign, size]


def _which_disguised(rng: Random, question: str) -> Draft:
    converge = question == CONVERGES_Q
    kinds = [converge, not converge, not converge, not converge]
    bodies, reasons = zip(*(_disguised(rng, kind) for kind in kinds))
    if len(set(bodies)) != 4:
        raise Reject("a term twice")
    options = [
        Option(
            named(body),
            reason,
            not place,
            None if not place else MISSED,
        )
        for place, (body, reason) in enumerate(zip(bodies, reasons))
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
            "The sizes go to 0 exactly when the bottom's power is above the top's. They then fall "
            "from some point on, so the alternating series test applies. Otherwise the terms do "
            "not go to 0.",
            rf"{m}p > {j}",
            rf"p > {mathwrite.number(bound)}",
        ),
        identity=f"{j} {m} {below} {converge}",
    )


SIZE_EXPONENTS = ("3/2", "5/3", "4/3", "2/3", "3/5", "3/4")


def _which_limit(rng: Random) -> Draft:
    converge = rng.random() < 0.5
    kinds = [converge, not converge, not converge, not converge]
    names = rng.sample(sorted(LOOKS), 4)
    bodies = []
    for name, kind in zip(names, kinds):
        look = LOOKS[name][0 if kind else 1]
        exponent = rng.choice(SIZE_EXPONENTS)
        look = look.replace("Q", exponent).replace("C", str(rng.randint(2, 9)))
        bodies.append(r"(-1)^{n} " + look)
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


def _level_of(body: str) -> Fraction:
    """The limit of the quotient beside k, then both halves of the test with that k."""
    quotient = re.fullmatch(r"\(-1\)\^\{n\} \\left\((.*) - k\\right\)", body)[1]
    term = real_term(quotient)
    with mpmath.workdps(80):
        # An even n far out; a power of 2 is near its limit long before that.
        far = term(600 if "2^{n}" in quotient else 10**30)
        key = Fraction(mpmath.nstr(far, 40)).limit_denominator(1000)
        level = mpmath.mpf(key.numerator) / key.denominator
        sizes = [abs(term(n) - level) for n in range(20, 201)]
        falls = all(after < before for before, after in zip(sizes, sizes[1:]))
        if not falls or sizes[-1] > sizes[0] / 5:
            raise ValueError("the sizes do not fall to 0")
    return key


def _solve_typed(q: Printed) -> Fraction:
    q = asked(q)
    question = plain_text([q.stem[-1]])
    if question == FROM_Q:
        return Fraction(_first_fall(exact_term(_displayed(q).removeprefix("b_{n} = "))))
    first, body = read_series(_displayed(q))
    if question == LEVEL_Q:
        return _level_of(body)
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
    "easy": (_from_rational, _from_factorial),
    "medium": (_level_to, _from_shifted),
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


def _s07(q) -> Fraction:
    """Each printed series judged from its terms."""
    bodies = [read_series(b["tex"]) for b in q.stem if b["type"] == "math-display"]
    return Fraction(sum(settle(real_term(body), first) != "diverges" for first, body in bodies))


CHECKS["s07"] = when_asked(r"How many of these three series converge\?", _s07)
