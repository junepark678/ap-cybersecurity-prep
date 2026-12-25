"""L'Hospital's rule: the templates of ``bc-u4-lhospital``. Only 0/0 and infinity over infinity.

A limit is solved by sampling the printed quotient at two depths near the point, at 200 digits, and
never by differentiating it. That relies on the limit existing, which holds for these quotients of
smooth functions. A choice among limits is solved by sampling the top and bottom of each.

``_tangent_cubed`` is marked hard and is medium: the rule is only used a third time. The other
family of its level is the hard one.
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
    numerator,
    segments,
    tidy,
    typed,
    unprinted,
    work,
)

SKILL = "bc-u4-lhospital"
AUTHOR = "sonnet-5.6"  # of the templates; a blind solver is another line

FORM = "form-not-checked"
CHAIN = "inner-derivative"
STOPPING = "steps-miscounted"
QUOTIENT = "not-top-and-bottom"

FIND = r"What is this limit?"
MAY = r"For which limit can L'Hospital's rule be used as it stands?"
ONCE = r"Which limit does one use of L'Hospital's rule give?"
NEXT = r"One use of L'Hospital's rule is made. Which describes what follows?"
FINITE = r"Which describes the values of \(k\) for which this limit is finite?"


def _lim(target: str, top: str, bottom: str) -> str:
    return rf"\lim_{{x \to {target}}} {frac(top, bottom)}"


def _x(k: int) -> str:
    return "x" if k == 1 else f"{k}x"


def _wave(name: str, k: int) -> str:
    return rf"\{name} x" if k == 1 else rf"\{name}({k}x)"


def _exp(k: int) -> str:
    return f"e^{{{_x(k)}}}"


def _log(k: int) -> str:
    return rf"\ln(1 + {_x(k)})"


# Each is 0 at 0 and has slope k there.
ZERO = (
    lambda k: f"{_exp(k)} - 1",
    lambda k: _wave("sin", k),
    lambda k: _log(k),
    lambda k: _wave("tan", k),
)


def _ask(target: str, top: str, bottom: str, key, mistakes: list, explanation: list) -> Draft:
    return typed(
        [math(tidy(_lim(target, top, bottom)), display=True), FIND],
        key,
        mistakes,
        explanation,
    )


# -- t1: the value ------------------------------------------------------------


def _zero_over_zero(rng: Random) -> Draft:
    p, q = rng.sample((1, 2, 3, 4, 5, 6, 7), 2)
    first, second = rng.sample(ZERO, 2)
    top, bottom = first(p), second(q)
    key = Fraction(p, q)
    mistakes = [
        (Fraction(q, p), "The derivative of the top stays on top.", QUOTIENT),
        (Fraction(1, q), "The top needs the derivative of the inside too.", CHAIN),
        (p, "The bottom needs the derivative of the inside too.", CHAIN),
        (0, "0 over 0 is not a value. Differentiate the top and the bottom.", FORM),
        (1, "0 over 0 is not 1. Differentiate the top and the bottom.", FORM),
    ]
    return _ask(
        "0",
        top,
        bottom,
        key,
        mistakes,
        work(
            "The form is 0/0. Differentiate the top and the bottom, then put in 0.",
            rf"\text{{limit}} = {mathwrite.number(key)}",
        ),
    )


def _infinite(rng: Random) -> Draft:
    p, r = rng.sample((2, 3, 4, 5, 6, 7, 8, 9), 2)
    q, s = rng.sample((1, 2, 3, 4, 5, 6, 7, 8, 9), 2)
    if Fraction(p, r) == Fraction(q, s):
        raise Reject("one ratio")
    top = mathwrite.signed_sum([(p, "x"), (q, r"\ln x")])
    bottom = mathwrite.signed_sum([(r, "x"), (s, r"\ln x")])
    key = Fraction(p, r)
    mistakes = [
        (Fraction(q, s), r"\(\ln x\) grows more slowly than \(x\), so it cannot decide.", STOPPING),
        (
            Fraction(p + q, r + s),
            r"The slope of \(\ln x\) is \(\frac{1}{x}\), which goes to 0.",
            CHAIN,
        ),
        (Fraction(r, p), "The derivative of the top stays on top.", QUOTIENT),
        (1, "Infinity over infinity is not 1. Differentiate the top and the bottom.", FORM),
    ]
    return _ask(
        r"\infty",
        top,
        bottom,
        key,
        mistakes,
        work(
            "The form is infinity over infinity.",
            rf"\lim_{{x \to \infty}} \frac{{{p} + \frac{{{q}}}{{x}}}}{{{r} + "
            rf"\frac{{{s}}}{{x}}}} = {mathwrite.number(key)}",
        ),
    )


def _twice(rng: Random) -> Draft:
    kind = rng.choice(("exp", "cos", "log"))
    p, q = rng.choice((2, 3, 4, 5, 6)), rng.choice((1, 2, 3, 4, 5))
    if p == q:
        raise Reject("alike")
    bottom = mathwrite.term(q, "x^{2}")
    if kind == "exp":
        top, key = f"{_exp(p)} - 1 - {_x(p)}", Fraction(p * p, 2 * q)
    elif kind == "cos":
        top, key = f"1 - {_wave('cos', p)}", Fraction(p * p, 2 * q)
    else:
        top, key = f"{_log(p)} - {_x(p)}", Fraction(-p * p, 2 * q)
    mistakes = [
        (2 * key, r"The second derivative of \(x^{2}\) is 2.", STOPPING),
        (key / p, "The inside gives a factor each time you differentiate.", CHAIN),
        (0, "After one step the form is still 0/0.", STOPPING),
        (-key, "Check the sign of the second derivative.", CHAIN),
    ]
    return _ask(
        "0",
        top,
        bottom,
        key,
        mistakes,
        work(
            "The form is 0/0 twice, so the rule is used twice.",
            rf"\text{{limit}} = {mathwrite.number(key)}",
        ),
    )


def _table(rng: Random) -> Draft:
    a = rng.choice((2, 3, 4, 5))
    others = [n for n in (1, 2, 3, 4, 5, 6) if n != a][:2]
    points = sorted([a, *others])
    values = {point: (nonzero(rng, -9, 9), nonzero(rng, -12, 12)) for point in points}
    slope = nonzero(rng, -12, 12)
    values[a] = (0, slope)
    other = rng.choice(others)
    key = Fraction(slope, 2 * a)
    mistakes = [
        (slope, "The bottom has to be differentiated as well.", QUOTIENT),
        (0, r"\(f(a) = 0\) over 0 is not 0. Differentiate both.", FORM),
        (Fraction(values[other][1], 2 * a), "Read the row for the point of the limit.", QUOTIENT),
        (Fraction(slope, a), r"The derivative of \(x^{2}\) is \(2x\).", CHAIN),
        (Fraction(slope, a * a), "The bottom is differentiated, not left alone.", QUOTIENT),
    ]
    table = {
        "type": "table",
        "columns": [r"\(x\)", r"\(f(x)\)", r"\(f'(x)\)"],
        "rows": [[str(point), str(values[point][0]), str(values[point][1])] for point in points],
    }
    bottom = mathwrite.polynomial({2: 1, 0: -a * a})
    return typed(
        [
            r"Here are some values of a differentiable function \(f\) and of its derivative.",
            table,
            math(tidy(_lim(str(a), "f(x)", bottom)), display=True),
            FIND,
        ],
        key,
        mistakes,
        work(
            "Both parts go to 0, so differentiate both.",
            rf"\frac{{f'({a})}}{{2({a})}} = {mathwrite.number(key)}",
        ),
        identity=f"{a} {values}",
    )


def _second_order(rng: Random) -> Draft:
    p = rng.choice((2, 3, 4, 5))
    second = nonzero(rng, -12, 12)
    key = Fraction(second, p * p)
    mistakes = [
        (Fraction(second, p), "The inside gives a factor each time: use it twice.", CHAIN),
        (second, "Differentiate the bottom too.", QUOTIENT),
        (Fraction(second, 2), r"The second derivative of the bottom is \(p^{2} \cos(px)\).", CHAIN),
        (0, "After one step the form is still 0/0.", STOPPING),
    ]
    cos = _wave("cos", p)
    return typed(
        [
            rf"The function \(f\) is twice differentiable, with \(f(0) = 0\), \(f'(0) = 0\) and "
            rf"\(f''(0) = {second}\). Its second derivative is continuous.",
            math(tidy(_lim("0", "f(x)", f"1 - {cos}")), display=True),
            FIND,
        ],
        key,
        mistakes,
        work(
            "Use the rule twice: the form stays 0/0 after the first use.",
            rf"\frac{{f''(0)}}{{{p * p}}} = {mathwrite.number(key)}",
        ),
    )


def _tangent_cubed(rng: Random) -> Draft:
    name, sign, third = rng.choice((("tan", 1, 2), ("sin", -1, 1)))
    p = rng.choice((1, 2, 3, 4))
    q = rng.choice((1, 2, 3, 4, 5, 6))
    key = Fraction(sign * third * p**3, 6 * q)
    wave = _wave(name, p)
    mistakes = [
        (key * 2, r"The third derivative of \(x^{3}\) is 6.", STOPPING),
        (-key, "Check the sign of the third derivative.", CHAIN),
        (key / p, "The inside gives a factor each time you differentiate.", CHAIN),
        (0, "The form is still 0/0 after one use, and after two.", STOPPING),
    ]
    return _ask(
        "0",
        f"{wave} - {_x(p)}",
        mathwrite.term(q, "x^{3}"),
        key,
        mistakes,
        work(
            "The form stays 0/0 until the third derivative.",
            rf"\frac{{{sign * third * p**3}}}{{{6 * q}}} = {mathwrite.number(key)}",
        ),
    )


# -- t2: choices --------------------------------------------------------------


def _choice(stem: list, rows: list, explanation: list, identity: str) -> Draft:
    """Options ``(content, feedback, is key, trap)``."""
    return Draft(
        stem=stem,
        answer=Choices(tuple(Option(*row) for row in rows)),
        explanation=explanation,
        identity=identity,
    )


def _limit_option(tex: str) -> dict:
    return paragraph(rf"The limit \({tidy(tex)}\)")


def _may_use(rng: Random) -> Draft:
    p, q = rng.sample((1, 2, 3, 4, 5, 6, 7), 2)
    kind = rng.choice(("sin", "tan", "log"))
    if kind == "log":
        tops = (_log(p), rf"\ln(2 + {_x(p)})")
    else:
        tops = (_wave(kind, p), _wave("cos", p))
    bottoms = rng.choice(
        (
            (f"{_exp(q)} - 1", f"{_exp(q)} + 1"),
            (_wave("sin", q), _wave("cos", q)),
            (_x(q), f"{_x(q)} + 1"),
        )
    )
    rows = []
    for i, top in enumerate(tops):
        for j, bottom in enumerate(bottoms):
            if not i and not j:
                said = "Top and bottom both go to 0."
            elif i and j:
                said = "Neither part goes to 0, so the value can be found directly."
            elif i:
                said = "The top does not go to 0, so this is not 0/0."
            else:
                said = "The bottom does not go to 0, so this is not 0/0."
            rows.append(
                (
                    _limit_option(_lim("0", top, bottom)),
                    said,
                    not i and not j,
                    FORM if i or j else None,
                )
            )
    return _choice(
        [paragraph(MAY)],
        rows,
        work(
            "The rule needs 0/0 or infinity over infinity.",
            rf"{_lim('0', tops[0], bottoms[0])}: \quad \frac{{0}}{{0}}",
        ),
        f"{tops} {bottoms}",
    )


def _after_one(rng: Random) -> Draft:
    p = rng.choice((2, 3, 4, 5, 6))
    r = rng.choice((2, 3, 4, 5, 6, 7))
    kind = rng.choice(("exp", "sin", "log"))
    top, slope, slipped = {
        "exp": (f"{_exp(p)} - 1", f"{p}{_exp(p)}", _exp(p)),
        "sin": (_wave("sin", p), rf"{p}\cos({p}x)", rf"\cos({p}x)"),
        "log": (_log(p), frac(str(p), f"1 + {p}x"), frac("1", f"1 + {p}x")),
    }[kind]
    bottom = mathwrite.polynomial({2: 1, 1: r})
    good, bad = f"2x + {r}", f"2x + {r}x"
    rows = []
    for i, upper in enumerate((slope, slipped)):
        for j, lower in enumerate((good, bad)):
            said, trap = [], None
            if i:
                said.append("The inside has a derivative, which the top is missing.")
                trap = CHAIN
            if j:
                said.append(rf"The derivative of \({r}x\) is {r}.")
                trap = trap or QUOTIENT
            rows.append(
                (
                    _limit_option(_lim("0", upper, lower)),
                    " ".join(said) or "Each part is differentiated on its own.",
                    not said,
                    trap,
                )
            )
    return _choice(
        [math(tidy(_lim("0", top, bottom)), display=True), paragraph(ONCE)],
        rows,
        work("Differentiate the top and the bottom separately.", _lim("0", slope, good)),
        f"{top} {bottom}",
    )


def _next_step(rng: Random) -> Draft:
    """After one use the quotient is either still 0/0 or ready."""
    p = rng.choice((2, 3, 4, 5, 6))
    r = rng.choice((2, 3, 4, 5, 6, 7))
    name = rng.choice(("exp", "log"))
    once = rng.random() < 0.5
    sign = 1 if name == "exp" else -1
    second = Fraction(sign * p * p, 2)
    if once:
        top = f"{_exp(p)} - 1" if name == "exp" else _log(p)
        bottom = mathwrite.polynomial({2: 1, 1: r})
        key, other = Fraction(p, r), second
    else:
        top = f"{_exp(p)} - 1 - {_x(p)}" if name == "exp" else f"{_log(p)} - {_x(p)}"
        bottom = "x^{2}"
        key, other = second, Fraction(sign * p, 2)
    if key == other or abs(key) == abs(other):
        raise Reject("one value")
    stop = "It is no longer 0/0, so stop. The limit is"
    again = "It is still 0/0, so use the rule again. The limit is"
    rows = []
    for head, is_stop in ((stop, True), (again, False)):
        for value in (key, other):
            right = is_stop == once and value == key
            if right:
                said, trap = "The form after one use decides the next step.", None
            elif is_stop != once:
                said = (
                    "After one use the bottom is no longer 0, so the rule may not be used again."
                    if once
                    else "After one use the top and bottom are both still 0."
                )
                trap = STOPPING
            else:
                said = "Check the value of the last quotient, with every inside factor."
                trap = CHAIN
            rows.append((paragraph(rf"{head} \({mathwrite.number(value)}\)."), said, right, trap))
    return _choice(
        [math(tidy(_lim("0", top, bottom)), display=True), paragraph(NEXT)],
        rows,
        work(
            "Check the form again after each use.",
            rf"\text{{limit}} = {mathwrite.number(key)}",
        ),
        f"{top} {bottom}",
    )


def _scaled_f(rng: Random) -> Draft:
    """A limit of f(px) over a function with slope q, left in terms of f'(0)."""
    p, q = rng.sample((2, 3, 4, 5, 6, 7), 2)
    bottom = rng.choice(ZERO)(q)
    rows = []
    for i, (over, under) in enumerate(((p, q), (q, p))):
        for j in (0, 1):
            tex = frac(f"{over} f'(0)", str(under)) if not j else frac(str(over), f"{under} f'(0)")
            said, trap = [], None
            if i:
                said.append(rf"The inside factor {p} belongs to the top, \(f({p}x)\).")
                trap = CHAIN
            if j:
                said.append(r"\(f'(0)\) comes from the top, so it stays on top.")
                trap = trap or QUOTIENT
            rows.append(
                (math(tex), " ".join(said) or "Both inside factors are kept.", not said, trap)
            )
    return _choice(
        [
            paragraph(
                r"The function \(f\) is differentiable, with \(f(0) = 0\) and \(f'(0) \ne 0\)."
            ),
            math(tidy(_lim("0", f"f({p}x)", bottom)), display=True),
            paragraph("Which of these equals the limit?"),
        ],
        rows,
        work(
            "Differentiate the top and the bottom, with the chain rule.",
            rf"\frac{{{p} f'(0)}}{{{q}}}",
        ),
        f"{p} {bottom}",
    )


