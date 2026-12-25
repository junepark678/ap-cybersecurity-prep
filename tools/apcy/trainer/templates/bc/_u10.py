r"""What the unit 10 modules share: how a series prints, and how a solver judges one.

A solver here reads the printed term and nothing else. It does not use the rules that wrote the
question:

``ratio_limit`` takes exact values of the quotient of two terms and finds the rational function of
n that gives them all, then reads the limit from its leading terms. The terms of these templates
are built from factorials, exponentials and powers of n, whose quotient is rational in n, so the
limit is exact and the ratio test settles the series. A quotient that no rational function fits is
refused. ``confirm_by_sums`` then holds the verdict against exact partial sums.

``converges_at`` judges one end of an interval from the terms there: their signs, how fast their
size falls (measured, then compared with that power of 1/n) and, for alternating terms, whether
they decrease. The theorem used is limit comparison with a p-series, or the alternating series
test. It refuses terms of any other kind.
"""

from __future__ import annotations

import re
from collections.abc import Callable, Sequence
from dataclasses import replace
from fractions import Fraction
from math import floor
from random import Random

import mpmath

from apcy.trainer import mathread
from apcy.trainer.template import (
    Choices,
    Draft,
    Option,
    Printed,
    Reject,
    Template,
    math,
    paragraph,
    plain_text,
)
from apcy.trainer.templates.bc._shared import drawn

SUM = r"\sum_{n=1}^{\infty}"
PLACES_LINE = "Give a fraction or a decimal to three places."
AUTHOR = "sonnet-5.6"  # of the templates; a blind solver is another line


def series(body: str, first: int = 1) -> str:
    """The series from n = ``first`` with this term."""
    return rf"\sum_{{n={first}}}^{{\infty}} {body}"


def read_series(tex: str) -> tuple[int, str]:
    """A printed series as its first index and its term."""
    found = re.fullmatch(r"\\sum_\{n=(\d+)\}\^\{\\infty\} (.*)", tex)
    if found is None:
        raise ValueError(f"not a series: {tex!r}")
    return int(found[1]), found[2]


def body_of(tex: str) -> str:
    """The term of a printed series, for a question where the first index changes nothing."""
    return read_series(tex)[1]


# -- the question and its answer, on the drawing side ---------------------------


def _shown(value: Fraction, places: int) -> str:
    """An exact decimal of at most ``places`` places."""
    scaled = (value * 10**places).numerator
    whole, part = divmod(abs(scaled), 10**places)
    text = f"{'-' if value < 0 else ''}{whole}.{part:0{places}d}"
    return text.rstrip("0").rstrip(".")


def finish(draft: Draft, places: int = 3) -> Draft:
    """A typed question as it is printed. A key with no exact decimal is at least 1/20, since it is
    marked to within 0.001, and the question says how to give it. A key with one has at most
    ``places`` places and is written as that decimal. No named slip is the key cut or rounded to
    two places, which a student who has the key may type."""
    answer = draft.answer
    key = Fraction(answer.accept)
    stem = draft.stem
    rest = key.denominator
    for factor in (2, 5):
        while rest % factor == 0:
            rest //= factor
    if rest != 1:
        if abs(key) < Fraction(1, 20):
            raise Reject("too small to mark")
        stem = [*stem, paragraph(PLACES_LINE)]
    else:
        if (key * 10**places).denominator != 1:
            raise Reject("too many decimals")
        if key.denominator != 1:
            answer = replace(answer, accept=_shown(key, places))
    cut = Fraction(int(key * 100), 100)
    rounded = Fraction(floor(key * 100 + Fraction(1, 2)), 100)
    if any(Fraction(near.value) in (cut, rounded) != key for near in answer.near):
        raise Reject("a slip that is the key to two places")
    return replace(draft, stem=stem, answer=answer)


def apart(values: list[Fraction]) -> None:
    """Refuse options too close to tell apart: the engine compares numbers to about 12 places."""
    ordered = sorted(values)
    if any(high - low < Fraction(1, 10**9) for low, high in zip(ordered, ordered[1:])):
        raise Reject("two options too close")


