"""Machine checks of the hand-written questions of ``bc-u2-differentiability``.

Each reads the printed question and finds the answer numerically: one-sided difference quotients at
a tiny step for slopes, and nearby values for continuity. That shows what the values do close to the
point; it does not prove a limit, and these formulas have no hidden oscillation.
"""

from __future__ import annotations

import re
from fractions import Fraction

import mpmath

from apcy.trainer import mathread
from apcy.trainer.template import formulas, plain_text
from apcy.trainer.templates.bc._depth622 import (
    ends,
    graphs,
    option,
    page,
    sides,
)
from apcy.trainer.templates.bc._shared import (
    function_of_x,
    graph_side,
    graph_value,
    match,
    read_cases,
    segments,
)

STEP = mpmath.mpf("1e-25")
CLOSE = mpmath.mpf("1e-12")


def _fraction(value: mpmath.mpf) -> str:
    return str(Fraction(float(value)).limit_denominator(1000))


def _slopes(function, a) -> tuple:
    """The left and right difference quotients of a function at a."""
    return (
        (function(a) - function(a - STEP)) / STEP,
        (function(a + STEP) - function(a)) / STEP,
    )


def _s02(q) -> str:
    match(
        r"At how many values of \\\(x\\\) with \\\(0 < x < 8\\\) is \\\(f\\\) not "
        r"differentiable\?",
        plain_text([q.stem[-1]]),
    )
    pieces = segments(q.stem[0]["long_description"])
    half = Fraction(1, 2)
    count = 0
    for x in sorted({end for piece in pieces for end in (piece[0], piece[2]) if 0 < end < 8}):
        value = graph_value(pieces, x)
        left, right = (graph_side(pieces, x, side) for side in (-1, 1))
        if value is None or not value == left == right:
            count += 1
        elif value - graph_value(pieces, x - half) != graph_value(pieces, x + half) - value:
            count += 1
    return str(count)


def _s04(q) -> str:
    _, rows = read_cases(formulas([q.stem[0]])[0])
    at = int(
        match(
            r"For what value of \\\(b\\\) is \\\(f\\\) differentiable at \\\(x = (\d+)\\\)\?",
            plain_text([q.stem[-1]]),
        )[1]
    )
    left, right = (mathread.read_expr(formula) for formula, _ in rows)
    with mpmath.workdps(60):
        # the left piece is linear in a and b, so both conditions are a linear system
        def gaps(a, b):
            piece = lambda x: left(x=x, a=a, b=b)  # noqa: E731
            return (
                piece(at) - right(x=at),
                _slopes(piece, at)[0] - mpmath.diff(lambda x: right(x=x), at),
            )

        base = gaps(0, 0)
        by_a, by_b = gaps(1, 0), gaps(0, 1)
        matrix = mpmath.matrix([[by_a[i] - base[i], by_b[i] - base[i]] for i in (0, 1)])
        _, b = mpmath.lu_solve(matrix, mpmath.matrix([-base[0], -base[1]]))
        return _fraction(b)


def _s05(q) -> str:
    _, rows = read_cases(formulas([q.stem[0]])[0])
    match(
        r"The function \\\(f\\\) is differentiable at \\\(x = c\\\)\. What is \\\(m\\\)\?",
        plain_text([q.stem[-1]]),
    )
    left, right = (mathread.read_expr(formula) for formula, _ in rows)
    with mpmath.workdps(60):

        def gaps(c, m):
            return [
                left(x=c) - right(x=c, m=m),
                mpmath.diff(lambda x: left(x=x), c) - mpmath.diff(lambda x: right(x=x, m=m), c),
            ]

        _, m = mpmath.findroot(gaps, (mpmath.mpf(1), mpmath.mpf(1)))
        return _fraction(m)


