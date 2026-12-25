r"""Variants for Calculus BC, ``bc-u3-inverse``: the derivative of an inverse function.

``t1`` asks for g'(x), g the inverse of f, as a formula: from a formula for f or from a rule that
f' follows (medium), and from harder rules (hard). Each question has four related functions, and
their four inverses' derivatives are the options. ``t2`` asks for a number: g' at a point from a
table or from single values (easy), where the point must be found or through tangent lines
(medium), and a product or a composite that holds g (hard). ``draw`` uses g'(f(a)) = 1/f'(a).

The solvers read only the print and do not use that rule. They invert f, or a local model of it,
numerically and differentiate the inverse; for a rule that f' follows they step f itself a little
way to both sides of a point and divide the step in x by the step in f.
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
    Reject,
    Template,
    math,
    plain_text,
    table,
)
from apcy.trainer.templates.bc._b549_draw import Asked, asked, shown
from apcy.trainer.templates.bc._b549_read import fit, near
from apcy.trainer.templates.bc._shared import drawn, nonzero, tidy, typed, unprinted, work

SKILL = "bc-u3-inverse"
AUTHOR = "sonnet-5.6"

DEFINED = r"Let \(g\) be the inverse of the function below."
RATE = (
    r"The function \(f\) is positive, increasing and differentiable, \(g\) is its inverse, and "
    r"the equation below holds for every \(x\)."
)
WHICH = r"Which of these is \(g'(x)\)?"
TABLE = (
    r"The function \(f\) is increasing and differentiable, and \(g\) is its inverse. The table "
    r"gives values of \(f\) and \(f'\)."
)
COLUMNS = (r"\(x\)", r"\(f(x)\)", r"\(f'(x)\)")


def frac(top: str, bottom: str) -> str:
    return rf"\frac{{{top}}}{{{bottom}}}"


# -- t1: which is g'(x) --------------------------------------------------------


def _from_rows(rng: Random, lead: str, rows: list, note: str) -> Draft:
    """``rows``: ``(definition, derivative of the inverse)``."""
    made = []
    for definition, answer in rows:
        tidy(definition)
        tidy(answer)
        made.append(
            Asked(
                [lead, shown(definition), WHICH],
                answer,
                rf"This is \(g'(x)\) when \({definition}\).",
                "wrong-point",
                [note, shown(rf"g'(x) = {answer}")],
            )
        )
    return asked(rng, made, "This is 1 over the derivative of f, taken at g(x).")


def _m_formula(rng: Random) -> Draft:
    """e^{kx} or e^{x/k}, and k ln x or ln x / k, each with a constant added or taken away."""
    k, c = rng.randint(2, 9), rng.randint(1, 9)
    if rng.random() < 0.5:
        rows = []
        for sign, less in (("+", "-"), ("-", "+")):
            rows.append(
                (f"f(x) = e^{{{k}x}} {sign} {c}", frac("1", rf"{k}\left(x {less} {c}\right)"))
            )
            rows.append(
                (rf"f(x) = e^{{\frac{{x}}{{{k}}}}} {sign} {c}", frac(str(k), f"x {less} {c}"))
            )
        note = r"Solve \(y = f(x)\) for \(x\) to get \(g\), then differentiate."
    else:
        rows = []
        for sign, less in (("+", "-"), ("-", "+")):
            inside = rf"\left(x {less} {c}\right)"
            rows.append(
                (
                    rf"f(x) = {k}\ln x {sign} {c}",
                    frac("1", str(k)) + rf"e^{{\frac{{x {less} {c}}}{{{k}}}}}",
                )
            )
            rows.append((rf"f(x) = \frac{{\ln x}}{{{k}}} {sign} {c}", rf"{k}e^{{{k}{inside}}}"))
        note = r"Solve \(y = f(x)\) for \(x\) to get \(g\), then differentiate."
    return _from_rows(rng, DEFINED, rows, note)


RATE_NOTE = (
    r"\(g'(x) = \frac{1}{f'(g(x))}\), and \(f(g(x)) = x\): write the right side with \(x\) in "
    r"place of \(f(x)\), then take 1 over it."
)


def _m_rate(rng: Random) -> Draft:
    """f' = f^2 + k, f + k, k f^2 or k f."""
    k = rng.randint(2, 24)
    rows = [
        (rf"f'(x) = \left(f(x)\right)^{{2}} + {k}", frac("1", f"x^{{2}} + {k}")),
        (rf"f'(x) = f(x) + {k}", frac("1", f"x + {k}")),
        (rf"f'(x) = {k}\left(f(x)\right)^{{2}}", frac("1", f"{k}x^{{2}}")),
        (rf"f'(x) = {k}f(x)", frac("1", f"{k}x")),
    ]
    return _from_rows(rng, RATE, rows, RATE_NOTE)


