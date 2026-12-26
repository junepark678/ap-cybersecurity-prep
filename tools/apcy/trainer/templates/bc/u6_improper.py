r"""Variants for Calculus BC, ``bc-u6-improper``.

``t1``: a power or an exponential over an infinite interval (easy, typed), an endpoint where the
integrand grows without bound or an arctangent tail (medium), x times an exponential, a
substitution under the limit or a point inside the interval (hard). ``t2`` is chosen: which
integral converges or diverges (easy), the limit that defines the integral (medium), a value or
"it diverges" (hard).

``draw`` uses the antiderivatives. ``solve`` integrates the printed integrand in the logarithm of
the distance to the difficulty, and watches the pieces to see whether they die away.
"""

from __future__ import annotations

import re
from fractions import Fraction
from random import Random

import mpmath

from apcy.trainer import mathread, mathwrite
from apcy.trainer.template import (
    Draft,
    Printed,
    Template,
    formulas,
    math,
    paragraph,
    plain_text,
)
from apcy.trainer.templates.bc import _deep as deep
from apcy.trainer.templates.bc._shared import work
from apcy.trainer.templates.bc._u6 import (
    by_level,
    definite,
    graph_area,
    options,
    read_graph,
    scaled,
    two_by_two,
    value_typed,
    when_asked,
)

SKILL = "bc-u6-improper"
AUTHOR = "sonnet-5.6"

LIMIT = "no-limit"
ENDS = "ignored-point"
RULE = "p-rule"

VALUE = "What is the value of this integral?"
BEST = "Which of these is true of this integral?"
DIVERGES = "It diverges."
CONVERGES_ASKED = "Which of these integrals converges?"
DIVERGES_ASKED = "Which of these integrals diverges?"
DEFINES = r"Which is the definition of \({}\) as an improper integral?"
INF = r"\infty"


def _typed(tex: str, key, mistakes: list, words: str) -> Draft:
    return value_typed(
        [math(tex, display=True), paragraph(VALUE)],
        key,
        mistakes,
        work(words, rf"{tex} = {mathwrite.number(Fraction(key))}"),
        printed=tex,
    )


def _exp(k) -> str:
    """e to the power -kx."""
    return "e^{-x}" if k == 1 else f"e^{{-{k}x}}"


def _scaled_exp(c: int, k: int, x: str = "") -> str:
    return f"{'' if c == 1 else c}{x}{_exp(k)}"


# -- t1 ---------------------------------------------------------------------


def _power_tail(rng: Random) -> Draft:
    p, a, c = rng.choice((2, 3, 4, 5, 6)), rng.choice((1, 2, 3)), rng.randint(1, 12)
    key = Fraction(c, (p - 1) * a ** (p - 1))
    tex = definite(a, INF, rf"\frac{{{c}}}{{x^{{{p}}}}}")
    wrong = [
        (-key, "The value at the lower limit is subtracted from 0.", LIMIT),
        (Fraction(c, (p + 1) * a ** (p + 1)), "Integrating raises the power -p by one.", RULE),
        (Fraction(c, a**p), "This is the integrand at the lower limit.", LIMIT),
        (Fraction(c, a ** (p - 1)), "The new power also divides.", RULE),
    ]
    return _typed(tex, key, wrong, "Integrate to b, then let b grow: the part at b goes to 0.")


def _exp_tail(rng: Random) -> Draft:
    k, c = rng.choice((2, 4, 5, 8, 10)), rng.randint(1, 30)
    key = Fraction(c, k)
    tex = definite(0, INF, _scaled_exp(c, k))
    wrong = [
        (-key, "The value at 0 is subtracted from the limit, which is 0.", LIMIT),
        (c * k, "The antiderivative divides by the rate.", RULE),
        (c, "The factor from the exponent is missing.", RULE),
    ]
    return _typed(tex, key, wrong, "Integrate to b, then let b grow: the exponential goes to 0.")


def _endpoint(rng: Random) -> Draft:
    """A power below 1 at 0, with a limit that has a whole root."""
    kind = rng.choice(("half", "third", "two"))
    c = rng.randint(1, 8)
    root = rng.choice((1, 2, 3, 4, 5) if kind == "half" else (1, 2, 3))
    if kind == "half":
        a, below, key = root**2, r"\sqrt{x}", Fraction(2 * c * root)
        naive, low = Fraction(c * root), Fraction(c, root)
    elif kind == "third":
        a, below, key = root**3, r"\sqrt[3]{x}", Fraction(3 * c * root**2, 2)
        naive, low = Fraction(c * root**2), Fraction(c, root)
    else:
        a, below, key = root**3, r"\sqrt[3]{x^{2}}", Fraction(3 * c * root)
        naive, low = Fraction(c * root), Fraction(c, root**2)
    tex = definite(0, a, rf"\frac{{{c}}}{{{below}}}")
    wrong = [
        (naive, "Divide by the new power.", RULE),
        (low, "This is the integrand at the upper limit.", ENDS),
        (-key, "Take the value at the lower limit from the value at the upper one.", RULE),
        (
            naive * (naive / key),
            "Integrating divides by the new power, not multiplies by it.",
            RULE,
        ),
    ]
    return _typed(tex, key, wrong, "Integrate from t to the limit, then let t go to 0.")


