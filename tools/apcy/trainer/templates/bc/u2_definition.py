"""The derivative as a limit of difference quotients: the templates of ``bc-u2-definition``.

A typed limit is solved from the printed quotient by the limit test of ``_shared``. A question
that asks which function and point, or which limit, is solved by comparing the printed or offered
quotient with (f(a+h) - f(a))/h or (f(x) - f(a))/(x - a) at several h, term by term and not only
in the limit. A question about an unnamed f writes particular functions and a point in for it.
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
    VALUE,
    drawn,
    frac,
    lim,
    match,
    nonzero,
    read_limit,
    solve_value,
    typed_limit,
    unprinted,
    work,
)

SKILL = "bc-u2-definition"
AUTHOR = "sonnet-5.6"  # of the templates; a blind solver is another line

PLACE = "wrong-point"
SCALE = "lost-factor"
VALUE_ONLY = "value-for-derivative"
SIGN = "lost-sign"

REPRESENTS = r"This limit is \(f'(a)\). Which function \(f\) and number \(a\) does it use?"
WHICH_LIMIT = r"Which of these limits is \(f'({})\)?"
EVERY_F = r"The function \(f\) is differentiable at \(a\)."
EQUALS = "Which of these is equal to this limit?"
FOR = r"Let \(f(x) = {}\)."


# -- functions with a rational slope at the point -----------------------------


def _function(rng: Random) -> tuple:
    """(printed f(x), printed f at an argument, f(a) printed, a, f'(a), printed f'(x))."""
    kind = rng.choice(("root", "recip", "log", "power"))
    if kind == "root":
        r = rng.choice((2, 3, 4, 5, 6, 7))
        k = rng.choice((1, 2, 3, 4, 5, 6))
        a = r * r
        return (
            mathwrite.term(k, r"\sqrt{x}"),
            lambda u: mathwrite.term(k, rf"\sqrt{{{u}}}"),
            str(k * r),
            a,
            Fraction(k, 2 * r),
            frac(str(k), r"2\sqrt{x}"),
        )
    if kind == "recip":
        a = rng.choice((2, 3, 4, 5))
        k = a * rng.choice((1, 2, 3))
        return (
            frac(str(k), "x"),
            lambda u: frac(str(k), u),
            str(k // a),
            a,
            Fraction(-k, a * a),
            "-" + frac(str(k), "x^{2}"),
        )
    if kind == "log":
        a = rng.choice((2, 3, 4, 5, 6, 8))
        k = rng.choice((1, 2, 3, 5, 7))
        return (
            mathwrite.term(k, r"\ln x"),
            lambda u: mathwrite.term(k, rf"\ln({u})"),
            mathwrite.term(k, rf"\ln {a}"),
            a,
            Fraction(k, a),
            frac(str(k), "x"),
        )
    n = rng.choice((3, 4, 5))
    a = nonzero(rng, -3, 3)
    k = rng.choice((1, 2, 3))
    return (
        mathwrite.term(k, f"x^{{{n}}}"),
        lambda u: mathwrite.term(k, f"({u})^{{{n}}}"),
        str(k * a**n),
        a,
        Fraction(k * n * a ** (n - 1)),
        mathwrite.term(k * n, mathwrite.power("x", n - 1)),
    )


def _less(body: str, value: str) -> str:
    """``body`` minus a printed value, which may be negative."""
    return f"{body} + {value[1:]}" if value.startswith("-") else f"{body} - {value}"


def _shifted(a: int) -> str:
    return f"{a} + h" if a > 0 else f"-{-a} + h"


def _h_limit(f, at, value, a) -> str:
    return lim("0", frac(_less(at(_shifted(a)), value), "h")).replace(r"x \to", r"h \to")


def _x_limit(f, at, value, a) -> str:
    return lim(str(a), frac(_less(f, value), mathwrite.shift("x", a)))


# -- t1: the value of a limit that is a derivative -----------------------------


def _slips(f, a, slope) -> list:
    """The slips every form shares."""
    with mpmath.workdps(30):
        value = mathread.read_expr(f)(x=a)
    mistakes = [
        (0, "Top and bottom both go to 0; that does not make the quotient 0.", VALUE_ONLY),
        (-slope, "Check the sign of the derivative and of each difference.", SIGN),
    ]
    if abs(value - mpmath.nint(value)) < mpmath.mpf(10) ** -20:
        mistakes.insert(
            0,
            (int(mpmath.nint(value)), r"That is \(f(a)\), not \(f'(a)\).", VALUE_ONLY),
        )
    return mistakes


def _typed_derivative(rng: Random, form: str, kinds: tuple) -> Draft:
    f, at, value, a, slope, printed_slope = _function(rng)
    kind = (
        "root" if r"\sqrt" in f else "log" if r"\ln" in f else "recip" if "frac" in f else "power"
    )
    if kind not in kinds:
        raise Reject("another function")
    build = _h_limit if form == "h" else _x_limit
    tex = build(f, at, value, a)
    if kind == "power":
        n = int(match(r".*x\^\{(\d+)\}", f)[1])
        first = (slope / n, rf"The derivative of \(x^{{{n}}}\) brings down the {n}.", SCALE)
    elif kind == "root":
        first = (2 * slope, r"The derivative of \(\sqrt{x}\) has a \(2\) in the bottom.", SCALE)
    elif kind == "recip":
        first = (
            slope * a,
            r"The derivative of \(\frac{1}{x}\) is \(-\frac{1}{x^{2}}\).",
            SCALE,
        )
    else:
        first = (slope * a, r"The derivative of \(\ln x\) is \(\frac{1}{x}\).", SCALE)
    mistakes = [first, *_slips(f, a, slope)]
    return typed_limit(
        tex,
        slope,
        mistakes,
        work(
            rf"This is \(f'({a})\) for \(f(x) = {f}\).",
            rf"f'(x) = {printed_slope}, \quad f'({a}) = {mathwrite.number(slope)}",
        ),
    )


def _power_h(rng: Random) -> Draft:
    return _typed_derivative(rng, "h", ("power",))


def _power_x(rng: Random) -> Draft:
    return _typed_derivative(rng, "x", ("power",))


def _other_h(rng: Random) -> Draft:
    return _typed_derivative(rng, "h", ("root", "recip", "log"))


def _other_x(rng: Random) -> Draft:
    return _typed_derivative(rng, "x", ("root", "recip", "log"))


def _scaled(rng: Random) -> Draft:
    """A step other than h, on top or in the bottom."""
    n = rng.choice((2, 3, 4))
    a = nonzero(rng, -3, 3)
    k = rng.choice((-3, -2, 2, 3, 4, 5))
    m = rng.choice((1, 1, 2, 3))
    if abs(k) == m:
        raise Reject("the step cancels")
    slope = n * a ** (n - 1)
    key = Fraction(k * slope, m)
    step = mathwrite.term(k, "h")
    inside = f"{a} {'-' if k < 0 else '+'} {step.lstrip('-')}"
    top = _less(f"({inside})^{{{n}}}", str(a**n))
    tex = lim("0", frac(top, mathwrite.term(m, "h"))).replace(r"x \to", r"h \to")
    mistakes = [
        (
            Fraction(slope, m),
            rf"The step on top is \({step}\), which multiplies the derivative.",
            SCALE,
        ),
        (Fraction(slope), "Both the step on top and the bottom scale the derivative.", SCALE),
        (Fraction(m * slope, k), "The two factors are upside down.", SCALE),
        (-key, "Check the sign of the step.", SIGN),
    ]
    return typed_limit(
        tex,
        key,
        mistakes,
        work(
            rf"Write the quotient with the step \({step}\) in the bottom as well.",
            rf"\frac{{{k}}}{{{m}}} \cdot {n}({a})^{{{n - 1}}} = {mathwrite.number(key)}",
        ),
    )


def _both_sides(rng: Random) -> Draft:
    """Two steps from the same point."""
    n = rng.choice((2, 3, 4))
    a = nonzero(rng, -3, 3)
    p, q = rng.choice(((1, -1), (2, -1), (3, -2), (1, -3), (3, 1), (5, 2), (4, -1), (2, -2)))
    slope = n * a ** (n - 1)
    key = Fraction((p - q) * slope)

    def moved(step: int) -> str:
        size = mathwrite.term(abs(step), "h")
        return f"({a} {'+' if step > 0 else '-'} {size})^{{{n}}}"

    top = f"{moved(p)} - {moved(q)}"
    tex = lim("0", frac(top, "h")).replace(r"x \to", r"h \to")
    mistakes = [
        (Fraction(slope), "The two points are more than one step apart.", SCALE),
        (
            Fraction((p + q) * slope),
            "The distance between the points is the difference of the steps.",
            SIGN,
        ),
        (-key, "The order of the two terms gives the sign.", SIGN),
        (0, "Each term goes to the same value, but the difference is as large as h.", VALUE_ONLY),
    ]
    return typed_limit(
        tex,
        key,
        mistakes,
        work(
            r"Add and subtract \(f(a)\): each step gives its own multiple of \(f'(a)\).",
            rf"({p} - ({q})) \cdot {slope} = {mathwrite.number(key)}",
        ),
    )


# -- t2: recognizing the parts ------------------------------------------------

NAMED = {
    "log": (r"\ln x", r"\frac{1}{x}", lambda u: rf"\ln({u})", (2, 3, 4, 5, 7)),
    "root": (r"\sqrt{x}", r"\frac{1}{2\sqrt{x}}", lambda u: rf"\sqrt{{{u}}}", (4, 9, 16, 25)),
    "sin": (r"\sin x", r"\cos x", lambda u: rf"\sin({u})", (r"\pi",)),
    "cos": (r"\cos x", r"-\sin x", lambda u: rf"\cos({u})", (r"\pi",)),
    "exp": ("e^{x}", r"x e^{x - 1}", lambda u: rf"e^{{{u}}}", (2, 3, 4, 5)),
    "square": ("x^{2}", "2x", lambda u: rf"({u})^{{2}}", (2, 3, 4, 5, 6)),
    "cube": ("x^{3}", "3x^{2}", lambda u: rf"({u})^{{3}}", (2, 3, 4, 5)),
}


def _value_at(name: str, a) -> str:
    """f(a) as a student writes it, unsimplified."""
    f, _, at, _ = NAMED[name]
    if name in ("square", "cube"):
        return f"{a}^{{{2 if name == 'square' else 3}}}"
    return at(str(a))


def _plus_h(a) -> str:
    return f"{a} + h"


def _quotient(name: str, a, form: str) -> str:
    f, _, at, _ = NAMED[name]
    if form == "h":
        top = f"{at(_plus_h(a))} - {_value_at(name, a)}"
        return lim("0", frac(top, "h")).replace(r"x \to", r"h \to")
    return lim(str(a), frac(f"{f} - {_value_at(name, a)}", rf"x - {a}"))


def _name_it(rng: Random, names: tuple) -> Draft:
    name = rng.choice(names)
    f, derivative, _, points = NAMED[name]
    a = rng.choice(points)
    form = rng.choice(("h", "x"))
    other = rng.choice(("0", "h" if form == "h" else "x"))
    tex = _quotient(name, a, form)
    options = []
    for i, function in enumerate((f, derivative)):
        for j, point in enumerate((a, other)):
            said, traps = [], []
            if i:
                said.append(r"That is the derivative. The quotient uses values of \(f\) itself.")
                traps.append(VALUE_ONLY)
            if j:
                said.append(r"\(a\) is the fixed number that the moving point approaches.")
                traps.append(PLACE)
            shown = paragraph(rf"\(f(x) = {function}\) and \(a = {point}\)")
            options.append(
                Option(
                    shown,
                    " ".join(said) or "Compare with the definition term by term.",
                    not said,
                    (traps or [None])[0],
                )
            )
    return Draft(
        stem=[math(tex, display=True), paragraph(REPRESENTS)],
        answer=Choices(tuple(options)),
        explanation=work(
            r"Match the parts with \(\frac{f(a + h) - f(a)}{h}\) or \(\frac{f(x) - f(a)}{x - a}\).",
            rf"f(x) = {f}, \quad a = {a}",
        ),
        identity=tex,
    )


def _name_easy(rng: Random) -> Draft:
    return _name_it(rng, ("square", "cube"))


def _name_medium(rng: Random) -> Draft:
    return _name_it(rng, ("log", "root", "sin", "cos"))


def _which_limit(rng: Random, names: tuple) -> Draft:
    """The limit that is f'(a): where the variable goes and what is subtracted."""
    name = rng.choice(names)
    f, _, at, points = NAMED[name]
    a = rng.choice(points)
    value = _value_at(name, a)
    form = rng.choice(("h", "x"))
    if form == "h":
        targets = ("0", str(a))
        top, bottom = at(_plus_h(a)), "h"
        target_said = r"The step \(h\) goes to 0, not to \(a\)."
    else:
        targets = (str(a), "0")
        top, bottom = f, rf"x - {a}"
        target_said = r"The moving point \(x\) goes to \(a\)."
    options = []
    for i, target in enumerate(targets):
        for j, swapped in enumerate((False, True)):
            said, traps = [], []
            if i:
                said.append(target_said)
                traps.append(PLACE)
            if j:
                said.append(r"Start from the nearby value and subtract \(f(a)\), not the reverse.")
                traps.append(SIGN)
            body = frac(f"{value} - {top}" if swapped else f"{top} - {value}", bottom)
            tex = lim(target, body)
            if form == "h":
                tex = tex.replace(r"x \to", r"h \to")
            options.append(
                Option(
                    paragraph(rf"The limit \({tex}\)"),
                    " ".join(said) or "This is the definition.",
                    not said,
                    (traps or [None])[0],
                )
            )
    return Draft(
        stem=[math(rf"f(x) = {f}", display=True), paragraph(WHICH_LIMIT.format(a))],
        answer=Choices(tuple(options)),
        explanation=work(
            r"The top is the change of \(f\) and the bottom is the change of \(x\), "
            "as the two points come together.",
            _quotient(name, a, form),
        ),
        identity=name + str(a) + form,
    )


