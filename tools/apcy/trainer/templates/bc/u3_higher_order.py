r"""Variants for Calculus BC, ``bc-u3-higher-order``: second and higher derivatives.

``t1`` gives dy/dx in x and y and asks for d^2y/dx^2 as an expression: a quotient or a linear rule
(medium), products and trigonometric rules (hard). Each question has four related rules, and their
four second derivatives are the options. ``t2`` asks for a number: a derivative of a polynomial or
of a sine or exponential (easy), y'' at a point from dy/dx, or from a table through a product
(medium), and y'' from a relation, or from a table through a composite (hard). ``draw``
differentiates term by term.

The solvers read only the print. They follow the printed rule or relation a little way to both
sides of a point and take the change of the slope, or differentiate the printed function
numerically.
"""

from __future__ import annotations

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
from apcy.trainer.templates.bc._b549_draw import Asked, asked, over, shown
from apcy.trainer.templates.bc._b549_read import fit, near
from apcy.trainer.templates.bc._shared import drawn, nonzero, tidy, typed, unprinted, work

SKILL = "bc-u3-higher-order"
AUTHOR = "sonnet-5.6"

RULE = r"The function \(y\) is differentiable and satisfies the equation below."
WHICH = r"Which of these is \(\frac{d^{2}y}{dx^{2}}\) in terms of \(x\) and \(y\)?"
NOTE = (
    r"Differentiate the right side with respect to \(x\), where \(y\) is a function of \(x\), "
    r"then put the given expression in for every \(\frac{dy}{dx}\)."
)


def plus(*parts: str) -> str:
    """Terms joined with their signs; empty ones left out."""
    text = ""
    for part in parts:
        if not part:
            continue
        if not text:
            text = part
        else:
            text += f" - {part[1:]}" if part.startswith("-") else f" + {part}"
    return text


# -- t1: which is y'' -----------------------------------------------------------


def _from_rows(rng: Random, rows: list) -> Draft:
    """``rows``: ``(dy/dx, d^2y/dx^2)``."""
    made = []
    for first, second in rows:
        tidy(first)
        tidy(second)
        rule = rf"\frac{{dy}}{{dx}} = {first}"
        made.append(
            Asked(
                [RULE, shown(rule), WHICH],
                second,
                rf"This is \(\frac{{d^{{2}}y}}{{dx^{{2}}}}\) when \({rule}\).",
                None,
                [NOTE, shown(rf"\frac{{d^{{2}}y}}{{dx^{{2}}}} = {second}")],
            )
        )
    return asked(rng, made, "The right side was differentiated, with the chain rule for y.")


def _m_quotient(rng: Random) -> Draft:
    """y' = a x/y, -a x/y, a y/x and -a y/x."""
    a = rng.randint(2, 15)
    if a == 3:
        raise Reject("the sheet's worked example")
    ax, ay = mathwrite.term(a, "x"), mathwrite.term(a, "y")
    top = plus(mathwrite.term(a, "y^{2}"), mathwrite.term(-a * a, "x^{2}"))
    both = plus(mathwrite.term(a, "y^{2}"), mathwrite.term(a * a, "x^{2}"))
    rows = [
        (over(ax, "y"), over(top, "y^{3}")),
        ("-" + over(ax, "y"), "-" + over(both, "y^{3}")),
        (over(ay, "x"), over(mathwrite.term(a * (a - 1), "y"), "x^{2}")),
        ("-" + over(ay, "x"), over(mathwrite.term(a * (a + 1), "y"), "x^{2}")),
    ]
    return _from_rows(rng, rows)


def _m_linear(rng: Random) -> Draft:
    """y' = ax + by with each sign."""
    a, b = rng.randint(2, 7), rng.randint(2, 7)
    rows = []
    for s in (1, -1):
        for t in (1, -1):
            first = plus(mathwrite.term(s * a, "x"), mathwrite.term(t * b, "y"))
            second = plus(
                str(s * a), mathwrite.term(s * t * a * b, "x"), mathwrite.term(b * b, "y")
            )
            rows.append((first, second))
    return _from_rows(rng, rows)