def _h_rate(rng: Random) -> Draft:
    """f' = e^{kf}, k/f, 1/(f^2 + k) or f/(f + k)."""
    k = rng.randint(2, 24)
    rows = [
        (rf"f'(x) = e^{{{k}f(x)}}", rf"e^{{-{k}x}}"),
        (rf"f'(x) = \frac{{{k}}}{{f(x)}}", frac("x", str(k))),
        (rf"f'(x) = \frac{{1}}{{\left(f(x)\right)^{{2}} + {k}}}", f"x^{{2}} + {k}"),
        (rf"f'(x) = \frac{{f(x)}}{{f(x) + {k}}}", frac(f"x + {k}", "x")),
    ]
    return _from_rows(rng, RATE, rows, RATE_NOTE)


def _h_root(rng: Random) -> Draft:
    """f' = the root of f^2 + k, f + k, k f or f^2 + k f."""
    k = rng.randint(2, 24)
    rows = [
        (rf"f'(x) = \sqrt{{\left(f(x)\right)^{{2}} + {k}}}", frac("1", rf"\sqrt{{x^{{2}} + {k}}}")),
        (rf"f'(x) = \sqrt{{f(x) + {k}}}", frac("1", rf"\sqrt{{x + {k}}}")),
        (rf"f'(x) = \sqrt{{{k}f(x)}}", frac("1", rf"\sqrt{{{k}x}}")),
        (
            rf"f'(x) = \sqrt{{\left(f(x)\right)^{{2}} + {k}f(x)}}",
            frac("1", rf"\sqrt{{x^{{2}} + {k}x}}"),
        ),
    ]
    return _from_rows(rng, RATE, rows, RATE_NOTE)


CHOICE_FORMS = {"medium": (_m_formula, _m_rate), "hard": (_h_rate, _h_root)}


def _which(rng: Random, level: str) -> Draft:
    return drawn(CHOICE_FORMS[level], rng, level)


# -- t2: a number ----------------------------------------------------------------

NOT_AT = r"This reads \(f'\) at the number given to \(g\). It is read at \(g\) of that number."
NOT_OVER = r"This is \(f'\) there, not 1 over it."


def _rising(rng: Random) -> dict:
    """x from 1 to 5 with f rising and f' positive."""
    value = rng.randint(-3, 2)
    values = {}
    for x in range(1, 6):
        value += rng.randint(1, 4)
        values[x] = value
    slopes = rng.sample(range(2, 12), 5)
    return {x: (values[x], slopes[x - 1]) for x in values}


def _printed_table(values: dict) -> dict:
    return table(COLUMNS, [[str(x), str(f), str(d)] for x, (f, d) in values.items()])


def _point_in(rng: Random, values: dict, wanted=None) -> tuple:
    """``a`` with ``b = f(a)`` itself in the x column, so that the row for b tempts."""
    found = [
        (a, b)
        for a, (b, _) in values.items()
        if b != a and (b in values if wanted is None else b == wanted)
    ]
    if not found:
        raise Reject("no tempting row")
    return rng.choice(found)