def _finite_k(rng: Random) -> Draft:
    p = rng.choice((2, 3, 4, 5, 6)) * rng.choice((1, -1))
    kind = rng.choice(("exp", "log", "sin"))
    log = _log(p) if p > 0 else rf"\ln(1 - {-p}x)"
    top, order, value = {
        "exp": (f"{_exp(p)} - 1 - kx", 2, Fraction(p * p, 2)),
        "log": (f"{log} - kx", 2, Fraction(-p * p, 2)),
        "sin": (f"{_wave('sin', p)} - kx", 3, Fraction(-(p**3), 6)),
    }[kind]
    bottom = f"x^{{{order}}}"
    slipped = 2 * value
    rows = []
    for k, k_right in ((p, True), (-p, False)):
        for limit, value_right in ((value, True), (slipped, False)):
            said, trap = [], None
            if not k_right:
                said.append("The top must have slope 0 at 0, or one use leaves a number over 0.")
                trap = FORM
            if not value_right:
                nth = "second" if order == 2 else "third"
                said.append(
                    rf"The {nth} derivative of \(x^{{{order}}}\) is {2 if order == 2 else 6}."
                )
                trap = trap or STOPPING
            rows.append(
                (
                    paragraph(
                        rf"Only \(k = {k}\), and then the limit is \({mathwrite.number(limit)}\)."
                    ),
                    " ".join(said) or "The first use needs a top that goes to 0.",
                    not said,
                    trap,
                )
            )
    return _choice(
        [math(tidy(_lim("0", top, bottom)), display=True), paragraph(FINITE)],
        rows,
        work(
            "After one use the bottom goes to 0, so the top must too.",
            rf"k = {p}, \quad \text{{limit}} = {mathwrite.number(value)}",
        ),
        f"{top}",
    )