def _arctan_tail(rng: Random) -> Draft:
    a = rng.choice((2, 3, 4, 5))
    both = rng.random() < 0.5
    low = rf"-{INF}" if both else "0"
    half = Fraction(1) if both else Fraction(1, 2)
    # The number before pi is right or a times it, so its size says nothing.
    sizes = [rng.choice((1, 2, 3, 4))]
    sizes.append(sizes[0] * a)
    rng.shuffle(sizes)
    size, other = sizes
    c = size * a

    def form(front: int, part: Fraction) -> str:
        value = front * part
        top = scaled(value.numerator, r"\pi")
        if value.denominator == 1:
            return top
        return rf"\frac{{{top}}}{{{value.denominator}}}"

    key, wrong = two_by_two(
        form,
        (
            size,
            other,
            rf"An antiderivative is \(\frac{{1}}{{{a}}}\arctan\frac{{x}}{{{a}}}\).",
            RULE,
        ),
        (
            half,
            half / 2 if rng.random() < 0.5 else half * 2,
            "Read the arctangent at both ends: it runs to half of pi each way.",
            LIMIT,
        ),
    )
    tex = definite(low, INF, rf"\frac{{{c}}}{{x^{{2}} + {a * a}}}")
    return options(
        [math(tex, display=True), paragraph(VALUE)],
        key,
        wrong,
        "The arctangent tends to half of pi.",
        work("Use the arctangent and its limits.", rf"{tex} = {key}"),
    )


def _x_exp_tail(rng: Random) -> Draft:
    k, c = rng.choice((2, 4, 5)), rng.choice((1, 2, 3, 4, 6, 8, 10, 12, 16, 20))
    key = Fraction(c, k * k)
    tex = definite(0, INF, _scaled_exp(c, k, "x"))
    wrong = [
        (Fraction(c, k), "Parts divides by the rate twice.", RULE),
        (-key, "The sign: the part at infinity is 0 and the part at 0 is subtracted.", LIMIT),
        (c * k * k, "Each antiderivative divides by the rate.", RULE),
        (0, r"\(x e^{-kx}\) going to 0 does not make the area 0.", LIMIT),
    ]
    return _typed(tex, key, wrong, "Use parts; x times the exponential goes to 0.")


def _substitution_tail(rng: Random) -> Draft:
    m, d = rng.randint(0, 3), rng.randint(1, 9)
    c = rng.randint(2, 40)
    low = m * m + d
    key = Fraction(c, 2 * low)
    tex = definite(
        m, INF, rf"\frac{{{mathwrite.term(c, 'x')}}}{{\left(x^{{2}} + {d}\right)^{{2}}}}"
    )
    wrong = [
        (Fraction(c, low), r"\(du = 2x\,dx\), so a half comes out.", RULE),
        (-key, "The value at the lower limit is subtracted from 0.", LIMIT),
        (Fraction(c, 2 * low**2), "Integrating raises the power -2 to -1.", RULE),
        (Fraction(c, 2 * d), rf"The lower limit is x = {m}, so u starts at {low}.", LIMIT),
    ]
    return _typed(tex, key, wrong, "Put u = x squared plus the constant, limits included.")


def _said(value) -> str:
    return rf"It equals \({mathwrite.number(Fraction(value))}\)."


def _verdict(tex: str, size: int, sign: int, other: int, diverges: bool, words: str) -> Draft:
    """Every set has a number, its negative, one more number and "it diverges", and each of the
    first two and the last is right equally often."""
    said = DIVERGES if diverges else _said(sign * size)
    rows = [
        (_said(size), "Follow the signs through both limits.", LIMIT),
        (_said(-size), "Follow the signs through both limits.", LIMIT),
        (_said(other), "Take the limit of the whole antiderivative, factor included.", RULE),
        (DIVERGES, "Each limit is finite here.", RULE),
    ]
    if diverges:
        blows = "The antiderivative grows without bound at a limit."
        rows = [(text, blows, ENDS) for text, _, _ in rows]
    return options(
        [math(tex, display=True), paragraph(BEST)],
        said,
        [row for row in rows if row[0] != said],
        words,
        [paragraph(words), paragraph(said)],
        words=True,
    )


def _kind(rng: Random) -> tuple:
    """(the sign of the integrand, whether it diverges), each of three cases as often."""
    case = rng.randrange(3)
    sign = rng.choice((1, -1)) if case == 2 else (1, -1)[case]
    return sign, case == 2


def _over_power(c: int, below: str, sign: int) -> str:
    return rf"{'-' if sign < 0 else ''}\frac{{{c}}}{{{below}}}"