def _s08(q) -> str:
    inside = match(r"Let \\\(h\(x\) = \|(.*)\|\\\)\.", plain_text([q.stem[0]]))[1]
    points = [
        int(point)
        for point in match(
            r"At which of \\\(x = (-?\d+)\\\) and \\\(x = (-?\d+)\\\) is \\\(h\\\) not "
            r"differentiable\?",
            plain_text([q.stem[-1]]),
        ).groups()
    ]
    function = function_of_x(inside)
    with mpmath.workdps(60):
        sharp = []
        for point in points:
            left, right = _slopes(lambda x: abs(function(x)), point)
            if abs(left - right) > CLOSE:
                sharp.append(point)
    said = {
        (): "At neither of them",
        (points[0],): rf"At \(x = {points[0]}\) only",
        (points[1],): rf"At \(x = {points[1]}\) only",
        tuple(points): "At both of them",
    }[tuple(sharp)]
    (found,) = (i for i, content in q.options.items() if plain_text(content) == said)
    return found


def _s09(q) -> str:
    asked = match(
        r"For what value of \\\(c\\\) is \\\(f\(x\) = \(x \+ c\)\|(\d+)x - (\d+)\|\\\) "
        r"differentiable at \\\(x = (\d+)\\\)\?",
        plain_text([q.stem[-1]]),
    )
    slope, down, at = map(int, asked.groups())
    with mpmath.workdps(60):

        def gap(c):
            left, right = _slopes(lambda x: (x + c) * abs(slope * x - down), at)
            return right - left

        zero, one = gap(0), gap(1)
        return _fraction(mpmath.nint(-zero / (one - zero)))


def _s11(q) -> str:
    formula = match(
        r"At what value of \\\(x\\\) is \\\(f\(x\) = (.*)\\\) not differentiable\?",
        plain_text([q.stem[-1]]),
    )[1]
    function = function_of_x(formula)
    with mpmath.workdps(60):
        sharp = []
        for tenth in range(-200, 201):
            x = mpmath.mpf(tenth) / 10
            left, right = _slopes(function, x)
            if abs(left - right) > CLOSE:
                sharp.append(x)
        (only,) = sharp
        return _fraction(only)


def _s12(q) -> str:
    formula, at = match(
        r"For \\\(f\(x\) = \|(.*)\|\\\), what is the right-hand derivative at \\\(x = (\d+)\\\), "
        r"which is \\\(\\lim_\{h \\to 0\^\{\+\}\} \\frac\{f\(\2 \+ h\) - f\(\2\)\}\{h\}\\\)\?",
        plain_text([q.stem[-1]]),
    ).groups()
    inside = function_of_x(formula)
    with mpmath.workdps(60):
        _, right = _slopes(lambda x: abs(inside(x)), int(at))
        return _fraction(mpmath.nint(right))


FIG = r"FIGURE (.*)"
NEAR = Fraction(1, 10**6)
X = r"\\\(x = (-?\d+)\\\)"


def _graph_slopes(pieces: list, x) -> tuple:
    """The slopes of a drawn graph just left and just right of x."""
    found = []
    for side in (-1, 1):
        one, two = (graph_value(pieces, x + side * NEAR * k) for k in (1, 2))
        found.append((two - one) / (side * NEAR))
    return tuple(found)


def _smooth_at(pieces: list, x) -> bool:
    left, right = sides(pieces, x)
    here = graph_value(pieces, x)
    one, two = _graph_slopes(pieces, x)
    return left == right == here and one == two


def _option_point(q, good) -> str:
    """The one option naming a point for which ``good`` holds."""
    (only,) = (
        name
        for name, content in q.options.items()
        if good(Fraction(match(X, plain_text(content))[1]))
    )
    return only


def _s13(q) -> str:
    (said,) = page(
        q,
        FIG,
        r"At which of these values of \\\(x\\\) is \\\(f\\\) continuous but not differentiable\?",
    )
    pieces = graphs(said)["f"]

    def bent(x):
        left, right = sides(pieces, x)
        one, two = _graph_slopes(pieces, x)
        return left == right == graph_value(pieces, x) and one != two

    return _option_point(q, bent)