def _limit_easy(rng: Random) -> Draft:
    return _which_limit(rng, ("square", "cube", "root"))


def _limit_medium(rng: Random) -> Draft:
    # not cosine: at pi its slope is 0, and the reversed difference would be right too
    return _which_limit(rng, ("log", "sin", "exp"))


def _times(value: Fraction) -> str:
    """A multiple of f'(a)."""
    if value == 1:
        return "f'(a)"
    if value == -1:
        return "-f'(a)"
    if value.denominator == 1:
        return f"{value.numerator}f'(a)"
    sign = "-" if value < 0 else ""
    return rf"{sign}\frac{{{abs(value.numerator)}}}{{{value.denominator}}}f'(a)"


def _symbolic(tex: str, key: Fraction, first: tuple, second: tuple, why: str) -> Draft:
    """Options that are multiples of f'(a), from two decisions ``(right, wrong, feedback, trap)``
    whose product is the multiple."""
    options = []
    for i, one in enumerate(first[:2]):
        for j, other in enumerate(second[:2]):
            said, traps = [], []
            for wrong, decision in ((i, first), (j, second)):
                if wrong:
                    said.append(decision[2])
                    traps.append(decision[3])
            options.append(
                Option(
                    math(_times(one * other)), " ".join(said) or why, not said, (traps or [None])[0]
                )
            )
    if len({option.content["tex"] for option in options}) != 4:
        raise Reject("two options alike")
    return Draft(
        stem=[paragraph(EVERY_F), math(tex, display=True), paragraph(EQUALS)],
        answer=Choices(tuple(options)),
        explanation=work(why, rf"= {_times(key)}"),
        identity=tex,
    )