def _two_levels(rng: Random) -> Draft:
    a = rng.choice((1, 2, 3))
    still = rng.random() < 0.5
    first = (0, 0) if still else (nonzero(rng, -9, 9), nonzero(rng, -9, 9))
    second = (nonzero(rng, -12, 12), nonzero(rng, -12, 12))
    used, unused = (second, first) if still else (first, second)
    key = Fraction(*used)
    wrong = Fraction(*unused) if unused[1] else Fraction(0)
    if key == wrong or key == 1:
        raise Reject("one value")
    mistakes = [
        (
            wrong,
            "The first derivatives give 0/0 here."
            if still
            else "After one use the form is not 0/0.",
            STOPPING,
        ),
        (Fraction(used[1], used[0]), "The top stays on top.", QUOTIENT),
        (0, "Both parts are 0 at the point. That is not a value.", FORM),
    ]
    table = {
        "type": "table",
        "columns": [rf"At \(x = {a}\)", r"\(f\)", r"\(g\)"],
        "rows": [
            ["Value", "0", "0"],
            ["First derivative", str(first[0]), str(first[1])],
            ["Second derivative", str(second[0]), str(second[1])],
        ],
    }
    return typed(
        [
            r"The functions \(f\) and \(g\) have continuous second derivatives. The table gives "
            rf"their values and derivatives at \(x = {a}\).",
            table,
            math(_lim(str(a), "f(x)", "g(x)"), display=True),
            FIND,
        ],
        key,
        mistakes,
        work(
            "Go to the next derivative only while the form is 0/0.",
            rf"\text{{limit}} = {mathwrite.number(key)}",
        ),
        identity=f"{a} {first} {second}",
    )


