"""Tangent line estimates: the templates of ``bc-u4-linearization``.

An estimate is solved with a numeric derivative of the printed formula. Whether it is too large is
never read from the sign of a second derivative: the solver compares the estimate with the true
value, computed from the formula or, from a printed derivative, by numeric integration. Where only
a sign is printed, it compares with one function that has that sign.

``_cubic_shape`` is marked easy and is medium. ``_nearest_row`` is marked hard, and a blind solver
found it easy: do not count it as hard, ``_differential`` is the hard form of that level.
"""

from __future__ import annotations

import re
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
    decimal,
    drawn,
    frac,
    match,
    nonzero,
    segments,
    sqrt,
    tidy,
    typed,
    unprinted,
    work,
)

SKILL = "bc-u4-linearization"
AUTHOR = "sonnet-5.6"  # of the templates; a blind solver is another line

LINE = "wrong-line"
SLOPE = "wrong-slope"
STEP = "wrong-step"
BEND = "over-under"

OVER, UNDER = "an overestimate", "an underestimate"
STEPS = (Fraction(1, 10), Fraction(1, 5), Fraction(1, 20), Fraction(3, 10), Fraction(1, 2))


def _num(value: Fraction) -> str:
    return decimal(value)


def _signed(rng: Random, step: Fraction) -> Fraction:
    return step if rng.random() < 0.6 else -step


def _estimate(stem: list, value, slope, step, explanation: list, mistakes: list) -> Draft:
    key = Fraction(value) + Fraction(slope) * step
    rows = [row for row in mistakes if Fraction(row[0]) != key]
    if any(len(_num(Fraction(row[0]))) > 8 for row in rows):
        raise Reject("a long slip")
    return typed(stem, key, rows, explanation)


def _line_work(value, slope, step, key) -> list:
    return work(
        "Use the value plus the slope times the change in x.",
        rf"{_num(value)} + ({_num(slope)})({_num(step)}) = {_num(key)}",
    )


# -- t1: the estimate ---------------------------------------------------------


def _from_values(rng: Random) -> Draft:
    a = rng.randint(2, 9)
    value = Fraction(nonzero(rng, -12, 12))
    slope = Fraction(nonzero(rng, -9, 9))
    step = _signed(rng, rng.choice(STEPS))
    if abs(slope) == 1 or value == slope:
        raise Reject("alike")
    near = a + step
    key = value + slope * step
    mistakes = [
        (value - slope * step, r"The change in x is the new x less \(a\), with its sign.", STEP),
        (value + slope * near, r"Multiply the slope by the change in x, not by x itself.", STEP),
        (slope * step, "That is only the change. Add it to the value.", LINE),
        (value + slope, "The change in x is not 1.", STEP),
    ]
    return _estimate(
        [
            rf"The function \(f\) is differentiable, \(f({a}) = {value}\) and "
            rf"\(f'({a}) = {slope}\).",
            rf"Use the line tangent to the graph of \(f\) at \(x = {a}\) to approximate "
            rf"\(f({_num(near)})\).",
        ],
        value,
        slope,
        step,
        _line_work(value, slope, step, key),
        mistakes,
    )


def _from_polynomial(rng: Random) -> Draft:
    a = rng.choice((1, 2, 3, -1, -2))
    p, q = rng.choice((1, 2)), nonzero(rng, -9, 9)
    step = _signed(rng, rng.choice((Fraction(1, 10), Fraction(1, 5), Fraction(1, 2))))
    value = p * a**3 + q * a
    slope = 3 * p * a * a + q
    if abs(slope) < 2 or not value:
        raise Reject("a flat line")
    near = a + step
    key = value + slope * step
    exact = p * near**3 + q * near
    mistakes = [
        (exact, "That is the exact value. The question asks for the tangent line estimate.", LINE),
        (value - slope * step, "The change in x has a sign.", STEP),
        (value + (p * a * a + q) * step, r"The derivative of \(x^{3}\) is \(3x^{2}\).", SLOPE),
        (Fraction(value), "That is the value at the point of contact.", LINE),
    ]
    formula = mathwrite.polynomial({3: p, 1: q})
    return _estimate(
        [
            math(f"f(x) = {tidy(formula)}", display=True),
            rf"Use the line tangent to the graph of \(f\) at \(x = {a}\) to approximate "
            rf"\(f({_num(near)})\).",
        ],
        value,
        slope,
        step,
        _line_work(Fraction(value), Fraction(slope), step, key),
        mistakes,
    )


