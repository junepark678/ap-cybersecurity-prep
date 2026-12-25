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
from apcy.trainer.templates.bc._shared import work
from apcy.trainer.templates.bc._u6 import (
    by_level,
    definite,
    options,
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
DEFINES = r"With \(f(x)\) for the integrand, which of these is what this integral means?"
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
    """Three of one kind and one of the other."""
    converges = rng.random() < 0.5
    mine, others = (finite, infinite) if converges else (infinite, finite)
    right = rng.choice(mine)
    wrong = [
        (rf"The integral \({tex}\)", "Find the antiderivative and take the limit.", RULE)
        for tex in rng.sample(others, 3)
    ]
    ask = CONVERGES_ASKED if converges else DIVERGES_ASKED
    return options(
        [paragraph(ask)],
        rf"The integral \({right}\)",
        wrong,
        "Compare the power with 1.",
        [paragraph("A power of x settles by comparing with 1."), math(right, display=True)],
        identity=f"{ask} {right} {sorted(row[0] for row in wrong)}",
        words=True,
    )


def _which_tail(rng: Random) -> Draft:
    start = rng.choice((1, 2, 3))
    c = rng.choice((2, 3, 4, 5))

    def integral(body: str) -> str:
        return definite(start, INF, body)

    finite = [
        integral(rf"\frac{{{c}}}{{x^{{2}}}}"),
        integral(rf"\frac{{{c}}}{{x^{{3}}}}"),
        integral(rf"\frac{{{c}}}{{x\sqrt{{x}}}}"),
        integral(_exp(c)),
        integral(rf"\frac{{{c}}}{{x^{{2}} + {c}}}"),
    ]
    infinite = [
        integral(rf"\frac{{{c}}}{{x}}"),
        integral(rf"\frac{{{c}}}{{\sqrt{{x}}}}"),
        integral(rf"\frac{{{c}}}{{x + {c}}}"),
        integral(rf"\frac{{{c}}}{{\sqrt[3]{{x^{{2}}}}}}"),
        integral(rf"\frac{{{mathwrite.term(c, 'x')}}}{{x^{{2}} + {c}}}"),
    ]
    return _which(rng, finite, infinite)


def _which_endpoint(rng: Random) -> Draft:
    top = rng.choice((1, 2, 3, 4))
    c = rng.choice((2, 3, 4, 5))

    def integral(body: str) -> str:
        return definite(0, top, body)

    finite = [
        integral(rf"\frac{{{c}}}{{\sqrt{{x}}}}"),
        integral(rf"\frac{{{c}}}{{\sqrt[3]{{x}}}}"),
        integral(rf"\frac{{{c}}}{{\sqrt[3]{{x^{{2}}}}}}"),
        integral(rf"\frac{{{c}}}{{\sqrt[4]{{x^{{3}}}}}}"),
    ]
    infinite = [
        integral(rf"\frac{{{c}}}{{x}}"),
        integral(rf"\frac{{{c}}}{{x^{{2}}}}"),
        integral(rf"\frac{{{c}}}{{x\sqrt{{x}}}}"),
        integral(rf"\frac{{{c}}}{{x^{{3}}}}"),
    ]
    return _which(rng, finite, infinite)


# -- t2 medium --------------------------------------------------------------


def _limit(letter: str, to: str, lower: str, upper: str) -> str:
    return rf"\lim_{{{letter} \to {to}}} {definite(lower, upper, 'f(x)')}"


def _means(tex: str, case: int, rows: list) -> Draft:
    """``rows`` holds the expressions that are right in cases 0, 1 and 2, and one never right.
    Each of the three says when it is right, and the last says what is wrong with it."""
    key = rf"\({rows[case][0]}\)."
    wrong = [
        (rf"\({text}\).", f"That fits {says}. {rows[case][1]}" if n < 3 else says, trap)
        for n, (text, _, says, trap) in enumerate(rows)
        if n != case
    ]
    return options(
        [math(tex, display=True), paragraph(DEFINES)],
        key,
        wrong,
        rows[case][1],
        [paragraph("Find where the integral is improper first."), paragraph(key)],
        words=True,
    )


def _bad_point(rng: Random) -> Draft:
    """The integrand has no value at the lower end, the upper end or a point between."""
    a = rng.randint(-3, 3)
    b = a + rng.randint(3, 6)
    m = rng.randint(a + 1, b - 1)
    case = rng.randrange(3)
    c = rng.choice((1, 2, 3, 4, 5, 6))
    under = (
        mathwrite.shift("x", a),
        mathwrite.linear(-1, b),
        mathwrite.shift("x", m) if m else "x",
    )[case]
    root = rf"\sqrt[3]{{{under}}}" if case == 2 else rf"\sqrt{{{under}}}"
    tex = definite(a, b, rf"\frac{{{c}}}{{{root}}}")
    split = f"{_limit('s', f'{m}^{{-}}', str(a), 's')} + {_limit('t', f'{m}^{{+}}', 't', str(b))}"
    once = (
        rf"\lim_{{h \to 0^{{+}}}} \left({definite(a, mathwrite.linear(-1, m, 'h'), 'f(x)')} + "
        rf"{definite(mathwrite.linear(1, m, 'h'), b, 'f(x)')}\right)"
    )
    rows = [
        (
            _limit("t", f"{a}^{{+}}", "t", str(b)),
            f"The integrand has no value at x = {a}: come to it from inside.",
            f"an integrand with no value at x = {a}",
            ENDS,
        ),
        (
            _limit("t", f"{b}^{{-}}", str(a), "t"),
            f"The integrand has no value at x = {b}: come to it from inside.",
            f"an integrand with no value at x = {b}",
            ENDS,
        ),
        (
            split,
            f"Split at x = {m}; each side gets a limit of its own.",
            f"an integrand with no value at x = {m}",
            ENDS,
        ),
        (once, "", "One shared letter lets the two sides cancel: each needs its own limit.", LIMIT),
    ]
    return _means(tex, case, rows)


def _unbounded(rng: Random) -> Draft:
    """An interval that runs on to the right, to the left or both ways."""
    k = rng.randint(-5, 5)
    case = rng.randrange(3)
    c, d = rng.choice((1, 2, 3, 4, 5, 6)), rng.choice((1, 2, 3, 4, 5, 7, 9, 10))
    low, high = ((k, INF), ("-" + INF, k), ("-" + INF, INF))[case]
    tex = definite(low, high, rf"\frac{{{c}}}{{x^{{2}} + {d}}}")
    right = _limit("t", INF, str(k), "t")
    left = _limit("t", "-" + INF, "t", str(k))
    both = f"{_limit('s', '-' + INF, 's', str(k))} + {_limit('t', INF, str(k), 't')}"
    together = _limit("t", INF, "-t", "t")
    rows = [
        (
            right,
            "The interval starts at a number and runs on to the right.",
            "an interval that runs on to the right only",
            LIMIT,
        ),
        (
            left,
            "The interval runs on to the left and stops at a number.",
            "an interval that runs on to the left only",
            LIMIT,
        ),
        (
            both,
            "Both ends are infinite: split anywhere and take two limits.",
            "an interval with both ends infinite",
            LIMIT,
        ),
        (together, "", "One letter for both ends lets the two sides cancel.", LIMIT),
    ]
    return _means(tex, case, rows)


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


def _tail_value(rng: Random) -> Draft:
    a = rng.randint(-3, 3)
    sign, diverges = _kind(rng)
    gap = rng.choice((1, 2, 3, 4))
    size = rng.choice((2, 3, 4, 5, 6, 8, 10, 12))
    line = mathwrite.shift("x", a) if a else "x"
    wrapped = rf"\left({line}\right)" if a else "x"
    if diverges:
        if rng.random() < 0.5:
            below, c = wrapped, size * gap
        else:
            below, c = rf"\sqrt{{{line}}}", size * gap
    else:
        p = rng.choice((2, 3))
        below = rf"{wrapped}^{{{p}}}"
        c = size * (p - 1) * gap ** (p - 1)
    other = rng.choice((1, -1)) * (size * 2 if size % 2 or rng.random() < 0.5 else size // 2)
    tex = definite(a + gap, INF, _over_power(c, below, sign))
    words = "Integrate up to a letter and take the limit."
    return _verdict(tex, size, sign, other, diverges, words)


T1 = {
    "easy": (_power_tail, _exp_tail),
    "medium": (_endpoint, _arctan_tail),
    "hard": (_x_exp_tail, _substitution_tail, _interior),
}
T2 = {
    "easy": (_which_tail, _which_endpoint),
    "medium": (_bad_point, _unbounded),
    "hard": (_power_at_end, _tail_value),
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


_LIMIT = re.compile(r"\\lim_\{[st] \\to (.*?)\} \\int_\{(.*?)\}\^\{(.*?)\} f\(x\)")


def _solve_means(q: Printed) -> list[str]:
    low, high, body = _DEFINITE.fullmatch(q.stem[0]["tex"]).groups()
    expr = mathread.read_expr(body)
    if INF in low + high:
        bad = []
    else:
        bad = [int(x) for x in _singular(lambda x: expr(x=x), int(low), int(high))]
    right = []
    for name, content in q.options:
        found = _LIMIT.findall(plain_text(content))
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
    if question == DEFINES:
        return _solve_means(q)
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
        r"p > \frac{1}{2}": lambda p: p > Fraction(1, 2),
        "p < 1": lambda p: p < 1,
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


CHECKS = {
    "s02": when_asked(
        "How many liters leak out if the leak goes on at this rate for all later time?",
        _whole_leak,
    ),
    "s03": when_asked(r"What is \(p\)?", _power_for),
    "s04": _both_converge,
}