def _h_powers(rng: Random) -> Draft:
    """y' = k x y^2, k x^2 y, k x y and k x / y^2."""
    k = rng.randint(2, 15)
    rows = [
        (
            f"{k}xy^{{2}}",
            plus(mathwrite.term(k, "y^{2}"), mathwrite.term(2 * k * k, "x^{2}y^{3}")),
        ),
        (f"{k}x^{{2}}y", plus(mathwrite.term(2 * k, "xy"), mathwrite.term(k * k, "x^{4}y"))),
        (f"{k}xy", plus(mathwrite.term(k, "y"), mathwrite.term(k * k, "x^{2}y"))),
        (
            over(mathwrite.term(k, "x"), "y^{2}"),
            over(str(k), "y^{2}") + " - " + over(mathwrite.term(2 * k * k, "x^{2}"), "y^{5}"),
        ),
    ]
    return _from_rows(rng, rows)


def _h_trig(rng: Random) -> Draft:
    """y' = k y cos x, k y sin x, k x cos y and k x sin y."""
    k = rng.randint(2, 15)
    cos_x, sin_x = r"\cos x", r"\sin x"
    both = r"\sin y\cos y"
    rows = [
        (
            f"{k}y{cos_x}",
            plus(mathwrite.term(k * k, r"y\cos^{2} x"), mathwrite.term(-k, r"y\sin x")),
        ),
        (
            f"{k}y{sin_x}",
            plus(mathwrite.term(k * k, r"y\sin^{2} x"), mathwrite.term(k, r"y\cos x")),
        ),
        (
            rf"{k}x\cos y",
            plus(mathwrite.term(k, r"\cos y"), mathwrite.term(-k * k, "x^{2}" + both)),
        ),
        (
            rf"{k}x\sin y",
            plus(mathwrite.term(k, r"\sin y"), mathwrite.term(k * k, "x^{2}" + both)),
        ),
    ]
    return _from_rows(rng, rows)


CHOICE_FORMS = {"medium": (_m_quotient, _m_linear), "hard": (_h_powers, _h_trig)}


def _which(rng: Random, level: str) -> Draft:
    return drawn(CHOICE_FORMS[level], rng, level)


# -- t2: a number ----------------------------------------------------------------


def _value_of(value: Fraction) -> str:
    return mathwrite.number(Fraction(value))


def _e_poly(rng: Random) -> Draft:
    """f''(n) or f'''(n) of a polynomial."""
    a, b, c = nonzero(rng, -3, 3), nonzero(rng, -6, 6), nonzero(rng, -9, 9)
    top = rng.choice((4, 5))
    n = nonzero(rng, -2, 2)
    order = rng.choice((2, 3))
    terms = {top: a, 3: b, 1: c}
    f = mathwrite.polynomial(terms)

    def derived(k: int) -> Fraction:
        total = Fraction(0)
        for p, coefficient in terms.items():
            if p >= k:
                factor = 1
                for i in range(k):
                    factor *= p - i
                total += coefficient * factor * Fraction(n) ** (p - k)
        return total

    key = derived(order)
    primes = "'" * order
    mistakes = [
        (derived(order - 1), "This is one derivative short.", "too-few"),
        (derived(order + 1), "This is one derivative too many.", "too-few"),
        (derived(order) + c, "A linear term leaves nothing after two derivatives.", None),
        (-key, "The sign is wrong.", None),
    ]
    return typed(
        [math(f"f(x) = {f}", display=True), rf"What is \(f{primes}({n})\)?"],
        key,
        [row for row in mistakes if row[0] != key],
        work(
            "Differentiate one step at a time, then put in the number.",
            f"f{primes}({n}) = {_value_of(key)}",
        ),
        identity=f"poly {f} {n} {order}",
    )