def _s14(q) -> str:
    said, *asked = page(
        q,
        FIG,
        r"The curved part of the graph is the parabola \\\(y = x\^\{2\}\\\)\. At which of "
        + rf"{X}, {X} and {X} is \\\(f\\\) differentiable\?",
    )
    end = r"\((-?\d+), (-?\d+)\)"
    text = said.replace("−", "-")
    parts = []
    for kind, a, b, c, d in re.findall(
        rf"(a straight segment|the parabola y = x²) from {end} to {end}", text
    ):
        if kind == "a straight segment":
            x1, y1, x2, y2 = (Fraction(v) for v in (a, b, c, d))
            line = lambda x, x1=x1, y1=y1, m=(y2 - y1) / (x2 - x1): y1 + m * (x - x1)  # noqa: E731
        else:
            line = lambda x: x * x  # noqa: E731
        parts.append((Fraction(a), Fraction(c), line))

    def at(x):
        return next(f for low, high, f in parts if low <= x <= high)(x)

    smooth = []
    for x in map(Fraction, asked):
        left = (at(x) - at(x - NEAR)) / NEAR
        right = (at(x + NEAR) - at(x)) / NEAR
        if abs(left - right) < Fraction(1, 1000):
            smooth.append(x)
    (only,) = smooth
    return option(q, rf"At \\\(x = {only}\\\) only")


def _s15(q) -> str:
    left_out_one, left_out_two, said, one, two = page(
        q,
        r"The function \\\(f\\\) is continuous for all \\\(x\\\)\. The graph shows "
        r"\\\(f'\(x\)\\\) for every \\\(x\\\) from \\\(-?\d+\\\) to -?\d+ except "
        rf"{X} and {X}, where it says nothing\.",
        FIG,
        rf"At which of {X} and {X} is \\\(f\\\) not differentiable\?",
    )
    if {left_out_one, left_out_two} != {one, two}:
        raise ValueError("the points asked for are not the ones the graph leaves out")
    pieces = graphs(said)["f'"]
    broken = [x for x in (one, two) if len(set(sides(pieces, int(x)))) > 1]
    if len(broken) == 1:
        return option(q, rf"At \\\(x = {broken[0]}\\\) only")
    return option(q, "At both of them" if broken else "At neither of them")


def _s16(q) -> str:
    said, at = page(q, r"The graph of \\\(f'\\\) is shown\.", FIG, rf"Which is true at {X}\?")
    pieces = graphs(said)["f'"]
    left, right = sides(pieces, int(at))
    one, two = _graph_slopes(pieces, int(at))
    if not (left == right == graph_value(pieces, int(at)) and one != two):
        raise ValueError("not a corner of the derivative")
    return option(q, r"\\\(f\\\) is differentiable there, but \\\(f'\\\) is not\.")


def _s17(q) -> str:
    _, said, at = page(
        q,
        r"(The graph of \\\(f\\\) is shown\.)",
        FIG,
        r"Consider three statements about \\\(x = (\d+)\\\)\. I: \\\(f\\\) has a limit there\. "
        r"II: \\\(f\\\) is continuous there\. III: \\\(f\\\) is differentiable there\. "
        r"Which are true\?",
    )
    pieces = graphs(said.split("; a single closed point")[0] + ".")["f"]
    found = re.search(r"a single closed point at \((\d+), (\d+)\)", said)
    at = int(at)
    left, right = graph_side(pieces, at, -1), graph_side(pieces, at, 1)
    value = int(found[2]) if int(found[1]) == at else graph_value(pieces, at)
    if left != right:
        return option(q, "None of them")
    if value != left:
        return option(q, "I only")
    slopes = _graph_slopes(pieces, at)
    return option(q, "I, II and III" if slopes[0] == slopes[1] else "I and II only")