def _root(rng: Random) -> Draft:
    """A square or cube root beside a perfect power."""
    if rng.random() < 0.6:
        root, order = rng.choice((2, 4, 5, 8, 10, 20)), 2
        change = rng.choice((-3, -2, -1, 1, 2, 3, 4, 6))
    else:
        root, order = rng.choice((5, 10)), 3
        change = rng.choice((-6, -3, 3, 6, 9))
    base = root**order
    slope = Fraction(1, order * root ** (order - 1))
    key = root + slope * change
    if abs(change) * 10 > base and abs(change) > 1:
        raise Reject("too far from the point")
    tex = sqrt("x") if order == 2 else r"\sqrt[3]{x}"
    shown = tex.replace("x", str(base + change))
    mistakes = [
        (
            root + Fraction(change, root ** (order - 1)),
            rf"The derivative has a \(\frac{{1}}{{{order}}}\).",
            SLOPE,
        ),
        (root - slope * change, "The change in x has a sign.", STEP),
        (Fraction(root + change), "Multiply the change in x by the slope.", SLOPE),
        (slope * change, "That is only the change. Add it to the root.", LINE),
    ]
    return _estimate(
        [
            rf"Use the line tangent to the graph of \(y = {tex}\) at \(x = {base}\) to "
            rf"approximate \({shown}\).",
        ],
        root,
        slope,
        Fraction(change),
        work(
            "Take the slope at the perfect power.",
            rf"{root} + ({mathwrite.number(slope)})({change}) = {_num(key)}",
        ),
        mistakes,
    )


def _exp_or_log(rng: Random) -> Draft:
    k = rng.choice((2, 3, 4, 5, -2, -3))
    c = nonzero(rng, -7, 7)
    step = rng.choice((Fraction(1, 10), Fraction(1, 20), Fraction(1, 50), Fraction(1, 5)))
    if rng.random() < 0.5:
        a, value = 0, Fraction(1 + c)
        formula = mathwrite.signed_sum([(1, f"e^{{{mathwrite.term(k, 'x')}}}"), (c, "")])
        chain = (
            Fraction(c) + 1 + step,
            r"The inside \(" + mathwrite.term(k, "x") + r"\) has a slope.",
            SLOPE,
        )
        zero = (c + k * step, r"\(e^{0} = 1\), not 0.", LINE)
        near = step
    else:
        a, value = 1, Fraction(c)
        formula = mathwrite.signed_sum([(k, r"\ln x"), (c, "")])
        chain = (c + step, r"The factor in front of \(\ln x\) stays in the slope.", SLOPE)
        zero = (k * step, r"Add the value at 1, which is \(f(1)\).", LINE)
        near = 1 + step
    if not value:
        raise Reject("a zero value")
    key = value + k * step
    mistakes = [chain, zero, (value - k * step, "Check the sign of the slope.", STEP)]
    return _estimate(
        [
            math(f"f(x) = {tidy(formula)}", display=True),
            rf"Use the line tangent to the graph of \(f\) at \(x = {a}\) to approximate "
            rf"\(f({_num(near)})\).",
        ],
        value,
        k,
        step,
        _line_work(value, Fraction(k), step, key),
        mistakes,
    )