def _e_cycle(rng: Random) -> Draft:
    """A high derivative of e^{kx}, sin kx or cos kx at 0."""
    name = rng.choice(("exp", "sin", "cos"))
    k = rng.randint(2, 3)
    if name == "exp":
        order = rng.randint(3, 6)
        sign, function = 1, f"e^{{{k}x}}"
    else:
        order = rng.choice((3, 5, 7)) if name == "sin" else rng.choice((4, 6))
        function = rf"\{name} {k}x"
        turn = (order - 1) // 2 if name == "sin" else order // 2
        sign = -1 if turn % 2 else 1
    m = rng.randint(1, 5)
    if m > 1:
        function = f"{m}{function}"
    key = Fraction(sign * m * k**order)
    mistakes = [
        (-key, "The sign goes wrong in the cycle of derivatives.", "wrong-cycle"),
        (
            m * sign * k,
            "The inside gives one factor for every derivative, not one in all.",
            "chain-factor",
        ),
        (m * sign * k ** (order - 1), "This is one factor of the inside short.", "too-few"),
        (m * sign, "The factors from the inside are missing.", "chain-factor"),
    ]
    return typed(
        [math(f"f(x) = {function}", display=True), rf"What is \(f^{{({order})}}(0)\)?"],
        key,
        [row for row in mistakes if row[0] != key],
        work(
            "Each derivative brings the coefficient of x out once more; sine and cosine repeat "
            "every four.",
            rf"f^{{({order})}}(0) = {_value_of(key)}",
        ),
        identity=f"cycle {function} {order}",
    )


def _m_rate(rng: Random) -> Draft:
    """y'' at a point from dy/dx = a x^m + b y^n."""
    a, b = nonzero(rng, -4, 4), nonzero(rng, -3, 3)
    m, n = rng.choice((1, 2, 3)), 2
    x0, y0 = nonzero(rng, -2, 2), nonzero(rng, -2, 2)
    first = a * x0**m + b * y0**n
    key = Fraction(m * a * x0 ** (m - 1) + n * b * y0 ** (n - 1) * first)
    if first == 0 or abs(key) > 300:
        raise Reject("flat or large")
    rhs = plus(mathwrite.term(a, mathwrite.power("x", m)), mathwrite.term(b, f"y^{{{n}}}"))
    mistakes = [
        (
            m * a * x0 ** (m - 1) + n * b * y0 ** (n - 1),
            r"The derivative of \(y^{2}\) is \(2y\frac{dy}{dx}\): the last factor is missing.",
            "chain-factor",
        ),
        (first, r"This is the first derivative.", "too-few"),
        (m * a * x0 ** (m - 1), r"The term in \(y\) changes with \(x\) too.", "chain-factor"),
        (
            m * a * x0 ** (m - 1) + n * b * first,
            r"The factor \(y\) is missing from the derivative of \(y^{2}\).",
            None,
        ),
    ]
    return typed(
        [
            RULE,
            math(rf"\frac{{dy}}{{dx}} = {rhs}", display=True),
            rf"The graph passes through \(\left({x0}, {y0}\right)\). What is "
            r"\(\frac{d^{2}y}{dx^{2}}\) there?",
        ],
        key,
        [row for row in mistakes if row[0] != key],
        work(
            rf"At the point \(\frac{{dy}}{{dx}} = {first}\). " + NOTE,
            rf"\frac{{d^{{2}}y}}{{dx^{{2}}}} = {_value_of(key)}",
        ),
        identity=f"rate {rhs} {x0} {y0}",
    )


def _table_values(rng: Random) -> dict:
    return {
        x: (nonzero(rng, -6, 6), nonzero(rng, -6, 6), nonzero(rng, -6, 6)) for x in (1, 2, 4, 9)
    }


TABLE = r"The table gives values of a twice differentiable function \(f\) and of its derivatives."
COLUMNS = (r"\(x\)", r"\(f(x)\)", r"\(f'(x)\)", r"\(f''(x)\)")


def _printed_table(values: dict) -> dict:
    return table(COLUMNS, [[str(x), *map(str, row)] for x, row in values.items()])


