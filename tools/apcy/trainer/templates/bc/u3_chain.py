r"""Unit 3 chain rule, asked two ways at each level.

Of a formula: which of four is the derivative of a composite function. A wrong option is a
derivative with a named slip in it, or two. Each question has a pool of them, and
``distract.choices`` takes the three that leave the key's shape saying nothing: not the longest or
the shortest option, the one with the largest number or the one most like the rest any more often
than another would be.

Of a table: the value of a composite's derivative at a number, typed, from the values of f, g and
their derivatives. A near value is what a slip gives on the way a student reads the table.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, replace
from fractions import Fraction
from random import Random

from apcy.trainer import distract, mathread, mathwrite
from apcy.trainer.template import (
    Draft,
    Numeric,
    Printed,
    Template,
    formulas,
    math,
    paragraph,
    plain_text,
    table,
)

SKILL = "bc-u3-chain"
AUTHOR = "sonnet-5.6"  # of the template; a blind solver is another line
TRIG = {"sin": ("cos", 1), "cos": ("sin", -1)}  # the derivative: its function and sign
# Where a solver compares derivatives. A wrong option may be undefined at a negative one.
POINTS = tuple(Fraction(value) for value in ("-0.4", "-1.1", "0.2", "0.7", "1.3"))

FEEDBACK = {
    "inner": "The derivative of the inside was left out.",
    "atx": "The outer derivative was taken at x, not at the inner function.",
    "inside": "The derivative of the inside was put inside the outer function, not multiplied.",
    "factor": "The exponent was lowered but did not come down as a factor.",
    "half": r"The 2 below is missing: the derivative of \(\sqrt{u}\) is \(\frac{1}{2\sqrt{u}}\).",
    "lower": "The exponent came down as a factor but was not lowered.",
    "sign": "The sign is wrong: the derivative of sine is cosine, of cosine minus sine.",
    "middle": "The derivative of the middle layer was left out.",
    "kept": "The exponent was differentiated in place. An exponential keeps its exponent.",
    "raised": "This is the power rule. The derivative of an exponential keeps its exponent.",
    "product": "This is the product rule, but one function is inside the other, not times it.",
    "both": "The derivative of the inside only multiplies. It does not also go inside.",
    "added": "The derivative of the inside was added. The chain rule multiplies by it.",
    "twice": "The derivative of the innermost part was multiplied in twice. It counts once.",
    "value": "This is the value of h there, not of its derivative.",
    "unmoved": "The table was read at x. Work out the innermost part first, and read it there.",
}
TRAPS = {
    "inner": "inner-dropped",
    "middle": "inner-dropped",
    "atx": "outer-at-x",
    "inside": "inside-not-times",
    "both": "inside-not-times",
    "product": "product-not-composite",
    "unmoved": "outer-at-x",
}


def _bracket(tex: str) -> str:
    return rf"\left({tex}\right)"


def _trig(name: str, argument: str, exponent: int = 1) -> str:
    head = rf"\{name}" + (f"^{{{exponent}}}" if exponent != 1 else "")
    return head + _bracket(argument)


def _raised(base: str, exponent: int) -> str:
    """A bracketed base to a power, without ``^1``."""
    return mathwrite.power(_bracket(base), exponent)


def _over(coefficient: int, factors: str, below: str) -> str:
    """``coefficient * factors / below``, the sign kept out of the fraction."""
    alone = abs(coefficient) == 1 and factors.count(r"\left(") == 1
    if alone and factors.startswith(r"\left(") and factors.endswith(r"\right)"):
        top = factors[len(r"\left(") : -len(r"\right)")]  # a numerator needs no brackets
    else:
        top = mathwrite.term(abs(coefficient), factors)
    return ("-" if coefficient < 0 else "") + rf"\frac{{{top}}}{{{below}}}"


@dataclass(frozen=True)
class Inner:
    """g(x): how it prints and how its derivative multiplies what stands after it."""

    tex: str
    slope: int  # the number in front of g'(x)
    factor: str  # the rest of g'(x): "", "x", "x^{2}", "e^{x}" or a bracketed sum
    derivative: str  # g'(x) as it prints inside another function
    less: str  # g(x) - 1, the exponent a power rule would leave


def _inner(coefficients: dict[int, int]) -> Inner:
    tex = mathwrite.polynomial(coefficients)
    less = mathwrite.polynomial({**coefficients, 0: coefficients.get(0, 0) - 1})
    slopes = {power - 1: power * value for power, value in coefficients.items() if power}
    printed = mathwrite.polynomial(slopes)
    if len(slopes) == 1:
        ((power, value),) = slopes.items()
        factor = mathwrite.power("x", power) if power else ""
        return Inner(tex, value, factor, printed, less)
    return Inner(tex, 1, _bracket(printed), printed, less)


def _grown(constant: int) -> Inner:
    """e^x + constant."""
    less = f"e^{{x}} + {constant - 1}" if constant > 1 else "e^{x}"
    return Inner(f"e^{{x}} + {constant}", 1, "e^{x}", "e^{x}", less)


def _derivative(family: str, n: int, inner: Inner, slip: frozenset[str]) -> str:
    """F'(g(x)) * g'(x) for one outer function F, with the slips named in ``slip``."""
    argument = "x" if "atx" in slip else inner.tex
    slope, factor = (inner.slope, inner.factor) if "inner" not in slip else (1, "")
    if "inside" in slip:
        argument, slope, factor = inner.derivative, 1, ""
    if family == "power":
        coefficient = 1 if "factor" in slip else n
        exponent = n if "lower" in slip else n - 1
        coefficient *= slope
        if argument != "x":
            raised = mathwrite.power(_bracket(argument), exponent)
            return mathwrite.term(coefficient, factor + raised)
        return _times_power(coefficient, factor, exponent)
    if family in TRIG:
        name, sign = TRIG[family]
        if "sign" in slip:
            sign = -sign
        return mathwrite.term(sign * slope, factor + _trig(name, argument))
    if family == "exp":
        if "raised" in slip:
            return mathwrite.term(slope, factor + _bracket(inner.tex) + f"e^{{{inner.less}}}")
        return mathwrite.term(slope, factor + f"e^{{{argument}}}")
    # The inside's derivative stands over u for ln u, and over twice the root for a square root.
    if family == "ln":
        if slope == 1 and not factor:
            return rf"\frac{{1}}{{{argument}}}"
        return _over(slope, factor, argument)
    root = rf"\sqrt{{{argument}}}"
    if "factor" not in slip and slope % 2 == 0:
        return _over(slope // 2, factor, root)
    half = root if "factor" in slip else "2" + root
    if slope == 1 and not factor:
        return rf"\frac{{1}}{{{half}}}"
    return _over(slope, factor, half)


def _times_power(coefficient: int, factor: str, exponent: int) -> str:
    """``coefficient * factor * x^exponent`` with one power of x, as a student would write it."""
    if factor.startswith("x"):
        exponent += int(factor[3:-1]) if "^" in factor else 1
        factor = ""
    return mathwrite.term(coefficient, mathwrite.power("x", exponent) + factor)


def _product(family: str, inner: Inner) -> str:
    """F(x) g(x) differentiated by the product rule, in place of F(g(x))."""
    if family == "ln":
        first = rf"\frac{{{inner.tex}}}{{x}}"
        value, sign = r"\ln\left(x\right)", 1
    else:
        name, sign = TRIG[family]
        whole = _bracket(inner.tex) if " " in inner.tex else inner.tex
        first = mathwrite.term(sign, whole + _trig(name, "x"))
        value = _trig(family, "x")
    second = mathwrite.term(inner.slope, inner.factor + value)
    return f"{first} - {second[1:]}" if second.startswith("-") else f"{first} + {second}"


def _added(outer: str, derivative: str) -> str:
    """F'(g(x)) + g'(x)."""
    if derivative.startswith("-"):
        return f"{outer} - {derivative[1:]}"
    return f"{outer} + {derivative}"


def _outer(family: str, n: int, inner: str) -> str:
    if family == "power":
        return _raised(inner, n)
    if family in TRIG:
        return _trig(family, inner)
    if family == "exp":
        return f"e^{{{inner}}}"
    return rf"\ln{_bracket(inner)}" if family == "ln" else rf"\sqrt{{{inner}}}"


def _line(rng: Random) -> Inner:
    """Easy: the inside is a line."""
    constant = rng.choice((-7, -5, -3, -2, -1, 1, 2, 3, 5, 7))
    return _inner({1: rng.randint(2, 6), 0: constant})


def _curve(rng: Random, family: str) -> Inner:
    """Medium: the inside has a derivative that depends on x, in several shapes. A logarithm and
    a root get insides that are positive everywhere."""
    constant = rng.randint(1, 12)
    kinds = ("square", "fourth", "quadratic", "grown")
    if family not in ("ln", "sqrt"):
        kinds = ("power", "quadratic", "cubic") + (() if family == "exp" else ("grown",))
    kind = rng.choice(kinds)
    if kind == "grown":
        return _grown(constant)
    if kind in ("square", "fourth"):
        return _inner({2 if kind == "square" else 4: 1, 0: constant})
    odd = rng.choice((-5, -3, -2, 2, 3, 5))
    if kind == "power":
        return _inner({rng.choice((2, 3)): rng.randint(1, 3), 0: rng.choice((-5, -3, 2, 4, 7))})
    if kind == "cubic":
        return _inner({3: 1, 1: odd, 0: rng.choice((-4, -1, 1, 6))})
    if family in ("ln", "sqrt"):
        constant = odd * odd // 4 + rng.randint(1, 6)  # no real root
    else:
        constant = rng.choice((-6, -1, 1, 3, 8))
    return _inner({2: 1, 1: odd, 0: constant})


def _times(*factors: str) -> str:
    return r" \cdot ".join(factors)


def _simple(rng: Random, level: str) -> tuple[str, str, str, list[tuple]]:
    """One function of one inside: the function, its derivative, the derivative's factors, and
    every (slips, wrong derivative)."""
    if level == "easy":
        family = rng.choice(("power", "power", "sin", "cos", "exp"))
        inner = _line(rng)
    else:
        family = rng.choice(("power", "sin", "cos", "exp", "ln", "sqrt"))
        inner = _curve(rng, family)
    n = rng.randint(3, 6)
    # Taken at x alone, ln u and the root print as 2x/x and x over the root of x, which nobody
    # writes. So there x comes in only with the inside's derivative left out.
    bare = family in ("ln", "sqrt")
    forms = {"power": ("factor", "lower"), "sin": ("sign",), "cos": ("sign",), "sqrt": ("factor",)}
    forms = forms.get(family, ())
    slips = [("inner",), ("inside",), ("inner", "atx"), *((form,) for form in forms)]
    slips += [("inner", form) for form in forms]
    if not bare:
        slips += [("atx",), *(("atx", form) for form in forms)]
    if family == "exp":
        slips += [("raised",), ("raised", "inner")]

    def under(*slip: str) -> str:
        return _derivative(family, n, inner, frozenset(slip))

    wrong = [(slip, under(*slip)) for slip in slips]
    wrong.append((("added",), _added(under("inner"), inner.derivative)))
    if not inner.factor:  # a line: its derivative is a number, put inside and multiplied by
        swapped = _derivative(family, n, replace(inner, tex=inner.derivative), frozenset())
        wrong.append((("both",), swapped))
    # A named function invites reading f(g) as f times g; a power or an exponential does not.
    # With three terms inside, the product rule's two parts do not fit a phone's line.
    if family in ("sin", "cos", "ln") and inner.tex.count(" + ") + inner.tex.count(" - ") < 2:
        wrong.append((("product",), _product(family, inner)))
    if family == "sqrt":
        wrong = [(tuple("half" if s == "factor" else s for s in slip), t) for slip, t in wrong]
    derivative = inner.derivative
    if " " in derivative or derivative.startswith("-"):
        derivative = _bracket(derivative)
    return _outer(family, n, inner.tex), under(), _times(under("inner"), derivative), wrong


def _count(slip: tuple[str, ...]) -> int:
    """How many times the innermost derivative is multiplied in."""
    return 0 if "inner" in slip else 2 if "twice" in slip else 1


def _layers(rng: Random) -> tuple[str, str, str, list[tuple]]:
    """Hard: three layers, so three factors."""
    family = rng.choice(("sin^n", "cos^n", "exp-trig", "ln^n", "shifted^n", "root-trig"))
    n, k = rng.randint(3, 5), rng.randint(2, 6)
    trig = family[:3] if family in ("sin^n", "cos^n") else rng.choice(("sin", "cos"))
    mid_name, mid_sign = TRIG[trig]
    argument = mathwrite.linear(k, 0)
    wave = _trig(trig, argument)
    turned = _trig(mid_name, argument)
    middle = mathwrite.term(mid_sign, turned)  # the derivative of the wave, k aside
    middle = _bracket(middle) if mid_sign < 0 else middle

    def signed(slip) -> int:
        return -mid_sign if "sign" in slip else mid_sign

    if family in ("sin^n", "cos^n"):
        function = _trig(trig, argument, n)

        def under(*slip: str) -> str:
            coefficient = (1 if "factor" in slip else n) * k ** _count(slip)
            factors = _trig(trig, argument, n - 1)
            if "middle" not in slip:
                coefficient *= signed(slip)
                factors += turned
            return mathwrite.term(coefficient, factors)

        forms = ("factor", "sign")
        parts = (mathwrite.term(n, _trig(trig, argument, n - 1)), middle, str(k))
    elif family == "exp-trig":
        function = f"e^{{{wave}}}"

        def under(*slip: str) -> str:
            power = mathwrite.term(mid_sign, turned) if "kept" in slip else wave
            coefficient = k ** _count(slip)
            factors = f"e^{{{power}}}"
            if "middle" not in slip:
                coefficient *= signed(slip)
                factors = turned + factors
            return mathwrite.term(coefficient, factors)

        forms = ("kept", "sign")
        parts = (function, middle, str(k))
    elif family == "ln^n":
        where = mathwrite.polynomial({2: 1, 0: rng.randint(1, 12)})
        log = rf"\ln{_bracket(where)}"
        function = _raised(log, n)

        def under(*slip: str) -> str:
            coefficient = (1 if "factor" in slip else n) * 2 ** _count(slip)
            factors = mathwrite.power("x", _count(slip)) if _count(slip) else ""
            factors += _raised(log, n - 1)
            if "middle" in slip:
                return mathwrite.term(coefficient, factors)
            return _over(coefficient, factors, where)

        forms = ("factor",)
        parts = (mathwrite.term(n, _raised(log, n - 1)), rf"\frac{{1}}{{{where}}}", "2x")
    elif family == "shifted^n":
        base = f"{rng.randint(2, 7)} + {wave}"
        function = _raised(base, n)

        def under(*slip: str) -> str:
            coefficient = (1 if "factor" in slip else n) * k ** _count(slip)
            factors = _raised(base, n - 1)
            if "middle" not in slip:
                # After the bracket: a function before one reads as taking it for its argument.
                coefficient *= signed(slip)
                factors += turned
            return mathwrite.term(coefficient, factors)

        forms = ("factor", "sign")
        parts = (mathwrite.term(n, _raised(base, n - 1)), middle, str(k))
    else:
        inside = f"{rng.randint(2, 9)} + {wave}"
        root = rf"\sqrt{{{inside}}}"
        function = root

        def under(*slip: str) -> str:
            coefficient = k ** _count(slip)
            factors = ""
            if "middle" not in slip:
                coefficient *= signed(slip)
                factors = turned
            below = root
            if "factor" not in slip:
                if coefficient % 2 == 0:
                    coefficient //= 2
                else:
                    below = "2" + root
            if not factors and abs(coefficient) == 1:
                return ("-" if coefficient < 0 else "") + rf"\frac{{1}}{{{below}}}"
            return _over(coefficient, factors, below)

        forms = ("factor", "sign")
        parts = (rf"\frac{{1}}{{2{root}}}", middle, str(k))

    slips = [("inner",), ("middle",), ("twice",), *((form,) for form in forms)]
    slips += [("inner", "middle"), ("twice", "middle")]
    for form in forms:
        slips += [("inner", form)]
        slips += [("middle", form)] if form != "sign" else []
    wrong = [(slip, under(*slip)) for slip in slips]
    if family == "root-trig":
        wrong = [(tuple("half" if s == "factor" else s for s in slip), t) for slip, t in wrong]
    return function, under(), _times(*parts), wrong


COLUMNS = (r"\(x\)", r"\(f(x)\)", r"\(f'(x)\)", r"\(g(x)\)", r"\(g'(x)\)")
ROWS = (1, 2, 3, 4)
ASKED = "What is \\(h'({})\\)?"


def _signed(value: int) -> str:
    """A factor in a product, in brackets where it is negative."""
    return _bracket(str(value)) if value < 0 else str(value)


def _values(rng: Random) -> dict[str, dict[int, int]]:
    """f and g take the numbers 1 to 4, so either can stand inside the other."""
    slopes = [n for n in range(-6, 7) if n]
    return {
        name: {x: rng.choice(ROWS) for x in ROWS}
        if name in ("f", "g")
        else {x: rng.choice(slopes) for x in ROWS}
        for name in ("f", "f'", "g", "g'")
    }


def _composite(rng: Random, level: str, t: dict) -> tuple | None:
    """h as it prints, a, h'(a), its factors as symbols and as numbers, the inner value read
    first and the (value, slips) of a student's slips. None where the draw would hide one."""
    outer, inner = rng.sample(("f", "g"), 2)
    a = rng.choice(ROWS)
    big, slope = t[outer], t[outer + "'"]  # the outer function and its derivative
    if level == "easy":
        b, d = t[inner][a], t[inner + "'"][a]
        if b == a:
            return None
        wrong = [
            (slope[b], ("inner",)),
            (slope[a] * d, ("atx",)),
            (slope[a] * t[inner][a] + big[a] * d, ("product",)),
            (big[b], ("value",)),
        ]
        h = f"{outer}({inner}(x))"
        symbols = _times(f"{outer}'({inner}({a}))", f"{inner}'({a})")
        numbers = _times(f"{outer}'({b})", f"{inner}'({a})")
        values = _times(str(slope[b]), _signed(d))
        return h, a, slope[b] * d, symbols, numbers, values, wrong
    if level == "medium" and rng.random() < 0.5:  # a power of a function in the table
        n = rng.choice((2, 3))
        v, d = big[a], slope[a]
        if v == 1:
            return None
        wrong = [
            (n * v ** (n - 1), ("inner",)),
            (v ** (n - 1) * d, ("factor",)),
            (n * v**n * d, ("lower",)),
            (n * d ** (n - 1), ("inside",)),
        ]
        h = rf"\left({outer}(x)\right)^{{{n}}}"
        first = mathwrite.term(n, mathwrite.power(rf"\left({outer}({a})\right)", n - 1))
        symbols = _times(first, f"{outer}'({a})")
        numbers = _times(mathwrite.term(n, mathwrite.power(rf"\left({v}\right)", n - 1)))
        values = _times(str(n * v ** (n - 1)), _signed(d))
        return h, a, n * v ** (n - 1) * d, symbols, numbers + rf" \cdot {_signed(d)}", values, wrong
    if level == "medium":  # a function in the table, of a polynomial
        a = rng.choice((1, 2))
        c = rng.choice([n for n in range(-3, 4) if a * a + n in ROWS and a * a + n != a])
        u = a * a + c
        wrong = [
            (slope[u], ("inner",)),
            (slope[a] * 2 * a, ("atx",)),
        ]
        if 2 * a in ROWS:
            wrong.append((slope[2 * a], ("inside",)))
        wrong.append((big[u], ("value",)))
        h = f"{outer}({mathwrite.polynomial({2: 1, 0: c})})"
        symbols = _times(f"{outer}'({u})", rf"2 \cdot {a}")
        values = _times(str(slope[u]), str(2 * a))
        return h, a, slope[u] * 2 * a, symbols, None, values, wrong
    if rng.random() < 0.5:  # three layers: a power of a composite
        n = rng.choice((2, 3))
        b, d = t[inner][a], t[inner + "'"][a]
        v, e = big[b], slope[b]
        if b == a or v == 1:
            return None
        front = n * v ** (n - 1)
        wrong = [
            (front * d, ("middle",)),
            (front * e, ("inner",)),
            (front * slope[a] * d, ("atx",)),
            (v ** (n - 1) * e * d, ("factor",)),
        ]
        h = rf"\left({outer}({inner}(x))\right)^{{{n}}}"
        first = mathwrite.term(n, mathwrite.power(rf"\left({outer}({inner}({a}))\right)", n - 1))
        symbols = _times(first, f"{outer}'({inner}({a}))", f"{inner}'({a})")
        numbers = _times(
            mathwrite.term(n, mathwrite.power(rf"\left({v}\right)", n - 1)),
            f"{outer}'({b})",
            f"{inner}'({a})",
        )
        values = _times(str(front), _signed(e), _signed(d))
        return h, a, front * e * d, symbols, numbers, values, wrong
    a = rng.choice((1, 2))  # three layers: two functions of the table around a polynomial
    c = rng.choice([n for n in range(-3, 4) if a * a + n in ROWS and a * a + n != a])
    u = a * a + c
    w, d = t[inner][u], t[inner + "'"][u]
    wrong = [
        (slope[w] * d, ("inner",)),
        (slope[w] * 2 * a, ("middle",)),
        (slope[t[inner][a]] * t[inner + "'"][a] * 2 * a, ("unmoved",)),
    ]
    h = f"{outer}({inner}({mathwrite.polynomial({2: 1, 0: c})}))"
    symbols = _times(f"{outer}'({inner}({u}))", f"{inner}'({u})", rf"2 \cdot {a}")
    values = _times(str(slope[w]), _signed(d), str(2 * a))
    return h, a, slope[w] * d * 2 * a, symbols, None, values, wrong


