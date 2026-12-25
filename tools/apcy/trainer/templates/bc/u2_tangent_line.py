"""Tangent and normal lines: the templates of ``bc-u2-tangent-line``.

An equation is solved by finding, numerically, the point and slope of the printed function and
checking which printed line passes through that point with that slope. A typed number comes from a
numeric derivative: a root of ``f'(x) = m`` for a parallel line, and a linear condition for an
unknown constant.
"""

from __future__ import annotations

from fractions import Fraction
from random import Random

import mpmath

from apcy.trainer import mathread, mathwrite
from apcy.trainer.template import (
    Choices,
    Draft,
    Option,
    Printed,
    Reject,
    Template,
    formulas,
    math,
    paragraph,
    plain_text,
)
from apcy.trainer.templates.bc._shared import (
    drawn,
    frac,
    match,
    nonzero,
    sqrt,
    tidy,
    typed,
    unprinted,
    work,
)

SKILL = "bc-u2-tangent-line"
AUTHOR = "sonnet-5.6"  # of the templates; a blind solver is another line

SLOPE = "wrong-slope"
POINT = "wrong-point"
WHICH_LINE = "tangent-or-normal"
INTERCEPT = "value-or-intercept"

TANGENT = r"Which is the line tangent to the graph of \(f\) at \(x = {}\)?"
NORMAL = r"Which is the line perpendicular to the graph of \(f\) at \(x = {}\)?"
AT_HEIGHT = r"Which is the line tangent to the curve at the point where \(y = {}\)?"


def _line(x0: int, y0: int, slope: Fraction) -> str:
    """``y - y0 = m(x - x0)`` as printed."""
    left = mathwrite.shift("y", y0)
    inside = mathwrite.shift("x", x0)
    front = mathwrite.number(slope)
    if slope == 1:
        right = inside
    elif slope == -1:
        right = f"-({inside})" if x0 else "-x"
    else:
        right = f"{front}({inside})" if x0 else f"{front}x"
    return f"{left} = {right}"


def _same(one: tuple, other: tuple) -> bool:
    """Whether two (x0, y0, m) name one line."""
    (x0, y0, m), (u0, v0, n) = one, other
    return m == n and y0 - m * x0 == v0 - n * u0


def _pair(
    right: tuple, slip: tuple, swapped: tuple, why: str, slope_fb: tuple, point_fb: tuple
) -> Choices:
    """Four lines from two decisions: the slope (right or slipped) and the point."""
    (x0, y0), slope = right
    wrong_slope = slip
    rows = []
    for i, m in enumerate((slope, wrong_slope)):
        for j, (u, v) in enumerate(((x0, y0), swapped)):
            said = []
            if i:
                said.append(slope_fb[0])
            if j:
                said.append(point_fb[0])
            trap = slope_fb[1] if i else point_fb[1] if j else None
            rows.append(((u, v, m), " ".join(said) or why, trap))
    for n, (line, _, _) in enumerate(rows):
        if any(_same(line, other) for other, _, _ in rows[n + 1 :]):
            raise Reject("two options give one line")
    return Choices(
        tuple(
            Option(paragraph(rf"The line \({tidy(_line(*line))}\)"), feedback, trap is None, trap)
            for line, feedback, trap in rows
        )
    )


def _equation(stem: list, question: str, answer: Choices, why: str, explanation: list) -> Draft:
    blocks = [*stem, paragraph(question)]
    return Draft(
        stem=blocks,
        answer=answer,
        explanation=explanation,
        identity=" ".join(block.get("tex", block.get("text", "")) for block in blocks),
    )


def _function(tex: str) -> list:
    return [math(f"f(x) = {tidy(tex)}", display=True)]


def _choose(rng: Random, slips: list, slope) -> tuple:
    """One of the slips of the slope that is not the slope itself."""
    open_ = [(value, fb, trap) for value, fb, trap in slips if value != slope]
    if not open_:
        raise Reject("no slip")
    return rng.choice(open_)