def _interior(rng: Random) -> Draft:
    """A point inside the interval where the integrand grows without bound."""
    m = rng.randint(-2, 3)
    sign, diverges = _kind(rng)
    one, two = rng.sample((1, 2, 3), 2)
    base = rng.choice((1, 2, 3, 4))
    line = mathwrite.shift("x", m) if m else "x"
    wrapped = rf"\left({line}\right)" if m else "x"
    # An exponent of -4/3 diverges; its antiderivative read straight across gives the same size.
    power = 4 if diverges else 2
    c = base * one * two if diverges else base
    size = 3 * base * (one + two)
    other = sign * rng.choice((1, -1)) * 3 * base * abs(two - one)
    below = rf"\sqrt[3]{{{wrapped}^{{{power}}}}}"
    tex = definite(m - one**3, m + two**3, _over_power(c, below, sign))
    words = "Split at the bad point and take a limit on each side."
    return _verdict(tex, size, sign, other, diverges, words)


# -- t2 easy ----------------------------------------------------------------


def _which(rng: Random, finite: list, infinite: list) -> Draft:
    """Three of one kind and one of the other, from ``(integral, why)`` rows. Every option says
    what its own integral does."""
    converges = rng.random() < 0.5
    mine, others = (finite, infinite) if converges else (infinite, finite)
    right, why = rng.choice(mine)
    wrong = [(rf"The integral \({tex}\)", says, RULE) for tex, says in rng.sample(others, 3)]
    ask = CONVERGES_ASKED if converges else DIVERGES_ASKED
    return options(
        [paragraph(ask)],
        rf"The integral \({right}\)",
        wrong,
        why,
        [paragraph(why), math(right, display=True)],
        identity=f"{ask} {right} {sorted(row[0] for row in wrong)}",
        words=True,
    )


def _which_tail(rng: Random) -> Draft:
    start = rng.choice((1, 2, 3))
    c = rng.choice((2, 3, 4, 5))

    def integral(body: str) -> str:
        return definite(start, INF, body)

    def above(power: str) -> str:
        return rf"This one converges: the power of \(x\) is \({power}\), which is above 1."

    def below(power: str) -> str:
        return rf"This one diverges: the power of \(x\) is \({power}\), which is not above 1."

    half = "" if c == 2 else mathwrite.number(Fraction(c, 2))

    finite = [
        (integral(rf"\frac{{{c}}}{{x^{{2}}}}"), above("2")),
        (integral(rf"\frac{{{c}}}{{x^{{3}}}}"), above("3")),
        (integral(rf"\frac{{{c}}}{{x\sqrt{{x}}}}"), above(r"\frac{3}{2}")),
        (
            integral(_exp(c)),
            rf"This one converges: an antiderivative is a multiple of \({_exp(c)}\), "
            "which tends to 0.",
        ),
        (
            integral(rf"\frac{{{c}}}{{x^{{2}} + {c}}}"),
            rf"This one converges: the integrand is less than \(\frac{{{c}}}{{x^{{2}}}}\), "
            "and the power 2 is above 1.",
        ),
    ]
    infinite = [
        (
            integral(rf"\frac{{{c}}}{{x}}"),
            rf"This one diverges: an antiderivative is \({c}\ln x\), which grows without bound.",
        ),
        (integral(rf"\frac{{{c}}}{{\sqrt{{x}}}}"), below(r"\frac{1}{2}")),
        (
            integral(rf"\frac{{{c}}}{{x + {c}}}"),
            rf"This one diverges: an antiderivative is \({c}\ln\left(x + {c}\right)\), "
            "which grows without bound.",
        ),
        (integral(rf"\frac{{{c}}}{{\sqrt[3]{{x^{{2}}}}}}"), below(r"\frac{2}{3}")),
        (
            integral(rf"\frac{{{mathwrite.term(c, 'x')}}}{{x^{{2}} + {c}}}"),
            rf"This one diverges: an antiderivative is \({half}\ln\left(x^{{2}} + {c}\right)\), "
            "which grows without bound.",
        ),
    ]
    return _which(rng, finite, infinite)


def _which_endpoint(rng: Random) -> Draft:
    """Roots stand on both sides, so that the look of an integrand does not tell which is which."""
    top = rng.choice((1, 2, 3, 4))
    c = rng.choice((2, 3, 4, 5))

    def integral(body: str) -> str:
        return definite(0, top, body)

    def under(power: str) -> str:
        return rf"This one converges: near 0 the power of \(x\) is \({power}\), below 1."

    def over(power: str) -> str:
        return rf"This one diverges: near 0 the power of \(x\) is \({power}\), not below 1."

    finite = [
        (integral(rf"\frac{{{c}}}{{\sqrt{{x}}}}"), under(r"\frac{1}{2}")),
        (integral(rf"\frac{{{c}}}{{\sqrt[3]{{x}}}}"), under(r"\frac{1}{3}")),
        (integral(rf"\frac{{{c}}}{{\sqrt[3]{{x^{{2}}}}}}"), under(r"\frac{2}{3}")),
        (integral(rf"\frac{{{c}}}{{\sqrt[4]{{x^{{3}}}}}}"), under(r"\frac{3}{4}")),
    ]
    infinite = [
        (
            integral(rf"\frac{{{c}}}{{x}}"),
            rf"This one diverges: an antiderivative is \({c}\ln x\), which has no bound near 0.",
        ),
        (integral(rf"\frac{{{c}}}{{x^{{2}}}}"), over("2")),
        (integral(rf"\frac{{{c}}}{{\sqrt{{x^{{3}}}}}}"), over(r"\frac{3}{2}")),
        (integral(rf"\frac{{{c}}}{{\sqrt[3]{{x^{{4}}}}}}"), over(r"\frac{4}{3}")),
        (integral(rf"\frac{{{c}}}{{\sqrt[3]{{x^{{5}}}}}}"), over(r"\frac{5}{3}")),
    ]
    return _which(rng, finite, infinite)