def _tabled(rng: Random, level: str) -> Draft:
    while True:  # redrawn here, so that the form keeps its share
        t = _values(rng)
        found = _composite(rng, level, t)
        if found is None:
            continue
        h, a, key, symbols, numbers, values, wrong = found
        mistakes = [(str(value), FEEDBACK[slips[0]], TRAPS.get(slips[0])) for value, slips in wrong]
        if len({value for value, *_ in mistakes} - {str(key)}) >= 2:
            break
    steps = [rf"h'({a}) = {symbols}", *([numbers] if numbers else []), values]
    return Draft(
        stem=[
            paragraph(
                r"The table gives values of two differentiable functions, \(f\) and \(g\), and of "
                "their derivatives."
            ),
            table(COLUMNS, [[str(x), *(str(t[n][x]) for n in t)] for x in ROWS]),
            paragraph(rf"Let \(h(x) = {h}\)."),
            paragraph(ASKED.format(a)),
        ],
        answer=Numeric(key, distract.near(str(key), mistakes)),
        explanation=[
            paragraph(
                "Differentiate from the outside in, then read the table, inner values first."
            ),
            math(steps[0], display=True),
            *(math(f"= {step}", display=True) for step in steps[1:]),
            math(f"= {key}", display=True),
        ],
    )