def _finish(
    point: tuple, slope, swapped, rng, slips, why, stem, question, point_fb, steps
) -> Draft:
    wrong, feedback, trap = _choose(rng, slips, slope)
    answer = _pair((point, slope), wrong, swapped, why, (feedback, trap), (point_fb, POINT))
    return _equation(stem, question, answer, why, steps)


def _swap(rng: Random, x0: int, y0: int) -> tuple[tuple, str]:
    """A wrong point: the coordinates exchanged, or their signs flipped."""
    if x0 != y0 and rng.random() < 0.5:
        return (y0, x0), "The point is (x, f(x)): the two numbers have changed places."
    return (-x0, -y0), r"In \(y - y_{1} = m(x - x_{1})\) the point is subtracted."


def _explain(x0: int, y0: int, slope: Fraction) -> list:
    return work(
        "Find the point, then the slope there.",
        rf"f({x0}) = {y0}, \quad f'({x0}) = {mathwrite.number(slope)}, \quad "
        rf"{_line(x0, y0, slope)}",
    )


# -- t1: which equation -------------------------------------------------------


def _polynomial(rng: Random) -> Draft:
    p = rng.choice((-3, -2, -1, 1, 2, 3))
    q, r = nonzero(rng, -7, 7), nonzero(rng, -9, 9)
    a = rng.choice((-3, -2, -1, 1, 2, 3))
    value = p * a * a + q * a + r
    slope = 2 * p * a + q
    if not value or abs(slope) < 2:
        raise Reject("a flat or bare line")
    swapped, point_fb = _swap(rng, a, value)
    slips = [
        (p * a + q, "The exponent comes down in front of the square.", SLOPE),
        (slope + r, "The constant term has derivative 0.", SLOPE),
        (2 * p * a, "The derivative of the term in x is its coefficient.", SLOPE),
    ]
    why = rf"\(f({a}) = {value}\) and \(f'({a}) = {slope}\)."
    return _finish(
        (a, value),
        slope,
        swapped,
        rng,
        slips,
        why,
        _function(mathwrite.polynomial({2: p, 1: q, 0: r})),
        TANGENT.format(a),
        point_fb,
        _explain(a, value, slope),
    )


def _given(rng: Random) -> Draft:
    a = nonzero(rng, -6, 6)
    value, slope = nonzero(rng, -8, 8), nonzero(rng, -8, 8)
    if abs(slope) < 2 or abs(value) < 2 or value == slope or abs(a) == abs(value):
        raise Reject("numbers too alike")
    swapped, point_fb = _swap(rng, a, value)
    why = rf"The point is \(({a}, {value})\) and the slope is \(f'({a}) = {slope}\)."
    return _finish(
        (a, value),
        slope,
        swapped,
        rng,
        [(value, rf"The slope is \(f'({a})\), not \(f({a})\).", SLOPE)],
        why,
        [
            paragraph(
                rf"The function \(f\) is differentiable, with \(f({a}) = {value}\) and "
                rf"\(f'({a}) = {slope}\)."
            )
        ],
        TANGENT.format(a),
        point_fb,
        work(
            "The tangent line has slope f'(a) and passes through (a, f(a)).", _line(a, value, slope)
        ),
    )