# -- t2 medium --------------------------------------------------------------


def _limit(letter: str, to: str, lower: str, upper: str) -> str:
    return rf"\lim_{{{letter} \to {to}}} {definite(lower, upper, 'f(x)')}"


def _means(minus: str, low, high, body: str, case: int, rows: list) -> Draft:
    """``rows`` holds four (expression, feedback on it), and ``case`` is the one that is right.
    The integrand stands on its own, so that a minus in front of the integral cannot be read
    into it."""
    key = rf"\({rows[case][0]}\)."
    wrong = [
        (rf"\({text}\).", said, trap) for n, (text, said, trap) in enumerate(rows) if n != case
    ]
    why = rows[case][1]
    return options(
        [
            math(f"f(x) = {body}", display=True),
            paragraph(DEFINES.format(minus + definite(low, high, "f(x)"))),
        ],
        key,
        wrong,
        why,
        [paragraph(why), paragraph(key)],
        words=True,
    )


def _bad_point(rng: Random) -> Draft:
    """The integrand has no value at the lower end, the upper end or a point between, and its
    top is 0 at another of these numbers: each stem prints both."""
    a = rng.randint(-3, 3)
    b = a + rng.randint(3, 6)
    m = rng.randint(a + 1, b - 1)
    case = rng.randrange(3)
    c = rng.choice((1, 2, 3, 4, 5, 6))
    zero = rng.choice((a, b)) if case == 2 else m
    under = (
        mathwrite.shift("x", a),
        mathwrite.linear(-1, b),
        mathwrite.shift("x", m) if m else "x",
    )[case]
    root = rf"\sqrt[3]{{{under}}}" if case == 2 else rf"\sqrt{{{under}}}"
    line = mathwrite.shift("x", zero) if zero else "x"
    top = line if c == 1 else rf"{c}x" if not zero else rf"{c}\left({line}\right)"
    body = rf"\frac{{{top}}}{{{root}}}"
    split = f"{_limit('s', f'{m}^{{-}}', str(a), 's')} + {_limit('t', f'{m}^{{+}}', 't', str(b))}"
    once = (
        rf"\lim_{{h \to 0^{{+}}}} \left({definite(a, mathwrite.linear(-1, m, 'h'), 'f(x)')} + "
        rf"{definite(mathwrite.linear(1, m, 'h'), b, 'f(x)')}\right)"
    )
    bad = (a, b, m)[case]
    here = f"The bottom is 0 at x = {bad}, and at x = {zero} only the top is."
    rows = [
        (
            _limit("t", f"{a}^{{+}}", "t", str(b)),
            f"{here} The limit belongs where the integrand has no value.",
            ENDS,
        ),
        (
            _limit("t", f"{b}^{{-}}", str(a), "t"),
            f"{here} The limit belongs where the integrand has no value.",
            ENDS,
        ),
        (split, f"{here} Split where the bottom is 0, with a limit on each side.", ENDS),
        (once, f"{here} One shared letter lets two sides cancel: each needs its own.", LIMIT),
    ]
    return _means("", a, b, body, case, rows)


def _unbounded(rng: Random) -> Draft:
    """An interval that runs on to one side or both, with or without a minus in front, which
    turns the limits of every piece round."""
    k = rng.randint(-5, 5)
    c, d = rng.choice((1, 2, 3, 4, 5, 6)), rng.choice((1, 2, 3, 4, 5, 7, 9, 10))
    body = rf"\frac{{{c}}}{{x^{{2}} + {d}}}"
    turned = rng.random() < 0.5
    minus = "-" if turned else ""
    front = "With the minus in front, the limits of each piece are turned round."
    plain = "A letter takes the place of the end that runs on, and the other limit stays put."
    order = front if turned else plain
    if rng.randrange(3) == 0:
        low, high = "-" + INF, INF
        natural = f"{_limit('s', '-' + INF, 's', str(k))} + {_limit('t', INF, str(k), 't')}"
        backwards = f"{_limit('s', '-' + INF, str(k), 's')} + {_limit('t', INF, 't', str(k))}"
        one = "Both ends run on: each takes a letter of its own, or the sides can cancel."
        rows = [
            (natural, order, LIMIT),
            (backwards, order, LIMIT),
            (_limit("t", INF, "-t", "t"), f"{one} {order}", LIMIT),
            (_limit("t", INF, "t", "-t"), f"{one} {order}", LIMIT),
        ]
        case = 1 if turned else 0
    else:
        up = rng.random() < 0.5
        low, high = (k, INF) if up else ("-" + INF, k)
        rows = []
        for to in (INF, "-" + INF):
            for forward in (True, False):
                limits = (str(k), "t") if forward else ("t", str(k))
                said = []
                if (to == INF) != up:
                    said.append(rf"The end that runs on is \({INF if up else '-' + INF}\).")
                if forward != (up != turned):
                    said.append(order)
                rows.append((_limit("t", to, *limits), " ".join(said) or order, LIMIT))
        case = (0 if up else 2) + (0 if up != turned else 1)
    return _means(minus, low, high, body, case, rows)