def four(rows: list[tuple]) -> Choices:
    """Four options from rows ``(content, feedback, is key, trap)``, refused when two are alike or
    more or fewer than one is the key."""
    if len(rows) != 4 or len({str(row[0]) for row in rows}) != 4:
        raise Reject("two options alike")
    if sum(bool(row[2]) for row in rows) != 1:
        raise Reject("not one key")
    return Choices(
        tuple(
            Option(content, feedback, bool(key), None if key else trap)
            for content, feedback, key, trap in rows
        )
    )


def templates(
    typed: dict,
    choice: dict,
    solve_typed: Callable,
    solve_choice: Callable,
    seconds: dict,
    places: int = 3,
) -> list[Template]:
    """A strand's typed form ``t1`` and choice form ``t2`` from the families of each level."""

    def draw_typed(rng: Random, level: str) -> Draft:
        return finish(drawn(typed[level], rng, level), places)

    def draw_choice(rng: Random, level: str) -> Draft:
        return drawn(choice[level], rng, level)

    return [
        Template(
            key, 1, ("easy", "medium", "hard"), draw, solve, est_seconds=seconds, author=AUTHOR
        )
        for key, draw, solve in (
            ("t1", draw_typed, solve_typed),
            ("t2", draw_choice, solve_choice),
        )
    ]


def named(body: str, first: int = 1) -> str:
    """An option that is a series. In words, so it is not worked out as a number: many diverge."""
    return rf"The series \({series(body, first)}\)"


def listed(first: int, body: str) -> dict:
    """An option or a stem block that shows a series."""
    return math(series(body, first))


def n_to(power: Fraction) -> str:
    """n to a power."""
    if power == 1:
        return "n"
    if power.denominator == 1:
        return f"n^{{{power.numerator}}}"
    return f"n^{{{power.numerator}/{power.denominator}}}"


def root_of(top: int, degree: int) -> str:
    """The degree-th root of n^top."""
    inside = "n" if top == 1 else f"n^{{{top}}}"
    return rf"\sqrt{{{inside}}}" if degree == 2 else rf"\sqrt[{degree}]{{{inside}}}"


# For each look: the size where it falls to 0, the size where it does not, written at one length;
# and the exponents that make the sizes have a sum, or none. Q is the exponent, C a number.
LOOKS = {
    "sine": (r"\sin\left(\frac{C}{n^{Q}}\right)", r"\cos\left(\frac{C}{n^{Q}}\right)"),
    "cosine": (
        r"\left(1 - \cos\left(\frac{C}{n^{Q}}\right)\right)",
        r"\left(1 + \cos\left(\frac{C}{n^{Q}}\right)\right)",
    ),
    "roots": (
        r"\left(\sqrt{n^{Q} + C} - \sqrt{n^{Q}}\right)",
        r"\left(\sqrt{n^{2} + Cn} - \sqrt{n^{2}}\right)",
    ),
    "log": (r"\frac{\ln n + C}{n^{Q}}", r"\frac{n^{Q}}{\ln n + C}"),
    "power": (
        r"\left(e^{\frac{C}{n^{Q}}} - 1\right)",
        r"\left(e^{\frac{C}{n^{Q}}} + 1\right)",
    ),
    "arctan": (r"\frac{\arctan n}{n^{Q} + C}", r"\frac{n^{Q} + C}{\arctan n}"),
}


# -- reading a question, on the solving side ------------------------------------


def read_named(content) -> tuple[int, str]:
    """A series option as its first index and its term."""
    found = re.fullmatch(r"The series \\\((.*)\\\)", plain_text(content))
    if found is None:
        raise ValueError(f"not a series option: {plain_text(content)!r}")
    return read_series(found[1])


def asked(q: Printed) -> Printed:
    """The question without the line that says how to type the answer."""
    return replace(q, stem=tuple(b for b in q.stem if b.get("text") != PLACES_LINE))


# In a shape of ``known``: ``#`` is a number, ``@`` a power of x and ``~`` a place in a list.
_SLOTS = {
    "#": r"-?(?:\d+(?:\.\d+)?|\\d?frac\{-?\d+\}\{\d+\})",
    "@": r"(?:x|\\left\(x [+-] \d+\\right\))\^\{\d+\}",
    "~": r"(?:third|fourth|fifth|sixth|seventh|eighth|ninth)",
}