def _waves(rng: Random) -> Draft:
    """e^x, ln, sine or cosine at the point where their values are plain."""
    kind = rng.choice(("exp", "ln", "trig"))
    p, q = nonzero(rng, -7, 7), nonzero(rng, -7, 7)
    if kind == "exp":
        a, value, slope = 0, p, p + q
        tex = mathwrite.signed_sum([(p, "e^{x}"), (q, "x")])
        slips = [(q, r"\(e^{0} = 1\), so the first term has a slope too.", SLOPE)]
    elif kind == "ln":
        a, value, slope = 1, q, p + 2 * q
        tex = mathwrite.signed_sum([(p, r"\ln x"), (q, "x^{2}")])
        slips = [(p + q, r"The derivative of \(x^{2}\) is \(2x\).", SLOPE)]
    else:
        a, value, slope = 0, q, p
        tex = mathwrite.signed_sum([(p, r"\sin x"), (q, r"\cos x")])
        slips = [(p - q, r"The derivative of \(\cos x\) is \(-\sin x\), which is 0 at 0.", SLOPE)]
    if abs(slope) < 2 or abs(value) < 2 or value == slope:
        raise Reject("numbers too alike")
    if kind == "ln":
        swapped, point_fb = _swap(rng, a, value)
    else:
        swapped, point_fb = (
            (value, a),
            "The point is (0, f(0)): the two numbers have changed places.",
        )
    why = rf"\(f({a}) = {value}\) and \(f'({a}) = {slope}\)."
    return _finish(
        (a, value),
        slope,
        swapped,
        rng,
        slips,
        why,
        _function(tex),
        TANGENT.format(a),
        point_fb,
        _explain(a, value, Fraction(slope)),
    )


def _normal(rng: Random) -> Draft:
    a = nonzero(rng, -4, 4)
    q = nonzero(rng, -9, 9)
    p = rng.choice((-2, -1, 1, 2))
    value = p * a * a + q * a
    slope = 2 * p * a + q
    if not value or abs(slope) < 2:
        raise Reject("a flat or bare line")
    right = Fraction(-1, slope)
    swapped, point_fb = _swap(rng, a, value)
    slips = [
        (
            Fraction(slope),
            r"That is the tangent's slope. A perpendicular line has slope \(-\frac{1}{m}\).",
            WHICH_LINE,
        ),
        (
            -right,
            "A perpendicular slope is the negative reciprocal: the sign changes too.",
            WHICH_LINE,
        ),
    ]
    why = (
        rf"The tangent slope is {slope}, so the perpendicular slope is "
        rf"\({mathwrite.number(right)}\)."
    )
    return _finish(
        (a, value),
        right,
        swapped,
        rng,
        slips,
        why,
        _function(mathwrite.polynomial({2: p, 1: q})),
        NORMAL.format(a),
        point_fb,
        work(
            "Take the negative reciprocal of the tangent slope.",
            rf"f'({a}) = {slope}, \quad {_line(a, value, right)}",
        ),
    )


def _quotient(rng: Random) -> Draft:
    a = nonzero(rng, -5, 5)
    bottom = rng.choice((-3, -2, -1, 1, 2, 3))
    r = bottom - a
    value = nonzero(rng, -7, 7)
    p = nonzero(rng, -9, 9)
    s = value * bottom - p * a
    if not r or not s or abs(value) < 2:
        raise Reject("a bare quotient")
    slope = Fraction(p * r - s, bottom * bottom)
    if not slope or abs(slope) == 1:
        raise Reject("a flat line")
    tex = frac(mathwrite.linear(p, s), mathwrite.linear(1, r))
    swapped, point_fb = _swap(rng, a, value)
    slips = [
        (
            Fraction(p),
            "The derivative of a quotient is not the quotient of the derivatives.",
            SLOPE,
        ),
        (-slope, "The top of the quotient rule begins with the derivative of the top.", SLOPE),
    ]
    why = rf"\(f({a}) = {value}\) and \(f'({a}) = {mathwrite.number(slope)}\)."
    return _finish(
        (a, value),
        slope,
        swapped,
        rng,
        slips,
        why,
        _function(tex),
        TANGENT.format(a),
        point_fb,
        _explain(a, value, slope),
    )