def _differential(rng: Random) -> Draft:
    a = rng.choice((1, 2, 3, 4))
    b = rng.choice((-3, -2, -1, 1, 2, 3, 4, 5))
    step = rng.choice((Fraction(1, 10), Fraction(1, 5), Fraction(1, 20)))
    kind = rng.choice(("product", "squares", "sum"))
    tex, slope = {
        "product": ("xy", a * b),
        "squares": ("x^{2} - y", a * a - b),
        "sum": ("x + y^{2}", a + b * b),
    }[kind]
    if abs(slope) < 2 or slope == b:
        raise Reject("alike")
    near = a + step
    key = b + slope * step
    at_end = {
        "product": near * b,
        "squares": near**2 - b,
        "sum": near + b * b,
    }[kind]
    mistakes = [
        (b + at_end * step, r"Take the slope at the known point \((a, f(a))\).", SLOPE),
        (slope * step, r"That is only the change in \(y\). Add it to \(f(a)\).", LINE),
        (Fraction(b + slope), "The change in x is not 1.", STEP),
        (a + slope * step, r"Start from \(f(a)\), the y-value, not from \(a\).", LINE),
    ]
    return _estimate(
        [
            rf"The function \(y = f(x)\) satisfies \(\frac{{dy}}{{dx}} = {tex}\), and "
            rf"\(f({a}) = {b}\).",
            rf"Use the line tangent to the graph of \(f\) at \(x = {a}\) to approximate "
            rf"\(f({_num(near)})\).",
        ],
        b,
        slope,
        step,
        work(
            "The equation gives the slope at the known point.",
            rf"\frac{{dy}}{{dx}} = {slope}, \quad {b} + ({slope})({_num(step)}) = {_num(key)}",
        ),
        mistakes,
    )


def _nearest_row(rng: Random) -> Draft:
    start = rng.randint(1, 5)
    points = (start, start + 1, start + 2)
    values = [nonzero(rng, -15, 15) for _ in points]
    slopes = [nonzero(rng, -9, 9) for _ in points]
    index = rng.choice((0, 1, 2))
    step = rng.choice((Fraction(1, 10), Fraction(1, 5))) * (
        1 if index == 0 else -1 if index == 2 else rng.choice((1, -1))
    )
    a, value, slope = points[index], values[index], slopes[index]
    near = a + step
    other = index + 1 if step > 0 and index < 2 else index - 1
    if abs(slope) == 1 or slopes[other] == slope or values[other] == value:
        raise Reject("alike")
    key = value + slope * step
    mistakes = [
        (
            values[other] + slopes[other] * (near - points[other]),
            "Use the row nearest to the new x.",
            LINE,
        ),
        (value - slope * step, "The change in x has a sign.", STEP),
        (values[other] + slope * step, r"Take \(f\) and \(f'\) from the same row.", LINE),
        (value + slopes[other] * step, r"Take \(f\) and \(f'\) from the same row.", SLOPE),
    ]
    table = {
        "type": "table",
        "columns": [r"\(x\)", r"\(f(x)\)", r"\(f'(x)\)"],
        "rows": [[str(x), str(v), str(m)] for x, v, m in zip(points, values, slopes, strict=True)],
    }
    return _estimate(
        [
            r"The table gives values of a differentiable function \(f\) and of its derivative.",
            table,
            rf"Approximate \(f({_num(near)})\) with the tangent line at the value of \(x\) in the "
            rf"table nearest to {_num(near)}.",
        ],
        value,
        slope,
        step,
        _line_work(Fraction(value), Fraction(slope), step, key),
        mistakes,
    )


# -- t2: the estimate and on which side it falls ------------------------------


def _sides(
    stem: list,
    name: str,
    key: Fraction,
    wrong: Fraction,
    over: bool,
    slip: str,
    bend: str,
    explanation: list,
    identity: str,
) -> Draft:
    """Four options from two decisions: the estimate, and on which side it falls."""
    if key == wrong:
        raise Reject("one value")
    options = []
    for value in (key, wrong):
        for said in (OVER, UNDER):
            value_right, side_right = value == key, (said == OVER) == over
            feedback = []
            if not value_right:
                feedback.append(slip)
            if not side_right:
                feedback.append(bend)
            trap = SLOPE if not value_right else BEND if not side_right else None
            options.append(
                Option(
                    paragraph(rf"\({name} \approx {_num(value)}\), {said}"),
                    " ".join(feedback) or bend,
                    value_right and side_right,
                    trap,
                )
            )
    return Draft(
        stem=stem, answer=Choices(tuple(options)), explanation=explanation, identity=identity
    )