def _e_table(rng: Random) -> Draft:
    values = _rising(rng)
    a, b = _point_in(rng, values)
    slope, other = values[a][1], values[b][1]
    key = Fraction(1, slope)
    mistakes = [
        (Fraction(1, other), NOT_AT, "wrong-point"),
        (slope, NOT_OVER, "no-reciprocal"),
        (other, r"This is \(f'\) at the wrong point, and not 1 over it.", "wrong-point"),
        (Fraction(-1, slope), "The derivative of an inverse has no minus sign.", "no-reciprocal"),
    ]
    return typed(
        [TABLE, _printed_table(values), rf"What is \(g'({b})\)?"],
        key,
        mistakes,
        work(
            rf"\(g({b}) = {a}\) because \(f({a}) = {b}\).",
            rf"g'({b}) = \frac{{1}}{{f'({a})}} = {mathwrite.number(key)}",
        ),
        identity=f"table {values} {b}",
    )


def _e_values(rng: Random) -> Draft:
    a, b = rng.sample(range(1, 10), 2)
    c, d = rng.sample(range(2, 12), 2)
    key = Fraction(1, c)
    mistakes = [
        (Fraction(1, d), NOT_AT, "wrong-point"),
        (c, NOT_OVER, "no-reciprocal"),
        (Fraction(1, a), r"This is 1 over the input of \(f\), not over its derivative.", None),
        (Fraction(-1, c), "The derivative of an inverse has no minus sign.", "no-reciprocal"),
    ]
    return typed(
        [
            rf"The increasing, differentiable function \(f\) has \(f({a}) = {b}\), "
            rf"\(f'({a}) = {c}\) and \(f'({b}) = {d}\). Let \(g\) be the inverse of \(f\).",
            rf"What is \(g'({b})\)?",
        ],
        key,
        mistakes,
        work(
            rf"\(g({b}) = {a}\), so \(f'\) is read at {a}.",
            rf"g'({b}) = \frac{{1}}{{f'({a})}} = {mathwrite.number(key)}",
        ),
        identity=f"values {a} {b} {c} {d}",
    )


def _m_inspect(rng: Random) -> Draft:
    """x^3 + kx + m, or e^{kx} + cx + m: the input that gives b is found by trying."""
    if rng.random() < 0.7:
        k, n, m = rng.randint(1, 9), rng.choice((-2, -1, 1, 2)), rng.randint(-9, 9)
        b = n**3 + k * n + m
        if (k, n, m) == (4, 1, 0):
            raise Reject("the sheet's worked example")
        f = f"x^{{3}} + {mathwrite.term(k, 'x')}" + (
            "" if m == 0 else f" {'+' if m > 0 else '-'} {abs(m)}"
        )
        slope = 3 * n * n + k
        at_b = 3 * b * b + k
        note = rf"Trying small numbers, \(f({n}) = {b}\), and \(f'(x) = 3x^{{2}} + {k}\)."
    else:
        k, c, m = rng.randint(2, 7), rng.randint(1, 9), rng.randint(-8, 9)
        n, b = 0, 1 + m
        f = f"e^{{{k}x}} + {mathwrite.term(c, 'x')}" + (
            "" if m == 0 else f" {'+' if m > 0 else '-'} {abs(m)}"
        )
        slope = k + c
        at_b = None
        note = rf"\(f(0) = {b}\), and \(f'(x) = {k}e^{{{k}x}} + {c}\)."
    tidy(f)
    if b == n:
        raise Reject("the input is the value")
    key = Fraction(1, slope)
    mistakes = [
        (slope, NOT_OVER, "no-reciprocal"),
        (Fraction(-1, slope), "The derivative of an inverse has no minus sign.", "no-reciprocal"),
    ]
    if at_b:
        mistakes.insert(0, (Fraction(1, at_b), NOT_AT, "wrong-point"))
    else:
        mistakes.append(
            (Fraction(1, c), rf"The derivative of \(e^{{{k}x}}\) at 0 is {k}, not 0.", None)
        )
    return typed(
        [DEFINED, math(f"f(x) = {f}", display=True), rf"What is \(g'({b})\)?"],
        key,
        mistakes,
        work(note, rf"g'({b}) = \frac{{1}}{{f'({n})}} = {mathwrite.number(key)}"),
        identity=f"inspect {f} {b}",
    )