def _at_height(rng: Random) -> Draft:
    """The point is given by its y-value."""
    root = rng.choice((1, 2, 3, 4, 5))
    a = root * root
    p = rng.choice((-6, -4, -2, 2, 4, 6, 8))
    q = nonzero(rng, -9, 9)
    height = p * root + q
    slope = Fraction(p, 2 * root)
    if not height or abs(slope) == 1 or height == a:
        raise Reject("a bare line")
    tex = mathwrite.signed_sum([(p, sqrt("x")), (q, "")])
    swapped, point_fb = (height, a), rf"\({height}\) is the y-value. Solve for x first."
    slips = [
        (Fraction(p, root), r"The derivative of \(\sqrt{x}\) has a \(\frac{1}{2}\).", SLOPE),
        (Fraction(p * root, 2), r"The square root belongs in the bottom of the derivative.", SLOPE),
    ]
    why = rf"\(y = {height}\) at \(x = {a}\), where the slope is \({mathwrite.number(slope)}\)."
    return _finish(
        (a, height),
        slope,
        swapped,
        rng,
        slips,
        why,
        [math(f"y = {tidy(tex)}", display=True)],
        AT_HEIGHT.format(height),
        point_fb,
        work(
            "Solve for x, then take the slope there.",
            rf"x = {a}, \quad y' = {'-' if p < 0 else ''}\frac{{{abs(p)}}}{{2\sqrt{{x}}}}, "
            rf"\quad {_line(a, height, slope)}",
        ),
    )


# -- t2: a number from a tangent line -----------------------------------------


def _cubic(rng: Random) -> tuple[int, int, int]:
    return rng.choice((-2, -1, 1, 2)), nonzero(rng, -8, 8), nonzero(rng, -9, 9)


def _y_intercept(rng: Random) -> Draft:
    p, q, r = _cubic(rng)
    a = rng.choice((-3, -2, 2, 3))
    value = p * a * a + q * a + r
    slope = 2 * p * a + q
    key = value - slope * a
    if not slope:
        raise Reject("a flat line")
    tex = mathwrite.polynomial({2: p, 1: q, 0: r})
    mistakes = [
        (r, "That is where the curve meets the y-axis, not the tangent line.", INTERCEPT),
        (value + slope * a, r"From \(x = a\) back to 0 the line changes by \(-m a\).", POINT),
        (value, r"That is \(f(a)\), the height at the point of contact.", INTERCEPT),
        (slope, "That is the slope of the line.", INTERCEPT),
    ]
    return typed(
        [
            *_function(tex),
            rf"The line tangent to the graph of \(f\) at \(x = {a}\) meets the \(y\)-axis at "
            r"\((0, b)\). What is \(b\)?",
        ],
        key,
        mistakes,
        work(
            "Write the tangent line and put in x = 0.",
            rf"{_line(a, value, slope)}, \quad b = {key}",
        ),
    )


def _read_line(rng: Random) -> Draft:
    a = nonzero(rng, -6, 6)
    m = nonzero(rng, -8, 8)
    c = nonzero(rng, -12, 12)
    value = m * a + c
    key = value + m
    if abs(m) < 2 or not value:
        raise Reject("a bare line")
    mistakes = [
        (c + m, r"\(f(a)\) is the height of the line at \(x = a\), not its intercept.", INTERCEPT),
        (m, r"That is \(f'(a)\) alone.", SLOPE),
        (value, r"That is \(f(a)\) alone.", INTERCEPT),
        (value + c, r"\(f'(a)\) is the slope of the line.", SLOPE),
    ]
    return typed(
        [
            rf"The line \(y = {tidy(mathwrite.linear(m, c))}\) is tangent to the graph of \(f\) "
            rf"at \(x = {a}\).",
            rf"What is \(f({a}) + f'({a})\)?",
        ],
        key,
        mistakes,
        work(
            "The line and the graph share the point and the slope.",
            rf"f({a}) = {value}, \quad f'({a}) = {m}, \quad f({a}) + f'({a}) = {key}",
        ),
    )