def _s18(q) -> str:
    said, low, high = page(
        q,
        FIG,
        r"Let \\\(g\(x\) = \|f\(x\)\|\\\)\. At how many values of \\\(x\\\) with "
        r"\\\((-?\d+) < x < (-?\d+)\\\) is \\\(g\\\) not differentiable\?",
    )
    pieces = graphs(said)["f"]
    points = set(ends(pieces))
    for x1, y1, x2, y2, _, _ in pieces:
        if y1 * y2 < 0:
            points.add(x1 - y1 * (x2 - x1) / (y2 - y1))
    count = 0
    for x in points:
        if int(low) < x < int(high):
            left, right = (
                (abs(graph_value(pieces, x + side * NEAR)) - abs(graph_value(pieces, x)))
                / (side * NEAR)
                for side in (-1, 1)
            )
            count += left != right
    return str(count)


def _s19(q) -> str:
    said, at = page(
        q, FIG, r"Let \\\(s\(x\) = f\(x\) \+ g\(x\)\\\)\. What is \\\(s'\((\d+)\)\\\)\?"
    )
    drawn_ = graphs(said)
    totals = {
        _graph_slopes(drawn_["f"], int(at))[i] + _graph_slopes(drawn_["g"], int(at))[i]
        for i in (0, 1)
    }
    (total,) = totals
    return option(q, str(total))


def _s20(q) -> str:
    said, at = page(
        q,
        FIG,
        r"What is \\\(\\lim_\{h \\to 0\^\{-\}\} \\frac\{f\((\d+) \+ h\) - f\(\1\)\}\{h\}\\\)\?",
    )
    return str(_graph_slopes(graphs(said)["f"], int(at))[0])


def _s21(q) -> str:
    said, _ = page(
        q,
        FIG,
        r"(The graph of \\\(g\\\) is shown\. At which of these values of \\\(x\\\) is \\\(g\\\) "
        r"continuous but not differentiable\?)",
    )
    steep = re.search(r"steeper the closer it is to x = (-?\d+), where it stands vertical", said)
    return _option_point(q, lambda x: x == int(steep[1]))


def _s22(q) -> str:
    at, value, asked = page(
        q,
        r"It is known that \\\(f'\((\d+)\) = -?\d+\\\) and \\\(f\(\1\) = (-?\d+)\\\)\.",
        r"What is \\\(\\lim_\{x \\to (\d+)\} \\left\(f\(x\) \+ x f\(x\)\\right\)\\\)\?",
    )
    if at != asked:
        raise ValueError("another point")
    return str(int(value) * (1 + int(asked)))


def _real_power(base, top: int, bottom: int):
    """base ** (top / bottom) with the real odd root."""
    root = mpmath.sign(base) * mpmath.power(abs(base), mpmath.mpf(1) / bottom)
    return root**top


def _s25(q) -> str:
    shift, top, bottom, at = page(
        q,
        r"Let \\\(f\(x\) = \(x - (\d+)\)\^\{\\frac\{(\d+)\}\{(\d+)\}\}\\\)\.",
        rf"Which describes the graph of \\\(f\\\) at {X}\?",
    )
    if shift != at or int(bottom) % 2 == 0:
        raise ValueError("not the root's zero")
    with mpmath.workdps(60):
        f = lambda x: _real_power(x - int(shift), int(top), int(bottom))  # noqa: E731
        left, right = _slopes(f, int(at))
    if not (left < -(10**6) and right > 10**6):
        raise ValueError("not a cusp that opens upward")
    return option(q, "A cusp")


def _s26(q) -> str:
    said, at = page(q, FIG, r"Which explains why \\\(f'\((\d+)\)\\\) does not exist\?")
    pieces = graphs(said)["f"]
    if len(set(sides(pieces, int(at)))) != 2:
        raise ValueError("no jump")
    return option(q, rf"\\\(f\\\) is not continuous at \\\(x = {at}\\\)\.")