# -- solvers ------------------------------------------------------------------


def _split(tex: str) -> tuple[str, str, str]:
    """A printed limit of a fraction as (target, top, bottom)."""
    target, body = match(r"(?s)\\lim_\{x \\to (\\infty|-?\d+)\} (.*)", tex).groups()
    top = numerator(body)
    bottom = match(r"\{(.*)\}", body[len(top) + len(r"\frac{}") :])[1]
    return target, top, bottom


def _sample(function, target: str) -> mpmath.mpf:
    """The value at two depths, refused if they differ."""
    found = []
    for depth in (30, 45):
        x = (
            mpmath.mpf(10) ** depth
            if target == r"\infty"
            else int(target) + mpmath.mpf(10) ** -depth
        )
        found.append(function(x))
    if abs(found[0] - found[1]) > mpmath.mpf("1e-12") * (1 + abs(found[1])):
        raise ValueError("no settled value")
    return found[1]


def _value(tex: str, **more) -> mpmath.mpf:
    target, top, bottom = _split(tex)
    upper, lower = mathread.read_expr(top), mathread.read_expr(bottom)
    return _sample(lambda x: upper(x=x, **more) / lower(x=x), target)


def _near(value) -> mpmath.mpf:
    found = Fraction(float(value)).limit_denominator(1000)
    return mpmath.mpf(found.numerator) / found.denominator


