r"""Variants for Calculus BC, ``bc-u3-inverse``: the derivative of an inverse function.

``t1`` asks for a formula, g the inverse of f. At medium: g'(x) from a formula for f, with the
answers of four related formulas as options; and g'(x) or g'(f(x)) from a rule that f' follows,
where the options are 1 over the rule and the rule itself, each with x and with f(x). Every rule
has its reciprocal in the list, so neither way up, and neither of the two questions, is the
likelier one from the options. At hard: h(x) = g(x^n) or (g(x))^n, crossed with the way up of g'.
``t2`` asks for a number: g' at a point from a table or from single values (easy), where the
point must be found or through tangent lines (medium), and a product or a composite that holds g
(hard). ``draw`` uses g'(f(a)) = 1/f'(a).

The solvers read only the print and do not use that rule. They invert f, or a local model of it,
numerically and differentiate the inverse; for a rule that f' follows they step f itself a little
way to both sides of a point and divide the step in x by the step in f.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, replace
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
from apcy.trainer.templates.bc._b549_draw import (
    Asked,
    along,
    apart,
    asked,
    group,
    offered,
    shown,
)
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
WHICH_H = r"Which of these is \(h'(x)\)?"
COMPOSED = r"Let \(h(x) = g\left({}\right)\)."
TABLE = (
    r"The function \(f\) is increasing and differentiable, and \(g\) is its inverse. The table "
    r"gives values of \(f\) and \(f'\)."
)
COLUMNS = (r"\(x\)", r"\(f(x)\)", r"\(f'(x)\)")


def frac(top: str, bottom: str) -> str:
    return rf"\frac{{{top}}}{{{bottom}}}"


# -- t1: which is g'(x), or h'(x) for an h that holds g ------------------------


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
                None,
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


@dataclass(frozen=True)
class Form:
    """``coefficient x^power above / below``, with ``above`` and ``below`` printed factors that
    are sums where ``sums`` says so."""

    coefficient: Fraction = Fraction(1)
    power: int = 0
    above: str = ""
    below: str = ""
    sums: tuple = (False, False)
    held: str = ""

    def times(self, coefficient: int, power: int) -> Form:
        return replace(self, coefficient=self.coefficient * coefficient, power=self.power + power)

    def turned(self) -> Form:
        """1 over this."""
        return Form(1 / self.coefficient, -self.power, self.below, self.above, self.sums[::-1])

    def tex(self) -> str:
        sides = []
        for number, power, held, body, is_sum in (
            (
                abs(self.coefficient.numerator),
                max(self.power, 0),
                self.held,
                self.above,
                self.sums[0],
            ),
            (self.coefficient.denominator, max(-self.power, 0), "", self.below, self.sums[1]),
        ):
            head = ("" if number == 1 else str(number)) + (
                mathwrite.power("x", power) if power else ""
            )
            if held:
                head += (r" \cdot " if head.endswith("x") else "") + held
            if body and head and is_sum:
                body = group(body)
            sides.append(head + body or "1")
        top, bottom = sides
        sign = "-" if self.coefficient < 0 else ""
        return sign + (top if bottom == "1" else frac(top, bottom))


def _shapes(k: int) -> dict:
    """The rules f' = r(f) that are asked. Each name leads to ``(rule, over)``: r printed with
    ``u(p)`` for f to the power p, and 1 / r(x^n) as a ``Form``. Every rule comes with its
    reciprocal, so that neither way up is the likelier key."""

    def x(p: int) -> str:
        return mathwrite.power("x", p)

    def plus(n: int, p: int = 1) -> str:
        return f"{x(n * p)} + {k}"

    def both(n: int) -> str:
        return f"{x(2 * n)} + {k}{x(n)}"

    def root(tex: str) -> str:
        return rf"\sqrt{{{tex}}}"

    def under(tex: str) -> str:
        return frac("1", tex)

    one = Fraction(1)
    pairs = {}

    def pair(name: str, rule, flipped, over) -> None:
        pairs[name] = (rule, over)
        pairs[f"under {name}"] = (flipped, lambda n: over(n).turned())

    for name, rule, form in (
        ("and", lambda u: f"{u(1)} + {k}", lambda n: (plus(n), True)),
        ("square and", lambda u: f"{u(2)} + {k}", lambda n: (plus(n, 2), True)),
        ("cube and", lambda u: f"{u(3)} + {k}", lambda n: (plus(n, 3), True)),
        ("both", lambda u: f"{u(2)} + {k}{u(1)}", lambda n: (both(n), True)),
        (
            "root and",
            lambda u: rf"\sqrt{{{u(1)}}} + {k}",
            lambda n: (rf"\sqrt{{{x(n)}}} + {k}", True),
        ),
        ("root of and", lambda u: root(f"{u(1)} + {k}"), lambda n: (root(plus(n)), False)),
        (
            "root of square and",
            lambda u: root(f"{u(2)} + {k}"),
            lambda n: (root(plus(n, 2)), False),
        ),
        (
            "root of both",
            lambda u: root(f"{u(2)} + {k}{u(1)}"),
            lambda n: (root(both(n)), False),
        ),
        ("root of times", lambda u: root(f"{k}{u(1)}"), lambda n: (root(f"{k}{x(n)}"), False)),
    ):
        pair(
            name,
            rule,
            lambda u, rule=rule: under(rule(u)),
            lambda n, form=form: Form(below=form(n)[0], sums=(False, form(n)[1])),
        )
    for name, rule, flipped, over in (
        (
            "times",
            lambda u: f"{k}{u(1)}",
            lambda u: under(f"{k}{u(1)}"),
            lambda n: Form(Fraction(1, k), -n),
        ),
        (
            "times square",
            lambda u: f"{k}{u(2)}",
            lambda u: under(f"{k}{u(2)}"),
            lambda n: Form(Fraction(1, k), -2 * n),
        ),
        (
            "over",
            lambda u: frac(str(k), u(1)),
            lambda u: frac(u(1), str(k)),
            lambda n: Form(Fraction(1, k), n),
        ),
        (
            "over square",
            lambda u: frac(str(k), u(2)),
            lambda u: frac(u(2), str(k)),
            lambda n: Form(Fraction(1, k), 2 * n),
        ),
        (
            "share",
            lambda u: frac(u(1), f"{u(1)} + {k}"),
            lambda u: frac(f"{u(1)} + {k}", u(1)),
            lambda n: Form(one, -n, plus(n), "", (True, False)),
        ),
        (
            "square share",
            lambda u: frac(u(1), f"{u(2)} + {k}"),
            lambda u: frac(f"{u(2)} + {k}", u(1)),
            lambda n: Form(one, -n, plus(n, 2), "", (True, False)),
        ),
        (
            "power",
            lambda u: f"e^{{{k}{u(1)}}}",
            lambda u: f"e^{{-{k}{u(1)}}}",
            lambda n: Form(above=f"e^{{-{k}{x(n)}}}"),
        ),
    ):
        pairs[name] = (rule, over)
        turned = (
            (lambda n, over=over, name=name: Form(above=f"e^{{{k}{x(n)}}}"))
            if name == "power"
            else (lambda n, over=over: over(n).turned())
        )
        pairs[f"under {name}"] = (flipped, turned)
    return pairs


def _of(u: str):
    """f to the power p, for the argument ``u`` of f."""

    def shown_power(p: int) -> str:
        return f"f({u})" if p == 1 else mathwrite.power(rf"\left(f({u})\right)", p)

    return shown_power


def _rate_shape(rng: Random) -> tuple:
    """A rule and its reciprocal: ``(name, rule, over, turned rule, turned over)``."""
    k = rng.randint(2, 6) if rng.random() < 0.5 else rng.randint(7, 24)
    shapes = _shapes(k)
    name = rng.choice(tuple(shapes))
    if "power" in name and k > 9:
        raise Reject("a heavy exponent")
    partner = name[len("under ") :] if name.startswith("under ") else f"under {name}"
    rule, over = shapes[name]
    turned_rule, turned = shapes[partner]
    return name, rule, over, turned_rule, turned


RATE_NOTE = (
    r"\(g'(x) = \frac{1}{f'(g(x))}\), and \(f(g(x)) = x\): write the right side with \(x\) in "
    r"place of \(f(x)\), then take 1 over it."
)
UNTURNED = r"This is \(f'\) there. The derivative of \(g\) is 1 over it."
AT_X = r"This reads \(f'\) at \(x\). It is read at \(g(x)\), where \(f\) equals \(x\)."
AT_G = (
    r"This is the slope of \(g\) at \(x\). The question asks for it at \(f(x)\), where the slope "
    r"of \(f\) is \(f'(x)\)."
)
WHICH_AT_F = r"Which of these is \(g'(f(x))\)?"


def _m_rate(rng: Random) -> Draft:
    """f' = r(f): g'(x), or g'(f(x)). The options are 1 over r and r itself, each with x and with
    f(x), so that the question line and the printed rule together pick one."""
    name, rule, over, turned_rule, turned = _rate_shape(rng)
    at_f = rng.random() < 0.5
    printed = rule(_of("x"))
    in_x = (over(1).tex(), turned(1).tex())  # 1 / r(x), r(x)
    in_f = (turned_rule(_of("x")), printed)  # 1 / r(f(x)), r(f(x))
    options = {(0, 0): in_x[0], (1, 0): in_x[1], (0, 1): in_f[0], (1, 1): in_f[1]}
    right = (0, int(at_f))
    wrong = []
    for (turned, point), tex in options.items():
        if (turned, point) == right:
            continue
        said, trap = [], None
        if point != right[1]:
            said.append(AT_G if at_f else AT_X)
            trap = "wrong-point"
        if turned:
            said.append(UNTURNED)
            trap = trap or "no-reciprocal"
        wrong.append((tex, " ".join(said), trap))
    for tex in in_x:
        tidy(tex)
    apart(in_x, along())
    return offered(
        [RATE, shown(f"f'(x) = {printed}"), WHICH_AT_F if at_f else WHICH],
        options[right],
        "This is 1 over the derivative of f, taken at the input that the question needs.",
        wrong,
        [
            r"\(f(g(x)) = x\) and \(g(f(x)) = x\), so \(g'(f(x)) = \frac{1}{f'(x)}\)."
            if at_f
            else RATE_NOTE,
            shown(rf"g'({'f(x)' if at_f else 'x'}) = {options[right]}"),
        ],
        identity=f"rate {name} {at_f}",
    )


def _h_composed(rng: Random) -> Draft:
    """h(x) = g(x^n) or (g(x))^n. The options cross the two with the way up of g', so the two
    questions share their options; now and then one derivative is left out instead."""
    name, rule, over, _, turned = _rate_shape(rng)
    printed = rule(_of("x"))
    n = rng.choice((2, 3))
    outside = rng.random() < 0.5
    inside = mathwrite.power("x", n)
    of_g = "g(x)" if n == 2 else mathwrite.power(r"\left(g(x)\right)", n - 1)

    def option(out: bool, turn: bool) -> str:
        form = turned if turn else over
        if out:
            return replace(form(1).times(n, 0), held=of_g).tex()
        return form(n).times(n, n - 1).tex()

    said_place = {
        True: rf"This is for \(\left(g(x)\right)^{{{n}}}\), where the power is outside \(g\).",
        False: rf"This is for \(g\left({inside}\right)\), where the power is inside \(g\).",
    }
    said_turned = r"\(g'\) is 1 over \(f'\), and here it is not turned upside down."
    wrong = [
        (option(outside, True), said_turned, "no-reciprocal"),
        (option(not outside, False), said_place[not outside], "missing-rule"),
        (option(not outside, True), f"{said_place[not outside]} {said_turned}", "no-reciprocal"),
    ]
    if rng.random() < 0.3:
        lost = Form(Fraction(n), held=of_g).tex() if outside else over(n).tex()
        wrong[rng.randrange(3)] = (
            lost,
            "The chain rule has two factors, and one is missing.",
            "missing-rule",
        )
    key = option(outside, False)
    plain = [t.replace("g(x)", "w") for t in (key, *(w[0] for w in wrong))]
    for tex in plain:
        tidy(tex)
    function = rf"Let \(h(x) = \left(g(x)\right)^{{{n}}}\)." if outside else COMPOSED.format(inside)
    if outside:
        first = (
            rf"\(h'(x) = {n}{of_g} \cdot g'(x)\), and \(g'(x) = \frac{{1}}{{f'(g(x))}}\), with "
            r"\(f(g(x)) = x\)."
        )
    else:
        first = (
            rf"\(h'(x) = g'\left({inside}\right) \cdot "
            rf"{mathwrite.term(n, mathwrite.power('x', n - 1))}\), and "
            rf"\(f\left(g\left({inside}\right)\right) = {inside}\)."
        )
    return offered(
        [RATE, shown(f"f'(x) = {printed}"), function, WHICH_H],
        key,
        "The outer derivative is taken at the inside, times the derivative of the inside.",
        wrong,
        [first, shown(rf"h'(x) = {key}")],
        identity=f"composed {name} {n} {outside}",
    )


CHOICE_FORMS = {"medium": (_m_formula, _m_rate), "hard": (_h_composed,)}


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


def _held(tex: str, g: str = "0.37", f: str = "7.3") -> mathread.Expr:
    """An option with numbers for g(x) and f(x): nothing fixes the first, and the second is a
    value that the question does not give."""
    return mathread.read_expr(
        tex.replace("g(x)", rf"\left({g}\right)").replace("f(x)", rf"\left({f}\right)")
    )


def _time(rule, low, high) -> mpmath.mpf:
    """How far x moves while f, which follows f' = rule(f), goes from ``low`` to a near ``high``:
    a Runge-Kutta step of the size that lands there."""
    guess = (high - low) / rule(low)

    def miss(share):
        size = share * guess
        k1 = rule(low)
        k2 = rule(low + size * k1 / 2)
        k3 = rule(low + size * k2 / 2)
        k4 = rule(low + size * k3)
        return (low + size * (k1 + 2 * k2 + 2 * k3 + k4) / 6 - low) / (high - low) - 1

    return guess * mpmath.findroot(miss, mpmath.mpf(1))


def _slope_of_h(rule, given: str, x) -> mpmath.mpf:
    """h'(x) from two near values of h, with g(x) = 0.37."""
    g = mpmath.mpf("0.37")
    with mpmath.workdps(60):
        step = mpmath.mpf("1e-15")
        sides = (x + step, x - step)
        if found := re.fullmatch(r"Let \\\(h\(x\) = g\\left\(x\^\{([23])\}\\right\)\\\)\.", given):
            n = int(found[1])
            ends = [_time(rule, x**n, side**n) for side in sides]
        else:
            n = int(fit(r"Let \\\(h\(x\) = \\left\(g\(x\)\\right\)\^\{([23])\}\\\)\.", given)[1])
            ends = [(g + _time(rule, x, side)) ** n for side in sides]
        return (ends[0] - ends[1]) / (2 * step)