def _a_plus(k: int) -> str:
    size = mathwrite.term(abs(k), "h")
    return f"a {'-' if k < 0 else '+'} {size}"


def _multiple(rng: Random) -> Draft:
    k = rng.choice((-5, -4, -3, -2, 2, 3, 4, 5))
    m = rng.choice((2, 3, 4, 5, 6, 7))
    if abs(k) == m:
        raise Reject("the step cancels")
    flipped = rng.random() < 0.5
    moved, still = rf"f({_a_plus(k)})", "f(a)"
    top = f"{still} - {moved}" if flipped else f"{moved} - {still}"
    tex = lim("0", frac(top, mathwrite.term(m, "h"))).replace(r"x \to", r"h \to")
    key = Fraction(-k if flipped else k, m)
    sign = Fraction(1 if key > 0 else -1)
    size = abs(key)
    return _symbolic(
        tex,
        key,
        (sign, -sign, "Check the sign: the step and the order of the two terms both count.", SIGN),
        (
            size,
            1 / size,
            "The step on top multiplies, and the number in the bottom divides.",
            SCALE,
        ),
        rf"The step on top is \({mathwrite.term(k, 'h')}\) and the bottom is \({m}h\).",
    )


def _two_steps(rng: Random) -> Draft:
    p = rng.choice((2, 3, 4, 5))
    q = rng.choice((1, 2, 3, 4, 5)) * rng.choice((1, -1))
    if abs(q) == p:
        raise Reject("a step that is 0")
    swap = rng.random() < 0.5
    first, second = (q, p) if swap else (p, q)
    top = rf"f({_a_plus(first)}) - f({_a_plus(second)})"
    tex = lim("0", frac(top, "h")).replace(r"x \to", r"h \to")
    key = Fraction(first - second)
    sign = Fraction(1 if key > 0 else -1)
    return _symbolic(
        tex,
        key,
        (sign, -sign, "The order of the two terms gives the sign.", SIGN),
        (
            Fraction(abs(first - second)),
            Fraction(abs(first + second)),
            "The distance between the two points is the difference of the steps.",
            SCALE,
        ),
        r"Add and subtract \(f(a)\) and split the quotient in two.",
    )