def _m_line(rng: Random) -> Draft:
    """The tangent line of the inverse from the tangent line of f."""
    a = nonzero(rng, -6, 6)
    m, q = rng.randint(2, 7), nonzero(rng, -9, 9)
    b = m * a + q
    if b in (a, 0):
        raise Reject("the two points meet")
    key = a - Fraction(b, m)
    line = f"y = {mathwrite.term(m, 'x')} {'+' if q > 0 else '-'} {abs(q)}"
    mistakes = [
        (
            a - b * m,
            r"The slope of the line for \(g\) is 1 over the slope for \(f\).",
            "no-reciprocal",
        ),
        (
            b - Fraction(a, m),
            r"The point on the graph of \(g\) has the two numbers exchanged.",
            "wrong-point",
        ),
        (b - a * m, r"This is the constant of the line for \(f\).", "wrong-point"),
    ]
    mistakes = [row for row in mistakes if row[0] != key]
    return typed(
        [
            r"The function \(f\) is increasing and differentiable, with inverse \(g\). The line "
            rf"tangent to the graph of \(f\) where \(x = {a}\) is shown below.",
            math(line, display=True),
            rf"The line tangent to the graph of \(g\) where \(x = {b}\) is \(y = px + r\). What is "
            r"\(r\)?",
        ],
        key,
        mistakes,
        work(
            rf"The point \(({a}, {b})\) is on the graph of \(f\), so \(({b}, {a})\) is on the "
            rf"graph of \(g\), where the slope is \(\frac{{1}}{{{m}}}\).",
            rf"r = {a} - \frac{{1}}{{{m}}}\left({b}\right) = {mathwrite.number(key)}",
        ),
        identity=f"line {a} {m} {q}",
    )


def _h_times(rng: Random) -> Draft:
    values = _rising(rng)
    a, b = _point_in(rng, values)
    slope, other = values[a][1], values[b][1]
    key = a + Fraction(b, slope)
    mistakes = [
        (a + Fraction(b, other), NOT_AT, "wrong-point"),
        (a + b * slope, NOT_OVER, "no-reciprocal"),
        (Fraction(1, slope), r"The product \(x\,g(x)\) needs the product rule.", "missing-rule"),
        (
            Fraction(b, slope),
            r"The product rule has a second term, \(g(x)\) itself.",
            "missing-rule",
        ),
        (b + Fraction(a, slope), "The two numbers are in each other's places.", "wrong-point"),
    ]
    return typed(
        [TABLE, _printed_table(values), r"Let \(h(x) = x\,g(x)\).", rf"What is \(h'({b})\)?"],
        key,
        [row for row in mistakes if row[0] != key],
        work(
            rf"By the product rule \(h'(x) = g(x) + x\,g'(x)\), and \(g({b}) = {a}\).",
            rf"h'({b}) = {a} + {b} \cdot \frac{{1}}{{{slope}}} = {mathwrite.number(key)}",
        ),
        identity=f"times {values} {b}",
    )