# -- t2 hard ----------------------------------------------------------------


def _power_at_end(rng: Random) -> Draft:
    a = rng.randint(-2, 3)
    sign, diverges = _kind(rng)
    base, root = rng.choice((1, 2, 3, 4)), rng.choice((1, 2, 3))
    line = mathwrite.shift("x", a) if a else "x"
    wrapped = rf"\left({line}\right)" if a else "x"
    index = rng.choice((2, 3))
    size = index * base * root
    if index == 2:
        below = rf"\sqrt{{{wrapped}^{{3}}}}" if diverges else rf"\sqrt{{{line}}}"
    else:
        below = rf"\sqrt[3]{{{wrapped}^{{{4 if diverges else 2}}}}}"
    if diverges:
        # With these numerators the antiderivative at the upper limit alone has the same size.
        c = base * root**2
    else:
        c = base
    other = rng.choice((1, -1)) * (size * 2 if rng.random() < 0.5 else base * root)
    tex = definite(a, a + root**index, _over_power(c, below, sign))
    words = "Put a letter in place of the bad end and take the limit."
    return _verdict(tex, size, sign, other, diverges, words)


def _split_tail(rng: Random) -> Draft:
    """Partial fractions on an infinite interval: each logarithm grows without bound, and their
    difference settles. With an x on top the integrand is like 1 over x far out, and does not."""
    a = rng.randint(-3, 3)
    apart_by, gap = rng.choice((2, 3, 4, 6)), rng.choice((1, 2, 3, 4, 6))
    b = a + apart_by
    size = rng.choice((1, 2, 3, 4, 5))
    sign, diverges = _kind(rng)
    ratio = Fraction(gap + apart_by, gap)

    def said(front: int) -> str:
        if ratio.denominator == 1:
            body = str(ratio)
        else:
            body = rf"\left({mathwrite.number(ratio)}\right)"
        return rf"It equals \({mathwrite.term(front, rf'\ln {body}')}\)."

    top = size if diverges else size * apart_by
    above = mathwrite.term(top, "x") if diverges else str(top)
    bottom = mathwrite.polynomial({2: 1, 1: -(a + b), 0: a * b})
    tex = definite(b + gap, INF, rf"{'-' if sign < 0 else ''}\frac{{{above}}}{{{bottom}}}")
    key = DIVERGES if diverges else said(sign * size)
    other = rng.choice((1, -1)) * size * apart_by
    rows = [
        (said(size), "Follow the signs through both limits.", LIMIT),
        (said(-size), "Follow the signs through both limits.", LIMIT),
        (
            said(other),
            rf"The partial fractions carry \(\frac{{1}}{{{apart_by}}}\) of the top.",
            RULE,
        ),
        (DIVERGES, "Each logarithm grows without bound, but their difference settles.", RULE),
    ]
    if diverges:
        far = "Far out the integrand is like a multiple of 1 over x, so the logarithms add up."
        rows = [(text, far, ENDS) for text, _, _ in rows]
    words = "Split into partial fractions, join the logarithms, and then take the limit."
    return options(
        [math(tex, display=True), paragraph(BEST)],
        key,
        [row for row in rows if row[0] != key],
        words,
        [paragraph(words), paragraph(key)],
        words=True,
    )


T1 = {
    "easy": (_power_tail, _exp_tail),
    "medium": (_endpoint, _arctan_tail),
    "hard": (_x_exp_tail, _substitution_tail, _interior),
}
T2 = {
    "easy": (_which_tail, _which_endpoint),
    "medium": (_bad_point, _unbounded),
    "hard": (_power_at_end, _split_tail),
}


def draw_value(rng: Random, level: str) -> Draft:
    return by_level(rng, T1, level)


def draw_behaviour(rng: Random, level: str) -> Draft:
    return by_level(rng, T2, level)


# -- solving ----------------------------------------------------------------

_DEFINITE = re.compile(r"\\int_\{(.*?)\}\^\{(.*?)\} (.*)\\,dx")


def _end(tex: str):
    if tex == INF:
        return mpmath.inf
    if tex == "-" + INF:
        return -mpmath.inf
    return mathread.read_expr(tex)()


def _singular(f, low, high) -> list:
    """The whole numbers in the interval where the integrand grows without bound."""

    def big(x):
        try:
            return abs(f(x))
        except (mathread.ReadError, ZeroDivisionError, ValueError):
            return mpmath.inf

    found = []
    for n in range(-40, 41):
        if low <= n <= high:
            near = [x for x in (n - mpmath.mpf("1e-18"), n + mpmath.mpf("1e-18")) if low < x < high]
            if any(big(x) > 1e5 for x in near):
                found.append(mpmath.mpf(n))
    return found