# -- solvers ------------------------------------------------------------------

STEPS = ("0.3", "0.11", "-0.07", "0.013", "-0.2")


def _solve_t1(q: Printed) -> mpmath.mpf:
    (tex,) = formulas(q.stem[:-1])
    if plain_text([q.stem[-1]]) != VALUE:
        raise ValueError("a question this does not know")
    if r"h \to" not in tex:
        return solve_value(q)
    body = match(r"\\lim_\{h \\to 0\} (.*)", tex)[1]
    expr = mathread.read_expr(body)
    with mpmath.workdps(60):
        near = [expr(h=sign * mpmath.mpf(10) ** -25) for sign in (1, -1)]
        if abs(near[0] - near[1]) > mpmath.mpf(10) ** -15:
            raise ValueError("the sides disagree")
        value = Fraction(float(near[0])).limit_denominator(1000)
        return mpmath.mpf(value.numerator) / value.denominator


def _quotient_of(tex: str):
    """A printed limit of a quotient as ("h" or "x", the point, the quotient as a function of the
    moving variable)."""
    found = match(r"\\lim_\{([hx]) \\to (.*?)\} (\\frac.*)", tex)
    variable, target, body = found.groups()
    expr = mathread.read_expr(body)
    return variable, mathread.read_expr(target)(), lambda t: expr(**{variable: t})