def _verdict_bend(up: bool) -> str:
    if up:
        return "The graph bends up, so the tangent line lies below it."
    return "The graph bends down, so the tangent line lies above it."


def _ask_side(a: int, near: Fraction) -> str:
    return (
        rf"The line tangent to the graph of \(f\) at \(x = {a}\) is used to approximate "
        rf"\(f({_num(near)})\). Which describes the result?"
    )


def _explain_side(up: bool, fact: str, key: Fraction) -> list:
    side = "below" if up else "above"
    return work(
        f"{fact} So the tangent line lies {side} the graph.",
        rf"\text{{estimate}} = {_num(key)}",
    )


def _known_shape(rng: Random) -> Draft:
    """A square root, logarithm, exponential or reciprocal, perhaps turned over."""
    kind = rng.choice(("root", "log", "exp", "reciprocal"))
    p = rng.choice((2, 4, 6, 8)) * rng.choice((1, -1))
    step = _signed(rng, rng.choice((Fraction(1, 10), Fraction(1, 5))))
    if kind == "root":
        a = rng.choice((1, 4))
        value, slope = Fraction(p * {1: 1, 4: 2}[a]), Fraction(p, 2 * {1: 1, 4: 2}[a])
        tex, up, wrong_slope = mathwrite.term(p, sqrt("x")), p < 0, slope * 2
        slip = r"The derivative of \(\sqrt{x}\) has a \(\frac{1}{2}\)."
    elif kind == "log":
        a, value, slope = 1, Fraction(0), Fraction(p)
        tex = mathwrite.term(p, r"\ln x")
        up, wrong_slope = p < 0, -slope
        slip = r"\(\ln x\) rises, so the slope has the sign of the factor in front."
    elif kind == "exp":
        a, value, slope = 0, Fraction(p), Fraction(p)
        tex, up, wrong_slope = mathwrite.term(p, "e^{x}"), p > 0, Fraction(0)
        slip = r"The slope of \(e^{x}\) at 0 is 1."
    else:
        a = rng.choice((1, 2))
        value, slope = Fraction(p, a), Fraction(-p, a * a)
        tex = ("-" if p < 0 else "") + frac(str(abs(p)), "x")
        up, wrong_slope = p > 0, -slope
        slip = r"The derivative of \(\frac{1}{x}\) is negative."
    near = a + step
    key, wrong = value + slope * step, value + wrong_slope * step
    bend = _verdict_bend(up)
    return _sides(
        [math(f"f(x) = {tidy(tex)}", display=True), paragraph(_ask_side(a, near))],
        rf"f({_num(near)})",
        key,
        wrong,
        not up,
        slip,
        bend,
        _explain_side(up, rf"Here \(f''\) is {'positive' if up else 'negative'}.", key),
        f"{tex} {near}",
    )


def _cubic_shape(rng: Random) -> Draft:
    a = rng.choice((-3, -2, -1, 1, 2, 3))
    q = nonzero(rng, -9, 9)
    step = _signed(rng, rng.choice((Fraction(1, 10), Fraction(1, 5))))
    p = rng.choice((1, -1, 2, -2))
    value = p * a**3 + q * a
    slope = 3 * p * a * a + q
    if not slope:
        raise Reject("a flat line")
    near = a + step
    up = 6 * p * a > 0
    key, wrong = value + slope * step, value + (p * a * a + q) * step
    tex = mathwrite.polynomial({3: p, 1: q})
    bend = _verdict_bend(up)
    return _sides(
        [math(f"f(x) = {tidy(tex)}", display=True), paragraph(_ask_side(a, near))],
        rf"f({_num(near)})",
        key,
        wrong,
        not up,
        r"The derivative of \(x^{3}\) is \(3x^{2}\).",
        bend,
        _explain_side(up, rf"Near {a}, \(f''\) has the sign of {6 * p * a}.", key),
        f"{tex} {a} {near}",
    )