def _parallel(rng: Random) -> Draft:
    c = nonzero(rng, -9, 9)
    if rng.random() < 0.5:
        x0 = rng.randint(2, 9)  # the positive one of two
        p = rng.choice((1, 2))
        q = -nonzero(rng, 1, 12)
        m = 3 * p * x0 * x0 + q
        tex = mathwrite.polynomial({3: p, 1: q})
        question = "At what positive value of"
        mistakes = [
            (x0 * x0, r"That is \(x^{2}\). Take the positive square root.", SLOPE),
            (-x0, "The question asks for the positive value.", POINT),
            (Fraction(m - q, p), "The power comes down in front: \\(3x^{2}\\).", SLOPE),
        ]
        step = rf"{3 * p}x^{{2}} - {-q} = {m}"
    else:
        x0 = rng.choice([n for n in range(-9, 13) if abs(n) > 1])
        p = rng.choice((-3, -2, 2, 3, 4))
        q = nonzero(rng, -9, 9)
        m = 2 * p * x0 + q
        tex = mathwrite.polynomial({2: p, 1: q})
        question = "At what value of"
        mistakes = [
            (Fraction(m - q, p), "The exponent comes down in front of the square.", SLOPE),
            (Fraction(m, 2 * p), "The term in x has a derivative too.", SLOPE),
            (Fraction(m + q, 2 * p), "Watch the sign when you move the constant across.", SLOPE),
        ]
        step = mathwrite.linear(2 * p, q) + f" = {m}"
    if abs(m) < 2 or x0 == abs(m) or x0 == abs(c):
        raise Reject("the slope gives the key away")
    return typed(
        [
            *_function(tex),
            rf"{question} \(x\) is the line tangent to the graph of \(f\) parallel to the line "
            rf"\(y = {tidy(mathwrite.linear(m, c))}\)?",
        ],
        x0,
        mistakes,
        work("Parallel lines have equal slopes, so solve f'(x) = m.", rf"{step}, \quad x = {x0}"),
    )


def _value_from_slope(rng: Random) -> Draft:
    a = nonzero(rng, -6, 6)
    m = nonzero(rng, -6, 6)
    run = rng.choice((2, 3, 4, 5, -2, -3))
    value = nonzero(rng, -12, 12)
    u, v = a + run, value + m * run
    if abs(m) < 2 or not v or not u:
        raise Reject("a bare line")
    mistakes = [
        (
            v + m * run,
            r"From the given point back to \(x = a\), \(y\) changes by slope times \(a - u\).",
            POINT,
        ),
        (v, "That is the height at the other point of the line.", POINT),
        (v - m * u, "That is where the line meets the y-axis.", INTERCEPT),
        (v - run, "Multiply the run by the slope.", SLOPE),
    ]
    return typed(
        [
            rf"The line tangent to the graph of \(f\) at \(x = {a}\) passes through "
            rf"\(({u}, {v})\), and \(f'({a}) = {m}\).",
            rf"What is \(f({a})\)?",
        ],
        value,
        mistakes,
        work(
            "f(a) is the height of the tangent line at a.",
            rf"f({a}) = {v} + ({m})({a - u}) = {value}",
        ),
    )


def _tangent_constant(rng: Random) -> Draft:
    """The k that makes y = mx + k touch a parabola."""
    p = rng.choice((-2, -1, 1, 2, 3))
    q, r = nonzero(rng, -8, 8), nonzero(rng, -9, 9)
    x0 = rng.choice((-3, -2, -1, 1, 2, 3))
    m = 2 * p * x0 + q
    value = p * x0 * x0 + q * x0 + r
    k = value - m * x0
    if not m or abs(m) == 1 or not k:
        raise Reject("a bare line")
    mistakes = [
        (
            value,
            r"That is the height at the point of contact. The line has \(y = mx + k\) there.",
            INTERCEPT,
        ),
        (value + m * x0, r"Solve \(mx + k = f(x)\) for k: \(k = f(x) - mx\).", POINT),
        (r, "That is where the curve meets the y-axis.", INTERCEPT),
        (x0, "That is the x-coordinate of the point of contact.", POINT),
    ]
    line = f"y = {mathwrite.term(m, 'x')} + k"
    return typed(
        [
            *_function(mathwrite.polynomial({2: p, 1: q, 0: r})),
            rf"For what value of \(k\) is the line \({tidy(line)}\) tangent to the graph of \(f\)?",
        ],
        k,
        mistakes,
        work(
            "Find the point where the slope is m, then make the line pass through it.",
            rf"x = {x0}, \quad f({x0}) = {value}, \quad k = {k}",
        ),
    )