def _solve_t1(q: Printed) -> mpmath.mpf:
    if plain_text([q.stem[-1]]) != FIND:
        raise ValueError("a question this does not know")
    tex = formulas([q.stem[-2]])[0]
    with mpmath.workdps(200):
        if len(q.stem) == 2:
            return _near(_value(tex))
        if "rows" in q.stem[1]:
            target, _, bottom = _split(tex)
            rows = {row[0]: (int(row[1]), int(row[2])) for row in q.stem[1]["rows"]}
            value, slope = rows[target]
            f = lambda x: value + slope * (x - int(target))  # noqa: E731
        else:
            target = "0"
            _, _, bottom = _split(tex)
            if _split(tex)[0] != target:
                raise ValueError("another point")
            facts = (
                r".*with \\\(f\(0\) = 0\\\), \\\(f'\(0\) = 0\\\) and "
                r"\\\(f''\(0\) = (-?\d+)\\\)\. Its.*"
            )
            second = int(match(facts, plain_text([q.stem[0]]))[1])
            f = lambda x: second * x**2 / 2  # noqa: E731
        lower = mathread.read_expr(bottom)
        return _near(_sample(lambda x: f(x) / lower(x=x), target))


def _goes_to_zero(tex: str) -> bool:
    expr = mathread.read_expr(tex)
    return abs(expr(x=mpmath.mpf("1e-40"))) < mpmath.mpf("1e-30")