def _s27(q) -> str:
    said, at = page(q, FIG, rf"Which shows that \\\(f\\\) is not differentiable at {X}\?")
    pieces = graphs(said)["f"]
    left, right = _graph_slopes(pieces, int(at))
    if left == right or len(set(sides(pieces, int(at)))) != 1:
        raise ValueError("not a corner")
    return option(
        q, rf"The slope is \\\({left}\\\) just left of {at} and {right} just right of it\."
    )


def _s28(q) -> str:
    _, rows = read_cases(formulas([q.stem[0]])[0])
    at = int(
        match(
            rf"The function \\\(f\\\) is differentiable at {X}\. What is \\\(b\\\)\?",
            plain_text([q.stem[-1]]),
        )[1]
    )
    left, right = (mathread.read_expr(formula) for formula, _ in rows)
    with mpmath.workdps(60):

        def gaps(a, b):
            piece = lambda x: left(x=x, a=a, b=b)  # noqa: E731
            return (
                piece(at) - right(x=at),
                mpmath.diff(piece, at) - mpmath.diff(lambda x: right(x=x), at),
            )

        base, by_a, by_b = gaps(0, 0), gaps(1, 0), gaps(0, 1)
        matrix = mpmath.matrix([[by_a[i] - base[i], by_b[i] - base[i]] for i in (0, 1)])
        _, b = mpmath.lu_solve(matrix, mpmath.matrix([-base[0], -base[1]]))
        return _fraction(b)


def _s29(q) -> str:
    at = int(match(rf"Which function is differentiable at {X}\?", plain_text([q.stem[-1]]))[1])
    smooth = []
    with mpmath.workdps(60):
        for name, content in q.options.items():
            said = plain_text(content)
            if found := re.fullmatch(r"\\\(\(x\^\{(\d+)\}\)\^\{\\frac\{1\}\{(\d+)\}\}\\\)", said):
                power, root = map(int, found.groups())

                def f(x, p=power, r=root):
                    return _real_power(x**p, 1, r) if r % 2 else (x**p) ** (mpmath.mpf(1) / r)
            elif found := re.fullmatch(r"\\\(x\^\{\\frac\{1\}\{(\d+)\}\}\\\)", said):
                f = lambda x, r=int(found[1]): _real_power(x, 1, r)  # noqa: E731
            else:
                match(r"\\\(x \+ \|x\|\\\)", said)
                f = lambda x: x + abs(x)  # noqa: E731
            left, right = _slopes(f, at)
            if abs(left - right) < CLOSE and abs(left) < 10**6:
                smooth.append(name)
    (only,) = smooth
    return only


def _s30(q) -> str:
    inside = match(
        r"Let \\\(f\(x\) = \((.*)\)\^\{\\frac\{1\}\{3\}\}\\\)\.", plain_text([q.stem[0]])
    )[1]
    match(
        r"At how many values of \\\(x\\\) is \\\(f\\\) not differentiable\?",
        plain_text([q.stem[-1]]),
    )
    g = function_of_x(inside)
    with mpmath.workdps(60):
        steep = [
            k
            for k in range(-100, 101)
            if abs(g(mpmath.mpf(k) / 10)) < CLOSE
            and abs(_slopes(lambda x: _real_power(g(x), 1, 3), mpmath.mpf(k) / 10)[1]) > 10**6
        ]
    return str(len(steep))


def _quotients(formula: str) -> list:
    """(f(h) - f(0)) / h at ever smaller and unevenly placed h, with f(0) = 0."""
    f = function_of_x(formula)
    found = []
    for k in range(1, 60):
        h = mpmath.mpf("1e-20") / (k + mpmath.mpf("0.37") * k * k)
        found += [f(h) / h, f(-h) / -h]
    return found


def _wild(q) -> list:
    _, rows = read_cases(formulas([q.stem[0]])[0])
    if rows[1] != ("0", "x = 0"):
        raise ValueError("another value at 0")
    with mpmath.workdps(60):
        return _quotients(rows[0][0])