def known(q: Printed, shapes: Sequence[str]) -> str:
    """Every sentence of the question, refused unless the whole of it is one of these shapes."""
    said = " ".join(plain_text([b]) for b in q.stem if b["type"] == "paragraph")
    for shape in shapes:
        pattern = re.escape(shape)
        for slot, fits in _SLOTS.items():
            pattern = pattern.replace(re.escape(slot), fits)
        if re.fullmatch(pattern, said):
            return said
    raise ValueError(f"a question this does not know: {said!r}")


def exact_term(body: str) -> Callable[[int], Fraction]:
    """A printed term as an exact function of n."""
    expr = mathread.read_expr(body)
    if set(expr.variables) - {"n"}:
        raise ValueError(f"a term in more than n: {body!r}")
    return lambda n: expr.exact(n=n) if expr.variables else expr.exact()


def real_term(body: str, **constants) -> Callable:
    """A printed term as a function of n at the caller's precision."""
    expr = mathread.read_expr(body)
    if set(expr.variables) - {"n", *constants}:
        raise ValueError(f"a term in more than n: {body!r}")

    def term(n: int):
        given = {name: value for name, value in constants.items() if name in expr.variables}
        if "n" in expr.variables:
            given["n"] = n
        return expr(**given)

    return term


# -- does a series converge -----------------------------------------------------

_FAR = (10**12, 10**15)


def _power_of(size: Callable, points: tuple[int, int]) -> Fraction | None:
    """p where size(n) falls like n^-p, p a fraction with a denominator of at most 100: the same at
    two points far out. None where it does not behave so."""
    found = []
    for n in points:
        estimate = mpmath.log(size(n) / size(2 * n)) / mpmath.log(2)
        near = Fraction(mpmath.nstr(estimate, 30)).limit_denominator(100)
        if abs(estimate - mpmath.mpf(near.numerator) / near.denominator) > mpmath.mpf("1e-5"):
            return None
        found.append(near)
    return found[0] if found[0] == found[1] else None


def _p_series(size: Callable, points: tuple[int, int]) -> bool | None:
    """Whether terms of one sign that fall like a power of n add up: they do when p > 1. At p = 1
    they must be a multiple of 1/n far out, or a logarithm is hiding there."""
    p = _power_of(size, points)
    if p is None:
        return None
    if p != 1:
        return p > 1
    first, second = (n * size(n) for n in points)
    return False if abs(first / second - 1) < mpmath.mpf("1e-5") else None


def _sum_of_sizes(size: Callable) -> bool:
    """Whether sizes whose ratio tends to 1 add up. A power of n is a p-series; and what does not
    fall like one is condensed, since a sum of falling terms and the sum of 2^k size(2^k) converge
    together."""
    found = _p_series(size, _FAR)
    if found is not None:
        return found
    # Terms that are still rising this far out do not go to 0.
    if size(10**60) >= size(10**30):
        return False
    # Far out: a power of ln n over n rises for a long while before it falls.
    if any(size(m + 1) >= size(m) for m in (10**30, 10**40, 10**60)):
        raise ValueError("the terms do not fall, so they cannot be condensed")

    def condensed(k: int):
        return mpmath.ldexp(size(mpmath.ldexp(1, k)), k)

    k = 10**4
    ratio = condensed(k + 1) / condensed(k)
    # A power of k gives a ratio within a few ten-thousandths of 1, and a geometric one does not.
    if ratio < mpmath.mpf("0.999"):
        return True
    if ratio > mpmath.mpf("1.001"):
        return False
    found = _p_series(condensed, (10**7, 10**9))
    if found is None:
        raise ValueError("neither a p-series nor one after condensation")
    return found


