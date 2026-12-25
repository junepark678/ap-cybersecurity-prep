r"""Unit 3 chain rule: the derivative of a composite function, as four formulas.

A wrong option is a derivative with a named slip in it. Most questions take two slips and offer
the key, each slip alone and both together, so every feature of the key is in two options. Where
the slips would leave the key the longest option, the fourth is the product rule used on a
composition, which is longer.
"""

from __future__ import annotations

from dataclasses import dataclass
from fractions import Fraction
from random import Random

from apcy.trainer import distract, mathread, mathwrite
from apcy.trainer.template import Draft, Printed, Template, formulas, math, paragraph

SKILL = "bc-u3-chain"
AUTHOR = "sonnet-5.6"  # of the template; a blind solver is another line
TRIG = {"sin": ("cos", 1), "cos": ("sin", -1)}  # the derivative: its function and sign
# Where a solver compares derivatives. Every function drawn here is defined on the whole line.
POINTS = tuple(Fraction(value) for value in ("0.2", "0.7", "1.3", "-0.4", "-1.1"))

FEEDBACK = {
    "inner": "The derivative of the inside was left out.",
    "atx": "The outer derivative was taken at x, not at the inner function.",
    "inside": "The derivative of the inside was put inside the outer function, not multiplied.",
    "factor": "The exponent was lowered but did not come down as a factor.",
    "lower": "The exponent came down as a factor but was not lowered.",
    "sign": "The sign is wrong: the derivative of sine is cosine, of cosine minus sine.",
    "middle": "The derivative of the middle layer was left out.",
    "kept": "The exponent was differentiated in place. An exponential keeps its exponent.",
    "product": "This is the product rule, but one function is inside the other, not times it.",
    "twice": "The derivative of the innermost part was multiplied in twice. It counts once.",
}
TRAPS = {
    "inner": "inner-dropped",
    "atx": "outer-at-x",
    "inside": "inside-not-times",
    "product": "product-not-composite",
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
    top = mathwrite.term(abs(coefficient), factors)
    return ("-" if coefficient < 0 else "") + rf"\frac{{{top}}}{{{below}}}"


@dataclass(frozen=True)
class Inner:
    """g(x): how it prints and how its derivative multiplies what stands after it."""

    tex: str
    slope: int  # the number in front of g'(x)
    factor: str  # the rest of g'(x): "", "x", "x^{2}" or a bracketed sum
    derivative: str  # g'(x) as it prints inside another function


def _inner(coefficients: dict[int, int]) -> Inner:
    tex = mathwrite.polynomial(coefficients)
    slopes = {power - 1: power * value for power, value in coefficients.items() if power}
    printed = mathwrite.polynomial(slopes)
    if len(slopes) == 1:
        ((power, value),) = slopes.items()
        return Inner(tex, value, mathwrite.power("x", power) if power else "", printed)
    return Inner(tex, 1, _bracket(printed), printed)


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
    return mathwrite.term(coefficient, factor + mathwrite.power("x", exponent))


def _product(family: str, n: int, inner: Inner) -> str:
    """F(x) g(x) differentiated by the product rule, in place of F(g(x))."""
    slope, factor, whole = inner.slope, inner.factor, _bracket(inner.tex)
    if family == "power":
        first = mathwrite.term(n, mathwrite.power("x", n - 1) + whole)
        second = _times_power(slope, factor, n)
    else:
        name = TRIG.get(family)
        value = _trig(family, "x") if name else "e^{x}"
        other, sign = (_trig(name[0], "x"), name[1]) if name else ("e^{x}", 1)
        first = mathwrite.term(sign, whole + other)
        second = mathwrite.term(slope, factor + value)
    return f"{first} - {second[1:]}" if second.startswith("-") else f"{first} + {second}"


def _outer(family: str, n: int, inner: str) -> str:
    if family == "power":
        return _raised(inner, n)
    if family in TRIG:
        return _trig(family, inner)
    if family == "exp":
        return f"e^{{{inner}}}"
    return rf"\ln{_bracket(inner)}" if family == "ln" else rf"\sqrt{{{inner}}}"


def _simple(rng: Random, level: str) -> tuple[str, dict[frozenset, str], list[tuple], str]:
    """One function of one inside: the function, its derivative under any slips, the pairs of
    slips to offer, and the inside."""
    if level == "easy":
        family = rng.choice(("power", "power", "sin", "cos", "exp"))
        slope = rng.randint(2, 6)
        constant = rng.choice((-7, -5, -3, -2, -1, 1, 2, 3, 5, 7))
        inner = _inner({1: slope, 0: constant})
    else:
        family = rng.choice(("power", "sin", "cos", "exp", "ln", "sqrt"))
        if family in ("ln", "sqrt"):
            # Positive everywhere.
            inner = _inner({2: 1, 0: rng.randint(1, 12)})
        else:
            power = rng.choice((2, 3))
            coefficients = {power: rng.choice((1, 1, 2, 3))}
            if rng.random() < 0.6:
                coefficients[rng.choice((0, 1)) if power == 2 else 0] = rng.choice(
                    (-5, -3, -1, 1, 2, 4, 5)
                )
            inner = _inner(coefficients)
    n = rng.randint(3, 6)
    forms = {"power": ("factor", "lower"), "sin": ("sign",), "cos": ("sign",), "sqrt": ("factor",)}
    # Taken at x alone, ln u and the root print as 2x/x and x over the root of x, which nobody
    # writes. So there x comes in only with the inside's derivative left out.
    bare = family in ("ln", "sqrt")
    pairs = ["inside"] if bare else [("inner", "atx")]
    if level != "easy" and not bare:
        pairs.append("inside")
    for form in forms.get(family, ()):
        pairs += [("inner", form)] if bare else [("inner", form), ("atx", form)]
    pair = rng.choice(pairs)

    def under(*slip: str) -> str:
        return _derivative(family, n, inner, frozenset(slip))

    if pair == "inside":
        third = ("inner", under("inner", "atx"), "atx") if bare else ("atx", under("atx"))
        offered = [("inner", under("inner")), ("inside", under("inside")), third]
    elif pair == ("inner", "atx"):
        offered = [(name, under(name)) for name in pair]
        offered.append(("product", _product(family, n, inner)))
    else:
        first, second = pair
        offered = [
            (first, under(first)),
            (second, under(second)),
            (first, under(first, second), second),
        ]
    return _outer(family, n, inner.tex), under(), offered, inner.tex


def _count(slip: tuple[str, ...]) -> int:
    """How many times the innermost derivative is multiplied in."""
    return 0 if "inner" in slip else 2 if "twice" in slip else 1


def _layers(rng: Random):
    """Hard: three layers, so three factors."""
    family = rng.choice(("sin^n", "cos^n", "exp-trig", "ln^n", "shifted^n", "root-trig"))
    n, k = rng.randint(3, 5), rng.randint(2, 6)
    trig = rng.choice(("sin", "cos"))
    mid_name, mid_sign = TRIG[trig]
    argument = mathwrite.linear(k, 0)
    wave = _trig(trig, argument)
    turned = _trig(mid_name, argument)

    if family in ("sin^n", "cos^n"):
        trig = family[:3]
        mid_name, mid_sign = TRIG[trig]
        function = _trig(trig, argument, n)

        def under(*slip: str) -> str:
            coefficient = (1 if "factor" in slip else n) * k ** _count(slip)
            factors = _trig(trig, argument, n - 1)
            if "middle" not in slip:
                coefficient *= mid_sign
                factors += _trig(mid_name, argument)
            return mathwrite.term(coefficient, factors)

        forms, where = ("factor",), argument
    elif family == "exp-trig":
        function = f"e^{{{wave}}}"

        def under(*slip: str) -> str:
            power = mathwrite.term(mid_sign, turned) if "kept" in slip else wave
            coefficient = k ** _count(slip)
            factors = f"e^{{{power}}}"
            if "middle" not in slip:
                coefficient *= mid_sign
                factors = turned + factors
            return mathwrite.term(coefficient, factors)

        forms, where = ("kept",), argument
    elif family == "ln^n":
        b = rng.randint(1, 12)
        where = mathwrite.polynomial({2: 1, 0: b})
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
    elif family == "shifted^n":
        b = rng.randint(2, 7)
        base = f"{b} + {wave}"
        function = _raised(base, n)

        def under(*slip: str) -> str:
            coefficient = (1 if "factor" in slip else n) * k ** _count(slip)
            factors = _raised(base, n - 1)
            if "middle" not in slip:
                # After the bracket: a function before one reads as taking it for its argument.
                coefficient *= mid_sign
                factors += turned
            return mathwrite.term(coefficient, factors)

        forms, where = ("factor",), argument
    else:
        b = rng.randint(2, 9)
        inside = f"{b} + {wave}"
        root = rf"\sqrt{{{inside}}}"
        function = root

        def under(*slip: str) -> str:
            coefficient = k ** _count(slip)
            factors = ""
            if "middle" not in slip:
                coefficient *= mid_sign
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

        forms, where = ("factor",), argument

    # With the innermost derivative twice the key's number is not the largest, and the longest
    # option is no guide.
    first, second = rng.choice(
        [
            ("inner", "middle"),
            ("twice", "middle"),
            ("twice", "middle"),
            ("twice", forms[0]),
            ("inner", forms[0]),
            ("middle", forms[0]),
        ]
    )
    offered = [
        (first, under(first)),
        (second, under(second)),
        (first, under(first, second), second),
    ]
    return function, under(), offered, where


def draw(rng: Random, level: str) -> Draft:
    function, key, offered, where = _layers(rng) if level == "hard" else _simple(rng, level)
    mistakes = [
        (tex, " ".join(FEEDBACK[name] for name in (first, *rest)), TRAPS.get(first))
        for first, tex, *rest in offered
    ]
    answer = distract.choices(
        key,
        mistakes,
        why="Every layer is here: the outer derivative at the inside, times the inside's own.",
        show=math,
    )
    layers = "three layers, so three factors" if level == "hard" else "an outer and an inner part"
    return Draft(
        stem=[math(f"f(x) = {function}"), paragraph(r"Which of these is \(f'(x)\)?")],
        answer=answer,
        explanation=[
            paragraph(
                f"The function has {layers}. Differentiate from the outside in, keeping each "
                r"inside as it is, and multiply. The innermost part is \(" + where + r"\)."
            ),
            math(f"f'(x) = {key}", display=True),
        ],
        identity=function,
    )


def solve(q: Printed) -> list[str]:
    """Differentiate the printed function numerically and judge each printed option by it."""
    (definition, _) = formulas(q.stem)
    _, _, function = mathread.read_function(definition)
    slopes = [mathread.derivative(function, x) for x in POINTS]
    found = []
    for identifier, content in q.options:
        (block,) = content
        option = mathread.read_expr(block["tex"])
        values = (option(x=x) for x in POINTS)
        if all(mathread.close(value, slope) for value, slope in zip(values, slopes)):
            found.append(identifier)
    return found


TEMPLATES = [
    Template(
        "t1",
        1,
        ("easy", "medium", "hard"),
        draw,
        solve,
        est_seconds=60,
        author=AUTHOR,
    )
]