def _solve_t2(q: Printed):
    question = plain_text([q.stem[-1]])
    with mpmath.workdps(200):
        if question == FIND:
            (tex,) = formulas([q.stem[-2]])
            target = _split(tex)[0]
            match(rf".*derivatives at \\\(x = {target}\\\)\.", plain_text([q.stem[0]]))
            match(rf"At \\\(x = {target}\\\)", q.stem[1]["columns"][0])
            rows = q.stem[1]["rows"]
            (f0, g0), (f1, g1), (f2, g2) = ((int(row[1]), int(row[2])) for row in rows)
            a = int(target)

            def quotient(x):
                t = x - a
                return (f0 + f1 * t + f2 * t**2 / 2) / (g0 + g1 * t + g2 * t**2 / 2)

            return _near(_sample(quotient, target))
        right = []
        if question == MAY:
            for identifier, content in q.options:
                _, top, bottom = _split(match(r"The limit \\\((.*)\\\)", plain_text(content))[1])
                if _goes_to_zero(top) and _goes_to_zero(bottom):
                    right.append(identifier)
        elif question == ONCE:
            target, top, bottom = _split(formulas([q.stem[0]])[0])
            if not (_goes_to_zero(top) and _goes_to_zero(bottom)):
                raise ValueError("the rule does not apply")
            truths = [mathread.read_expr(part) for part in (top, bottom)]
            for identifier, content in q.options:
                where, *parts = _split(match(r"The limit \\\((.*)\\\)", plain_text(content))[1])
                if where != target:
                    raise ValueError("another point")
                reads = [mathread.read_expr(part) for part in parts]
                if all(
                    mathread.close(mpmath.diff(lambda x, t=t: t(x=x), at), r(x=at))
                    for t, r in zip(truths, reads, strict=True)
                    for at in map(mpmath.mpf, ("0.13", "0.71", "1.9"))
                ):
                    right.append(identifier)
        elif question == NEXT:
            tex = formulas([q.stem[0]])[0]
            _, top, bottom = _split(tex)
            value = _near(_value(tex))
            lower = mathread.read_expr(bottom)
            still = abs(mpmath.diff(lambda x: lower(x=x), 0)) < mpmath.mpf("1e-20")
            head = "It is still 0/0" if still else "It is no longer 0/0"
            for identifier, content in q.options:
                said, stated = match(
                    r"(It is (?:still|no longer) 0/0), .* The limit is \\\((.*)\\\)\.",
                    plain_text(content),
                ).groups()
                if said == head and mathread.close(mathread.read_expr(stated)(), value):
                    right.append(identifier)
        elif question == "Which of these equals the limit?":
            target, top, bottom = _split(formulas([q.stem[1]])[0])
            match(
                r"The function \\\(f\\\) is differentiable, with \\\(f\(0\) = 0\\\) and "
                r"\\\(f'\(0\) \\ne 0\\\)\.",
                plain_text([q.stem[0]]),
            )
            if target != "0":
                raise ValueError("another point")
            p = int(match(r"f\((\d+)x\)", top)[1])
            slope = 7
            lower = mathread.read_expr(bottom)
            value = _sample(
                lambda x: (slope * p * x + (p * x) ** 2) / lower(x=x),
                "0",
            )
            for identifier, content in q.options:
                (block,) = content
                expr = mathread.read_expr(block["tex"].replace("f'(0)", "s"))
                if mathread.close(expr(s=slope), value):
                    right.append(identifier)
        elif question == FINITE:
            tex = formulas([q.stem[0]])[0]
            _, top, bottom = _split(tex)
            upper = mathread.read_expr(top)
            slopes = [mpmath.diff(lambda x, k=k: upper(x=x, k=k), 0) for k in (0, 1)]
            needed = -slopes[0] / (slopes[1] - slopes[0])
            value = _near(_value(tex, k=_near(needed)))
            for identifier, content in q.options:
                k, stated = match(
                    r"Only \\\(k = (.*)\\\), and then the limit is \\\((.*)\\\)\.",
                    plain_text(content),
                ).groups()
                if mathread.close(mathread.read_expr(k)(), needed) and mathread.close(
                    mathread.read_expr(stated)(), value
                ):
                    right.append(identifier)
        else:
            raise ValueError("a question this does not know")
        return right