def _formula(rng: Random, level: str) -> Draft:
    function, key, factors, wrong = _layers(rng) if level == "hard" else _simple(rng, level)
    mistakes = [
        (
            tex,
            " ".join(FEEDBACK[name] for name in slip),
            next((TRAPS[name] for name in slip if name in TRAPS), None),
        )
        for slip, tex in wrong
    ]
    answer = distract.choices(
        key,
        mistakes,
        why="Every layer is here: the outer derivative at the inside, times the inside's own.",
        show=math,
        rng=rng,
    )
    layers = "Three layers give three factors" if level == "hard" else "Two layers give two factors"
    return Draft(
        stem=[math(f"f(x) = {function}"), paragraph(r"Which of these is \(f'(x)\)?")],
        answer=answer,
        explanation=[
            paragraph(f"{layers}, taken from the outside in, each inside kept as it is."),
            math(factors, display=True),
            math(f"f'(x) = {key}", display=True),
        ],
        identity=function,
    )


def _is_derivative(option, slopes) -> bool:
    for x, slope in zip(POINTS, slopes, strict=True):
        try:
            value = option(x=x)
        except mathread.ReadError:  # undefined where f' exists, so not f'
            return False
        if not mathread.close(value, slope):
            return False
    return True


def _judged(q: Printed) -> list[str]:
    """Differentiate the printed function numerically and judge each printed option by it."""
    (definition, _) = formulas(q.stem)
    _, _, function = mathread.read_function(definition)
    slopes = [mathread.derivative(function, x) for x in POINTS]
    found = []
    for identifier, content in q.options:
        (block,) = content
        if _is_derivative(mathread.read_expr(block["tex"]), slopes):
            found.append(identifier)
    return found