def _is_quotient(function, point, variable: str, quotient) -> bool:
    """Whether the quotient is that of ``function`` at ``point``, term by term."""
    for step in STEPS:
        h = mpmath.mpf(step)
        moving = h if variable == "h" else point + h
        try:
            wanted = (function(point + h) - function(point)) / h
            if not mathread.close(quotient(moving), wanted):
                return False
        except (ZeroDivisionError, mathread.ReadError):  # not defined there
            return False
    return True


def _solve_t2(q: Printed) -> list[str]:
    question = plain_text([q.stem[-1]])
    right = []
    with mpmath.workdps(60):
        if question == REPRESENTS:
            variable, target, quotient = _quotient_of(formulas([q.stem[0]])[0])
            for identifier, content in q.options:
                found = match(r"\\\(f\(x\) = (.*)\\\) and \\\(a = (.*)\\\)", plain_text(content))
                expr = mathread.read_expr(found[1])
                if found[2] in ("h", "x"):
                    continue
                point = mathread.read_expr(found[2])()
                if not mathread.close(target, 0 if variable == "h" else point):
                    continue
                if _is_quotient(lambda t, e=expr: e(x=t), point, variable, quotient):
                    right.append(identifier)
            return right
        asked = re.fullmatch(r"Which of these limits is \\\(f'\((.*)\)\\\)\?", question)
        if asked:
            expr = mathread.read_expr(match(r"f\(x\) = (.*)", formulas([q.stem[0]])[0])[1])
            point = mathread.read_expr(asked[1])()
            for identifier, content in q.options:
                found = match(r"The limit \\\((.*)\\\)", plain_text(content))
                variable, target, quotient = _quotient_of(found[1])
                wanted = 0 if variable == "h" else point
                if mathread.close(target, wanted) and _is_quotient(
                    lambda t: expr(x=t), point, variable, quotient
                ):
                    right.append(identifier)
            return right
        if question != EQUALS or plain_text([q.stem[0]]) != EVERY_F:
            raise ValueError("a question this does not know")
        tex = formulas([q.stem[1]])[0]
        body = match(r"\\lim_\{h \\to 0\} (.*)", tex)[1]
        a = mpmath.mpf("1.7")

        def f(x):
            return mpmath.sin(x) + x**3 / 7

        h = mpmath.mpf(10) ** -25
        written = re.sub(r"f\((a(?: [+-] \d*h)?)\)", lambda m: rf"F_{{{_step(m[1])}}}", body)
        steps = set(re.findall(r"F_\{(-?\d+)\}", written))
        total = _substituted(written, {name: f(a + int(name) * h) for name in steps}, h)
        slope = mpmath.diff(f, a)
        for identifier, content in q.options:
            (block,) = content
            factor = match(r"(.*)f'\(a\)", block["tex"])[1]
            factor = {"": "1", "-": "-1"}.get(factor, factor)
            if abs(total - mathread.read_expr(factor)() * slope) < mpmath.mpf(10) ** -15:
                right.append(identifier)
    return right


