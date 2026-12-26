r"""Variants for Calculus BC, ``bc-u3-inverse-trig``: derivatives of inverse trigonometric
functions.

``t1`` asks which expression is f'(x). Each question has four related functions and their four
derivatives are the options: arcsin, arccos and arctan of kx or x/k (easy); of x^n or e^{kx}, and
times or over a power of x (medium); squared, in a logarithm, and of a root or of k/x (hard).
``t2`` asks for a number: a slope at a point chosen to make the root whole (easy), a composite from
a formula or a table (medium), and a limit that is a derivative, or a second derivative (hard).
``draw`` uses the derivative rules.

The solvers read only the print. They differentiate the printed function numerically, or evaluate
the printed quotient close to its limit.
"""

from __future__ import annotations

import itertools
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
    asked,
    offered,
    over,
    placed,
    plain_squares,
    shown,
)
from apcy.trainer.templates.bc._b549_read import fit, near
from apcy.trainer.templates.bc._shared import drawn, nonzero, tidy, typed, unprinted, work

SKILL = "bc-u3-inverse-trig"
AUTHOR = "sonnet-5.6"

DEFINED = r"Let \(f\) be the function below."
WHICH = r"Which of these is \(f'(x)\)?"


def call(name: str, inside: str) -> str:
    return rf"\{name}\left({inside}\right)"


def power(var: str, n: int) -> str:
    return mathwrite.power(var, n)


def signed(c: int, tex: str) -> str:
    """``tex`` or its negative, for a coefficient 1 or -1."""
    return tex if c > 0 else f"-{tex}"


# -- t1: which is f'(x) ----------------------------------------------------------


def _from_rows(rng: Random, rows: list, note: str) -> Draft:
    """``rows``: ``(function, derivative)``."""
    made = []
    for function, slope in rows:
        tidy(function)
        tidy(slope)
        made.append(
            Asked(
                [DEFINED, shown(f"f(x) = {function}"), WHICH],
                slope,
                rf"This is \(f'(x)\) for \(f(x) = {function}\).",
                "wrong-rule",
                [note, shown(f"f'(x) = {slope}")],
            )
        )
    return asked(
        rng, made, "The rule for this inverse function, times the derivative of the inside."
    )


BASIC = (
    r"\(\frac{d}{dx}\arcsin u = \frac{u'}{\sqrt{1 - u^{2}}}\), \(\arccos u\) has its negative, "
    r"and \(\frac{d}{dx}\arctan u = \frac{u'}{1 + u^{2}}\)."
)


def _e_scaled(rng: Random) -> Draft:
    """c arcsin or c arccos, and c arctan, of kx and of x/k."""
    c, k = rng.randint(1, 9), rng.randint(2, 9)
    name = rng.choice(("arcsin", "arccos"))
    flip = -1 if name == "arccos" else 1
    front = "" if c == 1 else str(c)
    kx, xk = mathwrite.term(k, "x"), rf"\frac{{x}}{{{k}}}"
    rows = [
        (
            front + call(name, kx),
            signed(flip, over(str(c * k), rf"\sqrt{{1 - {k * k}x^{{2}}}}")),
        ),
        (front + call(name, xk), signed(flip, over(str(c), rf"\sqrt{{{k * k} - x^{{2}}}}"))),
        (front + call("arctan", kx), over(str(c * k), f"1 + {k * k}x^{{2}}")),
        (front + call("arctan", xk), over(str(c * k), f"{k * k} + x^{{2}}")),
    ]
    return _from_rows(rng, rows, BASIC)


# The other forms offer slips on the printed function: a slip in the derivative of the inside, one
# in its square and one in the rule, each alone and together.

LOST = "no-inner-derivative"
ROOT_SAID = {
    "arctan": r"This is the rule for \(\arctan\), but the function is \(\arcsin\).",
    "arcsin": r"This is the rule for \(\arcsin\), but the function is \(\arctan\).",
}


def _other_rule(rule: str) -> list:
    other = "arcsin" if rule == "arctan" else "arctan"
    return [(other, ROOT_SAID[other], "wrong-rule")]


def _under(rule: str, squared: str) -> str:
    return f"1 + {squared}" if rule == "arctan" else rf"\sqrt{{1 - {squared}}}"