def _h_square(rng: Random) -> Draft:
    values = _rising(rng)
    c = rng.choice((2, 3))
    a, b = _point_in(rng, values, wanted=c * c)
    slope = values[a][1]
    at_c = values[c][1]
    key = Fraction(2 * c, slope)
    mistakes = [
        (
            Fraction(1, slope),
            r"The chain rule also needs the derivative of \(x^{2}\).",
            "missing-rule",
        ),
        (Fraction(2 * c, at_c), rf"\(f'\) is read where \(f\) takes the value {b}.", "wrong-point"),
        (2 * c * slope, NOT_OVER, "no-reciprocal"),
        (Fraction(1, at_c), r"This ignores the square inside \(g\).", "wrong-point"),
    ]
    return typed(
        [
            TABLE,
            _printed_table(values),
            r"Let \(h(x) = g\left(x^{2}\right)\).",
            rf"What is \(h'({c})\)?",
        ],
        key,
        [row for row in mistakes if row[0] != key],
        work(
            rf"By the chain rule \(h'(x) = g'\left(x^{{2}}\right) \cdot 2x\), and "
            rf"\(g({b}) = {a}\).",
            rf"h'({c}) = \frac{{1}}{{{slope}}} \cdot {2 * c} = {mathwrite.number(key)}",
        ),
        identity=f"square {values} {c}",
    )


VALUE_FORMS = {
    "easy": (_e_table, _e_values),
    "medium": (_m_inspect, _m_line),
    "hard": (_h_times, _h_square),
}


def _value(rng: Random, level: str) -> Draft:
    return drawn([unprinted(family) for family in VALUE_FORMS[level]], rng, level)


# -- solving from the printed question ------------------------------------------


def _inverse_slope(f, value, start) -> mpmath.mpf:
    """The derivative of the inverse at ``value``, from the inverse found numerically."""

    def g(y):
        return mpmath.findroot(lambda t: f(t) - y, start)

    with mpmath.workdps(40):
        return mpmath.diff(g, value)


def _stepped_slope(rule, value) -> mpmath.mpf:
    """dx/df at a point of a function that follows f' = rule(f): one Runge-Kutta step each way."""
    with mpmath.workdps(50):
        # The step in x is small beside the rate, so that f moves very little however fast it is.
        h = mpmath.mpf("1e-9") / (1 + abs(rule(mpmath.mpf(value))))

        def step(size):
            y = mpmath.mpf(value)
            k1 = rule(y)
            k2 = rule(y + size * k1 / 2)
            k3 = rule(y + size * k2 / 2)
            k4 = rule(y + size * k3)
            return y + size * (k1 + 2 * k2 + 2 * k3 + k4) / 6

        return 2 * h / (step(h) - step(-h))


def _solve_which(q: Printed) -> list[str]:
    lead, shown_block, question = q.stem
    if plain_text([question]) != WHICH:
        raise ValueError("a question this does not know")
    left, _, right = shown_block["tex"].partition(" = ")
    truths = []
    if plain_text([lead]) == DEFINED and left == "f(x)":
        f = mathread.read_expr(right)
        for start in ("0.4", "0.9", "1.7"):
            y = f(x=mpmath.mpf(start))
            truths.append((y, _inverse_slope(lambda t: f(x=t), y, mpmath.mpf(start))))
    elif plain_text([lead]) == RATE and left == "f'(x)":
        rule = mathread.read_expr(right.replace("f(x)", "y"))
        for value in ("0.6", "1.3", "2.1"):
            truths.append((mpmath.mpf(value), _stepped_slope(lambda t: rule(y=t), value)))
    else:
        raise ValueError("an introduction this does not know")
    found = []
    for identifier, content in q.options:
        option = mathread.read_expr(content[0]["tex"])
        if all(near(option(x=x), slope, "1e-10") for x, slope in truths):
            found.append(identifier)
    return found


def _rows_of(block: dict) -> dict:
    if block["columns"] != list(COLUMNS):
        raise ValueError("unknown columns")
    return {int(x): (int(f), int(d)) for x, f, d in block["rows"]}


