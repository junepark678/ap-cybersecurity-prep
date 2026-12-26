r"""Machine checks of the hand-written questions of ``bc-u5-mvt``, which has no template.

Each check reads what the question prints, the figure's drawn graph among it, and works the
answer out numerically. A question it cannot read is refused.
"""

from __future__ import annotations

from fractions import Fraction

import mpmath

from apcy.trainer import mathread
from apcy.trainer.template import plain_text
from apcy.trainer.templates.bc._u5_u8 import asked, drawn_curve, when_asked
from apcy.trainer.templates.bc._u5_u8_read import settled

SKILL = "bc-u5-mvt"
_TEX = r"((?:(?!\\\)).)*)"
_M = r"\\\(" + _TEX + r"\\\)"


def _function(tex: str):
    expr = mathread.read_expr(tex)
    return lambda x: expr(x=x)


def _roots(gap, a, b) -> list:
    """Where ``gap`` changes sign strictly inside (a, b)."""
    points = [a + (b - a) * (i + mpmath.mpf("0.37")) / 400 for i in range(400)]
    points = [mpmath.mpf(a) + mpmath.mpf("1e-12"), *points, mpmath.mpf(b) - mpmath.mpf("1e-12")]
    found = []
    for low, high in zip(points, points[1:]):
        if gap(low) == 0:
            found.append(low)
        elif gap(low) * gap(high) < 0:
            found.append(mpmath.findroot(gap, (low, high), solver="bisect"))
    return found


def _point(f, a: int, b: int) -> float:
    """The one c in (a, b) where f' equals the average rate of change."""
    slope = (f(mpmath.mpf(b)) - f(mpmath.mpf(a))) / (b - a)
    (c,) = _roots(lambda x: mpmath.diff(f, x) - slope, a, b)
    return float(mpmath.nint(c * 10**9) / 10**9)


def _s01(q, found):
    return _point(_function(found[1]), int(found[2]), int(found[3]))


def _s04(q, found):
    return _point(_function(found[1]), int(found[2]), int(found[3]))


def _s07(q, found):
    start, value, bound, end = map(int, found.groups())
    if end <= start:
        raise ValueError("the bound gives a least value to the left")
    return value + bound * (end - start)


def _s09(q, found):
    end, first, last = map(int, found.groups())
    points = drawn_curve(SKILL, q)
    area = sum((x1 - x0) * (y0 + y1) / 2 for (x0, y0), (x1, y1) in zip(points, points[1:]))
    if abs(area - (last - first)) > 0.05:
        raise ValueError("the graph and the two values of f disagree")
    level = (last - first) / end
    met = set()
    for (x0, y0), (x1, y1) in zip(points, points[1:]):
        if abs(y1 - y0) < 1e-6:
            if abs(y0 - level) < 1e-3:
                raise ValueError("the graph lies along the level")
            continue
        t = (level - y0) / (y1 - y0)
        x = x0 + t * (x1 - x0)
        if -1e-6 <= t <= 1 + 1e-6 and 0.01 < x < end - 0.01:
            met.add(round(x, 2))
    return len(met)


def _s11(q, found):
    (table,) = [block for block in q.stem if block["type"] == "table"]
    values = [int(value) for _, value in table["rows"]]
    signs = [(b > a) - (b < a) for a, b in zip(values, values[1:])]
    moving = [s for s in signs if s]
    turns = sum(a != b for a, b in zip(moving, moving[1:]))
    # equal values with the same sign on both sides still need a zero of their own
    flat = sum(
        1
        for i, s in enumerate(signs)
        if s == 0
        and next((t for t in signs[:i][::-1] if t), 0) == next((t for t in signs[i + 1 :] if t), 0)
    )
    return turns + flat


def _s14(q, found):
    left, right = _function(found[1]), _function(found[4])
    a, join, b, width = int(found[2]), int(found[3]), int(found[5]), int(found[6])
    if width != b - a:
        raise ValueError("not the average rate of change")
    slope = (right(mpmath.mpf(b)) - left(mpmath.mpf(a))) / width
    count = sum(
        len(_roots(lambda x, f=f: mpmath.diff(f, x) - slope, low, high))
        for f, low, high in ((left, a, join), (right, join, b))
    )
    smooth = mathread.close(left(mpmath.mpf(join)), right(mpmath.mpf(join))) and mathread.close(
        mpmath.diff(left, join), mpmath.diff(right, join)
    )
    start = {
        (1, False): "There is one, though",
        (0, False): "There is none",
        (2, False): "There are two",
    }[count, smooth]
    (picked,) = [
        identifier
        for identifier, content in q.options.items()
        if content[0]["text"].startswith(start)
    ]
    return picked