def _ratio(number: int, above: str, below: str) -> str:
    """``number above / below``, the sign in front."""
    sign = "-" if number < 0 else ""
    return sign + over(mathwrite.term(abs(number), above), below)


SIGNED = "This has a minus sign that the rule does not give."


def _slipped(rng: Random, function: str, correct: dict, slips: dict, render, note: str) -> Draft:
    """The key and three of the options that hold one slip or two, placed so that neither the
    look of an option nor its likeness to the others says which is the key."""
    tidy(function)
    key = render(correct)
    tidy(key)
    signed_key = key.startswith("-")
    listed = [(name, *row) for name, rows in slips.items() for row in rows]
    if not signed_key:
        listed.append(("sign", True, SIGNED, "wrong-rule"))
    pool = []
    for count in (1, 2):
        for held in itertools.combinations(listed, count):
            if len({name for name, *_ in held}) != count:
                continue
            values = dict(correct) | {name: value for name, value, *_ in held}
            tex = render(values)
            if values.get("sign"):
                tex = tex[1:] if tex.startswith("-") else f"-{tex}"
            if not mathwrite.faults(tex):
                pool.append((tex, " ".join(row[2] for row in held), held[0][3]))
    stem = [DEFINED, shown(f"f(x) = {function}"), WHICH]
    return offered(
        stem,
        key,
        "The rule for this inverse function, times the derivative of the inside.",
        placed(rng, key, pool),
        [note, shown(f"f'(x) = {key}")],
    )


def _m_inside(rng: Random) -> Draft:
    """arctan or arcsin of x^n or of e^{kx}."""
    rule = rng.choice(("arctan", "arcsin"))
    n, k, c = rng.randint(2, 7), rng.randint(2, 7), rng.randint(1, 5)
    front = "" if c == 1 else str(c)
    if rng.random() < 0.5:
        if (n, c) == (3, 1):
            raise Reject("the sheet's worked example")
        inside = power("x", n)
        correct = {"inner": (c * n, power("x", n - 1)), "square": power("x", 2 * n)}
        said = rf"The derivative of \({inside}\) is \({mathwrite.term(n, power('x', n - 1))}\)."
        inner = [
            ((c, ""), NO_CHAIN, LOST),
            ((c * n, power("x", n)), f"{said} The power goes down by 1.", LOST),
            ((c, power("x", n - 1)), f"{said} The {n} is missing.", LOST),
            (
                (c * n, power("x", 2 * n - 1)),
                "This multiplies by the inside as well as by its derivative.",
                "wrong-rule",
            ),
        ]
        square = [
            (power("x", n), "The whole of the inside is squared under the line.", "half-squared"),
            (
                f"2{power('x', n)}",
                "Squaring the inside is not the same as doubling it.",
                "half-squared",
            ),
            (
                power("x", n + 2),
                "The square of a power doubles the exponent. It does not add 2 to it.",
                "half-squared",
            ),
        ]
        if n == 2:
            square = square[:2]
        else:
            square.append((power("x", n * n), "The square doubles the exponent.", "half-squared"))
    else:
        inside = f"e^{{{k}x}}"
        correct = {"inner": (c * k, inside), "square": f"e^{{{2 * k}x}}"}
        said = rf"The derivative of \({inside}\) is \({k}{inside}\)."
        inner = [
            ((c, ""), NO_CHAIN, LOST),
            ((c, inside), f"{said} The {k} is missing.", LOST),
            ((c * k, ""), f"{said} The exponential stays.", LOST),
            (
                (c * k, f"e^{{{2 * k}x}}"),
                "This multiplies by the inside as well as by its derivative.",
                "wrong-rule",
            ),
        ]
        square = [
            (inside, "The whole of the inside is squared under the line.", "half-squared"),
            (f"2{inside}", "Squaring the inside is not the same as doubling it.", "half-squared"),
        ]
    correct["rule"] = rule

    def render(v: dict) -> str:
        number, factor = v["inner"]
        return over(mathwrite.term(number, factor), _under(v["rule"], v["square"]))

    slips = {"inner": inner, "square": square, "rule": _other_rule(rule)}
    return _slipped(rng, front + call(rule, inside), correct, slips, render, BASIC)


