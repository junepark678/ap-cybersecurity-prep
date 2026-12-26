r"""Variants for Calculus BC, ``bc-u6-sum-limit``.

``t1`` chooses the integral that a limit of sums equals: from a start, with a width that is or is
not the spacing (easy, where a typed upper limit also occurs), a number that stays inside the
function or a spacing against a width (medium), powers of k and n collected, or an integral on
[0, 1] (hard). ``t2`` chooses the limit of sums for an integral (easy, medium) and takes a typed
value, also of a sum that runs past n (hard). A chosen set is closed: its four stems print the
same numbers, and each wrong option is the answer to one of the other three.

``draw`` writes each sum from its partition. ``solve`` knows nothing of partitions: it adds the
printed terms for growing n, extrapolates, and integrates the printed integrals.
"""

from __future__ import annotations

import hashlib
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
from apcy.trainer.templates.bc import _deep as deep
from apcy.trainer.templates.bc._shared import work
from apcy.trainer.templates.bc._u6 import (
    _CONTENT,
    apart,
    by_level,
    definite,
    graph_area,
    options,
    quadrature,
    read_graph,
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


def _integral(low, high, body: str, front: str = "") -> str:
    head = f"{front} " if front else ""
    return head + definite(low, high, body)


def _ask(shown: str, question: str) -> list:
    return [math(shown, display=True), paragraph(question)]


# -- four sums and their four integrals --------------------------------------
# Each family has four limits of sums that print the same two numbers, and the integral that each
# one is. The stem is drawn from the four, evenly, and the other three are the wrong options. So
# every option is the key as often as any other, and every wrong option is one that the printed
# numbers give by a slip in reading them.
#
# A row is (sum, integral, how the sum is read, the trap of taking it for another row).


def _numbers(rng: Random, top: int) -> tuple:
    return tuple(rng.sample(range(2, top), 2))


def _started(a: int, b: int) -> str:
    return f"The points start at {a} and run over a length of {b}, in steps of \\({b}/n\\)."


def _spaced(start: int, length: int, f: str) -> list:
    """The sum on [start, start + length] with the width it has, and with 1/n for it."""
    end = start + length
    whole = f"\\({length}/n\\)"
    return [
        (f"{_started(start, length)} The factor {whole} is that width.", _integral(start, end, f)),
        (
            f"{_started(start, length)} The factor \\(1/n\\) is the width divided by {length}.",
            _integral(start, end, f, rf"\frac{{1}}{{{length}}}"),
        ),
    ]


def _interval(rng: Random) -> list:
    """f of x over an interval from a start: which number is the start, and what the width is."""
    kind = rng.choice(KINDS)
    a, b = _numbers(rng, 8)
    f = _f(kind, "x")
    rows = []
    for start, length, point in ((a, b, _point(a, b)), (b, a, _point(b, a))):
        (full, whole), (short, part) = _spaced(start, length, f)
        rows.append((_riemann(kind, point, length), whole, full, LIMITS))
        rows.append((_riemann(kind, point, 1), part, short, LIMITS))
    return rows


def _inside(rng: Random) -> list:
    """A number that stays inside the function: x stands for the rest of the point."""
    kind = rng.choice(KINDS)
    a, b = _numbers(rng, 7)
    rows = []
    for kept, length, point in ((a, b, _point(a, b)), (b, a, _point(b, a))):
        f = _f(kind, f"{kept} + x")
        said = (
            rf"Let x be \({length}k/n\), which runs from 0 to {length}; the {kept} stays inside "
            "the function."
        )
        rows.append(
            (
                _riemann(kind, point, length),
                _integral(0, length, f),
                f"{said} "
                rf"The factor \({length}/n\) is dx.",
                INSIDE,
            )
        )
        rows.append(
            (
                _riemann(kind, point, 1),
                _integral(0, length, f, rf"\frac{{1}}{{{length}}}"),
                rf"{said} The factor \(1/n\) is dx divided by {length}.",
                INSIDE,
            )
        )
    return rows


def _width(rng: Random) -> list:
    """The spacing of the points and the factor after them, alike or not."""
    kind, b = rng.choice(KINDS), rng.choice((2, 3, 4, 5, 6))
    f = _f(kind, "x")
    far = rf"With x as \({b}k/n\), from 0 to {b}, dx is \({b}/n\)"
    near = r"With x as \(k/n\), from 0 to 1, dx is \(1/n\)"
    return [
        (_riemann(kind, _ck(b), b), _integral(0, b, f), f"{far}, the factor printed.", WIDTH),
        (
            _riemann(kind, _ck(b), 1),
            _integral(0, b, f, rf"\frac{{1}}{{{b}}}"),
            rf"{far}, so the factor \(1/n\) is dx divided by {b}.",
            WIDTH,
        ),
        (
            _riemann(kind, _ck(1), b),
            _integral(0, 1, f, str(b)),
            rf"{near}, so {b} of the factor \({b}/n\) stays in front.",
            WIDTH,
        ),
        (
            _riemann(kind, _ck(b), b * b),
            _integral(0, b, f, str(b)),
            rf"{far}, so {b} of the factor \({b * b}/n\) stays in front.",
            WIDTH,
        ),
    ]


def _collected(rng: Random) -> list:
    """c^m k^p over n^(p+1): the width and the point must be taken apart."""
    p, c = rng.choice((2, 3)), rng.choice((2, 3, 4, 5))
    power = f"x^{{{p}}}"

    def total(top: int) -> str:
        return _sum(rf"\frac{{{top}k^{{{p}}}}}{{n^{{{p + 1}}}}}")

    point = rf"\(\left({c}k/n\right)^{{{p}}}\)"
    far = rf"With x as \({c}k/n\), from 0 to {c}, dx is \({c}/n\)"
    return [
        (
            total(c ** (p + 1)),
            _integral(0, c, power),
            rf"The term is {point} times \({c}/n\). {far}.",
            WIDTH,
        ),
        (
            total(c ** (p + 2)),
            _integral(0, c, power, str(c)),
            rf"The term is {point} times \({c * c}/n\). {far}, so one {c} stays in front.",
            WIDTH,
        ),
        (
            total(c**p),
            _integral(0, c, power, rf"\frac{{1}}{{{c}}}"),
            rf"The term is {point} times \(1/n\). {far}, so \(1/n\) is dx divided by {c}.",
            WIDTH,
        ),
        (
            total(c),
            _integral(0, 1, power, str(c)),
            rf"The term is \({c}(k/n)^{{{p}}}\) times \(1/n\): x is \(k/n\), from 0 to 1, "
            f"with {c} in front.",
            WIDTH,
        ),
    ]


def _squeezed(rng: Random) -> list:
    """The integral on [0, 1] that matches a sum on a longer interval."""
    kind = rng.choice(KINDS)
    a, b = _numbers(rng, 8)
    rows = []
    for start, length, point in ((a, b, _point(a, b)), (b, a, _point(b, a))):
        f = _f(kind, f"{start} + {length}x")
        said = rf"Let x be \(k/n\), from 0 to 1: the point is \({start} + {length}x\) and "
        rows.append(
            (
                _riemann(kind, point, length),
                _integral(0, 1, f, str(length)),
                rf"{said}\({length}/n\) is {length} times dx.",
                WIDTH,
            )
        )
        rows.append((_riemann(kind, point, 1), _integral(0, 1, f), rf"{said}\(1/n\) is dx.", WIDTH))
    return rows


def _integral_of(rng: Random, cases: Callable, words: str) -> Draft:
    rows = cases(rng)
    apart([quadrature(integral) for _, integral, _, _ in rows])
    at = rng.randrange(4)
    shown, key, read, _ = rows[at]
    wrong = [
        (integral, rf"{read} The integral taken is what \({other}\) equals.", trap)
        for n, (other, integral, _, trap) in enumerate(rows)
        if n != at
    ]
    return options(
        _ask(shown, WHICH_INTEGRAL), key, wrong, words, [*work(words, key), paragraph(read)]
    )


def _sum_of(rng: Random, cases: Callable, words: str) -> Draft:
    rows = cases(rng)
    apart([quadrature(integral) for _, integral, _, _ in rows])
    at = rng.randrange(4)
    key, shown, read, _ = rows[at]
    wrong = [
        (rf"\({other}\).", rf"This limit is \({integral}\). {said}", trap)
        for n, (other, integral, said, trap) in enumerate(rows)
        if n != at
    ]
    return options(
        _ask(shown, WHICH_SUM),
        rf"\({key}\).",
        wrong,
        words,
        [*work(words, key), paragraph(read)],
        words=True,
    )


# -- t1 ---------------------------------------------------------------------


def _from_points(rng: Random) -> Draft:
    words = "The first and last points give the limits, and the spacing gives dx."
    return _integral_of(rng, _interval, words)


def _kept_inside(rng: Random) -> Draft:
    words = "Name the part of the point that runs as x; the rest stays inside."
    return _integral_of(rng, _inside, words)


def _spacing(rng: Random) -> Draft:
    words = "The width outside must match the spacing of the points inside."
    return _integral_of(rng, _width, words)


def _split_term(rng: Random) -> Draft:
    words = "Split the term into a function of one point and a width."
    return _integral_of(rng, _collected, words)


def _unit_interval(rng: Random) -> Draft:
    words = "Let x be k over n: it runs from 0 to 1, and dx is 1 over n."
    return _integral_of(rng, _squeezed, words)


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
    words = "The spacing is the length over n, and the factor after the points carries the rest."
    return _sum_of(rng, _interval, words)


def _sum_widths(rng: Random) -> Draft:
    words = "The interval gives the width; the integrand takes the point."
    return _sum_of(rng, _width, words)


def _sum_inside(rng: Random) -> Draft:
    words = "Put the k-th point where x stands, together with what is added to x."
    return _sum_of(rng, _inside, words)


def _sum_powers(rng: Random) -> Draft:
    words = "Raise the whole point to the power, then multiply by the width."
    return _sum_of(rng, _collected, words)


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


def _value_longer(rng: Random) -> Draft:
    """A sum that runs past n, so that x = k/n runs past 1."""
    p, m = rng.choice((1, 2, 3)), rng.choice((2, 3))
    c = rng.choice((1, 2, 3, 4, 5, 6, 8, 9, 10, 12))
    power = "x" if p == 1 else f"x^{{{p}}}"
    top = "k" if p == 1 else f"k^{{{p}}}"
    top = top if c == 1 else f"{c}{top}"
    shown = rf"\lim_{{n \to \infty}} \sum_{{k=1}}^{{{m}n}} \frac{{{top}}}{{n^{{{p + 1}}}}}"
    key = Fraction(c * m ** (p + 1), p + 1)
    wrong = [
        (
            Fraction(c, p + 1),
            f"The sum runs to {m}n, so x = k/n runs from 0 to {m}, not 1.",
            LIMITS,
        ),
        (
            Fraction(c * m, p + 1),
            f"The longer run is not {m} times the integral from 0 to 1: the integrand grows.",
            LIMITS,
        ),
        (c * m**p, "This is the integrand at the upper limit, not the integral.", INSIDE),
        (c * m ** (p + 1), "The new power also divides.", INSIDE),
    ]
    return value_typed(
        _ask(shown, VALUE),
        key,
        [row for row in wrong if row[0] != key],
        work(
            rf"With \(x = \frac{{k}}{{n}}\) and \(dx = \frac{{1}}{{n}}\), the last term has "
            rf"\(x = {m}\).",
            rf"{_integral(0, m, power, '' if c == 1 else str(c))} = {mathwrite.number(key)}",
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
    "hard": (_value_shifted, _value_longer),
}


def draw_integral(rng: Random, level: str) -> Draft:
    return by_level(rng, T1, level)


def draw_sum(rng: Random, level: str) -> Draft:
    return by_level(rng, T2, level)


# -- solving ----------------------------------------------------------------

_HEAD = re.compile(r"\\lim_\{n \\to \\infty\} \\sum_\{k=1\}\^\{(\d*)n\} ")


def _limit_of(tex: str) -> mpmath.mpf:
    """The limit of a printed sum, from the sums at n, 2n and 4n."""
    head = _HEAD.match(tex)
    if not head:
        raise ValueError("not a limit of sums")
    term = mathread.read_expr(tex[head.end() :])
    with mpmath.workdps(30):

        def total(n):
            return mpmath.fsum(term(k=k, n=n) for k in range(1, int(head[1] or 1) * n + 1))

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


def _sum_limit(term) -> mpmath.mpf:
    """The limit of ``term(n)`` by Richardson's method on its values for growing ``n``."""
    row = [term(100 * 2**j) for j in range(6)]
    for order in range(1, len(row)):
        row = [(2**order * b - a) / (2**order - 1) for a, b in zip(row, row[1:])]
    return row[0]


def _summand(q) -> str:
    return deep.tex(q)[-1]


def _area_of_the_graph(q) -> mpmath.mpf:
    """The printed sum itself, with f read from the figure, for growing n."""
    f, xs = read_graph(SKILL, q.stem[0])
    reach, width = map(
        int,
        re.search(
            r"f\\left\(\\frac\{(\d+)k\}\{n\}\\right\)\\frac\{(\d+)\}\{n\}", _summand(q)
        ).groups(),
    )
    whole = graph_area(f, xs, 0, reach) * width / reach
    n = 3000
    near = sum(f(mpmath.mpf(reach) * k / n) for k in range(1, n + 1)) * width / n
    if abs(near - whole) > mpmath.mpf(20) / n:
        raise ValueError("the sum does not approach the area")
    return whole


def _derivative_sum(q) -> mpmath.mpf:
    values = deep.table(q)["f(x)"]
    start, reach, width = map(
        int,
        re.search(
            r"f'\\left\((\d+) \+ \\frac\{(\d+)k\}\{n\}\\right\)\\frac\{(\d+)\}\{n\}", _summand(q)
        ).groups(),
    )
    change = values[start + reach] - values[start]
    return change * mpmath.mpf(width) / reach


def _sine_average(q) -> mpmath.mpf:
    if _summand(q) != r"\lim_{n\to\infty}\frac{1}{n}\sum_{k=1}^{n}\sin\left(\frac{\pi k}{n}\right)":
        raise ValueError("another sum")
    return _sum_limit(lambda n: sum(mpmath.sin(mpmath.pi * k / n) for k in range(1, n + 1)) / n)


def _area_of_the_region(q) -> str:
    """The shaded area from the drawn polygon, against each option's sum."""
    block = q.stem[0]
    raw = (_CONTENT / SKILL / block["src"]).read_bytes()
    if hashlib.sha256(raw).hexdigest() != block["sha256"]:
        raise ValueError("the figure is not the one printed")
    points = [
        tuple(map(float, pair.split(",")))
        for pair in re.search(r'class="shade" points="([^"]+)"', raw.decode())[1].split()
    ]
    size = abs(sum(a * d - c * b for (a, b), (c, d) in zip(points, points[1:] + points[:1]))) / 2
    across = max(x for x, _ in points) - min(x for x, _ in points)
    share = size / across**2

    def same(text):
        body = text.split(r"\sum_{k=1}^{n}", 1)[1]
        width = r"\frac{1}{n}"
        weighted = body.endswith(width)
        term = body.removesuffix(width).replace(r"\frac{k}{n}", "x")
        f = deep.function(term)
        value = sum(f(mpmath.mpf(k) / 2000) for k in range(1, 2001)) / (2000 if weighted else 1)
        return abs(value - share) < 0.002

    return deep.pick(q, same)


def _quarter_disk(q) -> mpmath.mpf:
    radius, reach, width = map(
        int,
        re.search(
            r"\\sqrt\{(\d+) - \\left\(\\frac\{(\d+)k\}\{n\}\\right\)\^\{2\}\}"
            r"\\cdot\\frac\{(\d+)\}\{n\}",
            _summand(q),
        ).groups(),
    )
    return mpmath.quad(lambda x: mpmath.sqrt(radius - x**2), [0, reach]) * width / reach


def _over_n_plus(q) -> mpmath.mpf:
    (step,) = re.search(r"\\frac\{1\}\{n \+ (\d+)k\}", _summand(q)).groups()
    return _sum_limit(
        lambda n: mpmath.fsum(mpmath.mpf(1) / (n + int(step) * k) for k in range(1, n + 1))
    )


def _third_of_the_graph(q) -> mpmath.mpf:
    return mpmath.nint(_area_of_the_graph(q) * 1000) / 1000


def _exponential_sum(q) -> mpmath.mpf:
    if _summand(q) != r"\lim_{n\to\infty}\sum_{k=1}^{n}\frac{k}{n^{2}}\,e^{k^{2}/n^{2}}":
        raise ValueError("another sum")

    def term(n):
        return mpmath.fsum(
            mpmath.mpf(k) / n**2 * mpmath.exp((mpmath.mpf(k) / n) ** 2) for k in range(1, n + 1)
        )

    return _sum_limit(term)


def _upper_end(q) -> mpmath.mpf:
    (scale,) = deep.shown(q, r"\\frac\{(\d+)bk\}\{n\}\\cdot\\frac\{b\}\{n\}")
    (value,) = deep.shown(q, r"\\frac\{b\}\{n\} = (\d+)\\\)")

    def gap(b):
        n = 100000
        return int(scale) * b * b * (n + 1) / (2 * mpmath.mpf(n)) - int(value)

    return mpmath.nint(mpmath.findroot(gap, 2) * 1000) / 1000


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
    "s05": when_asked(
        r"What is \(\lim_{n\to\infty}\sum_{k=1}^{n} f\left(\frac{4k}{n}\right)\frac{4}{n}\)?",
        _area_of_the_graph,
    ),
    "s08": when_asked(
        r"What is \(\lim_{n\to\infty}\sum_{k=1}^{n} f'\left(1 + \frac{2k}{n}\right)"
        r"\frac{6}{n}\)?",
        _derivative_sum,
    ),
    "s09": when_asked(
        r"What is \(\lim_{n\to\infty}\frac{1}{n}\sum_{k=1}^{n}\sin\left(\frac{\pi k}{n}\right)\)? "
        "Give a decimal to three places.",
        _sine_average,
    ),
    "s10": when_asked("Which limit is its area?", _area_of_the_region),
    "s11": when_asked(
        r"What is \(\lim_{n\to\infty}\sum_{k=1}^{n}\sqrt{4 - \left(\frac{2k}{n}\right)^{2}}"
        r"\cdot\frac{2}{n}\)? Give a decimal to three places.",
        _quarter_disk,
    ),
    "s12": when_asked(
        r"What is \(\lim_{n\to\infty}\sum_{k=1}^{n}\frac{1}{n + 3k}\)? Give a decimal to three "
        "places.",
        _over_n_plus,
    ),
    "s13": when_asked(
        r"What is \(\lim_{n\to\infty}\sum_{k=1}^{n} f\left(\frac{6k}{n}\right)\frac{2}{n}\)? "
        "Give a decimal to three places.",
        _third_of_the_graph,
    ),
    "s14": when_asked(
        r"What is \(\lim_{n\to\infty}\sum_{k=1}^{n}\frac{k}{n^{2}}\,e^{k^{2}/n^{2}}\)? Give a "
        "decimal to three places.",
        _exponential_sum,
    ),
    "s16": when_asked(r"What is \(b\)?", _upper_end),
}