def _s15(q, found):
    left, join, end = _function(found[1]), int(found[2]), int(found[3])
    if not 0 < join < end:
        raise ValueError("the pieces do not meet inside the interval")
    a = mpmath.diff(left, join)
    b = left(mpmath.mpf(join)) - a * join
    return settled(a * end + b)


def _s17(q, found) -> int:
    """The drawn graph's slope against the slope between its ends, sampled along the polyline."""
    points = drawn_curve(SKILL, q, "f")
    (x0, y0), (x1, y1) = points[0], points[-1]
    secant = (y1 - y0) / (x1 - x0)
    above = [(b[1] - a[1]) / (b[0] - a[0]) > secant for a, b in zip(points, points[1:])]
    return sum(first != second for first, second in zip(above, above[1:]))


def _s18(q, found) -> int:
    a, at_a, b, at_b = (int(found[i]) for i in (1, 2, 3, 4))
    if (int(found[5]), int(found[6])) != (a, b):
        raise ValueError("another interval")
    return (at_b - at_a) // (b - a) if (at_b - at_a) % (b - a) == 0 else (at_b - at_a) / (b - a)


def _table(q) -> list:
    (table,) = [block for block in q.stem if block["type"] == "table"]
    return table["rows"]


def _choice(q, truth: str) -> str:
    (identifier,) = [i for i, content in q.options.items() if plain_text(content) == truth]
    return identifier


def _s19(q, found) -> Fraction:
    power, a, b = (int(found[i]) for i in (1, 2, 3))
    return Fraction(b**power - a**power, b - a)


def _s25(q, found) -> int:
    power, a, c = int(found[1]), int(found[2]), int(found[4])
    if int(found[3]) != a:
        raise ValueError("another left end")
    (b,) = [
        b for b in range(a + 1, 200) if b**power - a**power == power * c ** (power - 1) * (b - a)
    ]
    return b


def _s26(q, found) -> str:
    a, start, low, high, b = (int(found[i]) for i in (1, 2, 3, 4, 5))
    return _choice(q, rf"\([{start + low * (b - a)}, {start + high * (b - a)}]\)")


def _s30(q, found) -> int:
    (first, f0, g0), (second, f1, _) = _table(q)
    if second != found[1] or first == second:
        raise ValueError("another point")
    return int(f1) - (int(f0) - int(g0))


def _s32(q, found) -> int:
    b, value, slope, a = (int(found[i]) for i in (1, 2, 3, 4))
    return value - slope * (b - a)


def _s33(q, found) -> Fraction:
    top, second, a, b, c = (int(found[i]) for i in (1, 2, 3, 4, 5))
    gap = lambda k: (  # noqa: E731
        top * c ** (top - 1)
        + second * k * c ** (second - 1)
        - Fraction(b**top + k * b**second - a**top - k * a**second, b - a)
    )
    (k,) = [k for k in (Fraction(i, 4) for i in range(-200, 201)) if gap(k) == 0]
    return k


def _s36(q, found) -> str:
    a, b = int(found[1]), int(found[2])
    rows = {int(x): (int(f), int(g)) for x, f, g in _table(q)}
    h = {x: rows[rows[x][1]][0] for x in (a, b)}
    slope = Fraction(h[b] - h[a], b - a)
    text = (
        str(slope)
        if slope.denominator == 1
        else rf"\frac{{{slope.numerator}}}{{{slope.denominator}}}"
    )
    return _choice(q, rf"\(h'(c) = {text}\)")