def _m_table(rng: Random) -> Draft:
    """h'' of x f(x) or of x^2 f(x)."""
    values = _table_values(rng)
    a = rng.choice((2, 4))
    f0, f1, f2 = values[a]
    if rng.random() < 0.5:
        rule = "x f(x)"
        key = Fraction(2 * f1 + a * f2)
        mistakes = [
            (a * f2, r"The product rule gives two terms in \(f'\) as well.", "rule-twice"),
            (f1 + a * f2, "The second use of the product rule gives the term twice.", "rule-twice"),
            (f2, "Differentiating each factor twice is not the rule.", "rule-twice"),
            (f1 * a + f0, "This is the first derivative.", "too-few"),
        ]
        steps = rf"h''({a}) = 2f'({a}) + {a}f''({a}) = {_value_of(key)}"
    else:
        rule = "x^{2} f(x)"
        key = Fraction(2 * f0 + 4 * a * f1 + a * a * f2)
        mistakes = [
            (a * a * f2, "Only one of the three terms was kept.", "rule-twice"),
            (2 * f0 + 2 * a * f1 + a * a * f2, r"The middle term comes twice.", "rule-twice"),
            (2 * f2, "Differentiating each factor twice is not the rule.", "rule-twice"),
            (2 * a * f0 + a * a * f1, "This is the first derivative.", "too-few"),
        ]
        steps = rf"h''({a}) = 2f({a}) + {4 * a}f'({a}) + {a * a}f''({a}) = {_value_of(key)}"
    return typed(
        [TABLE, _printed_table(values), rf"Let \(h(x) = {rule}\).", rf"What is \(h''({a})\)?"],
        key,
        [row for row in mistakes if row[0] != key],
        work("Apply the product rule twice.", steps),
        identity=f"product {rule} {a} {values[a]}",
    )


def _h_composed(rng: Random) -> Draft:
    """h'' of f(x^2)."""
    values = _table_values(rng)
    c = rng.choice((2, 3))
    b = c * c
    _, f1, f2 = values[b]
    key = Fraction(2 * f1 + 4 * b * f2)
    mistakes = [
        (4 * b * f2, "The product rule on the second step gives a second term.", "rule-twice"),
        (
            2 * f1 + 2 * c * f2,
            r"The inner derivative \(2x\) appears twice in that term.",
            "chain-factor",
        ),
        (f2, r"The derivatives of \(x^{2}\) are missing.", "chain-factor"),
        (2 * c * f1, "This is the first derivative.", "too-few"),
        (2 * f2, "The chain rule gives a product, which needs the product rule.", "rule-twice"),
    ]
    return typed(
        [
            TABLE,
            _printed_table(values),
            r"Let \(h(x) = f\left(x^{2}\right)\).",
            rf"What is \(h''({c})\)?",
        ],
        key,
        [row for row in mistakes if row[0] != key],
        work(
            r"\(h'(x) = 2x f'\left(x^{2}\right)\), a product, so differentiate with both rules.",
            rf"h''({c}) = 2f'({b}) + {4 * b}f''({b}) = {_value_of(key)}",
        ),
        identity=f"composed {c} {f1} {f2}",
    )