def _solve_at_f(q: Printed, rule) -> list[str]:
    """g'(f(x)): how far x moves for a step of f, where f has the value 7.3 as in ``_held``. An
    option in x is judged at a point of its own."""
    with mpmath.workdps(50):
        here, x, step = mpmath.mpf("7.3"), mpmath.mpf("1.3"), mpmath.mpf("1e-15")
        ends = [_time(lambda t: rule(y=t), here, here + side * step) for side in (1, -1)]
        slope = (ends[0] - ends[1]) / (2 * step)
    found = []
    for identifier, content in q.options:
        option = _held(content[0]["tex"])
        given = {name: x for name in option.variables}
        if abs(option(**given) - slope) <= mpmath.mpf("1e-8") * abs(slope):
            found.append(identifier)
    return found


def _solve_which(q: Printed) -> list[str]:
    lead, shown_block, *given, question = q.stem
    left, _, right = shown_block["tex"].partition(" = ")
    asked_of = plain_text([question])
    truths = []
    if not given and asked_of == WHICH and plain_text([lead]) == DEFINED and left == "f(x)":
        f = mathread.read_expr(right)
        for start in ("0.4", "0.9", "1.7"):
            y = f(x=mpmath.mpf(start))
            truths.append((y, _inverse_slope(lambda t: f(x=t), y, mpmath.mpf(start))))
    elif plain_text([lead]) == RATE and left == "f'(x)" and not given and asked_of == WHICH_AT_F:
        return _solve_at_f(q, mathread.read_expr(right.replace("f(x)", "y")))
    elif plain_text([lead]) == RATE and left == "f'(x)":
        rule = mathread.read_expr(right.replace("f(x)", "y"))
        for value in ("0.6", "1.3", "2.1"):
            if not given and asked_of == WHICH:
                slope = _stepped_slope(lambda t: rule(y=t), value)
            elif len(given) == 1 and asked_of == WHICH_H:
                slope = _slope_of_h(lambda t: rule(y=t), plain_text(given), mpmath.mpf(value))
            else:
                raise ValueError("a question this does not know")
            truths.append((mpmath.mpf(value), slope))
    else:
        raise ValueError("an introduction this does not know")
    found = []
    for identifier, content in q.options:
        option = _held(content[0]["tex"])
        # Relative, since some rules make every value tiny.
        if all(abs(option(x=x) - slope) <= mpmath.mpf("1e-8") * abs(slope) for x, slope in truths):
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
