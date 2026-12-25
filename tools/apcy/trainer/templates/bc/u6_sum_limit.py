r"""Variants for Calculus BC, ``bc-u6-sum-limit``.

``t1`` chooses the integral that a limit of sums equals: from 0 or from a start (easy, where a
typed upper limit also occurs), a number that stays inside the function or a width unlike the
spacing (medium), powers of k and n collected, or an integral on [0, 1] (hard). ``t2`` chooses
the limit of sums for an integral (easy, medium) and takes a typed value (hard).

``draw`` writes each sum from its partition. ``solve`` knows nothing of partitions: it adds the
printed terms for growing n, extrapolates, and integrates the printed integrals.
"""

from __future__ import annotations

import re
from collections.abc import Callable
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
    apart,
    by_level,
    definite,
    options,
    quadrature,
    value_typed,
    when_asked,
)

SKILL = "bc-u6-sum-limit"
AUTHOR = "sonnet-5.6"

WIDTH = "width"
LIMITS = "wrong-limits"
INSIDE = "inside-shift"

WHICH_INTEGRAL = "Which integral is equal to this limit?"
WHICH_SUM = "Which limit of sums is equal to this integral?"
VALUE = "What is the value of this limit?"


def _f(kind: str, p: str) -> str:
    """The function of the point ``p``."""
    if p == "x":
        return {
            "square": "x^{2}",
            "cube": "x^{3}",
            "root": r"\sqrt{x}",
            "sin": r"\sin x",
            "cos": r"\cos x",
            "exp": "e^{x}",
            "over": r"\frac{1}{1 + x}",
            "ln": r"\ln\left(1 + x\right)",
        }[kind]
    added = re.fullmatch(r"(\d+) \+ (.*)", p)
    above = f"{int(added[1]) + 1} + {added[2]}" if added else f"1 + {p}"
    return {
        "square": rf"\left({p}\right)^{{2}}",
        "cube": rf"\left({p}\right)^{{3}}",
        "root": rf"\sqrt{{{p}}}",
        "sin": rf"\sin\left({p}\right)",
        "cos": rf"\cos\left({p}\right)",
        "exp": f"e^{{{p}}}",
        "over": rf"\frac{{1}}{{{above}}}",
        "ln": rf"\ln\left({above}\right)",
    }[kind]


KINDS = ("square", "cube", "root", "sin", "cos", "exp", "over", "ln")


def _ck(c: int) -> str:
    """c k over n."""
    return rf"\frac{{{mathwrite.term(c, 'k')}}}{{n}}"


def _point(start: int, length: int) -> str:
    return f"{start} + {_ck(length)}" if start else _ck(length)


def _sum(body: str) -> str:
    return rf"\lim_{{n \to \infty}} \sum_{{k=1}}^{{n}} {body}"


def _riemann(kind: str, point: str, wide: int) -> str:
    return _sum(rf"{_f(kind, point)} \cdot \frac{{{wide}}}{{n}}")


def _integral(low, high, body: str, front: int = 1) -> str:
    head = "" if front == 1 else f"{front} "
    return head + definite(low, high, body)


def _ask(shown: str, question: str) -> list:
    return [math(shown, display=True), paragraph(question)]


# -- four sums and their four integrals --------------------------------------
# Each family has four limits of sums and the integral that each one is. The stem is drawn from
# the four, evenly, and the other three are the wrong options. So every option is the key as often
# as any other, and no option shows which.


def _interval(rng: Random) -> list:
    """f of x over an interval from 0 or from a start."""
    kind = rng.choice(KINDS)
    a, b = rng.sample(range(1, 8), 2)
    f = _f(kind, "x")
    return [
        (_riemann(kind, _point(a, b), b), _integral(a, a + b, f)),
        (_riemann(kind, _point(b, a), a), _integral(b, a + b, f)),
        (_riemann(kind, _ck(b), b), _integral(0, b, f)),
        (_riemann(kind, _ck(a), a), _integral(0, a, f)),
    ]