def _m_product(rng: Random) -> Draft:
    """arctan(kx) or arcsin(kx), times a power of x or over it."""
    rule = rng.choice(("arctan", "arcsin"))
    n, k = rng.randint(1, 5), rng.randint(2, 9)
    kx, xn = mathwrite.term(k, "x"), power("x", n)
    f = call(rule, kx)
    quotient = rng.random() < 0.5
    correct = {
        "inner": k,
        "square": mathwrite.term(k * k, "x^{2}"),
        "rule": rule,
        "joined": "right",
    }
    lower = power("x", n - 1) if n > 1 else ""

    def render(v: dict) -> str:
        under = _under(v["rule"], v["square"])
        wrapped = rf"\left({under}\right)" if v["rule"] == "arctan" else under
        number = v["inner"]
        if quotient:
            second = over(mathwrite.term(n, f), power("x", n + 1))
            if v["joined"] == "multiplied":
                return "-" + over(mathwrite.term(n * number, ""), power("x", n + 1) + wrapped)
            first = over(str(number), xn + wrapped)
            return f"{first} + {second}" if v["joined"] == "sign" else f"{first} - {second}"
        first = mathwrite.term(n, lower + f)
        second = over(mathwrite.term(number, xn), under)
        if v["joined"] == "multiplied":
            return over(mathwrite.term(n * number, lower), under)
        return f"{first} - {second}" if v["joined"] == "sign" else f"{first} + {second}"

    rulename = "quotient" if quotient else "product"
    slips = {
        "inner": [
            (1, rf"The derivative of the inside, {k}, is missing.", LOST),
            (k * k, rf"The derivative of the inside is {k}. It is not squared.", LOST),
        ],
        "square": [
            (
                mathwrite.term(k, "x^{2}"),
                rf"The {k} is inside, so it is squared too.",
                "half-squared",
            ),
            (mathwrite.term(k, "x"), "The inside is squared under the line.", "half-squared"),
            ("x^{2}", rf"The inside is \({kx}\), and its {k} was left out.", "half-squared"),
        ],
        "rule": _other_rule(rule),
        "joined": [
            (
                "multiplied",
                f"This multiplies the two derivatives. The {rulename} rule adds two terms.",
                "wrong-rule",
            ),
            ("sign", f"The sign between the terms of the {rulename} rule is wrong.", "wrong-rule"),
        ],
    }
    function = over(f, xn) if quotient else xn + f
    return _slipped(
        rng,
        function,
        correct,
        slips,
        render,
        BASIC + " A product or a quotient needs its rule first.",
    )


def _h_outer(rng: Random) -> Draft:
    """arctan(kx) or arcsin(kx), raised to a power or inside a logarithm."""
    rule = rng.choice(("arctan", "arcsin"))
    k, n = rng.randint(2, 9), rng.randint(2, 5)
    kx = mathwrite.term(k, "x")
    raised = rng.random() < 0.5
    f = call(rule, kx)
    inside = rf"\left({f}\right)"
    correct = {"inner": k, "square": mathwrite.term(k * k, "x^{2}"), "rule": rule, "outer": "right"}

    def bare(exponent: int) -> str:
        if exponent == 0:
            return ""
        return f if exponent == 1 else f"{inside}^{{{exponent}}}"

    def render(v: dict) -> str:
        under = _under(v["rule"], v["square"])
        wrapped = rf"\left({under}\right)" if v["rule"] == "arctan" else under
        number = v["inner"]
        if v["outer"] == "none":
            return over(str(number), under)
        if raised:
            exponent = n if v["outer"] == "kept" else n - 1
            factor = number if v["outer"] == "dropped" else n * number
            return over(mathwrite.term(factor, bare(exponent)), under)
        if v["outer"] == "kept":
            return over(mathwrite.term(number, f), under)
        return over(str(number), wrapped + f)

    if raised:
        outer = [
            ("none", "The power rule for the outer function is missing.", "wrong-rule"),
            ("kept", "The power goes down by 1.", "wrong-rule"),
            ("dropped", f"The {n} from the power rule is missing.", "wrong-rule"),
        ]
        function = f"{inside}^{{{n}}}"
    else:
        outer = [
            ("none", r"The derivative of \(\ln\) is missing: divide by the inside.", "wrong-rule"),
            (
                "kept",
                r"The derivative of \(\ln u\) is \(\frac{u'}{u}\): divide by u.",
                "wrong-rule",
            ),
        ]
        function = rf"\ln{inside}"
    slips = {
        "inner": [
            (1, rf"The derivative of \({kx}\), which is {k}, is missing.", LOST),
            (k * k, rf"The derivative of \({kx}\) is {k}, not its square.", LOST),
        ],
        "square": [
            (
                mathwrite.term(k, "x^{2}"),
                rf"The {k} is inside, so it is squared too.",
                "half-squared",
            ),
            (mathwrite.term(k, "x"), "The inside is squared under the line.", "half-squared"),
            (mathwrite.term(2 * k, "x"), "Squaring is not doubling.", "half-squared"),
        ],
        "rule": _other_rule(rule),
        "outer": outer,
    }
    return _slipped(
        rng, function, correct, slips, render, BASIC + " The outer function comes first."
    )