def _curve_constant(rng: Random) -> Draft:
    """The k in the curve, from where its tangent meets the y-axis."""
    a = rng.choice((1, 2, 3))
    s = nonzero(rng, -7, 7)
    k = nonzero(rng, -6, 6)
    r = nonzero(rng, -9, 9)
    # f(a) - a f'(a) = -k a^2 + r
    b = r - k * a * a
    tex = f"kx^{{2}} {'+' if s > 0 else '-'} {abs(s) if abs(s) != 1 else ''}x "
    tex += f"{'+' if r > 0 else '-'} {abs(r)}"
    if not b or abs(k) == 1:
        raise Reject("a bare line")
    mistakes = [
        (Fraction(b - r, a * a), "That has the sign of k reversed.", POINT),
        *(
            [
                (
                    Fraction(r - b, a),
                    rf"The \(x^{{2}}\) terms leave \({mathwrite.term(-a * a, 'k')}\), so divide by "
                    rf"\({a * a}\), not by \({a}\).",
                    SLOPE,
                )
            ]
            if a != 1
            else []
        ),
        (
            Fraction(b - r - s * a, a * a),
            r"The intercept is \(f(a) - a f'(a)\), not \(f(a)\).",
            INTERCEPT,
        ),
    ]
    return typed(
        [
            *_function(tex),
            rf"The line tangent to the graph of \(f\) at \(x = {a}\) meets the \(y\)-axis at "
            rf"\((0, {b})\). What is \(k\)?",
        ],
        k,
        mistakes,
        work(
            "Write the intercept as f(a) - a f'(a) and solve.",
            rf"{r} - {mathwrite.term(a * a, 'k')} = {b}, \quad k = {k}",
        ),
    )


# -- solvers ------------------------------------------------------------------


def _solve_t1(q: Printed) -> list[str]:
    question = plain_text([q.stem[-1]])
    with mpmath.workdps(mathread.DPS):
        if question.startswith("Which is the line tangent to the curve"):
            height = int(match(r".*\\\(y = (-?\d+)\\\)\?", question)[1])
            tex = match(r"y = (.*)", formulas([q.stem[0]])[0])[1]
            expr = mathread.read_expr(tex)
            f = lambda x: expr(x=x)  # noqa: E731
            a = mpmath.findroot(
                lambda x: f(x) - height, (mpmath.mpf("0.01"), 100), solver="anderson"
            )
            point, slope = (a, mpmath.mpf(height)), mpmath.diff(f, a)
        else:
            kind, at = match(
                r"Which is the line (tangent|perpendicular) to the graph of \\\(f\\\) at "
                r"\\\(x = (-?\d+)\\\)\?",
                question,
            ).groups()
            a = int(at)
            if len(q.stem) == 2 and "text" in q.stem[0]:
                facts = rf".*\\\(f\({a}\) = (-?\d+)\\\) and \\\(f'\({a}\) = (-?\d+)\\\)\."
                value, slope = map(int, match(facts, plain_text([q.stem[0]])).groups())
            else:
                tex = match(r"f\(x\) = (.*)", formulas([q.stem[0]])[0])[1]
                expr = mathread.read_expr(tex)
                f = lambda x: expr(x=x)  # noqa: E731
                value, slope = f(a), mpmath.diff(f, a)
            if kind == "perpendicular":
                slope = -1 / mpmath.mpf(slope)
            point = (mpmath.mpf(a), mpmath.mpf(value))
        right = []
        for identifier, content in q.options:
            line = match(r"The line \\\((.*)\\\)", plain_text(content))[1]
            left, side = (mathread.read_expr(part) for part in line.split(" = "))

            def gap(x, y, left=left, side=side):
                return left(y=y, x=x) - side(x=x, y=y)

            x0, y0 = point
            on = mathread.close(gap(x0, y0), 0)
            tilted = mathread.close(gap(x0 + 1, y0 + slope), 0)
            if on and tilted:
                right.append(identifier)
    return right