def _inside(rng: Random) -> list:
    """A number that stays inside the function, with the limits from 0 or from that number."""
    kind = rng.choice(KINDS)
    a, b = rng.sample(range(1, 7), 2)
    one, two = _f(kind, f"{a} + x"), _f(kind, f"{b} + x")
    return [
        (_riemann(kind, _point(a, b), b), _integral(0, b, one)),
        (_riemann(kind, _point(b, a), a), _integral(0, a, two)),
        (_riemann(kind, _point(2 * a, b), b), _integral(a, a + b, one)),
        (_riemann(kind, _point(2 * b, a), a), _integral(b, a + b, two)),
    ]


def _width(rng: Random) -> list:
    """The spacing of the points and the width outside, alike or not."""
    kind, b = rng.choice(KINDS), rng.choice((2, 3, 4, 5, 6))
    f = _f(kind, "x")
    return [
        (_riemann(kind, _ck(b), b), _integral(0, b, f)),
        (_riemann(kind, _ck(1), 1), _integral(0, 1, f)),
        (_riemann(kind, _ck(b), 1), _integral(0, 1, _f(kind, f"{b}x"))),
        (_riemann(kind, _ck(1), b), _integral(0, 1, f, b)),
    ]


def _collected(rng: Random) -> list:
    """c k^p over n^(p+1): the width and the point must be taken apart."""
    p, c = rng.choice((2, 3)), rng.choice((2, 3, 4, 5))
    power = f"x^{{{p}}}"

    def total(top: int) -> str:
        head = f"k^{{{p}}}" if top == 1 else f"{top}k^{{{p}}}"
        return _sum(rf"\frac{{{head}}}{{n^{{{p + 1}}}}}")

    return [
        (total(c ** (p + 1)), _integral(0, c, power)),
        (total(1), _integral(0, 1, power)),
        (total(c), _integral(0, 1, power, c)),
        (total(c ** (p + 2)), _integral(0, c, power, c)),
    ]


def _squeezed(rng: Random) -> list:
    """The integral on [0, 1] that matches a sum on a longer interval."""
    kind = rng.choice(KINDS)
    a, b = rng.sample(range(2, 8), 2)
    one, two = _f(kind, f"{a} + {b}x"), _f(kind, f"{b} + {a}x")
    return [
        (_riemann(kind, _point(a, b), b), _integral(0, 1, one, b)),
        (_riemann(kind, _point(b, a), a), _integral(0, 1, two, a)),
        (_riemann(kind, _point(a, b), 1), _integral(0, 1, one)),
        (_riemann(kind, _point(b, a), 1), _integral(0, 1, two)),
    ]


def _integral_of(rng: Random, cases: Callable, words: str, trap: str) -> Draft:
    rows = cases(rng)
    apart([quadrature(integral) for _, integral in rows])
    at = rng.randrange(4)
    shown, key = rows[at]
    wrong = [
        (integral, rf"This is what \({other}\) equals.", trap)
        for n, (other, integral) in enumerate(rows)
        if n != at
    ]
    return options(_ask(shown, WHICH_INTEGRAL), key, wrong, words, work(words, key))


def _sum_of(rng: Random, cases: Callable, words: str, trap: str) -> Draft:
    rows = cases(rng)
    apart([quadrature(integral) for _, integral in rows])
    at = rng.randrange(4)
    key, shown = rows[at]
    wrong = [
        (rf"\({other}\).", rf"This limit is \({integral}\).", trap)
        for n, (other, integral) in enumerate(rows)
        if n != at
    ]
    return options(
        _ask(shown, WHICH_SUM),
        rf"\({key}\).",
        wrong,
        words,
        work(words, key),
        words=True,
    )


# -- t1 ---------------------------------------------------------------------


def _from_points(rng: Random) -> Draft:
    words = "The point inside the function is x; its first and last values are the limits."
    return _integral_of(rng, _interval, words, LIMITS)