def _side(f, point, direction: int, reach) -> tuple:
    """The integral from a bad point (or towards infinity) over a length ``reach``, taken in the
    logarithm of the distance, with whether it settles."""
    tail = point is None

    def piece(low, high):
        def inside(u):
            step = mpmath.exp(u)
            x = reach + direction * step if tail else point + direction * step
            return f(x) * step

        return mpmath.quad(inside, [low, high], method="gauss-legendre", maxdegree=4)

    if tail:
        edges = (-40, -12, -5, -1, 2, 4, 6, 10, 15, 20, 30, 40)
    else:
        edges = (-40, -30, -20, -12, -7, -3, mpmath.log(reach))
    pieces = [piece(a, b) for a, b in zip(edges, edges[1:])]
    if not tail:
        pieces = pieces[::-1]
    far = [abs(value) for value in pieces[1:]]
    settles = far[-1] < mpmath.mpf("1e-6") or far[-1] < far[-2] / 2
    total = sum(pieces)
    if settles and tail:
        total += piece(40, 120)
    if settles and not tail:
        # Closer to the point than 25 digits can tell apart.
        with mpmath.workdps(48):
            total += piece(-90, -40)
    return total, settles


def _integrate(tex: str) -> tuple:
    """(value, whether the integral converges)."""
    low, high, body = _DEFINITE.fullmatch(tex).groups()
    expr = mathread.read_expr(body)

    def f(x):
        return expr(x=x) if expr.variables else expr()

    low, high = _end(low), _end(high)
    with mpmath.workdps(25):
        if low == -mpmath.inf:
            left, one = _side(f, None, -1, 0)
            right, two = _side(f, None, 1, 0)
            return left + right, one and two
        bad = _singular(f, low, high)
        if high == mpmath.inf:
            if bad:
                raise ValueError("a bad point under an infinite interval")
            return _side(f, None, 1, low)
        if not bad:
            return mpmath.quad(f, [low, high]), True
        (m,) = bad
        total, settles = mpmath.mpf(0), True
        for direction, length in ((-1, m - low), (1, high - m)):
            if length > 0:
                value, fine = _side(f, m, direction, length)
                total, settles = total + value, settles and fine
        return total, settles


def _inside(text: str) -> str:
    return text.removeprefix(r"The integral \(").removesuffix(r"\)")


def solve_value(q: Printed):
    question = plain_text(q.stem[-1:])
    value, settles = _integrate(q.stem[0]["tex"])
    if question == VALUE:
        if not settles:
            raise ValueError("this diverges")
        if not q.options:
            return Fraction(mpmath.nstr(value, 12)).limit_denominator(1000)
        right = []
        for name, content in q.options:
            (tex,) = formulas(content)
            if abs(mathread.read_expr(tex)() - value) < mpmath.mpf("1e-6") * max(1, abs(value)):
                right.append(name)
        return right
    if question != BEST:
        raise ValueError("a question this does not know")
    right = []
    for name, content in q.options:
        text = plain_text(content)
        if text == DIVERGES:
            if not settles:
                right.append(name)
        else:
            stated = re.fullmatch(r"It equals \\\((.*)\\\)\.", text)
            number = mathread.read_expr(stated[1])()
            if settles and abs(number - value) < mpmath.mpf("1e-6") * max(1, abs(value)):
                right.append(name)
    return right


_DEFINED = re.compile(
    r"Which is the definition of \\\((-?)\\int_\{(.*?)\}\^\{(.*?)\} f\(x\)\\,dx\\\) "
    r"as an improper integral\?"
)
_LIMIT = re.compile(r"\\lim_\{[st] \\to (.*?)\} \\int_\{(.*?)\}\^\{(.*?)\} f\(x\)")


def _solve_means(q: Printed, asked: re.Match) -> list[str]:
    shown, _ = q.stem
    body = shown["tex"].removeprefix("f(x) = ")
    if body == shown["tex"]:
        raise ValueError(f"the integrand is not defined: {body!r}")
    minus, low, high = asked.groups()
    # A minus in front turns the limits of every piece round.
    turned = minus == "-"
    expr = mathread.read_expr(body)
    if INF in low + high:
        bad = []
    else:
        bad = [int(x) for x in _singular(lambda x: expr(x=x), int(low), int(high))]
    right = []
    for name, content in q.options:
        found = _LIMIT.findall(plain_text(content))
        if turned:
            # Read each piece the other way round, and compare as for the integral itself.
            found = [(to, upper, lower) for to, lower, upper in found]
        if low == "-" + INF and high == INF:
            fine = (
                len(found) == 2
                and found[0][:2] == (low, "s")
                and found[1][0::2] == (high, "t")
                and found[0][2] == found[1][1]
            )
        elif high == INF:
            fine = found == [(high, low, "t")]
        elif low == "-" + INF:
            fine = found == [(low, "t", high)]
        elif turned:
            raise ValueError("a form this does not know")
        elif bad == [int(low)]:
            fine = found == [(f"{low}^{{+}}", "t", high)]
        elif bad == [int(high)]:
            fine = found == [(f"{high}^{{-}}", low, "t")]
        else:
            (m,) = bad
            fine = found == [(f"{m}^{{-}}", low, "s"), (f"{m}^{{+}}", "t", high)]
        if fine:
            right.append(name)
    return right