def settle(term: Callable, first: int = 1) -> str:
    """ "absolute", "conditional" or "diverges", for terms of one sign or of alternating signs.

    The judgement rests on the ratio test, comparison with a p-series, Cauchy condensation and the
    alternating series test, each read from the terms themselves far out. A series that none of
    these settles is refused.
    """
    with mpmath.workdps(200):
        signs = [mpmath.sign(term(n)) for n in range(first + 20, first + 44)]
        if all(a == b != 0 for a, b in zip(signs, signs[1:])):
            alternating = False
        elif all(a == -b != 0 for a, b in zip(signs, signs[1:])):
            alternating = True
        else:
            raise ValueError("the signs follow no pattern this knows")

        def size(n):
            return abs(term(n))

        # The ratio test, where the ratio is away from 1. It is read at an n whose factorial the
        # reader still takes.
        n = 5 * 10**4
        ratio = size(n + 1) / size(n)
        if ratio < 1 - mpmath.mpf("1e-3"):
            return "absolute"
        if ratio > 1 + mpmath.mpf("1e-3"):
            return "diverges"
        if not alternating:
            return "absolute" if _sum_of_sizes(size) else "diverges"
        # An alternating series needs sizes that go to 0. Sizes that have stopped falling far out,
        # well above 0, do not.
        far, farther = size(_FAR[0]), size(_FAR[1])
        if far > mpmath.mpf("1e-4") and farther > far * (1 - mpmath.mpf("1e-6")):
            return "diverges"
        if _sum_of_sizes(size):
            return "absolute"
        # Far out, where a factor that rises for a while has stopped; both parities of n.
        samples = [n + step for n in (10**6, 10**9, 10**12) for step in (0, 1)]
        if any(size(n + 1) >= size(n) for n in samples):
            raise ValueError("the sizes do not fall, so the alternating series test is silent")
        # Far enough for a logarithm to have fallen, near enough for n times pi to be exact.
        if not size(10**150) < size(10**30) * mpmath.mpf("0.6"):
            raise ValueError("the sizes are not seen to go to 0")
        return "conditional"


def converges(body: str, first: int = 1) -> bool:
    """Whether the printed series converges."""
    return settle(real_term(body), first) != "diverges"


def when_asked(wording: str, check: Callable) -> Callable:
    """``check``, refused when the paragraphs of the question do not fit ``wording``.

    A check of a hand-written question reads a few numbers and a displayed formula. Without this
    it answers a question whose words were changed as if it were still the one it was written for.
    ``wording`` is a pattern for the paragraphs of the stem, one line each, with only the numbers
    the check reads left open.
    """

    def read(q):
        said = plain_text([block for block in q.stem if block["type"] == "paragraph"])
        if re.fullmatch(wording, said) is None:
            raise ValueError(f"a question this check does not know: {said!r}")
        return check(q)

    return read


# -- the quotient of two terms ------------------------------------------------


def _solution(rows: list[list[Fraction]]) -> list[Fraction] | None:
    """A solution other than zero of the homogeneous system, or None."""
    rows = [list(row) for row in rows]
    width = len(rows[0])
    pivots: list[int] = []
    for column in range(width):
        found = next((r for r in range(len(pivots), len(rows)) if rows[r][column]), None)
        if found is None:
            continue
        top = len(pivots)
        rows[top], rows[found] = rows[found], rows[top]
        rows[top] = [value / rows[top][column] for value in rows[top]]
        for r, row in enumerate(rows):
            if r != top and row[column]:
                rows[r] = [a - row[column] * b for a, b in zip(row, rows[top])]
        pivots.append(column)
    free = next((column for column in range(width) if column not in pivots), None)
    if free is None:
        return None
    values = [Fraction(0)] * width
    values[free] = Fraction(1)
    for row, column in zip(rows, pivots):
        values[column] = -row[free]
    return values


def ratio_limit(quotient: Callable[[int], Fraction], start: int = 2) -> Fraction | None:
    """The limit of an exact quotient that is a rational function of n; None if it is infinite."""
    known: dict[int, Fraction] = {}

    def at(n: int) -> Fraction:
        if n not in known:
            known[n] = quotient(n)
        return known[n]

    for degree in range(24):
        points = range(start, start + 2 * degree + 1)
        rows = [
            [
                *(Fraction(n) ** i for i in range(degree + 1)),
                *(-at(n) * n**i for i in range(degree + 1)),
            ]
            for n in points
        ]
        found = _solution(rows)
        if found is None:
            continue
        top, bottom = found[: degree + 1], found[degree + 1 :]

        def value(coefficients: list[Fraction], n: int) -> Fraction:
            return sum(c * n**i for i, c in enumerate(coefficients))

        beyond = range(points.stop, points.stop + 6)
        if any(value(top, n) != at(n) * value(bottom, n) for n in beyond):
            continue
        high = max(i for i, c in enumerate(bottom) if c)
        over = max((i for i, c in enumerate(top) if c), default=-1)
        if over > high:
            return None
        return top[over] / bottom[high] if over == high else Fraction(0)
    raise ValueError("the quotient is not a rational function this finds")