def _h_implicit(rng: Random) -> Draft:
    """y'' at a point of a x^2 + b y^2 = c or x^2 + kxy + y^2 = c."""
    x0, y0 = nonzero(rng, -3, 3), nonzero(rng, -3, 3)
    if rng.random() < 0.5:
        a, b = rng.randint(1, 4), rng.randint(1, 4)
        c = a * x0**2 + b * y0**2
        relation = f"{mathwrite.term(a, 'x^{2}')} + {mathwrite.term(b, 'y^{2}')} = {c}"
        first = Fraction(-a * x0, b * y0)
        key = -(a + b * first**2) / (b * y0)
        mistakes = [
            (first, "This is the first derivative.", "too-few"),
            (
                -Fraction(a, b * y0),
                r"The term with \(\left(\frac{dy}{dx}\right)^{2}\) is missing.",
                "chain-factor",
            ),
            (-key, "The sign is wrong.", None),
            (
                -Fraction(a, b),
                r"Only the constants were differentiated: \(y\) changes too.",
                "chain-factor",
            ),
        ]
    else:
        k = rng.choice((-3, -1, 1, 3))
        c = x0**2 + k * x0 * y0 + y0**2
        if x0 == y0 or c == 0:
            raise Reject("flat")
        relation = plus("x^{2}", mathwrite.term(k, "xy"), "y^{2}") + f" = {c}"
        bottom = k * x0 + 2 * y0
        if bottom == 0:
            raise Reject("upright")
        first = Fraction(-(2 * x0 + k * y0), bottom)
        key = -(2 + 2 * k * first + 2 * first**2) / bottom
        mistakes = [
            (first, "This is the first derivative.", "too-few"),
            (
                -(2 + k * first + 2 * first**2) / bottom,
                r"The product \(xy\) gives its cross term twice.",
                "rule-twice",
            ),
            (
                -(2 + 2 * k * first) / bottom,
                r"The term with \(\left(\frac{dy}{dx}\right)^{2}\) is missing.",
                "chain-factor",
            ),
            (-key, "The sign is wrong.", None),
        ]
    if key == 0 or key.denominator > 200 or abs(key.numerator) > 500:
        raise Reject("awkward")
    return typed(
        [
            rf"The point \(\left({x0}, {y0}\right)\) lies on the curve below.",
            math(relation, display=True),
            r"What is \(\frac{d^{2}y}{dx^{2}}\) at that point?",
        ],
        key,
        [row for row in mistakes if row[0] != key],
        work(
            "Differentiate twice, then put in the point and the slope there.",
            rf"\frac{{dy}}{{dx}} = {_value_of(first)}",
            rf"\frac{{d^{{2}}y}}{{dx^{{2}}}} = {_value_of(key)}",
        ),
        identity=f"implicit {relation} {x0} {y0}",
    )


VALUE_FORMS = {
    "easy": (_e_poly, _e_cycle),
    "medium": (_m_rate, _m_table),
    "hard": (_h_composed, _h_implicit),
}


def _value(rng: Random, level: str) -> Draft:
    return drawn([unprinted(family) for family in VALUE_FORMS[level]], rng, level)


# -- solving from the printed question ------------------------------------------


def _rule_of(tex: str):
    """``dy/dx = ...`` as a function of x and y."""
    right = mathread.read_expr(fit(r"\\frac\{dy\}\{dx\} = (.*)", tex)[1])

    def at(x, y):
        return right(**{n: {"x": x, "y": y}[n] for n in right.variables})

    return at


def _bend(rule, x, y) -> mpmath.mpf:
    """The change of the slope along the solution through (x, y): one Runge-Kutta step each way."""
    h = mpmath.mpf("1e-12")

    def slope_at(size):
        k1 = rule(x, y)
        k2 = rule(x + size / 2, y + size * k1 / 2)
        k3 = rule(x + size / 2, y + size * k2 / 2)
        k4 = rule(x + size, y + size * k3)
        return rule(x + size, y + size * (k1 + 2 * k2 + 2 * k3 + k4) / 6)

    return (slope_at(h) - slope_at(-h)) / (2 * h)


POINTS = (("0.7", "1.3"), ("-1.1", "0.6"), ("1.9", "-0.8"))


def _solve_which(q: Printed) -> list[str]:
    lead, middle, question = q.stem
    if plain_text([lead]) != RULE or plain_text([question]) != WHICH:
        raise ValueError("a question this does not know")
    rule = _rule_of(middle["tex"])
    found = []
    with mpmath.workdps(60):
        places = [(mpmath.mpf(x), mpmath.mpf(y)) for x, y in POINTS]
        truths = [_bend(rule, x, y) for x, y in places]
        for identifier, content in q.options:
            option = mathread.read_expr(content[0]["tex"])
            if all(
                near(option(**{n: {"x": x, "y": y}[n] for n in option.variables}), v, "1e-12")
                for (x, y), v in zip(places, truths)
            ):
                found.append(identifier)
    return found