def _sign_given(rng: Random, step_sign: int) -> Draft:
    a = rng.randint(2, 9)
    value = nonzero(rng, -12, 12)
    slope = nonzero(rng, -9, 9)
    step = step_sign * rng.choice((Fraction(1, 10), Fraction(1, 5), Fraction(3, 10)))
    up = rng.random() < 0.5
    if abs(slope) == 1 or value == slope:
        raise Reject("alike")
    near = a + step
    key, wrong = value + slope * step, value - slope * step
    return _sides(
        [
            paragraph(
                rf"The function \(f\) is twice differentiable, \(f({a}) = {value}\), "
                rf"\(f'({a}) = {slope}\), and \(f''(x) {'>' if up else '<'} 0\) for all \(x\)."
            ),
            paragraph(_ask_side(a, near)),
        ],
        rf"f({_num(near)})",
        key,
        wrong,
        not up,
        "The change in x is the new x less the old, with its sign.",
        _verdict_bend(up),
        _explain_side(up, rf"\(f''\) is {'positive' if up else 'negative'}.", key),
        f"{a} {value} {slope} {near} {up}",
    )


def _right_of_point(rng: Random) -> Draft:
    return _sign_given(rng, 1)


def _left_of_point(rng: Random) -> Draft:
    return _sign_given(rng, -1)


def _slope_table(rng: Random) -> Draft:
    a = rng.randint(1, 6)
    value = nonzero(rng, -12, 12)
    up = rng.random() < 0.5
    sizes = sorted(rng.sample(range(-9, 10), 3), reverse=not up)
    slope = sizes[0]
    if abs(slope) < 2 or not all(sizes):
        raise Reject("a flat line")
    step = rng.choice((Fraction(1, 10), Fraction(1, 5)))
    near = a + step
    key = value + slope * step
    wrong = value + sizes[1] * step
    table = {
        "type": "table",
        "columns": [r"\(x\)", str(a), str(a + 1), str(a + 2)],
        "rows": [[r"\(f'(x)\)", *map(str, sizes)]],
    }
    return _sides(
        [
            paragraph(
                rf"The derivative \(f'\) is {'increasing' if up else 'decreasing'} on the interval "
                rf"\([{a}, {a + 2}]\), and \(f({a}) = {value}\)."
            ),
            table,
            paragraph(_ask_side(a, near)),
        ],
        rf"f({_num(near)})",
        key,
        wrong,
        not up,
        rf"The slope of the tangent line is \(f'({a})\).",
        _verdict_bend(up),
        _explain_side(up, rf"\(f'\) is {'increasing' if up else 'decreasing'}.", key),
        f"{a} {value} {sizes}",
    )


DERIVATIVES = (
    # formula of f'(x), the point, f' there, whether f' increases just to the right of it
    (r"\sqrt{x^{2} + 5}", 2, 3, True),
    (r"\sqrt{x^{2} + 7}", 3, 4, True),
    (r"\sqrt{x^{3} + 1}", 2, 3, True),
    (r"\sqrt{x^{2} + 9}", 4, 5, True),
    (r"\sqrt{x^{3} + 8}", 2, 4, True),
    (r"\sqrt{29 - x^{2}}", 2, 5, False),
    (r"\sqrt{20 - x^{2}}", 2, 4, False),
    (r"\sqrt{25 - x^{2}}", 3, 4, False),
    (r"\frac{20}{x^{2} + 1}", 2, 4, False),
    (r"\frac{20}{x^{2} + 1}", 3, 2, False),
    (r"\frac{12}{x + 1}", 2, 4, False),
    (r"\frac{x^{3}}{4}", 2, 2, True),
    (r"e^{x^{2}} + 3", 0, 4, True),
    (r"3 \cos x + 2", 0, 5, False),
    (r"\ln(x^{2} + 1) + 3", 0, 3, True),
)