CHECKS = {
    "s01": when_asked(
        (
            r"Let \\\(f\(x\) = " + _TEX + r"\\\)\. The Mean Value Theorem applies to \\\(f\\\) on "
            r"\\\(\[(-?\d+), (-?\d+)\]\\\)\.",
            r"What is the value of \\\(c\\\) in \\\(\(\2, \3\)\\\) that the theorem "
            r"guarantees\?",
        ),
        _s01,
    ),
    "s04": when_asked(
        (
            r"Let \\\(f\(x\) = " + _TEX + r"\\\)\.",
            r"Find the value of \\\(c\\\) in \\\(\((-?\d+), (-?\d+)\)\\\) that satisfies the "
            r"conclusion of the Mean Value Theorem for \\\(f\\\) on \\\(\[\2, \3\]\\\)\.",
        ),
        _s04,
    ),
    "s07": when_asked(
        (
            r"The function \\\(f\\\) is differentiable for all \\\(x\\\), \\\(f\((\d+)\) = "
            r"(-?\d+)\\\), and \\\(f'\(x\) \\le (\d+)\\\) for all \\\(x\\\)\.",
            r"What is the greatest possible value of \\\(f\((\d+)\)\\\)\?",
        ),
        _s07,
    ),
    "s09": when_asked(
        (
            r"The graph of \\\(f'\\\) is shown for \\\(0 \\le x \\le (\d+)\\\), with "
            r"\\\(f\(0\) = (-?\d+)\\\) and \\\(f\(\1\) = (-?\d+)\\\)\.",
            r"How many values of \\\(c\\\) in \\\(\(0, \1\)\\\) satisfy the conclusion of the "
            r"Mean Value Theorem for \\\(f\\\) on \\\(\[0, \1\]\\\)\?",
        ),
        _s09,
    ),
    "s11": when_asked(
        (
            r"The function \\\(f\\\) is twice differentiable\. The table gives some values of "
            r"\\\(f\\\)\.",
            r"What is the least number of zeros that \\\(f'\\\) can have in \\\(\(0, "
            r"10\)\\\)\?",
        ),
        _s11,
    ),
    "s14": when_asked(
        (
            r"Let \\\(f\(x\) = "
            + _TEX
            + r"\\\) for \\\((-?\d+) \\le x \\le (-?\d+)\\\), and \\\(f\(x\) "
            r"= " + _TEX + r"\\\) for \\\(\3 < x \\le (-?\d+)\\\)\.",
            r"Which statement is true about the numbers \\\(c\\\) in \\\(\(\2, \5\)\\\) with "
            r"\\\(f'\(c\) = \\frac\{f\(\5\) - f\(\2\)\}\{(\d+)\}\\\)\?",
        ),
        _s14,
    ),
    "s15": when_asked(
        (
            r"Let \\\(f\(x\) = "
            + _TEX
            + r"\\\) for \\\(x \\le (-?\d+)\\\), and \\\(f\(x\) = ax \+ b\\\) "
            r"for \\\(x > \2\\\)\. The constants \\\(a\\\) and \\\(b\\\) are chosen so that "
            r"the Mean Value Theorem applies to \\\(f\\\) on \\\(\[0, (\d+)\]\\\)\.",
            r"What is \\\(f\(\3\)\\\)\?",
        ),
        _s15,
    ),
    "s17": when_asked(
        (
            r"The function \\\(f\\\) is differentiable, and its graph is shown for "
            r"\\\(0 \\le x \\le 6\\\) with the line through its end points\.",
            r"For how many values of \\\(c\\\) in \\\(\(0, 6\)\\\) is the tangent line at "
            r"\\\(x = c\\\) parallel to that line\?",
        ),
        _s17,
    ),
    "s18": asked(
        r"The function \(f\) is differentiable for all \(x\), \(f(§) = §\), and \(f(§) = §\).",
        r"The Mean Value Theorem guarantees a number \(c\) in \((§, §)\) with \(f'(c) = k\). "
        r"What is \(k\)?",
        check=_s18,
    ),
    "s19": asked(
        r"Rolle's theorem is to be used for \(f(x) = x^{§} - kx\) on \([§, §]\). What must "
        r"the constant \(k\) be?",
        check=_s19,
    ),
    "s25": asked(
        r"For \(f(x) = x^{§}\) on \([§, b]\), where \(b > §\), the Mean Value Theorem's "
        r"number is \(c = §\). What is \(b\)?",
        check=_s25,
    ),
    "s26": asked(
        r"A function \(f\) is differentiable for all \(x\), \(f(§) = §\), and \(§ \le f'(x) "
        r"\le §\). Which gives all the values that \(f(§)\) can have?",
        check=_s26,
    ),
    "s30": asked(
        r"The functions \(f\) and \(g\) are differentiable, and \(f'(x) = g'(x)\) for all "
        r"\(x\). What is \(g(§)\)?",
        check=_s30,
    ),
    "s32": asked(
        r"A function \(f\) is differentiable for all \(x\), \(f(§) = §\), and \(f'(x) \le "
        r"§\). What is the least possible value of \(f(§)\)?",
        check=_s32,
    ),
    "s33": asked(
        r"For the function \(f(x) = x^{§} + kx^{§}\) on \([§, §]\), \(c = §\) is a number "
        r"given by the Mean Value Theorem. What is \(k\)?",
        check=_s33,
    ),
    "s36": asked(
        r"The functions \(f\) and \(g\) are differentiable for all \(x\), and \(h(x) = "
        r"f(g(x))\). Which must be true for some \(c\) in \((§, §)\)?",
        check=_s36,
    ),
}