def _solve_t2(q: Printed) -> mpmath.mpf:
    question = plain_text([q.stem[-1]])
    head = plain_text([q.stem[0]]) if "text" in q.stem[0] else ""
    with mpmath.workdps(mathread.DPS):
        value = _number(q, question, head)
        near = Fraction(float(value)).limit_denominator(1000)
        return mpmath.mpf(near.numerator) / near.denominator


def _number(q: Printed, question: str, head: str):
    if head.startswith("The line \\(y = "):
        line, at = match(
            r"The line \\\(y = (.*)\\\) is tangent to the graph of \\\(f\\\) at "
            r"\\\(x = (-?\d+)\\\)\.",
            head,
        ).groups()
        match(rf"What is \\\(f\({at}\) \+ f'\({at}\)\\\)\?", question)
        read = mathread.read_expr(line)
        return read(x=int(at)) + mpmath.diff(lambda x: read(x=x), int(at))
    if head.startswith("The line tangent"):
        a, u, v, m = map(
            int,
            match(
                r"The line tangent to the graph of \\\(f\\\) at \\\(x = (-?\d+)\\\) passes "
                r"through \\\(\((-?\d+), (-?\d+)\)\\\), and \\\(f'\(\1\) = (-?\d+)\\\)\.",
                head,
            ).groups(),
        )
        match(rf"What is \\\(f\({a}\)\\\)\?", question)
        return mpmath.findroot(lambda y: y + m * (u - a) - v, 0)
    tex = match(r"f\(x\) = (.*)", formulas([q.stem[0]])[0])[1]
    expr = mathread.read_expr(tex)

    def f(x, k=0):
        return expr(x=x, k=k)

    if question.startswith("For what value of \\(k\\)"):
        line = match(r".*the line \\\(y = (.*)\\\) tangent to the graph of \\\(f\\\)\?", question)[
            1
        ]
        read = mathread.read_expr(line)
        slope = read(x=1, k=0) - read(x=0, k=0)
        x0 = mpmath.findroot(lambda x: mpmath.diff(f, x) - slope, 1)
        return f(x0) - slope * x0
    if "meets the" in question:
        at, tail = match(
            r"The line tangent to the graph of \\\(f\\\) at \\\(x = (-?\d+)\\\) meets the "
            r"\\\(y\\\)-axis at (.*)",
            question,
        ).groups()
        a = int(at)

        def crosses(k):
            return f(a, k) - a * mpmath.diff(lambda x: f(x, k), a)

        if tail == r"\((0, b)\). What is \(b\)?":
            return crosses(0)
        b = int(match(r"\\\(\(0, (-?\d+)\)\\\)\. What is \\\(k\\\)\?", tail)[1])
        return (b - crosses(0)) / (crosses(1) - crosses(0))
    positive, line = match(
        r"At what (positive )?value of \\\(x\\\) is the line tangent to the graph of "
        r"\\\(f\\\) parallel to the line \\\(y = (.*)\\\)\?",
        question,
    ).groups()
    read = mathread.read_expr(line)
    slope = read(x=1) - read(x=0)
    start = 20 if positive else 1
    root = mpmath.findroot(lambda x: mpmath.diff(f, x) - slope, start)
    if positive and root <= 0:
        raise ValueError("no positive root")
    return root


FAMILIES = {
    "t1": {
        "easy": (_polynomial, _given),
        "medium": (_waves, _normal),
        "hard": (_quotient, _at_height),
    },
    "t2": {
        "easy": (_y_intercept, _read_line),
        "medium": (_parallel, _value_from_slope),
        "hard": (_tangent_constant, _curve_constant),
    },
}