def _s31(q) -> str:
    match(
        r"Which statement about \\\(f\\\) at \\\(x = 0\\\) is correct\?", plain_text([q.stem[-1]])
    )
    if not all(abs(v) < CLOSE for v in _wild(q)):
        raise ValueError("the quotient does not go to 0")
    return option(q, r"\\\(f'\(0\) = 0\\\)")


def _s32(q) -> str:
    match(
        r"The function \\\(g\\\) is continuous at \\\(x = 0\\\)\. Which statement explains why "
        r"\\\(g'\(0\)\\\) does not exist\?",
        plain_text([q.stem[-1]]),
    )
    values = _wild(q)
    if not (max(values) > 0.9 and min(values) < -0.9):
        raise ValueError("the quotient does not swing")
    quotient = r"\\\(\\frac\{g\(h\) - g\(0\)\}\{h\} = \\sin\\left\(\\frac\{1\}\{h\}\\right\)\\\)"
    return option(q, quotient + r", and this has no limit as \\\(h \\to 0\\\)\.")


def _s33(q) -> str:
    one, two = match(
        r"Let \\\(m\(x\)\\\) be the larger of \\\((.*)\\\) and \\\((.*)\\\)\.",
        plain_text([q.stem[0]]),
    ).groups()
    match(
        r"At how many values of \\\(x\\\) is \\\(m\\\) not differentiable\?",
        plain_text([q.stem[-1]]),
    )
    f, g = function_of_x(one), function_of_x(two)
    count = 0
    with mpmath.workdps(60):
        last = None  # the latest point where the two differ, and which is larger there
        for k in range(-2001, 2002):
            x = mpmath.mpf(k) / 100
            sign = mpmath.sign(f(x) - g(x))
            if sign == 0:
                continue
            if last and sign != last[1]:
                low, high = last[0], x
                for _ in range(200):
                    middle = (low + high) / 2
                    if mpmath.sign(f(middle) - g(middle)) == last[1]:
                        low = middle
                    else:
                        high = middle
                left, right = _slopes(lambda t: max(f(t), g(t)), (low + high) / 2)
                count += abs(left - right) > CLOSE
            last = (x, sign)
    return str(count)


def _s34(q) -> str:
    at, value, factor = page(
        q,
        r"The function \\\(g\\\) is continuous at \\\(x = (\d+)\\\) but not differentiable there, "
        r"and \\\(g\(\1\) = (-?\d+)\\\)\. Let \\\(f\(x\) = \(x - (\d+)\) g\(x\)\\\)\.",
        r"What can be said about \\\(f'\(\d+\)\\\)\?",
    )
    asked = match(r"What can be said about \\\(f'\((\d+)\)\\\)\?", plain_text([q.stem[-1]]))[1]
    if not at == factor == asked:
        raise ValueError("another point")
    with mpmath.workdps(60):
        a = mpmath.mpf(at)
        left, right = _slopes(lambda x: (x - a) * (int(value) + abs(x - a)), a)
    if abs(left - right) > CLOSE:
        raise ValueError("the sides differ")
    return option(q, rf"It is {int(mpmath.nint(left))}\.")


def _s37(q) -> str:
    match(
        r"Let \\\(f\(x\) = \\begin\{cases\} x\^\{p\} & x > 0 \\\\ 0 & x \\le 0 \\end\{cases\}\\\), "
        r"where \\\(p\\\) is a positive constant\.",
        plain_text([q.stem[0]]),
    )
    match(
        r"For which values of \\\(p\\\) is \\\(f\\\) differentiable at \\\(x = 0\\\)\?",
        plain_text([q.stem[-1]]),
    )
    with mpmath.workdps(60):
        passing = []
        for tenth in range(1, 41):
            p = mpmath.mpf(tenth) / 10
            quotient = [
                mpmath.power(h, p) / h for h in (mpmath.mpf("1e-100"), mpmath.mpf("1e-200"))
            ]
            passing += [tenth / 10] if quotient[1] < quotient[0] < 1 else []
    claims = {
        r"\(p > 1\) only": lambda p: p > 1,
        r"All \(p > 0\)": lambda p: p > 0,
        r"\(p \ge 1\) only": lambda p: p >= 1,
        r"\(p \ge 2\) only": lambda p: p >= 2,
    }
    (found,) = (
        name
        for name, content in q.options.items()
        if [k / 10 for k in range(1, 41) if claims[plain_text(content)](k / 10)] == passing
    )
    return found