FAMILIES = {
    "t1": {
        "easy": (_zero_over_zero, _infinite),
        "medium": (_twice, _table),
        "hard": (_second_order, _tangent_cubed),
    },
    "t2": {
        "easy": (_may_use, _after_one),
        "medium": (_next_step, _scaled_f),
        "hard": (_finite_k, _two_levels),
    },
}


def _draw_t1(rng: Random, level: str) -> Draft:
    return drawn([unprinted(family) for family in FAMILIES["t1"][level]], rng, level)


def _draw_t2(rng: Random, level: str) -> Draft:
    return drawn([unprinted(family) for family in FAMILIES["t2"][level]], rng, level)


TEMPLATES = [
    Template(
        "t1",
        1,
        ("easy", "medium", "hard"),
        _draw_t1,
        _solve_t1,
        est_seconds={"easy": 45, "medium": 70, "hard": 100},
        author=AUTHOR,
    ),
    Template(
        "t2",
        1,
        ("easy", "medium", "hard"),
        _draw_t2,
        _solve_t2,
        est_seconds={"easy": 40, "medium": 60, "hard": 90},
        author=AUTHOR,
    ),
]


# -- machine checks of the hand-written questions ----------------------------


def _fraction(value) -> str:
    return str(Fraction(float(value)).limit_denominator(1000))