def _h_inner(rng: Random) -> Draft:
    """arctan or arcsin of the root of kx or of e^{-kx}."""
    rule = rng.choice(("arctan", "arcsin"))
    k = rng.randint(2, 30)
    kx = mathwrite.term(k, "x")
    root = rf"\sqrt{{{kx}}}"
    if rng.random() < 0.5:
        inside = root
        # An even factor takes the 2 of the root's derivative with it.
        halved = (k // 2, "", root) if k % 2 == 0 else (k, "", rf"2{root}")
        correct = {"inner": halved, "square": kx}
        said = rf"The derivative of \({root}\) is \(\frac{{{halved[0]}}}{{{halved[2]}}}\)."
        inner = [
            ((1, "", rf"2{root}"), f"{said} The {k} is missing.", LOST),
            ((k, "", root), f"{said} The one half is missing.", LOST),
            ((1, "", ""), NO_CHAIN, LOST),
        ]
        square = [
            (
                root,
                r"The inside is squared under the line, which gives \(" + kx + r"\).",
                "half-squared",
            ),
            (
                mathwrite.term(k * k, "x^{2}"),
                "The square of a root is what stands under the root.",
                "half-squared",
            ),
            (f"2{root}", "Squaring is not doubling.", "half-squared"),
        ]
        function = call(rule, root)
    else:
        if k > 9:
            raise Reject("a heavy exponent")
        inside = f"e^{{-{k}x}}"
        correct = {"inner": (-k, inside, ""), "square": f"e^{{-{2 * k}x}}"}
        said = rf"The derivative of \({inside}\) is \(-{k}{inside}\)."
        inner = [
            ((-1, inside, ""), f"{said} The {k} is missing.", LOST),
            ((k, inside, ""), f"{said} The minus sign is missing.", LOST),
            ((-k, "", ""), f"{said} The exponential stays.", LOST),
        ]
        square = [
            (inside, "The whole of the inside is squared under the line.", "half-squared"),
            (f"2{inside}", "Squaring the inside is not the same as doubling it.", "half-squared"),
        ]
        function = call(rule, inside)
    correct["rule"] = rule

    def render(v: dict) -> str:
        number, above, below = v["inner"]
        under = _under(v["rule"], v["square"])
        if below:
            wrapped = rf"\left({under}\right)" if v["rule"] == "arctan" else under
            under = below + wrapped
        return _ratio(number, above, under)

    slips = {"inner": inner, "square": square, "rule": _other_rule(rule)}
    return _slipped(rng, function, correct, slips, render, BASIC)


CHOICE_FORMS = {
    "easy": (_e_scaled,),
    "medium": (_m_inside, _m_product),
    "hard": (_h_outer, _h_inner),
}


def _which(rng: Random, level: str) -> Draft:
    return drawn(CHOICE_FORMS[level], rng, level)


# -- t2: a number ----------------------------------------------------------------

NO_CHAIN = "The derivative of the inside is missing."
NO_ROOT = r"The \(\arcsin\) rule has a square root under the line."
ROOTED = r"The \(\arctan\) rule has no root."
# Legs and hypotenuse of right triangles with whole sides.
TRIPLES = (
    (3, 4, 5),
    (4, 3, 5),
    (5, 12, 13),
    (12, 5, 13),
    (8, 15, 17),
    (15, 8, 17),
    (7, 24, 25),
    (24, 7, 25),
    (20, 21, 29),
    (21, 20, 29),
)


def _fraction(value: Fraction) -> str:
    return mathwrite.number(Fraction(value))


def _e_sine(rng: Random) -> Draft:
    p, r, q = rng.choice(TRIPLES)
    k, c = rng.randint(1, 8), rng.randint(1, 4)
    at = Fraction(p, q * k)
    front, inside = ("" if c == 1 else str(c)), mathwrite.term(k, "x")
    function = front + call("arcsin", inside)
    key = Fraction(c * k * q, r)
    mistakes = [
        (Fraction(c * q, r), NO_CHAIN, "no-inner-derivative"),
        (Fraction(c * k * q * q, r * r), NO_ROOT, "wrong-rule"),
        (
            Fraction(c * k * q * q, q * q + p * p),
            r"This is the rule for \(\arctan\).",
            "wrong-rule",
        ),
        (Fraction(c * k * r, q), "This is upside down.", None),
    ]
    return typed(
        [
            DEFINED,
            math(f"f(x) = {function}", display=True),
            rf"What is \(f'\left({_fraction(at)}\right)\)?",
        ],
        key,
        [row for row in mistakes if row[0] != key],
        work(
            BASIC,
            "f'(x) = " + over(str(c * k), rf"\sqrt{{1 - {mathwrite.term(k * k, 'x^{2}')}}}"),
            rf"f'\left({_fraction(at)}\right) = {_fraction(key)}",
        ),
        identity=f"sine {function} {at}",
    )


def _e_tangent(rng: Random) -> Draft:
    k, p, c = rng.randint(1, 8), rng.randint(1, 7), rng.randint(1, 6)
    if (k, p, c) == (3, 1, 1):
        raise Reject("the sheet's worked example")
    at = Fraction(p, k)
    front, inside = ("" if c == 1 else str(c)), mathwrite.term(k, "x")
    function = front + call("arctan", inside)
    key = Fraction(c * k, 1 + p * p)
    mistakes = [
        (Fraction(c, 1 + p * p), NO_CHAIN, "no-inner-derivative"),
        (
            Fraction(c * k, 1 + at * k * at),
            r"The whole of the inside is squared, \(k\) included.",
            "half-squared",
        ),
        (Fraction(c * k, p * p), "The 1 under the line is missing.", "wrong-rule"),
        (Fraction(c * k, 1 + p), "The inside is squared under the line.", "half-squared"),
    ]
    return typed(
        [
            DEFINED,
            math(f"f(x) = {function}", display=True),
            rf"What is \(f'\left({_fraction(at)}\right)\)?",
        ],
        key,
        [row for row in mistakes if row[0] != key],
        work(
            BASIC,
            "f'(x) = " + over(str(c * k), f"1 + {mathwrite.term(k * k, 'x^{2}')}"),
            rf"f'\left({_fraction(at)}\right) = {_fraction(key)}",
        ),
        identity=f"tangent {function} {at}",
    )


def _m_root(rng: Random) -> Draft:
    """c arctan of a root or of a square, at a point."""
    n, c = rng.randint(2, 3), rng.randint(1, 6)
    front = "" if c == 1 else str(c)
    if rng.random() < 0.5:
        at, function = n * n, front + call("arctan", r"\sqrt{x}")
        key = Fraction(c, 2 * n * (1 + n * n))
        steps = over(str(c), r"2\sqrt{x}\left(1 + x\right)")
        mistakes = [
            (Fraction(c, 1 + n * n), NO_CHAIN, "no-inner-derivative"),
            (
                Fraction(c, 2 * n * (1 + n**4)),
                r"The square of \(\sqrt{x}\) is \(x\).",
                "half-squared",
            ),
            (Fraction(c, 2 * n), r"This is only the derivative of \(\sqrt{x}\).", "wrong-rule"),
        ]
    else:
        at, function = n, front + call("arctan", "x^{2}")
        key = Fraction(2 * c * n, 1 + n**4)
        steps = over(mathwrite.term(2 * c, "x"), "1 + x^{4}")
        mistakes = [
            (Fraction(c, 1 + n**4), NO_CHAIN, "no-inner-derivative"),
            (
                Fraction(2 * c * n, 1 + n * n),
                r"The inside is \(x^{2}\), so its square is \(x^{4}\).",
                "half-squared",
            ),
            (
                Fraction(c, 1 + n * n),
                r"This is the derivative of \(\arctan x\), at the point.",
                "wrong-rule",
            ),
        ]
    return typed(
        [DEFINED, math(f"f(x) = {function}", display=True), rf"What is \(f'({at})\)?"],
        key,
        mistakes,
        work(BASIC, f"f'(x) = {steps}", f"f'({at}) = {_fraction(key)}"),
        identity=f"root {function} {at}",
    )


def _m_table(rng: Random) -> Draft:
    """arctan(f) or arcsin(f) with f known from a table."""
    name = rng.choice(("arctan", "arcsin"))
    values = {}
    for x in (1, 2, 3):
        if name == "arctan":
            values[x] = (nonzero(rng, -5, 5), nonzero(rng, -9, 9))
        else:
            p, _, q = rng.choice(TRIPLES[:4])
            values[x] = (Fraction(rng.choice((-1, 1)) * p, q), nonzero(rng, -9, 9))
    a = rng.choice((1, 2, 3))
    value, slope = values[a]
    if name == "arctan":
        key = slope / (1 + Fraction(value) ** 2)
        wrong_rule = None
    else:
        r = next(r for p, r, q in TRIPLES if Fraction(p, q) == abs(value))
        q = next(q for p, _, q in TRIPLES if Fraction(p, q) == abs(value))
        key = slope * Fraction(q, r)
        wrong_rule = (slope / (1 - value**2), NO_ROOT, "wrong-rule")
    mistakes = [
        (key / slope, NO_CHAIN, "no-inner-derivative"),
        (
            slope / (1 + Fraction(a) ** 2),
            r"The rule takes \(f(x)\), not \(x\), under the line.",
            "half-squared",
        ),
    ]
    if wrong_rule:
        mistakes.append(wrong_rule)
    else:
        mistakes.append(
            (1 / (1 + Fraction(slope) ** 2), r"This puts \(f'\) where \(f\) belongs.", "wrong-rule")
        )
    mistakes.append((-key, "The sign is wrong.", None))
    rows = [[str(x), _fraction(f), str(d)] for x, (f, d) in values.items()]
    return typed(
        [
            r"The table gives values of a differentiable function \(f\) and of its derivative.",
            table((r"\(x\)", r"\(f(x)\)", r"\(f'(x)\)"), rows),
            rf"Let \(h(x) = \{name}\left(f(x)\right)\).",
            rf"What is \(h'({a})\)?",
        ],
        key,
        [row for row in mistakes if row[0] != key],
        work(
            r"By the chain rule the rule for the inverse function takes \(f(x)\) and is "
            r"multiplied by \(f'(x)\).",
            rf"h'({a}) = "
            + plain_squares(
                over(str(slope), rf"1 + \left({_fraction(value)}\right)^{{2}}")
                if name == "arctan"
                else over(str(slope), rf"\sqrt{{1 - \left({_fraction(value)}\right)^{{2}}}}")
            )
            + f" = {_fraction(key)}",
        ),
        identity=f"table {name} {rows} {a}",
    )


# tan and its angle, for limits: (the point as printed, the angle as printed, 1 + point^2).
ANGLES = (
    ("1", r"\frac{\pi}{4}", Fraction(2)),
    (r"\sqrt{3}", r"\frac{\pi}{3}", Fraction(4)),
    (r"\frac{1}{\sqrt{3}}", r"\frac{\pi}{6}", Fraction(4, 3)),
    ("-1", r"-\frac{\pi}{4}", Fraction(2)),
    (r"-\sqrt{3}", r"-\frac{\pi}{3}", Fraction(4)),
)


def _h_limit(rng: Random) -> Draft:
    """A difference quotient of arctan or arcsin."""
    k = rng.randint(1, 9)
    step = "h" if k == 1 else f"{k}h"
    if rng.random() < 0.6:
        point, angle, under = rng.choice(ANGLES)
        top = call("arctan", f"{point} + {step}") + (
            f" + {angle[1:]}" if angle.startswith("-") else f" - {angle}"
        )
        key = k / under
        slope = 1 / under
        mistakes = [
            (
                slope,
                rf"The \({k}\) in front of \(h\) multiplies the derivative.",
                "no-inner-derivative",
            ),
            (k / (under - 1), "The 1 under the line is missing.", "wrong-rule"),
            (k * under, "This is upside down.", None),
            (0, "The top goes to 0, but so does the bottom: the quotient is a derivative.", None),
        ]
        note = rf"This is \({k}\) times the derivative of \(\arctan x\) at \(x = {point}\)."
    else:
        p, r, q = rng.choice(TRIPLES)
        point = over(str(p), str(q))
        top = call("arcsin", f"{point} + {step}") + " - " + call("arcsin", point)
        key = Fraction(k * q, r)
        mistakes = [
            (
                Fraction(q, r),
                rf"The \({k}\) in front of \(h\) multiplies the derivative.",
                "no-inner-derivative",
            ),
            (Fraction(k * q * q, r * r), NO_ROOT, "wrong-rule"),
            (
                Fraction(k * q * q, q * q + p * p),
                r"This is the rule for \(\arctan\).",
                "wrong-rule",
            ),
            (0, "The top goes to 0, but so does the bottom: the quotient is a derivative.", None),
        ]
        note = rf"This is \({k}\) times the derivative of \(\arcsin x\) at \(x = {point}\)."
    limit = rf"\lim_{{h \to 0}} \frac{{{top}}}{{h}}"
    tidy(limit)
    return typed(
        [math(limit, display=True), "What is the value of this limit?"],
        key,
        [row for row in mistakes if row[0] != key],
        work(note, f"{limit} = {_fraction(key)}"),
        identity=f"limit {limit}",
    )


def _h_second(rng: Random) -> Draft:
    """The second derivative of arctan(kx) or arcsin(kx)."""
    k = rng.randint(1, 5)
    kx = mathwrite.term(k, "x")
    if rng.random() < 0.6:
        p = rng.choice((-3, -2, -1, 1, 2, 3))
        at = Fraction(p, k)
        function = call("arctan", kx)
        key = Fraction(-2 * p * k * k, (1 + p * p) ** 2)
        first = over(str(k), f"1 + {mathwrite.term(k * k, 'x^{2}')}")
        mistakes = [
            (Fraction(k, 1 + p * p), "This is the first derivative.", None),
            (-key, "The minus sign from the power of the bottom is missing.", "wrong-rule"),
            (
                key / k,
                "The chain rule gives one more factor from the inside.",
                "no-inner-derivative",
            ),
            (
                Fraction(-k * k, (1 + p * p) ** 2),
                r"The derivative of the bottom is missing from the top.",
                "no-inner-derivative",
            ),
        ]
    else:
        p, r, q = rng.choice(TRIPLES[:2])
        at = Fraction(p, q * k)
        function = call("arcsin", kx)
        key = Fraction(k * k * p * q * q, r**3)
        first = over(str(k), rf"\sqrt{{1 - {mathwrite.term(k * k, 'x^{2}')}}}")
        mistakes = [
            (Fraction(k * q, r), "This is the first derivative.", None),
            (-key, "Two minus signs meet here, so the result is positive.", "wrong-rule"),
            (
                key / k,
                "The chain rule gives one more factor from the inside.",
                "no-inner-derivative",
            ),
            (
                Fraction(k * k * p * q * q, r**3) * 2,
                r"The \(2x\) from the inside cancels the \(\frac{1}{2}\).",
                "wrong-rule",
            ),
        ]
    return typed(
        [
            DEFINED,
            math(f"f(x) = {function}", display=True),
            rf"What is \(f''\left({_fraction(at)}\right)\)?",
        ],
        key,
        [row for row in mistakes if row[0] != key],
        work(
            "Differentiate once, then differentiate that with the power and chain rules.",
            f"f'(x) = {first}",
            rf"f''\left({_fraction(at)}\right) = {_fraction(key)}",
        ),
        identity=f"second {function} {at}",
    )


VALUE_FORMS = {
    "easy": (_e_sine, _e_tangent),
    "medium": (_m_root, _m_table),
    "hard": (_h_limit, _h_second),
}


def _value(rng: Random, level: str) -> Draft:
    family = rng.choice(VALUE_FORMS[level])
    if family is _m_table:
        return drawn([family], rng, level)
    return drawn([unprinted(family)], rng, level)


# -- solving from the printed question ------------------------------------------

# Places to look for points where a printed function is real and smooth.
CANDIDATES = ("-0.91", "-0.55", "-0.31", "-0.17", "0.71", "0.47", "0.29", "0.13", "0.047")
CANDIDATES += ("0.029", "0.021", "0.013", "0.0071")


def _slopes(f) -> list:
    """The slope of the function at every candidate where it is real nearby."""
    found = []
    for text in CANDIDATES:
        x = mpmath.mpf(text)
        try:
            for t in (x - mpmath.mpf("0.002"), x, x + mpmath.mpf("0.002")):
                f(t)
            found.append((x, mpmath.diff(f, x)))
        except (mathread.ReadError, ZeroDivisionError, ValueError):
            continue
    if len(found) < 3:
        raise ValueError("too few points where the function is real")
    return found


def _solve_which(q: Printed) -> list[str]:
    lead, middle, question = q.stem
    if plain_text([lead]) != DEFINED or plain_text([question]) != WHICH:
        raise ValueError("a question this does not know")
    left, _, right = middle["tex"].partition(" = ")
    if left != "f(x)":
        raise ValueError("a definition this does not know")
    function = mathread.read_expr(right)
    found = []
    with mpmath.workdps(60):
        truths = _slopes(lambda t: function(x=t))
        for identifier, content in q.options:
            option = mathread.read_expr(content[0]["tex"])
            try:
                values = [option(x=x) for x, _ in truths]
            except mathread.ReadError:
                continue  # not even real where the function is
            if all(abs(v - s) <= abs(s) * mpmath.mpf("1e-30") for v, (_, s) in zip(values, truths)):
                found.append(identifier)
    return found


def _rational(value) -> Fraction:
    exact = Fraction(mpmath.nstr(value, 30)).limit_denominator(100000)
    if not near(mpmath.mpf(exact.numerator) / exact.denominator, value, "1e-12"):
        raise ValueError("not a simple number")
    return exact


def _solve_value(q: Printed):
    last = plain_text(q.stem[-1:])
    with mpmath.workdps(60):
        if last == "What is the value of this limit?":
            tex = q.stem[0]["tex"]
            body = fit(r"\\lim_\{h \\to 0\} (.*)", tex)[1]
            quotient = mathread.read_expr(body)
            small = mpmath.mpf("1e-25")
            return _rational((quotient(h=small) + quotient(h=-small)) / 2)
        if plain_text(q.stem[:1]) == DEFINED:
            function = mathread.read_expr(q.stem[1]["tex"].partition(" = ")[2])
            found = fit(r"What is \\\(f('{1,2})(?:\\left\()?\(?(.*?)\)?(?:\\right\))?\\\)\?", last)
            at = mathread.read_expr(found[2])()
            return _rational(mpmath.diff(lambda t: function(x=t), at, len(found[1])))
        intro = plain_text(q.stem[:1])
        if (
            intro
            != r"The table gives values of a differentiable function \(f\) and of its derivative."
        ):
            raise ValueError("an introduction this does not know")
        name = fit(
            r"Let \\\(h\(x\) = \\(arctan|arcsin)\\left\(f\(x\)\\right\)\\\)\.",
            plain_text([q.stem[2]]),
        )[1]
        a = int(fit(r"What is \\\(h'\((\d)\)\\\)\?", last)[1])
        rows = {int(x): (mathread.read_expr(f)(), int(d)) for x, f, d in q.stem[1]["rows"]}
        value, slope = rows[a]
        outer = mpmath.atan if name == "arctan" else mpmath.asin
        return _rational(mpmath.diff(lambda t: outer(value + slope * (t - a)), mpmath.mpf(a)))


TEMPLATES = [
    Template(
        "t1",
        1,
        ("easy", "medium", "hard"),
        _which,
        _solve_which,
        est_seconds={"easy": 35, "medium": 60, "hard": 80},
        author=AUTHOR,
    ),
    Template(
        "t2",
        1,
        ("easy", "medium", "hard"),
        _value,
        _solve_value,
        est_seconds={"easy": 50, "medium": 75, "hard": 100},
        author=AUTHOR,
    ),
]