def _from_derivative(rng: Random) -> Draft:
    tex, a, slope, up = rng.choice(DERIVATIVES)
    value = nonzero(rng, -12, 12)
    step = rng.choice((Fraction(1, 10), Fraction(1, 5), Fraction(1, 20)))
    near = a + step
    key = value + slope * step
    wrong = value - slope * step
    return _sides(
        [
            paragraph(rf"The function \(f\) has \(f({a}) = {value}\)."),
            math(f"f'(x) = {tidy(tex)}", display=True),
            paragraph(_ask_side(a, near)),
        ],
        rf"f({_num(near)})",
        key,
        wrong,
        not up,
        rf"The slope is \(f'({a}) = {slope}\), and x goes up.",
        _verdict_bend(up),
        _explain_side(up, rf"\(f'\) is {'increasing' if up else 'decreasing'} there.", key),
        f"{tex} {a} {value} {step}",
    )


# -- solvers ------------------------------------------------------------------


def _exact(value) -> mpmath.mpf:
    found = Fraction(float(value)).limit_denominator(100000)
    return mpmath.mpf(found.numerator) / found.denominator


def _solve_t1(q: Printed) -> mpmath.mpf:
    question = plain_text([q.stem[-1]])
    head = plain_text([q.stem[0]]) if "text" in q.stem[0] else ""
    with mpmath.workdps(mathread.DPS):
        if question.startswith("Use the line tangent to the graph of \\(y = "):
            tex, base, number = match(
                r"Use the line tangent to the graph of \\\(y = (.*)\\\) at \\\(x = (\d+)\\\) to "
                r"approximate \\\((.*)\\\)\.",
                question,
            ).groups()
            inside = match(r"\\sqrt(?:\[3\])?\{(\d+)\}", number)[1]
            order = 3 if "[3]" in tex else 2

            def root(x):
                return mpmath.root(x, order)

            a = int(base)
            return _exact(root(a) + mpmath.diff(root, a) * (int(inside) - a))
        if question.startswith("Approximate"):
            shown, stated = match(
                r"Approximate \\\(f\((.*)\)\\\) with the tangent line at the value of \\\(x\\\) "
                r"in the table nearest to (.*)\.",
                question,
            ).groups()
            if shown != stated:
                raise ValueError("two new values")
            near = mathread.read_expr(shown)()
            rows = [[int(cell) for cell in row] for row in q.stem[1]["rows"]]
            a, value, slope = min(rows, key=lambda row: abs(row[0] - near))
            return _exact(value + slope * (near - a))
        a, shown = match(
            r"Use the line tangent to the graph of \\\(f\\\) at \\\(x = (-?\d+)\\\) to "
            r"approximate \\\(f\((.*)\)\\\)\.",
            question,
        ).groups()
        a, near = int(a), mathread.read_expr(shown)()
        if head.startswith("The function \\(f\\)"):
            value, slope = map(
                int,
                match(
                    rf".*\\\(f\({a}\) = (-?\d+)\\\) and \\\(f'\({a}\) = (-?\d+)\\\)\.", head
                ).groups(),
            )
        elif head.startswith("The function \\(y"):
            tex, b = match(
                rf".*\\\(\\frac\{{dy\}}\{{dx\}} = (.*)\\\), and \\\(f\({a}\) = (-?\d+)\\\)\.", head
            ).groups()
            value = int(b)
            slope = mathread.read_expr(tex)(x=a, y=value)
        else:
            f = mathread.read_expr(match(r"f\(x\) = (.*)", formulas([q.stem[0]])[0])[1])
            value = f(x=a)
            slope = mpmath.diff(lambda x: f(x=x), a)
        return _exact(value + slope * (near - a))