def _kept_inside(rng: Random) -> Draft:
    words = "Name the part of the point that runs as x; the rest stays inside."
    return _integral_of(rng, _inside, words, INSIDE)


def _spacing(rng: Random) -> Draft:
    words = "The width outside must match the spacing of the points inside."
    return _integral_of(rng, _width, words, WIDTH)


def _split_term(rng: Random) -> Draft:
    words = "Split the term into a function of one point and a width."
    return _integral_of(rng, _collected, words, WIDTH)


def _unit_interval(rng: Random) -> Draft:
    words = "Let x be k over n: it runs from 0 to 1, and dx is 1 over n."
    return _integral_of(rng, _squeezed, words, WIDTH)


def _upper_limit(rng: Random) -> Draft:
    """The upper limit that goes with a lower limit that is not 0."""
    kind = rng.choice(KINDS)
    a, length = rng.randint(1, 6), rng.randint(2, 9)
    shown = _riemann(kind, _point(a, length), length)
    stem = [
        math(shown, display=True),
        paragraph(rf"This limit equals \({definite(a, 'b', _f(kind, 'x'))}\)."),
        paragraph(r"What is \(b\)?"),
    ]
    wrong = [
        (length, rf"This is the length. The interval starts at {a}.", LIMITS),
        (a, "This is the lower limit.", LIMITS),
        (a * length, "The length is added to the start, not multiplied.", WIDTH),
    ]
    return value_typed(
        stem,
        a + length,
        wrong,
        work(
            "The points run from the lower limit, for a distance equal to the length.",
            rf"b = {a} + {length} = {a + length}",
        ),
        printed=f"{a} {length}",
    )


# -- t2 ---------------------------------------------------------------------


def _sum_points(rng: Random) -> Draft:
    words = "The width is the length over n; the k-th point is the start plus k widths."
    return _sum_of(rng, _interval, words, LIMITS)


def _sum_widths(rng: Random) -> Draft:
    words = "The interval gives the width; the integrand takes the point."
    return _sum_of(rng, _width, words, WIDTH)


def _sum_inside(rng: Random) -> Draft:
    words = "Put the k-th point where x stands, together with what is added to x."
    return _sum_of(rng, _inside, words, INSIDE)


def _sum_powers(rng: Random) -> Draft:
    words = "Raise the whole point to the power, then multiply by the width."
    return _sum_of(rng, _collected, words, WIDTH)


def _value_shifted(rng: Random) -> Draft:
    p = rng.choice((1, 2, 3, 4))
    a, length = rng.choice((-3, -2, -1, 1, 2, 3)), rng.choice((2, 3, 4, 5, 6))
    b = a + length
    point = f"{a} + {_ck(length)}"
    base = rf"\left({point}\right)"
    shown = _sum(rf"{base if p == 1 else f'{base}^{{{p}}}'} \cdot \frac{{{length}}}{{n}}")
    over = p + 1
    key = Fraction(b**over - a**over, over)
    wrong = [
        (Fraction(length**over, over), rf"The points start at {a}, not at 0.", LIMITS),
        (key / length, "The width was left out.", WIDTH),
        (Fraction(b**over, over), "The value at the lower limit was not subtracted.", LIMITS),
        (b**p - a**p, "Integrate the function before putting in the limits.", INSIDE),
        (b**over - a**over, "The new power also divides.", INSIDE),
    ]
    power = "x" if p == 1 else f"x^{{{p}}}"
    return value_typed(
        _ask(shown, VALUE),
        key,
        [row for row in wrong if row[0] != key],
        work(
            "Read the limit as an integral and evaluate that.",
            rf"{definite(a, b, power)} = {mathwrite.number(key)}",
        ),
        printed=shown,
    )