def quotient_of(term: Callable[[int], Fraction]) -> Callable[[int], Fraction]:
    """|a_{n+1} / a_n| for exact terms."""
    return lambda n: abs(term(n + 1) / term(n))


def confirm_by_sums(term: Callable[[int], Fraction], limit: Fraction | None) -> None:
    """Hold the ratio test's verdict against exact partial sums. A limit within 0.05 of 1 is left
    to the theorem: there the sums that a build can take say nothing."""
    if limit is not None and abs(limit - 1) < Fraction(1, 20):
        return
    quotient = quotient_of(term)
    if limit is None or limit > 1:
        n = next(n for n in range(2, 400, 7) if all(quotient(m) > 1 for m in range(n, n + 8)))
        if abs(term(n + 8)) <= abs(term(n)):
            raise ValueError("the terms do not grow")
        return
    bound = (1 + limit) / 2
    n = next(n for n in range(2, 420, 7) if all(quotient(m) <= bound for m in range(n, n + 20)))
    tail = sum(abs(term(m)) for m in range(n + 1, n + 21))
    if tail > abs(term(n)) * bound / (1 - bound):
        raise ValueError("the partial sums pass the bound of the tail")


# -- one end of an interval ----------------------------------------------------


def extrapolate(value: Callable[[int], mpmath.mpf], base: int = 300, count: int = 9):
    """The limit of a quantity that is a series in 1/n, by Neville's scheme at h = 0."""
    ns = [base + base * i // 2 for i in range(count)]
    steps = [mpmath.mpf(1) / n for n in ns]
    row = [value(n) for n in ns]
    for level in range(1, count):
        row = [
            (steps[i + level] * row[i] - steps[i] * row[i + 1]) / (steps[i + level] - steps[i])
            for i in range(count - level)
        ]
    return row[0]


def converges_at(term: Callable[[int], mpmath.mpf]) -> bool:
    """Whether the series converges, for terms of one sign or of signs that alternate."""
    with mpmath.workdps(60):
        signs = [mpmath.sign(term(n)) for n in range(1, 41)]
        if all(a == b != 0 for a, b in zip(signs, signs[1:])):
            alternating = False
        elif all(a == -b != 0 for a, b in zip(signs, signs[1:])):
            alternating = True
        else:
            raise ValueError("the signs follow no pattern this knows")

        def size(n: int):
            return abs(term(n))

        power = -extrapolate(lambda n: mpmath.log(size(2 * n) / size(n)) / mpmath.log(2))
        half = mpmath.nint(2 * power) / 2
        if abs(power - half) > mpmath.mpf("1e-9"):
            raise ValueError(f"the terms do not fall like a power of n: {power}")
        constant = extrapolate(lambda n: size(n) * mpmath.mpf(n) ** half)
        if not mpmath.mpf("1e-6") < constant < mpmath.mpf("1e6"):
            raise ValueError("no p-series to compare with")
        if half <= 0:
            return False
        total = mpmath.fsum(term(n) for n in range(201, 801))
        if alternating:
            if any(size(n + 1) >= size(n) for n in range(2, 300)):
                raise ValueError("the terms do not decrease")
            if abs(total) > size(201):
                raise ValueError("the partial sums pass the alternating bound")
            return True
        if half > 1:
            if abs(total) > size(200) * 200 / (half - 1) * mpmath.mpf("1.01"):
                raise ValueError("the partial sums pass the integral bound")
            return True
        if abs(total) < 200 * size(800):
            raise ValueError("the partial sums stay below those of the harmonic kind")
        return False