def _solve_t2(q: Printed) -> list[str]:
    a, shown = match(
        r"The line tangent to the graph of \\\(f\\\) at \\\(x = (-?\d+)\\\) is used to "
        r"approximate \\\(f\((.*)\)\\\)\. Which describes the result\?",
        plain_text([q.stem[-1]]),
    ).groups()
    with mpmath.workdps(mathread.DPS):
        a, near = int(a), mathread.read_expr(shown)()
        step = near - a
        head = plain_text([q.stem[0]]) if "text" in q.stem[0] else ""
        if not head:
            f = mathread.read_expr(match(r"f\(x\) = (.*)", formulas([q.stem[0]])[0])[1])
            value, slope = f(x=a), mpmath.diff(lambda x: f(x=x), a)
            truth = f(x=near)
        elif "twice differentiable" in head:
            value, slope, sign = match(
                rf".*\\\(f\({a}\) = (-?\d+)\\\), \\\(f'\({a}\) = (-?\d+)\\\), and "
                r"\\\(f''\(x\) ([<>]) 0\\\) for all \\\(x\\\)\.",
                head,
            ).groups()
            value, slope = int(value), int(slope)
            truth = value + slope * step + (1 if sign == ">" else -1) * step**2
        elif head.startswith("The derivative"):
            way, low, high, value = match(
                r"The derivative \\\(f'\\\) is (increasing|decreasing) on the interval "
                r"\\\(\[(\d+), (\d+)\]\\\), and \\\(f\(\d+\) = (-?\d+)\\\)\.",
                head,
            ).groups()
            slopes = [int(cell) for cell in q.stem[1]["rows"][0][1:]]
            if int(low) != a or not a < near < int(high):
                raise ValueError("outside the interval")
            if slopes != sorted(slopes, reverse=way == "decreasing"):
                raise ValueError("the table disagrees with the sentence")
            value, slope = int(value), slopes[0]
            # the graph of f' through the first two entries of the table
            truth = value + mpmath.quad(lambda x: slope + (slopes[1] - slope) * (x - a), [a, near])
        else:
            value = int(match(rf".*\\\(f\({a}\) = (-?\d+)\\\)\.", head)[1])
            tex = match(r"f'\(x\) = (.*)", formulas([q.stem[1]])[0])[1]
            derivative = mathread.read_expr(tex)
            slope = derivative(x=a)
            truth = value + mpmath.quad(lambda x: derivative(x=x), [a, near])
        estimate = value + slope * step
        if mathread.close(estimate, truth):
            raise ValueError("neither side")
        side = OVER if estimate > truth else UNDER
        right = []
        for identifier, content in q.options:
            number, said = match(
                r"\\\(f\(.*\) \\approx (.*)\\\), (an \w+)", plain_text(content)
            ).groups()
            if said == side and mathread.close(mathread.read_expr(number)(), _exact(estimate)):
                right.append(identifier)
    return right


FAMILIES = {
    "t1": {
        "easy": (_from_values, _from_polynomial),
        "medium": (_root, _exp_or_log),
        "hard": (_differential, _nearest_row),
    },
    "t2": {
        "easy": (_known_shape, _cubic_shape),
        "medium": (_right_of_point, _left_of_point),
        "hard": (_slope_table, _from_derivative),
    },
}


def _draw_t1(rng: Random, level: str) -> Draft:
    return drawn([unprinted(family) for family in FAMILIES["t1"][level]], rng, level)


def _draw_t2(rng: Random, level: str) -> Draft:
    return drawn(FAMILIES["t2"][level], rng, level)


TEMPLATES = [
    Template(
        "t1",
        1,
        ("easy", "medium", "hard"),
        _draw_t1,
        _solve_t1,
        est_seconds={"easy": 45, "medium": 60, "hard": 80},
        author=AUTHOR,
    ),
    Template(
        "t2",
        1,
        ("easy", "medium", "hard"),
        _draw_t2,
        _solve_t2,
        est_seconds={"easy": 60, "medium": 60, "hard": 80},
        author=AUTHOR,
    ),
]


# -- machine checks of the hand-written questions ----------------------------


def _fraction(value) -> str:
    return str(Fraction(float(value)).limit_denominator(1000))