def solve_behaviour(q: Printed):
    question = plain_text(q.stem[-1:])
    if question in (CONVERGES_ASKED, DIVERGES_ASKED):
        wanted = question == CONVERGES_ASKED
        return [
            name
            for name, content in q.options
            if _integrate(_inside(plain_text(content)))[1] == wanted
        ]
    asked = _DEFINED.fullmatch(question)
    if asked:
        return _solve_means(q, asked)
    return solve_value(q)


TEMPLATES = [
    Template(
        key="t1",
        version=1,
        levels=("easy", "medium", "hard"),
        draw=draw_value,
        solve=solve_value,
        est_seconds={"easy": 70, "medium": 90, "hard": 120},
        author=AUTHOR,
    ),
    Template(
        key="t2",
        version=1,
        levels=("easy", "medium", "hard"),
        draw=draw_behaviour,
        solve=solve_behaviour,
        est_seconds={"easy": 60, "medium": 60, "hard": 100},
        author=AUTHOR,
    ),
]


def _whole_leak(q) -> mpmath.mpf:
    said = re.fullmatch(
        r"Oil leaks from a tank at \\\(r\(t\) = (\d+)e\^\{-t/(\d+)\}\\\) liters per hour, where "
        r"\\\(t\\\) is the time in hours since the leak began\.",
        plain_text(q.stem[:1]),
    )
    start, slow = map(int, said.groups())
    total = mpmath.quad(lambda t: start * mpmath.exp(-t / slow), [0, mpmath.inf])
    return mpmath.nint(total * 10**9) / 10**9


def _power_for(q) -> mpmath.mpf:
    said = re.fullmatch(
        r"For a constant \\\(p\\\), \\\(\\int_\{1\}\^\{\\infty\} \\frac\{1\}\{x\^\{p\}\}\\,dx = "
        r"(\d+)\\\)\.",
        plain_text(q.stem[:1]),
    )
    # With u = ln x the integral is that of e^((1 - p)u) from 0 on.
    found = mpmath.findroot(
        lambda p: mpmath.quad(lambda u: mpmath.exp((1 - p) * u), [0, mpmath.inf]) - int(said[1]),
        mpmath.mpf("1.3"),
    )
    return mpmath.nint(found * 10**6) / 10**6


def _both_converge(q) -> str:
    """The option that holds at exactly the powers where both integrals stay finite."""
    said = re.fullmatch(
        r"Which describes all values of \\\(p\\\) for which both \\\(\\int_\{0\}\^\{1\} "
        r"x\^\{-p\}\\,dx\\\) and \\\(\\int_\{1\}\^\{\\infty\} x\^\{-(\d+)p\}\\,dx\\\) converge\?",
        plain_text(q.stem),
    )
    times = int(said[1])
    means = {
        r"\frac{1}{2} < p < 1": lambda p: Fraction(1, 2) < p < 1,
        "p > 1": lambda p: p > 1,
        r"p < \frac{1}{2}": lambda p: p < Fraction(1, 2),
        "There is no such value of \\(p\\).": lambda p: False,
    }

    def stays(p: Fraction) -> bool:
        # A power converges near 0 when it is above -1, and far out when it is below -1.
        return -p > -1 and -times * p < -1

    samples = [Fraction(n, 12) for n in range(-24, 37)]
    right = []
    for name, content in q.options.items():
        holds = means[content[0].get("tex") or content[0]["text"]]
        if all(holds(p) == stays(p) for p in samples):
            right.append(name)
    (name,) = right
    return name


def _from_marked_point(q) -> mpmath.mpf:
    """c from the drawn curve, then the integral by quadrature."""
    (curve,), _ = deep.drawn_points(SKILL, q.stem[0])
    c = {round(y * x**2, 1) for x, y in curve}
    if len(c) > 3 or max(c) - min(c) > 0.4:
        raise ValueError("the curve is not c over x squared")
    c = mpmath.nint(sum(c) / len(c))
    low, _, _, _ = deep.integral(deep.tex(q)[-1])
    return mpmath.nint(mpmath.quad(lambda x: c / x**2, [int(low), mpmath.inf]) * 10**8) / 10**8


def _holds_the_asymptote(q) -> str:
    _, lines = deep.drawn_points(SKILL, q.stem[0])

    def holds(text):
        low, high, _, _ = deep.integral(text)
        return int(low) <= lines["x"] <= int(high)

    return deep.pick(q, holds)


def _graph_then_tail(q) -> mpmath.mpf:
    f, xs = read_graph(SKILL, q.stem[0])
    (end,) = deep.shown(q, r"For \\\(x > (\d+)\\\)")
    (tail,) = deep.shown(q, r"f\(x\) = (\\frac\{\d+\}\{x\^\{\d\}\})")
    rest = mpmath.quad(deep.function(tail), [int(end), mpmath.inf])
    return mpmath.nint((graph_area(f, xs, 0, int(end)) + rest) * 10**8) / 10**8