def _value_collected(rng: Random) -> Draft:
    p = rng.choice((1, 2, 3, 4))
    c = rng.choice((3, 5, 6, 7, 9, 10, 11, 12, 13, 14, 15, 18, 21, 24))
    power = "x" if p == 1 else f"x^{{{p}}}"
    top = "k" if p == 1 else f"k^{{{p}}}"
    shown = _sum(rf"\frac{{{c}{top}}}{{n^{{{p + 1}}}}}")
    key = Fraction(c, p + 1)
    wrong = [
        (Fraction(c, p), "Integrating raises the power by one before dividing.", INSIDE),
        (c, rf"This is the factor in front of \({power}\), not its integral.", INSIDE),
        (c * p, "The power was differentiated.", INSIDE),
    ]
    return value_typed(
        _ask(shown, VALUE),
        key,
        [row for row in wrong if row[0] != key],
        work(
            r"With \(x = \frac{k}{n}\) and \(dx = \frac{1}{n}\) this is an integral from 0 to 1.",
            rf"{_integral(0, 1, power, c)} = {mathwrite.number(key)}",
        ),
        printed=shown,
    )


T1 = {
    "easy": (_from_points, _upper_limit),
    "medium": (_kept_inside, _spacing),
    "hard": (_split_term, _unit_interval),
}
T2 = {
    "easy": (_sum_points, _sum_widths),
    "medium": (_sum_inside, _sum_powers),
    "hard": (_value_shifted, _value_collected),
}


def draw_integral(rng: Random, level: str) -> Draft:
    return by_level(rng, T1, level)


def draw_sum(rng: Random, level: str) -> Draft:
    return by_level(rng, T2, level)


# -- solving ----------------------------------------------------------------

_HEAD = r"\lim_{n \to \infty} \sum_{k=1}^{n} "


def _limit_of(tex: str) -> mpmath.mpf:
    """The limit of a printed sum, from the sums at n, 2n and 4n."""
    if not tex.startswith(_HEAD):
        raise ValueError("not a limit of sums")
    term = mathread.read_expr(tex.removeprefix(_HEAD))
    with mpmath.workdps(30):

        def total(n):
            return mpmath.fsum(term(k=k, n=n) for k in range(1, n + 1))

        coarse, middle, fine = total(64), total(128), total(256)
        first, second = 2 * middle - coarse, 2 * fine - middle
        return (4 * second - first) / 3


def _value_of(tex: str) -> mpmath.mpf:
    return _limit_of(tex) if tex.startswith(r"\lim") else mathread.read_expr(tex)()


def solve(q: Printed):
    question = plain_text(q.stem[-1:])
    if question == r"What is \(b\)?":
        limit = _limit_of(q.stem[0]["tex"])
        said = plain_text(q.stem[1:2])
        found = re.fullmatch(r"This limit equals \\\(\\int_\{(\d+)\}\^\{b\} (.*)\\,dx\\\)\.", said)
        low, body = int(found[1]), mathread.read_expr(found[2])
        fits = [
            b
            for b in range(low + 1, low + 13)
            if abs(mpmath.quad(lambda t: body(x=t), [low, b]) - limit) < max(1, abs(limit)) / 10**5
        ]
        (b,) = fits
        return b
    truth = _value_of(q.stem[0]["tex"])
    if question == VALUE:
        return Fraction(mpmath.nstr(truth, 9)).limit_denominator(60)
    if question not in (WHICH_INTEGRAL, WHICH_SUM):
        raise ValueError("a question this does not know")
    right = []
    for name, content in q.options:
        (tex,) = formulas(content)
        if abs(_value_of(tex) - truth) < mpmath.mpf("1e-3") * max(1, abs(truth)):
            right.append(name)
    return right


TEMPLATES = [
    Template(
        key="t1",
        version=1,
        levels=("easy", "medium", "hard"),
        draw=draw_integral,
        solve=solve,
        est_seconds={"easy": 50, "medium": 70, "hard": 100},
        author=AUTHOR,
    ),
    Template(
        key="t2",
        version=1,
        levels=("easy", "medium", "hard"),
        draw=draw_sum,
        solve=solve,
        est_seconds={"easy": 60, "medium": 80, "hard": 90},
        author=AUTHOR,
    ),
]