def _s01(q) -> str:
    value, a, near = match(
        r"The function \\\(f\\\) has derivative \\\(g\\\) and \\\(f\(2\) = (\d+)\\\)\. The line "
        r"tangent to the graph of \\\(f\\\) at \\\(x = (\d+)\\\) is used to approximate "
        r"\\\(f\((.*)\)\\\)\.",
        plain_text([q.stem[1]]),
    ).groups()
    pieces = segments(q.stem[0]["long_description"])

    def g(x):
        (x1, y1, x2, y2, _, _) = next(p for p in pieces if p[0] <= x <= p[2])
        return int(y1) + int(y2 - y1) * (x - int(x1)) / int(x2 - x1)

    with mpmath.workdps(60):
        a, near = int(a), mathread.read_expr(near)()
        estimate = int(value) + g(a) * (near - a)
        truth = int(value) + mpmath.quad(g, [a, near])
        side = OVER if estimate > truth else UNDER
        right = []
        for identifier, content in q.options.items():
            number, said = match(
                r"\\\(f\(.*\) \\approx (.*)\\\), (an \w+)", plain_text(content)
            ).groups()
            if said == side and mathread.close(mathread.read_expr(number)(), estimate):
                right.append(identifier)
    (only,) = right
    return only


def _s03(q) -> str:
    at, first, one, second, two = match(
        r"Using the line tangent to the graph of \\\(f\\\) at \\\(x = (\d+)\\\) gives "
        r"\\\(f\(([\d.]+)\) \\approx ([\d.]+)\\\) and \\\(f\(([\d.]+)\) \\approx ([\d.]+)\\\)\.",
        plain_text([q.stem[0]]),
    ).groups()
    match(rf"What is \\\(f\({at}\)\\\)\?", plain_text([q.stem[-1]]))
    with mpmath.workdps(mathread.DPS):
        x1, y1, x2, y2 = map(mpmath.mpf, (first, one, second, two))
        rows = mpmath.matrix([[1, x1 - int(at)], [1, x2 - int(at)]])
        value, _ = mpmath.lu_solve(rows, mpmath.matrix([y1, y2]))
        return _fraction(value)


def _s04(q) -> str:
    line = match(
        r".*the tangent line to the graph of \\\(f\\\) is \\\(L\(x\) = (.*)\\\)\.",
        plain_text([q.stem[0]]),
    )[1]
    at = match(
        r"What approximation of \\\(f\(([\d.]+)\)\\\) does this line give\?",
        plain_text([q.stem[-1]]),
    )[1]
    with mpmath.workdps(mathread.DPS):
        return _fraction(mathread.read_expr(line)(x=mpmath.mpf(at)))


def _s05(q) -> str:
    tex, a, near = match(
        r"Let \\\(f\(x\) = (.*)\\\)\. The line tangent to its graph at \\\(x = (\d+)\\\) is used "
        r"to approximate \\\(f\(([\d.]+)\)\\\)\.",
        plain_text([q.stem[0]]),
    ).groups()
    match(r"What is the exact value of .* minus the approximation\?", plain_text([q.stem[-1]]))
    f, a = mathread.read_expr(tex), int(a)
    with mpmath.workdps(mathread.DPS):
        x = mpmath.mpf(near)
        line = f(x=a) + mpmath.diff(lambda t: f(x=t), a) * (x - a)
        return _fraction(f(x=x) - line)


def _s07(q) -> str:
    a, value, first, b, second = match(
        r"The function \\\(f\\\) is twice differentiable and \\\(f''\(x\) < 0\\\) for all "
        r"\\\(x\\\)\. Also \\\(f\((\d+)\) = (-?\d+)\\\), \\\(f'\(\1\) = (-?\d+)\\\) and "
        r"\\\(f'\(([\d.]+)\) = (-?\d+)\\\)\.",
        plain_text([q.stem[0]]),
    ).groups()
    match(
        rf"Which of these could be the value of \\\(f\({re.escape(b)}\)\\\)\?",
        plain_text([q.stem[-1]]),
    )
    step = Fraction(b) - int(a)
    # A falling slope keeps every mean slope between the slopes at the two ends.
    low, high = sorted(int(value) + int(slope) * step for slope in (first, second))
    (only,) = [
        identifier
        for identifier, content in q.options.items()
        if low < Fraction(match(r"\\\((.*)\\\)", plain_text(content))[1]) < high
    ]
    return only


CHECKS = {"s01": _s01, "s03": _s03, "s04": _s04, "s05": _s05, "s07": _s07}