def _step(argument: str) -> int:
    """The k of a + kh."""
    found = match(r"a(?: ([+-]) (\d*)h)?", argument)
    if found[1] is None:
        return 0
    size = int(found[2] or 1)
    return -size if found[1] == "-" else size


def _substituted(body: str, values: dict, h) -> mpmath.mpf:
    """The printed quotient of values of f, with numbers for them."""
    found = match(r"\\frac\{F_\{(-?\d+)\} - F_\{(-?\d+)\}\}\{(\d*)h\}", body)
    return (values[found[1]] - values[found[2]]) / (int(found[3] or 1) * h)


FAMILIES = {
    "t1": {
        "easy": (_power_h, _power_x),
        "medium": (_other_h, _other_x),
        "hard": (_scaled, _both_sides),
    },
    "t2": {
        "easy": (_name_easy, _limit_easy),
        "medium": (_name_medium, _limit_medium),
        "hard": (_multiple, _two_steps),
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
        est_seconds={"easy": 40, "medium": 60, "hard": 90},
        author=AUTHOR,
    ),
    Template(
        "t2",
        1,
        ("easy", "medium", "hard"),
        _draw_t2,
        _solve_t2,
        est_seconds={"easy": 40, "medium": 60, "hard": 80},
        author=AUTHOR,
    ),
]