def _s39(q) -> str:
    said, *points = page(
        q,
        FIG,
        r"The graph of \\\(f\\\) has corners at \\\(x = (\d+)\\\), "
        r"\\\((\d+)\\\), \\\((\d+)\\\) and "
        r"\\\((\d+)\\\)\. Let \\\(q\(x\) = \(f\(x\)\)\^\{2\}\\\)\. "
        r"At which of these four values "
        r"is \\\(q\\\) differentiable\?",
    )
    pieces = graphs(said)["f"]
    smooth = []
    for x in map(Fraction, points):
        left, right = (
            (graph_value(pieces, x + side * NEAR) ** 2 - graph_value(pieces, x) ** 2)
            / (side * NEAR)
            for side in (-1, 1)
        )
        if abs(left - right) < Fraction(1, 1000):
            smooth.append(x)
    one, two = smooth
    return option(q, rf"At \\\(x = {one}\\\) and \\\(x = {two}\\\) only")


def _s40(q) -> str:
    _, rows = read_cases(formulas([q.stem[0]])[0])
    at = int(
        match(
            rf"Which explains why \\\(f\\\) is not differentiable at {X}\?",
            plain_text([q.stem[-1]]),
        )[1]
    )
    left, right = (mathread.read_expr(formula) for formula, _ in rows)
    with mpmath.workdps(60):
        if left(x=at) != right(x=at):
            raise ValueError("the pieces do not meet")
        one = mpmath.nint(mpmath.diff(lambda x: left(x=x), at))
        two = mpmath.nint(mpmath.diff(lambda x: right(x=x), at))
    if one == two:
        raise ValueError("no corner")
    return option(q, rf"The one-sided slopes at {at} are {int(one)} and {int(two)}\.")


def _s23(q) -> str:
    table_, at = page(
        q,
        r"(.*)",
        r"Which is true of \\\(f\\\) at \\\(x = (\d+)\\\)\?",
    )
    _, rows = read_cases(formulas([q.stem[0]])[0])
    left, right = (mathread.read_expr(formula) for formula, _ in rows)
    at = int(at)
    with mpmath.workdps(60):
        one, two = left(x=at), right(x=at)
        if abs(one - two) > mpmath.mpf("1e-30"):
            return option(q, r"It is neither continuous nor differentiable\.")
        a = mpmath.diff(lambda x: left(x=x), at)
        b = mpmath.diff(lambda x: right(x=x), at)
    if abs(a - b) > mpmath.mpf("1e-20"):
        return option(q, r"It is continuous but not differentiable\.")
    return option(q, r"It is continuous and differentiable\.")


CHECKS = {
    "s02": _s02,
    "s04": _s04,
    "s05": _s05,
    "s08": _s08,
    "s09": _s09,
    "s11": _s11,
    "s12": _s12,
    "s13": _s13,
    "s14": _s14,
    "s15": _s15,
    "s16": _s16,
    "s17": _s17,
    "s18": _s18,
    "s19": _s19,
    "s20": _s20,
    "s21": _s21,
    "s22": _s22,
    "s25": _s25,
    "s26": _s26,
    "s27": _s27,
    "s28": _s28,
    "s29": _s29,
    "s30": _s30,
    "s31": _s31,
    "s32": _s32,
    "s33": _s33,
    "s34": _s34,
    "s37": _s37,
    "s39": _s39,
    "s40": _s40,
    "s23": _s23,
}