def _rational(value) -> Fraction:
    exact = Fraction(mpmath.nstr(value, 30)).limit_denominator(100000)
    if not near(mpmath.mpf(exact.numerator) / exact.denominator, value, "1e-12"):
        raise ValueError("not a simple number")
    return exact


def _bend_of_relation(gap, x0, y0) -> mpmath.mpf:
    """y'' from y itself solved next to the point."""

    def height(x):
        return mpmath.findroot(lambda t: gap(x, t), y0)

    return mpmath.diff(height, x0, 2)


def _solve_value(q: Printed):
    first = plain_text(q.stem[:1])
    last = plain_text(q.stem[-1:])
    with mpmath.workdps(60):
        if first == RULE:
            rule = _rule_of(q.stem[1]["tex"])
            found = fit(
                r"The graph passes through \\\(\\left\((-?\d+), (-?\d+)\\right\)\\\)\. What is "
                r"\\\(\\frac\{d\^\{2\}y\}\{dx\^\{2\}\}\\\) there\?",
                last,
            )
            return _rational(_bend(rule, mpmath.mpf(found[1]), mpmath.mpf(found[2])))
        if first == TABLE:
            if q.stem[1]["columns"] != list(COLUMNS):
                raise ValueError("unknown columns")
            rows = {int(r[0]): [int(n) for n in r[1:]] for r in q.stem[1]["rows"]}
            rule = fit(r"Let \\\(h\(x\) = (.*)\\\)\.", plain_text([q.stem[2]]))[1]
            a = int(fit(r"What is \\\(h''\((\d)\)\\\)\?", last)[1])

            def model(point):
                f0, f1, f2 = rows[point]
                return lambda t: f0 + f1 * (t - point) + f2 * (t - point) ** 2 / mpmath.mpf(2)

            if rule == r"f\left(x^{2}\right)":
                f = model(a * a)
                h = lambda x: f(x * x)  # noqa: E731
            else:
                power = {"x f(x)": 1, "x^{2} f(x)": 2}[rule]
                f = model(a)
                h = lambda x: x**power * f(x)  # noqa: E731
            return _rational(mpmath.diff(h, mpmath.mpf(a), 2))
        if found := _point_of(first):
            left, right = mathread.read_equation(q.stem[1]["tex"])

            def gap(x, y):
                given = {"x": x, "y": y}
                return left(**{n: given[n] for n in left.variables}) - right(
                    **{n: given[n] for n in right.variables}
                )

            x0, y0 = found
            if not near(gap(mpmath.mpf(x0), mpmath.mpf(y0)), 0):
                raise ValueError("the point is not on the curve")
            return _rational(_bend_of_relation(gap, mpmath.mpf(x0), mpmath.mpf(y0)))
        function = mathread.read_expr(q.stem[0]["tex"].partition(" = ")[2])
        if asked_primes := _maybe(r"What is \\\(f('+)\((-?\d+)\)\\\)\?", last):
            order, at = len(asked_primes[1]), int(asked_primes[2])
        else:
            found = fit(r"What is \\\(f\^\{\((\d+)\)\}\(0\)\\\)\?", last)
            order, at = int(found[1]), 0
        return _rational(mpmath.diff(lambda t: function(x=t), mpmath.mpf(at), order))


def _maybe(pattern: str, text: str):
    try:
        return fit(pattern, text)
    except ValueError:
        return None


def _point_of(text: str):
    """The point of a sentence that puts one on a curve, or None."""
    found = _maybe(
        r"The point \\\(\\left\((-?\d+), (-?\d+)\\right\)\\\) lies on the curve below\.", text
    )
    return (int(found[1]), int(found[2])) if found else None


TEMPLATES = [
    Template(
        "t1",
        1,
        ("medium", "hard"),
        _which,
        _solve_which,
        est_seconds={"medium": 75, "hard": 100},
        author=AUTHOR,
    ),
    Template(
        "t2",
        1,
        ("easy", "medium", "hard"),
        _value,
        _solve_value,
        est_seconds={"easy": 40, "medium": 80, "hard": 130},
        author=AUTHOR,
    ),
]