# -- machine checks of the hand-written questions ----------------------------


def _s01(q) -> str:
    match(
        r"The limit below is \\\(f'\(a\)\\\) for \\\(f\(x\) = x\^\{3\}\\\) and a positive number "
        r"\\\(a\\\)\.",
        plain_text([q.stem[0]]),
    )
    match(r"What is \\\(a\\\)\?", plain_text([q.stem[-1]]))
    tex = q.stem[1]["tex"]
    found = match(r"\\lim_\{x \\to a\} \\frac\{x\^\{3\} - (\d+)\}\{x - a\}", tex)
    constant = int(found[1])
    # The top must vanish at a, or the quotient has no limit.
    (a,) = [n for n in range(1, 100) if n**3 == constant]
    return str(a)


def _s03(q) -> str:
    found = match(
        r"The function \\\(f\\\) has \\\(f\(2\) = (\d+)\\\), and \\\(\\lim_\{x \\to 2\} "
        r"\\frac\{f\(x\) - \1\}\{x - 2\} = (\d+)\\\)\.",
        plain_text([q.stem[0]]),
    )
    value, slope = map(int, found.groups())
    target, _, body = read_limit(q.stem[1]["tex"])
    top = match(r"\\frac\{f\(x\)\^\{2\} - (\d+)\}\{x - 2\}", body)
    if int(top[1]) != value**2:
        raise ValueError("the top does not vanish")
    match(r"What is the value of this limit\?", plain_text([q.stem[-1]]))
    with mpmath.workdps(60):
        x = target + mpmath.mpf(10) ** -25
        f = value + slope * (x - target) + 5 * (x - target) ** 2
        return str(int(mpmath.nint((f**2 - int(top[1])) / (x - target))))


def _s04(q) -> str:
    found = match(
        r"The function \\\(f\\\) is differentiable at 3, and \\\(f'\(3\) = (\d+)\\\)\.",
        plain_text([q.stem[0]]),
    )
    slope = int(found[1])
    target, _, body = read_limit(q.stem[1]["tex"])
    if body != r"\frac{f(x) - f(3)}{x^{2} - 9}":
        raise ValueError("another quotient")
    match(r"What is the value of this limit\?", plain_text([q.stem[-1]]))
    with mpmath.workdps(60):
        x = target + mpmath.mpf(10) ** -25
        value = slope * (x - 3) / (x**2 - 9)
        return str(Fraction(float(value)).limit_denominator(100))


def _s06(q) -> str:
    """f'(3) as the height the drawn quotient heads to at h = 0, found from the line through the
    points its description names. The open circle, the last one named, is not read."""
    (figure,) = [block for block in q.stem if block["type"] == "figure"]
    if q.stem[-2]["tex"] != r"q(h) = \frac{f(3 + h) - f(3)}{h}":
        raise ValueError("another quotient")
    match(r"What is \\\(f'\(3\)\\\)\?", plain_text([q.stem[-1]]))
    words = figure["long_description"].replace("−", "-")
    *drawn_through, _ = [
        (int(h), int(value)) for h, value in re.findall(r"\((-?\d+), (-?\d+)\)", words)
    ]
    (h, value), (other_h, other) = drawn_through[:2]
    slope = Fraction(other - value, other_h - h)
    if any(v != value + slope * (k - h) for k, v in drawn_through):
        raise ValueError("the graph is not one line")
    limit = str(value - slope * h)
    (found,) = [ident for ident, content in q.options.items() if content[0].get("tex") == limit]
    return found


CHECKS = {"s01": _s01, "s03": _s03, "s04": _s04, "s06": _s06}