def _right_sum(q) -> str:
    """Each option with x cubed for f, against the right sum added up directly."""
    said = re.fullmatch(
        r"The interval \\\(\[(\d+), (\d+)\]\\\) is cut into \\\(n\\\) subintervals of "
        r"equal width\.",
        plain_text(q.stem[:1]),
    )
    low, high = int(said[1]), int(said[2])
    width = mpmath.mpf(high - low) / 7
    truth = sum((low + k * width) ** 3 for k in range(1, 8)) * width
    right = []
    for name, content in q.options.items():
        tex = re.sub(r"f\\left\((.*?)\\right\)", r"\\left(\1\\right)^{3}", content[0]["tex"])
        if abs(mathread.read_sum(tex.replace("{n}", "{7}")) - truth) < mpmath.mpf("1e-10"):
            right.append(name)
    (name,) = right
    return name


def _settled(total: Callable) -> mpmath.mpf:
    """The limit of ``total(n)`` from a few values of n, each step removing one power of 1/n."""
    values = [total(40 * 2**i) for i in range(6)]
    for power in range(1, 6):
        values = [(2**power * b - a) / (2**power - 1) for a, b in zip(values, values[1:])]
    return mpmath.nint(values[0] * 10**9) / 10**9


def _added_constant(q) -> mpmath.mpf:
    said = re.fullmatch(
        r"The function \\\(f\\\) is continuous, and "
        r"\\\(\\int_\{1\}\^\{5\} f\(x\)\\,dx = (\d+)\\\)\.",
        plain_text(q.stem[:1]),
    )
    given = int(said[1])
    # The sum of f alone tends to the integral given; the 2 is added up term by term.
    return _settled(lambda n: given + sum(mpmath.mpf(2) * 4 / n for _ in range(n)))


def _left_sum(q) -> mpmath.mpf:
    said = re.fullmatch(
        r"What is \\\(\\lim_\{n\\to\\infty\}\\sum_\{k=0\}\^\{n-1\}\\left\((\d+) \+ "
        r"\\frac\{(\d+)k\}\{n\}\\right\)\^\{(\d+)\}\\frac\{(\d+)\}\{n\}\\\)\?",
        plain_text(q.stem[-1:]),
    )
    start, step, power, width = map(int, said.groups())
    return _settled(
        lambda n: sum((start + mpmath.mpf(step) * k / n) ** power for k in range(n)) * width / n
    )


def _hidden_width(q) -> mpmath.mpf:
    said = re.fullmatch(
        r"What is \\\(\\lim_\{n\\to\\infty\}\\left\(\\frac\{n\}\{\(n\+1\)\^\{2\}\} \+ "
        r"\\frac\{n\}\{\(n\+2\)\^\{2\}\} \+ \\cdots \+ \\frac\{n\}\{\((\d+)n\)\^\{2\}\}"
        r"\\right\)\\\)\?",
        plain_text(q.stem[-1:]),
    )
    last = int(said[1]) - 1  # the last term is n over (n + k) squared with k = last * n
    return _settled(lambda n: sum(mpmath.mpf(n) / (n + k) ** 2 for k in range(1, last * n + 1)))


CHECKS = {
    "s01": when_asked(
        "Which sum adds the areas of the rectangles whose heights are the values of "
        r"\(f\) at the right ends?",
        _right_sum,
    ),
    "s02": when_asked(
        r"What is \(\lim_{n\to\infty}\sum_{k=1}^{n}\left(f\left(1 + \frac{4k}{n}\right) + 2"
        r"\right)\frac{4}{n}\)?",
        _added_constant,
    ),
    "s03": _left_sum,
    "s04": _hidden_width,
}