def _start_of_tail(q) -> mpmath.mpf:
    (printed,) = [t for t in deep.tex(q) if r"\int" in t]
    _, _, body, _ = deep.integral(printed)
    f = deep.function(body)
    (value,) = deep.shown(q, r"\\,dx = ([\d.]+)\\\)")

    def gap(k):
        return mpmath.quad(f, [k, mpmath.inf]) - mpmath.mpf(value)

    return mpmath.nint(mpmath.findroot(gap, 1.5) * 10**8) / 10**8


def _both_ends(q) -> mpmath.mpf:
    """After x = t squared, so that the end at 0 is smooth."""
    found = re.fullmatch(r"\\int_\{0\}\^\{\\infty\} \\frac\{dx\}\{(.*)\}", deep.tex(q)[-1])
    bottom = deep.function(found[1])

    def f(x):
        return 1 / bottom(x)

    return mpmath.quad(lambda t: 2 * t * f(t**2), [mpmath.mpf("1e-12"), 1, mpmath.inf])


def _change_to_the_line(q) -> mpmath.mpf:
    (curve,), lines = deep.drawn_points(SKILL, q.stem[0])
    low, _, body, _ = deep.integral(deep.tex(q)[-1])
    first, start = curve[0]
    if round(first) != int(low):
        raise ValueError("the curve starts elsewhere")
    if body != "f'(x)" or abs(curve[-1][1] - lines["y"]) > 1:
        raise ValueError("another integrand, or a curve that does not near its line")
    return lines["y"] - round(start)


def _rate_of_decay(q) -> mpmath.mpf:
    (shift,) = deep.shown(q, r"e\^\{\(k - (\d+)\)x\}")
    (value,) = deep.shown(q, r"\\,dx = (\d+)\\\)")

    def gap(k):
        return mpmath.quad(lambda x: mpmath.exp((k - int(shift)) * x), [0, mpmath.inf]) - int(value)

    return mpmath.nint(mpmath.findroot(gap, int(shift) - 0.3) * 10**8) / 10**8


def _arctangent_tail(q) -> mpmath.mpf:
    """With f(x) = f(a) + x - a, which increases without bound."""
    at, start = deep.shown(q, r"f\((\d+)\) = (\d+)\\\)")
    low, high, body, _ = deep.integral(deep.tex(q)[-1])
    if body != r"\frac{f'(x)}{1 + \left(f(x)\right)^{2}}" or low != at or high != r"\infty":
        raise ValueError("another integral")
    return mpmath.quad(lambda x: 1 / (1 + (int(start) + x - int(at)) ** 2), [int(low), mpmath.inf])


CHECKS = {
    "s02": when_asked(
        "How many liters leak out if the leak goes on at this rate for all later time?",
        _whole_leak,
    ),
    "s03": when_asked(r"What is \(p\)?", _power_for),
    "s04": _both_converge,
    "s05": when_asked(
        r"What is \(\int_{2}^{\infty} f(x)\,dx\)?",
        _from_marked_point,
        r"The graph shows \(f(x) = \frac{c}{x^{2}}\), where \(c\) is a constant.",
    ),
    "s07": when_asked(
        "Which of these integrals is improper?",
        _holds_the_asymptote,
        r"The graph of \(f\) is shown. The dashed line is a vertical asymptote.",
    ),
    "s09": when_asked(
        r"What is \(\int_{0}^{\infty} f(x)\,dx\)?",
        _graph_then_tail,
        r"The graph shows \(f\) for \(0 \le x \le 2\). For \(x > 2\), \(f(x) = "
        r"\frac{16}{x^{3}}\).",
    ),
    "s11": when_asked(r"What is \(k\)?", _start_of_tail),
    "s13": when_asked(
        r"What is \(\int_{0}^{\infty} \frac{dx}{\sqrt{x}\,(x + 1)}\)? Give a decimal to three "
        "places.",
        _both_ends,
    ),
    "s14": when_asked(
        r"What is \(\int_{2}^{\infty} f'(x)\,dx\)?",
        _change_to_the_line,
        r"The graph shows \(f\) for \(x \ge 2\). \(f'\) is continuous, and the "
        r"dashed line is a horizontal asymptote.",
    ),
    "s16": when_asked(
        r"What is \(k\)? Give a fraction or a decimal.",
        _rate_of_decay,
        r"For a constant \(k\), \(\int_{0}^{\infty} e^{(k - 2)x}\,dx = 4\).",
    ),
    "s17": when_asked(
        r"What is \(\int_{2}^{\infty} \frac{f'(x)}{1 + \left(f(x)\right)^{2}}\,dx\)? Give a "
        "decimal to three places.",
        _arctangent_tail,
        r"\(f\) has a continuous derivative, \(f(2) = 1\), and \(f(x)\) increases without bound "
        r"as \(x \to \infty\).",
    ),
}