def _jet(tex: str, rows: dict[str, dict[int, int]], a: int) -> tuple[int, int]:
    """The value and derivative at ``a`` of a printed composite, carried from the inside out."""
    if tex == "x":
        return a, 1
    if found := re.fullmatch(r"x\^\{2\}(?: ([+-]) (\d+))?", tex):
        return a * a + int(f"{found[1] or '+'}{found[2] or 0}"), 2 * a
    if found := re.fullmatch(r"([fg])\((.*)\)", tex):
        value, slope = _jet(found[2], rows, a)
        return rows[found[1]][value], rows[found[1] + "'"][value] * slope
    if found := re.fullmatch(r"\\left\((.*)\\right\)\^\{([23])\}", tex):
        value, slope = _jet(found[1], rows, a)
        n = int(found[2])
        return value**n, n * value ** (n - 1) * slope
    raise ValueError(f"not a composite this reads: {tex!r}")


def _from_table(q: Printed) -> Fraction:
    (values,) = [block for block in q.stem if block["type"] == "table"]
    if values["columns"] != list(COLUMNS):
        raise ValueError(f"unknown columns: {values['columns']}")
    rows = {name: {} for name in ("f", "f'", "g", "g'")}
    for row in values["rows"]:
        for name, cell in zip(rows, row[1:], strict=True):
            rows[name][int(row[0])] = int(cell)
    definition = re.fullmatch(r"Let \\\(h\(x\) = (.*)\\\)\.", plain_text([q.stem[-2]]))
    asked = re.fullmatch(r"What is \\\(h'\((\d)\)\\\)\?", plain_text([q.stem[-1]]))
    return Fraction(_jet(definition[1], rows, int(asked[1]))[1])


def _solve_formula(q: Printed) -> list[str]:
    if plain_text([q.stem[-1]]) != r"Which of these is \(f'(x)\)?":
        raise ValueError("a question this does not know")
    return _judged(q)


TEMPLATES = [
    Template(
        key,
        1,
        ("easy", "medium", "hard"),
        draw,
        solve,
        est_seconds={"easy": 40, "medium": 65, "hard": 90},
        author=AUTHOR,
    )
    for key, draw, solve in (("t1", _formula, _solve_formula), ("t2", _tabled, _from_table))
]