def _model(rows: dict, value: int) -> tuple:
    """A function with the table's value and slope where f takes ``value``, and that x."""
    (a,) = [x for x, (f, _) in rows.items() if f == value]
    slope = rows[a][1]
    return (lambda t: value + slope * (t - a) + (t - a) ** 2 / 7), a


def _solve_value(q: Printed):
    first = plain_text(q.stem[:1])
    last = plain_text(q.stem[-1:])
    if first == TABLE:
        rows = _rows_of(q.stem[1])
        if len(q.stem) == 3:
            b = int(fit(r"What is \\\(g'\((-?\d+)\)\\\)\?", last)[1])
            f, a = _model(rows, b)
            result = _inverse_slope(f, b, a)
        else:
            given = plain_text([q.stem[2]])
            at = int(fit(r"What is \\\(h'\((-?\d+)\)\\\)\?", last)[1])
            if given == r"Let \(h(x) = x\,g(x)\).":
                f, a = _model(rows, at)
                result = a + at * _inverse_slope(f, at, a)
            elif given == r"Let \(h(x) = g\left(x^{2}\right)\).":
                f, a = _model(rows, at * at)
                result = _inverse_slope(f, at * at, a) * 2 * at
            else:
                raise ValueError("a function this does not know")
    elif first == DEFINED:
        right = q.stem[1]["tex"].partition(" = ")[2]
        f = mathread.read_expr(right)
        b = int(fit(r"What is \\\(g'\((-?\d+)\)\\\)\?", last)[1])
        start = mpmath.findroot(lambda t: f(x=t) - b, mpmath.mpf("0.3"))
        result = _inverse_slope(lambda t: f(x=t), b, start)
    elif found := re.fullmatch(
        r"The increasing, differentiable function \\\(f\\\) has \\\(f\((\d+)\) = (\d+)\\\), "
        r"\\\(f'\(\1\) = (\d+)\\\) and \\\(f'\(\2\) = (\d+)\\\)\. Let \\\(g\\\) be the inverse of "
        r"\\\(f\\\)\.",
        first,
    ):
        a, b, c, _ = (int(n) for n in found.groups())
        if int(fit(r"What is \\\(g'\((\d+)\)\\\)\?", last)[1]) != b:
            raise ValueError("another point")
        result = _inverse_slope(lambda t: b + c * (t - a) + (t - a) ** 2 / 7, b, a)
    else:
        a = int(
            fit(
                r"The function \\\(f\\\) is increasing and differentiable, with inverse "
                r"\\\(g\\\)\. "
                r"The line tangent to the graph of \\\(f\\\) where \\\(x = (-?\d+)\\\) is shown "
                r"below\.",
                first,
            )[1]
        )
        b = int(
            fit(
                r"The line tangent to the graph of \\\(g\\\) where \\\(x = (-?\d+)\\\) is "
                r"\\\(y = px \+ r\\\)\. What is \\\(r\\\)\?",
                last,
            )[1]
        )
        line = mathread.read_expr(q.stem[1]["tex"].partition(" = ")[2])
        if line(x=a) != b:
            raise ValueError("the point is not on the line")
        slope = line(x=a + 1) - line(x=a)
        f = lambda t: b + slope * (t - a) + (t - a) ** 2 / 7  # noqa: E731
        result = a - b * _inverse_slope(f, b, a)
    exact = Fraction(mpmath.nstr(result, 25)).limit_denominator(1000)
    if not near(mpmath.mpf(exact.numerator) / exact.denominator, result, "1e-15"):
        raise ValueError("not a simple number")
    return exact


TEMPLATES = [
    Template(
        "t1",
        1,
        ("medium", "hard"),
        _which,
        _solve_which,
        est_seconds={"medium": 70, "hard": 90},
        author=AUTHOR,
    ),
    Template(
        "t2",
        1,
        ("easy", "medium", "hard"),
        _value,
        _solve_value,
        est_seconds={"easy": 40, "medium": 80, "hard": 110},
        author=AUTHOR,
    ),
]