def _draw_t1(rng: Random, level: str) -> Draft:
    return drawn(FAMILIES["t1"][level], rng, level)


def _draw_t2(rng: Random, level: str) -> Draft:
    return drawn([unprinted(family) for family in FAMILIES["t2"][level]], rng, level)


TEMPLATES = [
    Template(
        "t1",
        1,
        ("easy", "medium", "hard"),
        _draw_t1,
        _solve_t1,
        est_seconds={"easy": 50, "medium": 70, "hard": 90},
        author=AUTHOR,
    ),
    Template(
        "t2",
        1,
        ("easy", "medium", "hard"),
        _draw_t2,
        _solve_t2,
        est_seconds={"easy": 50, "medium": 70, "hard": 90},
        author=AUTHOR,
    ),
]


# -- machine checks of the hand-written questions ----------------------------


def _fraction(value) -> str:
    return str(Fraction(float(value)).limit_denominator(1000))


def _tangent(f, a):
    """The tangent line of f at a, as a function."""
    value, slope = f(a), mpmath.diff(f, a)
    return lambda x: value + slope * (x - a)


def _s01(q) -> str:
    u, v, tex = match(
        r"Two lines through the point \\\(\((-?\d+), (-?\d+)\)\\\) are tangent to the graph of "
        r"\\\(y = (.*)\\\)\.",
        plain_text([q.stem[0]]),
    ).groups()
    match(r"What is the larger of the \\\(x\\\)-coordinates.*", plain_text([q.stem[-1]]))
    expr = mathread.read_expr(tex)
    with mpmath.workdps(mathread.DPS):
        found = set()
        for start in range(-20, 21):
            a = mpmath.findroot(
                lambda a: _tangent(lambda x: expr(x=x), a)(int(u)) - int(v), start + 0.5
            )
            found.add(_fraction(a))
        if len(found) != 2:
            raise ValueError("not two tangent lines")
        return max(found, key=Fraction)


def _s03(q) -> str:
    tex, at = match(
        r"The line tangent to the graph of \\\(y = (.*)\\\) at \\\(x = (-?\d+)\\\) meets the "
        r"graph again at another point\.",
        plain_text([q.stem[0]]),
    ).groups()
    expr, a = mathread.read_expr(tex), int(at)
    with mpmath.workdps(mathread.DPS):
        line = _tangent(lambda x: expr(x=x), a)
        found = [
            x
            for x in range(-50, 51)
            if x != a and abs(expr(x=mpmath.mpf(x)) - line(x)) < mpmath.mpf("1e-20")
        ]
        (only,) = found
        return str(only)


def _s04(q) -> str:
    first, second, at = match(
        r"The graphs of \\\(f\(x\) = (.*)\\\) and \\\(g\(x\) = (.*)\\\) have the same tangent "
        r"line at \\\(x = (\d+)\\\)\.",
        plain_text([q.stem[0]]),
    ).groups()
    match(r"What is \\\(b\\\)\?", plain_text([q.stem[-1]]))
    f, g, a = mathread.read_expr(first), mathread.read_expr(second), int(at)
    with mpmath.workdps(mathread.DPS):

        def gaps(p, q_):
            mine, other = lambda x: f(x=x, a=p, b=q_), lambda x: g(x=x)
            return (mine(a) - other(a), mpmath.diff(mine, a) - mpmath.diff(other, a))

        base, by_a, by_b = gaps(0, 0), gaps(1, 0), gaps(0, 1)
        rows = mpmath.matrix([[by_a[i] - base[i], by_b[i] - base[i]] for i in (0, 1)])
        _, b = mpmath.lu_solve(rows, mpmath.matrix([-base[0], -base[1]]))
        return _fraction(b)


CHECKS = {"s01": _s01, "s03": _s03, "s04": _s04}