def _s02(q) -> str:
    target = match(
        r"What is \\\(\\lim_\{x \\to (\d+)\} \\frac\{f\(x\)\}\{g\(x\)\}\\\)\?",
        plain_text([q.stem[-1]]),
    )[1]
    text = q.stem[0]["long_description"]
    at = int(target)
    with mpmath.workdps(60):
        lines = []
        for name in ("f", "g"):
            graph = rf"(The graph of {name} is made of straight segments: [^\n]*?\.)"
            pieces = segments(match(rf"(?s).*{graph}(?: The graph.*|)", text)[1])

            def value(x, pieces=pieces):
                (x1, y1, x2, y2, _, _) = next(p for p in pieces if p[0] <= at <= p[2])
                run = mpmath.mpf(int(x2 - x1))
                return int(y1) + int(y2 - y1) * (x - int(x1)) / run

            lines.append(value)
        f, g = lines
        return _fraction(_sample(lambda x: f(x) / g(x), target))


def _s03(q) -> str:
    wanted = int(
        match(
            r"The constants \\\(a\\\) and \\\(b\\\) are such that \\\(b > 0\\\) and "
            r"\\\(\\lim_\{x \\to 0\} \\frac\{a - \\cos\(bx\)\}\{x\^\{2\}\} = (\d+)\\\)\.",
            plain_text([q.stem[0]]),
        )[1]
    )
    match(r"What is \\\(a \+ b\\\)\?", plain_text([q.stem[-1]]))
    with mpmath.workdps(200):
        found = [
            a + b
            for a in range(-20, 21)
            for b in range(1, 21)
            if abs((a - mpmath.cos(b * mpmath.mpf("1e-30"))) * mpmath.mpf("1e60") - wanted)
            < mpmath.mpf("1e-20")
        ]
    (only,) = found
    return str(only)


def _s04(q) -> str:
    top, bottom = match(
        r"A student writes \\\(\\lim_\{x \\to 0\} \\frac\{(.*?)\}\{(.*?)\} = \\lim_.*\\\)\.",
        plain_text([q.stem[0]]),
    ).groups()
    upper, lower = mathread.read_expr(top), mathread.read_expr(bottom)
    with mpmath.workdps(60):
        may = upper(x=0) == 0 and lower(x=0) == 0
        value = upper(x=mpmath.mpf("1e-30")) / lower(x=mpmath.mpf("1e-30"))
        right = []
        for identifier, content in q.options.items():
            said, stated = match(
                r"The rule (may|may not) be used here, and the limit is \\\((.*)\\\)\.",
                plain_text(content),
            ).groups()
            number = mathread.read_expr(stated)()
            if (said == "may") == may and abs(number - value) < mpmath.mpf("1e-20"):
                right.append(identifier)
    (only,) = right
    return only


def _s05(q) -> str:
    match(
        r"What is \\\(\\lim_\{x \\to \\pi\} \\frac\{\\sin x\}\{x - \\pi\}\\\)\?",
        plain_text([q.stem[-1]]),
    )
    with mpmath.workdps(100):
        x = mpmath.pi + mpmath.mpf("1e-30")
        return _fraction(mpmath.sin(x) / (x - mpmath.pi))


CHECKS = {"s02": _s02, "s03": _s03, "s04": _s04, "s05": _s05}
