r"""Variants for Calculus BC, ``bc-u3-rule-selection``: which rule comes first, and rules combined.

``t1`` shows a formula and asks which rule is applied first, and why. The answer is the last step
in computing the formula: easy formulas nest one thing at most, medium ones nest a second rule,
hard ones three. Half the formulas use named functions and half unnamed ``f`` and ``g``.
``t2`` needs
two rules together: a value from a table, typed, or the expression for h'(x) with unnamed ``f``
and ``g``. ``chain`` alone is ``bc-u3-chain`` and ``product and quotient`` alone are
``bc-u2-product-quotient``, so every ``t2`` question joins two of them or adds a sum.

The solvers read only the print. ``t1`` parses the formula and looks at its outermost operation,
with unnamed functions read as opaque ones. ``t2`` differentiates numerically: a table is turned
into the polynomials that pass through its values with its slopes, and an expression in f and g is
tried with two fixed functions at three points.
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from fractions import Fraction
from functools import partial
from random import Random

import mpmath

from apcy.trainer import distract, mathread, mathwrite
from apcy.trainer.template import (
    Choices,
    Draft,
    Option,
    Printed,
    Reject,
    Template,
    math,
    paragraph,
    plain_text,
    table,
)
from apcy.trainer.templates.bc._shared import bracket, tidy, typed, work

SKILL = "bc-u3-rule-selection"
AUTHOR = "sonnet-5.6"

# -- formulas as trees ---------------------------------------------------------

# ("x",)            the variable
# ("pow", n)        x^n
# ("fn", name)      a basic function of x: sin, cos, exp, ln, sqrt, f, g
# ("of", name, u)   one of those applied to a tree u that is not x
# ("up", u, n)      a tree u that is not x, to the power n
# ("mul", a, b), ("div", a, b), ("add", a, b), ("sub", a, b)
# ("num", c)        a whole number, inside sums only


def X():
    return ("x",)


def P(n):
    return ("pow", n)


def F(name):
    return ("fn", name)


def Of(name, inner):
    return ("fn", name) if inner == ("x",) else ("of", name, inner)


def Up(inner, n):
    return ("pow", n) if inner == ("x",) else ("up", inner, n)


def Mul(a, b):
    return ("mul", a, b)


def Div(a, b):
    return ("div", a, b)


def Add(a, b):
    return ("add", a, b)


def Sub(a, b):
    return ("sub", a, b)


def Num(c):
    return ("num", c)


def Lin(k):
    """kx."""
    return ("lin", k)


ROOTED = ("sin", "cos", "ln", "f", "g")


def _named(name: str, argument: str) -> str:
    if name == "exp":
        return f"e^{{{argument}}}"
    if name == "sqrt":
        return rf"\sqrt{{{argument}}}"
    head = name if name in ("f", "g") else rf"\{name}"
    return head + bracket(argument)


def show(node) -> str:
    """The formula as it prints."""
    kind = node[0]
    if kind == "x":
        return "x"
    if kind == "num":
        return str(node[1])
    if kind == "lin":
        return mathwrite.term(node[1], "x")
    if kind == "pow":
        return mathwrite.power("x", node[1])
    if kind == "fn":
        return _named(node[1], "x")
    if kind == "of":
        return _named(node[1], show(node[2]))
    if kind == "up":
        inner, n = node[1], node[2]
        if inner[0] in ("fn", "of") and inner[1] in ("sin", "cos", "ln"):
            argument = "x" if inner[0] == "fn" else show(inner[2])
            return rf"\{inner[1]}^{{{n}}}{bracket(argument)}"
        return mathwrite.power(bracket(show(inner)), n)
    if kind == "mul":
        left, right = (_grouped(part) for part in node[1:])
        # A bracket after a named function would read as its argument, so it goes first.
        if node[1][0] in ("fn", "of") and right.startswith((r"\left(", r"f\left(", r"g\left(")):
            left, right = right, left
        return left + right
    if kind == "div":
        return rf"\frac{{{show(node[1])}}}{{{show(node[2])}}}"
    joiner = " + " if kind == "add" else " - "
    right = show(node[2])
    if right.startswith("-"):
        raise Reject("two signs")
    return show(node[1]) + joiner + right


def _grouped(node) -> str:
    text = show(node)
    return bracket(text) if node[0] in ("add", "sub") else text


RULE = {
    "mul": "product",
    "div": "quotient",
    "add": "sum",
    "sub": "sum",
    "of": "chain",
    "up": "chain",
}
NAMES = {
    "product": "Product rule",
    "quotient": "Quotient rule",
    "chain": "Chain rule",
    "sum": "Sum or difference rule",
}
OPTIONS = {
    "product": r"Product rule: the last step multiplies two expressions in \(x\).",
    "quotient": r"Quotient rule: the last step divides one expression in \(x\) by another.",
    "chain": r"Chain rule: the last step applies an outer function to a whole expression.",
    "sum": r"Sum or difference rule: the last step adds or subtracts two expressions.",
}
FIRST = "Which rule is applied first, and why?"
INTRO_NAMED = r"Differentiate \(f\) as it is written, without rewriting it first."
INTRO_ABSTRACT = (
    r"The functions \(f\) and \(g\) are differentiable and positive. Differentiate \(h\) as it "
    "is written, without rewriting it first."
)
SHEET_TRAPS = {"inside": "inner-rule-first", "shape": "composite-or-product"}


def children(node) -> list:
    if node[0] in ("mul", "div", "add", "sub"):
        return [node[1], node[2]]
    if node[0] == "of":
        return [node[2]]
    if node[0] == "up":
        return [node[1]]
    return []


def inner_nodes(node) -> list:
    """Every operation below the root, outermost first."""
    found = []
    queue = children(node)
    while queue:
        part = queue.pop(0)
        if part[0] in RULE:
            found.append(part)
        queue.extend(children(part))
    return found


def step(node) -> str:
    """What the last step of computing a node does, in words."""
    kind = node[0]
    if kind == "mul":
        return rf"multiplies \({show(node[1])}\) by \({show(node[2])}\)"
    if kind == "div":
        return rf"divides \({show(node[1])}\) by \({show(node[2])}\)"
    if kind == "add":
        return rf"adds \({show(node[1])}\) and \({show(node[2])}\)"
    if kind == "sub":
        return rf"subtracts \({show(node[2])}\) from \({show(node[1])}\)"
    if kind == "up":
        return rf"raises \({show(node[1])}\) to the power {node[2]}"
    name, inner = node[1], show(node[2])
    words = {
        "sin": "takes the sine of",
        "cos": "takes the cosine of",
        "ln": "takes the natural logarithm of",
        "sqrt": "takes the square root of",
    }
    if name == "exp":
        return rf"raises \(e\) to the power \({inner}\)"
    if name in ("f", "g"):
        return rf"applies \({name}\) to \({inner}\)"
    return rf"{words[name]} \({inner}\)"


def _question(tree, head: str, intro: str) -> Draft:
    rule = RULE[tree[0]]
    below = inner_nodes(tree)
    used = {RULE[part[0]]: part for part in reversed(below)}
    formula = tidy(f"{head} = {show(tree)}")
    last = f"The last step {step(tree)}."
    options = []
    for name, text in OPTIONS.items():
        if name == rule:
            options.append(Option(paragraph(text), f"{last} So this rule goes first.", True))
        elif name in used:
            options.append(
                Option(
                    paragraph(text),
                    f"The {NAMES[name].lower()} is needed further in, for the part that "
                    f"{step(used[name])}. {last}",
                    False,
                    "inner-rule-first",
                )
            )
        else:
            mixed_up = {name, rule} == {"product", "chain"}
            options.append(
                Option(
                    paragraph(text),
                    f"Nothing here is put together that way at the end. {last}",
                    False,
                    "composite-or-product" if mixed_up else None,
                )
            )
    # A part met twice, such as the same cosine above and below, is named once.
    later = list(
        dict.fromkeys(
            f"the {NAMES[RULE[part[0]]].lower()} for the part that {step(part)}" for part in below
        )
    )
    explanation = [
        paragraph(
            "Ask what you would do last to work out a value of the formula. "
            f"Here the last step {step(tree)}, so the {NAMES[rule].lower()} comes first."
        )
    ]
    if later:
        explanation.append(paragraph("Inside it you then need " + "; then ".join(later) + "."))
    return Draft(
        stem=[paragraph(intro), math(formula, display=True), paragraph(FIRST)],
        answer=Choices(tuple(options)),
        explanation=explanation,
        identity=formula,
    )


# Pools of parts. Inner expressions are short, so a formula fits one line of a phone.


def _power(rng: Random, low: int = 2, high: int = 5):
    return P(rng.randint(low, high))


def _basic(rng: Random, names=("sin", "cos", "exp", "ln", "sqrt")):
    return F(rng.choice(names))


def _linear_inside(rng: Random):
    return rng.choice(
        (Lin(rng.randint(2, 7)), _power(rng, 2, 4), Add(P(2), Num(rng.randint(1, 9))))
    )


def _outer(rng: Random, inner, names=("sin", "cos", "exp", "ln", "sqrt")):
    """A chain: an outer function or power applied to a tree."""
    # A power of a power, a root of a power and e to a logarithm are not met as printed.
    bare = inner[0] in ("pow", "lin")
    if inner[0] == "pow":
        names = tuple(n for n in names if n not in ("sqrt", "ln"))
    if "ln" in show(inner):
        names = tuple(n for n in names if n != "exp")
    if not names:
        raise Reject("nothing fits outside")
    if not bare and rng.random() < 0.3:
        return Up(inner, rng.randint(3, 6))
    name = rng.choice(names)
    return Of(name, inner)


def _small_chain(rng: Random, names=("sin", "cos", "exp", "ln", "sqrt")):
    return _outer(rng, _linear_inside(rng), names)


def _plain(rng: Random):
    """A factor or term that needs no rule of its own."""
    return rng.choice((_power(rng), _basic(rng, ("sin", "cos", "exp", "ln"))))


def _pair(rng: Random):
    a, b = _plain(rng), _plain(rng)
    if a == b or a[0] == b[0] == "pow":
        raise Reject("alike")
    if a[0] == "fn" and b[0] == "pow":
        a, b = b, a
    return a, b


def _named_easy(rng: Random, rule: str):
    if rule == "chain":
        return _outer(rng, rng.choice((_linear_inside(rng), _basic(rng, ("sin", "cos", "ln")))))
    a, b = _pair(rng)
    if rule == "product":
        return Mul(a, b)
    if rule == "quotient":
        if b[0] == "fn" and b[1] == "ln":
            raise Reject("zero bottom")
        bottom = rng.choice((b, Add(P(2), Num(rng.randint(1, 9)))))
        return Div(a, bottom)
    return (Add if rng.random() < 0.6 else Sub)(a, b)


def _named_medium(rng: Random, rule: str):
    a, b = _pair(rng)
    if rule == "chain":
        inside = rng.choice((Mul(a, b), Div(a, Add(P(2), Num(rng.randint(1, 9)))), Add(P(2), b)))
        return _outer(rng, inside)
    if rule == "product":
        return Mul(rng.choice((a, b)), _small_chain(rng))
    if rule == "quotient":
        if rng.random() < 0.5:
            top, bottom = (
                _small_chain(rng),
                rng.choice((_power(rng), Add(P(2), Num(rng.randint(1, 9))))),
            )
        else:
            top, bottom = Mul(a, b), Add(P(2), Num(rng.randint(1, 9)))
        return Div(top, bottom)
    return (Add if rng.random() < 0.6 else Sub)(Mul(a, b), _small_chain(rng))


def _named_hard(rng: Random, rule: str):
    a, b = _pair(rng)
    k = rng.randint(2, 7)
    chained = Of(rng.choice(("sin", "cos")), Lin(k))
    if rule == "chain":
        inside = rng.choice(
            (
                Add(Mul(a, chained), b),
                Div(chained, Add(P(2), Num(rng.randint(1, 9)))),
                Mul(a, _small_chain(rng, ("sin", "cos", "exp"))),
                Add(P(2), Of("sin", Lin(k))),
                Div(Mul(a, b), Add(F("exp"), Num(rng.randint(1, 9)))),
            )
        )
        return _outer(rng, inside, ("sin", "cos", "ln", "sqrt", "exp"))
    if rule == "product":
        first = rng.choice((a, Up(Add(P(2), Num(rng.randint(1, 9))), rng.randint(3, 5))))
        second = rng.choice(
            (
                _outer(rng, Mul(X(), chained), ("sin", "exp", "sqrt")),
                _outer(rng, Div(X(), Add(P(2), Num(rng.randint(1, 9)))), ("sin", "cos", "exp")),
                Of(rng.choice(("sin", "exp", "sqrt")), Add(P(2), chained)),
            )
        )
        return Mul(first, second)
    if rule == "quotient":
        top = rng.choice((Mul(a, chained), Of(rng.choice(("sin", "exp", "sqrt")), Mul(a, b))))
        bottom = rng.choice((Add(chained, Num(rng.randint(2, 9))), Add(F("exp"), P(2))))
        return Div(top, bottom)
    first = rng.choice((Div(chained, P(rng.randint(1, 3))), Mul(a, Of("sin", P(2)))))
    second = rng.choice((_outer(rng, Mul(a, b)), Mul(b, chained), Div(F("ln"), Add(P(2), Num(k)))))
    if first[0] == "div" and first[2] == ("pow", 1):
        first = Div(first[1], X())
    return (Add if rng.random() < 0.6 else Sub)(first, second)


def _abstract_easy(rng: Random, rule: str):
    f, g = F("f"), F("g")
    n = rng.randint(2, 6)
    if rule == "chain":
        return rng.choice(
            (
                Of("f", P(n)),
                Of("f", Lin(n)),
                Up(f, n),
                Of("sqrt", f),
                Of("exp", g),
                Of("ln", f),
                Of("g", F("ln")),
            )
        )
    if rule == "product":
        return rng.choice(
            (Mul(P(n), f), Mul(f, g), Mul(F("exp"), g), Mul(F("sin"), f), Mul(F("ln"), g))
        )
    if rule == "quotient":
        return rng.choice(
            (Div(f, g), Div(f, P(n)), Div(P(n), g), Div(F("sin"), f), Div(g, F("exp")))
        )
    return rng.choice((Add(f, P(n)), Sub(f, g), Add(F("sin"), g), Sub(P(n), f), Add(g, F("exp"))))


def _abstract_medium(rng: Random, rule: str):
    f, g = F("f"), F("g")
    n, k = rng.randint(2, 5), rng.randint(2, 7)
    if rule == "chain":
        return rng.choice(
            (
                Of("f", Mul(X(), g)),
                Up(Mul(f, g), n),
                Of("sqrt", Mul(P(n), f)),
                Of("exp", Div(f, X())),
                Of("g", Add(P(n), f)),
                Of("ln", Div(f, g)),
            )
        )
    if rule == "product":
        return rng.choice(
            (
                Mul(P(n), Of("f", Lin(k))),
                Mul(Of("f", P(n)), g),
                Mul(Up(f, n), g),
                Mul(F("exp"), Of("g", P(n))),
            )
        )
    if rule == "quotient":
        return rng.choice(
            (
                Div(Of("f", P(n)), g),
                Div(Of("f", Lin(k)), Add(P(2), Num(n))),
                Div(Mul(X(), f), Of("g", Lin(k))),
                Div(Up(g, n), Add(f, P(2))),
            )
        )
    return rng.choice(
        (
            Add(Mul(X(), f), Of("g", Lin(k))),
            Sub(Div(f, X()), Of("g", P(n))),
            Add(Up(f, n), Mul(F("sin"), g)),
        )
    )


def _abstract_hard(rng: Random, rule: str):
    f, g = F("f"), F("g")
    n, k = rng.randint(2, 5), rng.randint(2, 7)
    if rule == "chain":
        return rng.choice(
            (
                Of("f", Mul(P(n), Of("g", Lin(k)))),
                Up(Div(f, Of("g", P(n))), k),
                Of("sqrt", Add(X(), Of("f", Mul(X(), g)))),
                Of("exp", Mul(Of("f", Lin(k)), g)),
                Of("g", Div(P(n), Add(f, Num(k)))),
                Up(Add(Mul(X(), f), Of("g", P(n))), k),
            )
        )
    if rule == "product":
        return rng.choice(
            (
                Mul(P(n), Of("f", Mul(X(), g))),
                Mul(g, Up(Add(Of("f", P(2)), X()), n)),
                Mul(Up(f, n), Of("g", Add(P(2), Num(k)))),
                Mul(F("sin"), Of("f", Div(g, X()))),
            )
        )
    if rule == "quotient":
        return rng.choice(
            (
                Div(Mul(X(), Of("f", P(n))), Add(Of("g", Lin(k)), Num(1))),
                Div(Of("f", Mul(X(), g)), P(n)),
                Div(Up(Mul(f, g), n), Add(P(2), Num(k))),
                Div(Of("sqrt", Mul(P(n), f)), Of("g", Lin(k))),
            )
        )
    return rng.choice(
        (
            Add(Mul(X(), Of("f", Of("g", P(n)))), Div(g, X())),
            Sub(Div(f, g), Mul(P(n), Of("f", P(2)))),
            Add(Of("sqrt", Mul(X(), g)), Mul(f, Of("g", Lin(k)))),
        )
    )


RULES = ("product", "quotient", "chain", "sum")
NAMED = {"easy": _named_easy, "medium": _named_medium, "hard": _named_hard}
ABSTRACT = {"easy": _abstract_easy, "medium": _abstract_medium, "hard": _abstract_hard}


def _named_form(level: str, rng: Random) -> Draft:
    rule = rng.choice(RULES)
    for _ in range(100):
        try:
            tree = NAMED[level](rng, rule)
            draft = _question(tree, "f(x)", INTRO_NAMED)
            _check_print(draft)
            return draft
        except Reject:
            continue
    raise Reject("no formula")


def _abstract_form(level: str, rng: Random) -> Draft:
    rule = rng.choice(RULES)
    for _ in range(100):
        try:
            tree = ABSTRACT[level](rng, rule)
            return _question(tree, "h(x)", INTRO_ABSTRACT)
        except Reject:
            continue
    raise Reject("no formula")


def _check_print(draft: Draft) -> None:
    """A formula that the reader cannot read is not printed."""
    try:
        mathread.read_expr(draft.stem[1]["tex"].split(" = ", 1)[1])
    except mathread.ReadError:
        raise Reject("unclear print") from None


def _first_rule(rng: Random, level: str) -> Draft:
    families = (partial(_named_form, level), partial(_abstract_form, level))
    return rng.choice(families)(rng)


# -- t2: two rules together ----------------------------------------------------

# A second kind of tree for the value questions: ("num", c), ("x",), ("pow", n), ("lin", k),
# ("of", "f" or "g", u), ("up", u, n), ("mul", a, b), ("div", a, b), ("add", a, b), ("sub", a, b).
# "of" covers f(x) here too.


def Fun(name, inner=("x",)):
    return ("of", name, inner)


@dataclass(frozen=True)
class Slip:
    """One mistake: which rule it breaks. ``inner`` drops the inner derivative, ``at-x`` takes the
    outer derivative at x, ``derivs`` multiplies or divides derivatives, ``order`` swaps the two
    terms of the quotient rule, ``square`` forgets to square the bottom, ``lower`` keeps a power
    and ``first`` keeps one term of the product rule."""

    name: str = ""


def jet(node, x, values, slip: str) -> tuple:
    """(value, derivative) at x, the derivative as a student with that slip would get it."""
    kind = node[0]
    if kind == "num":
        return Fraction(node[1]), Fraction(0)
    if kind == "x":
        return Fraction(x), Fraction(1)
    if kind == "pow":
        n = node[1]
        return Fraction(x) ** n, n * Fraction(x) ** (n - 1)
    if kind == "lin":
        return Fraction(node[1]) * x, Fraction(node[1])
    if kind == "of":
        name, inner = node[1], node[2]
        u, du = jet(inner, x, values, slip)
        u = _row(u)
        at = x if slip == "at-x" else u
        slope = Fraction(values[name + "'"][_row(at)])
        if slip == "inner":
            du = Fraction(1)
        return Fraction(values[name][u]), slope * du
    if kind == "up":
        inner, n = node[1], node[2]
        u, du = jet(inner, x, values, slip)
        lowered = n - 1 if slip != "lower" else n
        if slip == "inner":
            du = Fraction(1)
        if slip == "into":
            return u**n, n * du ** (n - 1)
        return u**n, n * u**lowered * du
    a, da = jet(node[1], x, values, slip)
    b, db = jet(node[2], x, values, slip)
    if kind == "add":
        return a + b, da + db
    if kind == "sub":
        return a - b, da - db
    if kind == "mul":
        if slip == "derivs":
            return a * b, da * db
        if slip == "first":
            return a * b, da * b
        return a * b, da * b + a * db
    if b == 0:
        raise Reject("divided by 0")
    top = da * b - a * db
    if slip == "derivs":
        if db == 0:
            raise Reject("divided by 0")
        return a / b, da / db
    if slip == "order":
        top = -top
    return a / b, top / (b if slip == "square" else b * b)


def _row(value) -> int:
    value = Fraction(value)
    if value.denominator != 1 or not 1 <= value <= 4:
        raise Reject("outside the table")
    return int(value)


def text_of(node, deriv: str = "") -> str:
    """The same trees as they print."""
    kind = node[0]
    if kind == "num":
        return str(node[1])
    if kind == "x":
        return "x"
    if kind == "pow":
        return mathwrite.power("x", node[1])
    if kind == "lin":
        return mathwrite.term(node[1], "x")
    if kind == "of":
        return node[1] + bracket(text_of(node[2]))
    if kind == "up":
        return mathwrite.power(bracket(text_of(node[1])), node[2])
    if kind == "mul":
        left, right = node[1], node[2]
        parts = [
            bracket(text_of(p)) if p[0] in ("add", "sub") else text_of(p) for p in (left, right)
        ]
        return "".join(parts)
    if kind == "div":
        return rf"\frac{{{text_of(node[1])}}}{{{text_of(node[2])}}}"
    return text_of(node[1]) + (" + " if kind == "add" else " - ") + text_of(node[2])


SLIP_WORDS = {
    "inner": (
        "The derivative of the inside is missing where a function is applied to another "
        "expression.",
        "skipped-second-rule",
    ),
    "at-x": (
        r"A derivative of \(f\) or \(g\) was read at \(x\), not at what goes into the function.",
        "rule-shape",
    ),
    "derivs": (
        "The derivatives were multiplied or divided directly. Use the product or quotient rule.",
        "rule-shape",
    ),
    "order": ("The two terms on top of the quotient rule are in the wrong order.", "rule-shape"),
    "square": ("The bottom of the quotient rule has to be squared.", "rule-shape"),
    "first": ("The product rule has two terms, and the second was left out.", "rule-shape"),
    "lower": ("The power was brought down but not lowered by 1.", None),
    "into": (
        "The derivative of the inside went inside the outer power. It multiplies instead.",
        "inner-rule-first",
    ),
}

TABLE_INTRO = (
    r"The table gives values of two differentiable functions, \(f\) and \(g\), and of their "
    "derivatives."
)
SYMBOL_INTRO = r"The functions \(f\) and \(g\) are differentiable and positive."

COLUMNS = (r"\(x\)", r"\(f(x)\)", r"\(f'(x)\)", r"\(g(x)\)", r"\(g'(x)\)")
ROWS = (1, 2, 3, 4)


def _values(rng: Random) -> dict:
    slopes = [n for n in range(-5, 6) if n]
    return {
        name: {x: rng.choice(ROWS) for x in ROWS}
        if name in ("f", "g")
        else {x: rng.choice(slopes) for x in ROWS}
        for name in ("f", "f'", "g", "g'")
    }


def _value_shape(rng: Random, level: str) -> tuple:
    """(h as a tree, the point, the steps of working that the explanation names)."""
    u, v = rng.sample(("f", "g"), 2)
    a = rng.choice((1, 2))
    k = rng.choice((2, 2, 3, 4) if a == 1 else (2,))
    lin = ("lin", k)
    if level == "easy":
        first = Fun(u, lin)
        second = rng.choice((("pow", 2), ("pow", 3), Fun(v)))
        join = rng.choice(("add", "sub"))
        pair = (first, second) if rng.random() < 0.5 else (second, first)
        return (
            (join, *pair),
            a,
            "Differentiate term by term; the composite term needs the chain rule.",
        )
    if level == "medium":
        kind = rng.choice(("fg", "xf", "f/x", "f/g", "xf2"))
        if kind == "fg":
            return (
                ("mul", Fun(v), Fun(u, lin)),
                a,
                "This is a product; one factor needs the chain rule.",
            )
        if kind == "xf":
            front = rng.choice((("x",), ("pow", 2)))
            return (
                ("mul", front, Fun(u, lin)),
                a,
                "This is a product; one factor needs the chain rule.",
            )
        if kind == "f/x":
            bottom = rng.choice((("x",), ("pow", 2)))
            return (
                ("div", Fun(u, lin), bottom),
                a,
                "This is a quotient; the top needs the chain rule.",
            )
        if kind == "f/g":
            return (
                ("div", Fun(u, lin), Fun(v)),
                a,
                "This is a quotient; the top needs the chain rule.",
            )
        a = rng.choice((1, 2))
        return (
            ("mul", ("x",), Fun(u, ("pow", 2))),
            a,
            "This is a product; one factor needs the chain rule.",
        )
    kind = rng.choice(("(xf)^n", "(fg)^n", "(f/x)^n", "f(xg)", "f(x+g)"))
    a = rng.choice((1, 2))
    n = rng.choice((2, 3))
    if kind == "(xf)^n":
        return (
            ("up", ("mul", ("x",), Fun(u)), n),
            a,
            "The outer power comes first, then the product rule.",
        )
    if kind == "(fg)^n":
        return (
            ("up", ("mul", Fun(u), Fun(v)), n),
            a,
            "The outer power comes first, then the product rule.",
        )
    if kind == "(f/x)^n":
        return (
            ("up", ("div", Fun(u), ("x",)), 2),
            a,
            "The outer power comes first, then the quotient rule.",
        )
    if kind == "f(xg)":
        return (
            Fun(u, ("mul", ("x",), Fun(v))),
            a,
            "The outer function comes first, then the product rule.",
        )
    return (
        Fun(u, ("add", ("x",), Fun(v))),
        a,
        "The outer function comes first, then the sum inside it.",
    )


def _table_form(level: str, rng: Random) -> Draft:
    for _ in range(400):
        values = _values(rng)
        try:
            tree, a, words = _value_shape(rng, level)
            value, key = jet(tree, a, values, "")
        except Reject:
            continue
        if key == 0 or abs(key.numerator) > 300 or key.denominator > 100:
            continue
        # A typed answer is not a number that the question prints.
        if key in {*ROWS, a, *(n for row in values.values() for n in row.values())}:
            continue
        mistakes = []
        for slip, (feedback, trap) in SLIP_WORDS.items():
            try:
                _, wrong = jet(tree, a, values, slip)
            except Reject:
                continue
            if wrong != key:
                mistakes.append((wrong, feedback, trap))
        mistakes.append((value, r"This is the value of \(h\), not of its derivative.", None))
        mistakes = [row for row in mistakes if row[0].denominator <= 100]
        if len({row[0] for row in mistakes} - {key}) < 3:
            continue
        h = text_of(tree)
        slope = derivative_text(tree)
        if tree[0] == "mul" and tree[1] == ("pow", 2) and h.endswith(r"\left(3x\right)"):
            continue  # the sheet's worked example
        rows = [[str(x), *(str(values[n][x]) for n in values)] for x in ROWS]
        return typed(
            [
                paragraph(TABLE_INTRO),
                table(COLUMNS, rows),
                paragraph(rf"Let \(h(x) = {h}\)."),
                paragraph(rf"What is \(h'({a})\)?"),
            ],
            key,
            mistakes,
            [
                paragraph(words),
                math(f"h'(x) = {slope}", display=True),
                math(f"h'({a}) = {_with_numbers(slope, a, values)}", display=True),
                math(rf"h'({a}) = {mathwrite.number(key)}", display=True),
            ],
            identity=f"table {h} {a} {values}",
        )
    raise Reject("no table")


# Symbolic expressions: a sum of terms (coefficient, factors). A factor is printed text.


def _term_text(coefficient: int, factors: tuple) -> str:
    powers, others = 0, []
    for factor in factors:
        found = re.fullmatch(r"x(?:\^\{(\d+)\})?", factor)
        if found:
            powers += int(found[1] or 1)
        else:
            others.append(factor)
    front = mathwrite.power("x", powers) if powers else ""
    return mathwrite.term(coefficient, front + "".join(others))


def _sum_text(terms: list) -> str:
    ordered = sorted(terms, key=lambda t: t[0] < 0)
    text = ""
    for coefficient, factors in ordered:
        part = _term_text(coefficient, factors)
        if not text:
            text = part
        elif part.startswith("-"):
            text += f" - {part[1:]}"
        else:
            text += f" + {part}"
    return text or "0"


def _as_factor(terms: list) -> tuple:
    """A sum of terms as one (coefficient, factors) entry."""
    if len(terms) == 1:
        return terms[0]
    return 1, (bracket(_sum_text(terms)),)


def _times(first: list, second: list) -> list:
    """The product of two sums, each kept as one bracketed factor if it has several terms."""
    c1, f1 = _as_factor(first)
    c2, f2 = _as_factor(second)
    return [(c1 * c2, (*f1, *f2))]


def symbolic(node, slips: frozenset) -> list:
    """The derivative of a tree, as printed terms, with the slips named."""
    kind = node[0]
    if kind == "x":
        return [(1, ())]
    if kind == "num":
        return []
    if kind == "pow":
        n = node[1]
        lowered = n if "pow-kept" in slips else n - 1
        return [(n, (mathwrite.power("x", lowered),) if lowered else ())]
    if kind == "lin":
        return [(node[1], ())]
    if kind == "of":
        name, inner = node[1], node[2]
        at = "x" if "at-x" in slips else text_of(inner)
        if "into" in slips and inner[0] not in ("x", "lin"):
            at = _sum_text(symbolic(inner, slips - {"into"}))
        head = [(1, (f"{name}'" + bracket(at),))]
        if inner == ("x",) or "inner" in slips:
            return head
        return _times(head, _inside(inner, slips))
    if kind == "up":
        inner, n = node[1], node[2]
        base = text_of(inner)
        if "into" in slips:
            base = _sum_text(symbolic(inner, slips - {"into"}))
        lowered = n if "lower" in slips else n - 1
        head = [(n, (mathwrite.power(bracket(base), lowered),))]
        return head if "inner" in slips else _times(head, _inside(inner, slips))
    a, b = node[1], node[2]
    da, db = symbolic(a, slips), symbolic(b, slips)
    if kind in ("add", "sub"):
        sign = -1 if kind == "sub" else 1
        if "join" in slips:
            sign = -sign
        return da + [(sign * c, f) for c, f in db]
    own_a, own_b = [(1, (_shown(a),))], [(1, (_shown(b),))]
    if kind == "mul":
        if "places" in slips:
            return _times(da, db) + _times(own_a, own_b)
        second = _times(own_a, db)
        if "sign" in slips:
            second = [(-c, f) for c, f in second]
        return _times(da, own_b) + second
    return [(1, (derivative_text(node, slips),))]


def _inside(inner, slips: frozenset) -> list:
    """The factor a chain rule takes from its inside: its derivative, or, slipping, itself."""
    if "by-inside" not in slips:
        return symbolic(inner, slips - {"into"})
    if inner[0] == "lin":
        return [(inner[1], ("x",))]
    return [(1, (_shown(inner),))]


def _shown(node) -> str:
    text = text_of(node)
    return bracket(text) if node[0] in ("add", "sub") else text


def derivative_text(node, slips: frozenset = frozenset()) -> str:
    """h'(x) as it prints; a quotient at the top stays one fraction."""
    if node[0] == "div":
        a, b = node[1], node[2]
        da, db = symbolic(a, slips), symbolic(b, slips)
        first = _times(da, [(1, (_shown(b),))])
        second = _times([(1, (_shown(a),))], db)
        if "order" in slips:
            first, second = second, first
        top = _sum_text(first + [(c if "sign" in slips else -c, f) for c, f in second])
        square = (
            mathwrite.power(bracket(text_of(b)), 2)
            if b[0] != "pow"
            else mathwrite.power("x", 2 * b[1])
        )
        return rf"\frac{{{top}}}{{{square}}}"
    return _sum_text(symbolic(node, slips))


def _with_numbers(tex: str, a: int, values: dict) -> str:
    """The derivative with x = a and the table's values put in."""

    def put(text: str) -> str:
        return text.replace("x", bracket(str(a)))

    def read(name: str, inner: str) -> str:
        return bracket(str(values[name][int(mpmath.nint(mathread.read_expr(put(inner))()))]))

    tex = put(_replaced(tex, read))
    return re.sub(r"\\left\(\\left\((-?\d+)\\right\)\\right\)", r"\\left(\1\\right)", tex)


# The symbolic options are a 2 by 2: a slip at the chain rule, or not, and a slip in the other
# rule, or not. The first one lengthens the expression about as often as it shortens it.
SYMBOL_WORDS = {
    "inner": ("The derivative of the inside is missing.", "skipped-second-rule"),
    "at-x": (
        r"A derivative of \(f\) or \(g\) was read at \(x\), not at what goes into the function.",
        "rule-shape",
    ),
    "by-inside": (
        "The chain rule multiplies by the derivative of the inside, not by the inside itself.",
        "rule-shape",
    ),
    "lower": ("The outer power was brought down but not lowered by 1.", "rule-shape"),
    "into": (
        "The derivative of the inside also went into the outer derivative. The inside stays as "
        "it was there.",
        "inner-rule-first",
    ),
    "join": ("The sign between the two terms of the function was changed.", None),
    "pow-kept": ("The power of x was brought down but not lowered by 1.", None),
    "sign": ("The sign between the two terms of the rule is wrong.", "rule-shape"),
    "places": (
        "Each term of the product rule has one derivative and one factor as it was. Here one "
        "term has two derivatives.",
        "rule-shape",
    ),
    "order": ("The two terms on top of the quotient rule are in the wrong order.", "rule-shape"),
}


def _forks(node, level: str) -> tuple:
    """(chain slips that shorten, chain slips that lengthen, slips in the other rule)."""
    if level == "easy":
        other = ["join"]
        if any(part[0] == "pow" for part in node[1:]):
            other.append("pow-kept")
        return ["inner", "at-x"], ["by-inside"], other
    if level == "medium":
        other = ["sign", "order"] if node[0] == "div" else ["sign", "places"]
        inside = (node[1] if node[0] == "div" else node[2])[2]
        if inside[0] == "lin":
            return ["inner", "at-x"], ["by-inside"], other
        # For a power inside, the inside is no longer than its derivative.
        return ["inner", "at-x", "by-inside"], ["into"], other
    inside = node[1] if node[0] == "up" else node[2]
    short = ["lower"] if node[0] == "up" else ["at-x"]
    if inside[0] == "add":
        inside = inside[1]
    other = ["sign", "places"] if inside[0] == "mul" else ["sign", "order"]
    return short, ["into"], other


def _symbol_shape(rng: Random, level: str):
    u, v = rng.sample(("f", "g"), 2)
    k, n = rng.randint(2, 7), rng.randint(2, 5)
    if level == "easy":
        first = Fun(u, rng.choice((("lin", k), ("pow", n))))
        second = rng.choice((("pow", rng.randint(2, 5)), Fun(v)))
        join = rng.choice(("add", "sub"))
        return (join, first, second) if rng.random() < 0.5 else (join, second, first)
    if level == "medium":
        inner = rng.choice((("lin", k), ("pow", n)))
        kind = rng.choice(("mul", "mul", "div"))
        if kind == "mul":
            front = rng.choice((("pow", rng.randint(2, 4)), Fun(v)))
            return ("mul", front, Fun(u, inner))
        bottom = rng.choice((("pow", rng.randint(2, 3)), Fun(v)))
        return ("div", Fun(u, inner), bottom)
    kind = rng.choice(("(xf)^n", "(fg)^n", "f(xg)", "f(x^n g)", "f(f+x)"))
    if kind == "(xf)^n":
        return ("up", ("mul", ("pow", rng.randint(2, 3)), Fun(u, ("lin", k))), n)
    if kind == "(fg)^n":
        return ("up", ("mul", Fun(u), Fun(v, ("lin", k))), n)
    if kind == "f(xg)":
        return Fun(u, ("mul", ("x",), Fun(v, ("lin", k))))
    if kind == "f(x^n g)":
        return Fun(u, ("mul", ("pow", n), Fun(v)))
    return Fun(u, ("add", ("mul", ("x",), Fun(v)), ("pow", n)))


def _group_end(tex: str, start: int) -> int:
    """The index just past the \\right) that closes the \\left( at ``start``."""
    depth, i = 0, start
    while i < len(tex):
        if tex.startswith(r"\left(", i):
            depth += 1
            i += len(r"\left(")
        elif tex.startswith(r"\right)", i):
            depth -= 1
            i += len(r"\right)")
            if depth == 0:
                return i
        else:
            i += 1
    raise ValueError("brackets do not close")


def with_functions(tex: str, table_of: dict) -> str:
    """The formula with f(u), g(u) and their primes written out as polynomials in u."""
    return _replaced(tex, lambda name, inner: bracket(_in(table_of[name], inner)))


def _replaced(tex: str, make) -> str:
    """Every f(u) and g(u), primed or not, replaced by ``make(name, u)``, inside out."""
    out, i = [], 0
    while i < len(tex):
        found = re.compile(r"(?<!\\)([fg]'?)(?=\\left\()").match(tex, i)
        if found is None:
            out.append(tex[i])
            i += 1
            continue
        start = found.end()
        end = _group_end(tex, start)
        inner = _replaced(tex[start + len(r"\left(") : end - len(r"\right)")], make)
        out.append(make(found[1], inner))
        i = end
    return "".join(out)


def _in(coefficients: list, inner: str) -> str:
    """The polynomial with the given coefficients, from the constant up, in ``inner``."""
    parts = []
    for power, c in enumerate(coefficients):
        if not c:
            continue
        factor = "" if power == 0 else bracket(inner) + ("" if power == 1 else f"^{{{power}}}")
        c = Fraction(c)
        value = (
            str(abs(c.numerator))
            if c.denominator == 1
            else rf"\frac{{{abs(c.numerator)}}}{{{c.denominator}}}"
        )
        parts.append(("-" if c < 0 else "+", value + (r" \cdot " + factor if factor else "")))
    if not parts:
        return "0"
    text = ("-" if parts[0][0] == "-" else "") + parts[0][1]
    for sign, body in parts[1:]:
        text += f" {sign} {body}"
    return text


# For telling options apart: two polynomials, positive for x > 0, and their derivatives.
TRIAL = {
    "f": [7, 2, 0, 1],
    "f'": [2, 0, 3],
    "g": [5, -1, 1],
    "g'": [-1, 2],
}
TRIAL_POINTS = ("0.41", "1.13", "1.87")


def _tried(tex: str) -> tuple:
    """The values of an expression in f and g at three points, to tell options apart."""
    expr = mathread.read_expr(with_functions(tex, TRIAL))
    return tuple(mpmath.nstr(expr(x=mpmath.mpf(x)), 15) for x in TRIAL_POINTS)


def _symbol_form(level: str, rng: Random) -> Draft:
    for _ in range(200):
        tree = _symbol_shape(rng, level)
        if tree[0] == "mul" and tree[1] == ("pow", 2) and tree[2][2] == ("lin", 3):
            continue  # the sheet's worked example
        short, long, other = _forks(tree, level)
        chain, rule = rng.choice(rng.choice((short, long))), rng.choice(other)
        sets = [frozenset(), frozenset({chain}), frozenset({rule}), frozenset({chain, rule})]
        try:
            texts = [tidy(derivative_text(tree, chosen)) for chosen in sets]
            values = [_tried(t) for t in texts]
        except (Reject, ValueError):
            continue
        if len(set(values)) != 4:
            continue
        key = texts[0]
        (chain_words, chain_trap), (rule_words, rule_trap) = SYMBOL_WORDS[chain], SYMBOL_WORDS[rule]
        pool = [
            (texts[1], chain_words, chain_trap),
            (texts[2], rule_words, rule_trap),
            (texts[3], f"{chain_words} {rule_words}", chain_trap or rule_trap),
        ]
        h = text_of(tree)
        return Draft(
            stem=[
                paragraph(SYMBOL_INTRO),
                math(f"h(x) = {h}", display=True),
                paragraph(r"Which of these is \(h'(x)\)?"),
            ],
            answer=distract.choices(
                key,
                pool,
                why="Each rule was used where it belongs, from the outside in.",
                show=math,
            ),
            explanation=work(
                "Start with the rule for the outermost step, then go inward.",
                f"h'(x) = {key}",
            ),
            identity=f"symbols {h}",
        )
    raise Reject("no expression")


def _combined(rng: Random, level: str) -> Draft:
    families = (partial(_table_form, level), partial(_symbol_form, level))
    return rng.choice(families)(rng)


# -- solving from the printed question ------------------------------------------


# The solvers read f(u) and g(u) with a small reader of their own and try other functions in
# their place, so nothing of the draw's can carry a mistake into the answer they reach.
TOKENS = re.compile(
    r"(?P<name>(?<!\\)[fg]'?(?=\\left\())|(?P<open>\\left\()|(?P<close>\\right\))|.", re.S
)


def _read_calls(tex: str, write) -> str:
    """``tex`` with every f(u), g(u), f'(u) and g'(u) replaced by ``write(name, u)``."""
    stack, name = [("", [])], ""
    for token in TOKENS.finditer(tex):
        if token["name"]:
            name = token["name"]
        elif token["open"]:
            stack.append((name, []))
            name = ""
        elif token["close"] and len(stack) > 1:
            called, pieces = stack.pop()
            inside = "".join(pieces)
            stack[-1][1].append(write(called, inside) if called else rf"\left({inside}\right)")
        else:
            stack[-1][1].append(token[0])
    if len(stack) != 1:
        raise ValueError("brackets do not close")
    return "".join(stack[0][1])


def _derivative_of(coefficients: list) -> list:
    return [power * c for power, c in enumerate(coefficients)][1:]


def _as_polynomials(tex: str, f: list, g: list) -> str:
    """``tex`` with f and g taken to be the polynomials with these coefficients, constant first."""
    known = {"f": f, "f'": _derivative_of(f), "g": g, "g'": _derivative_of(g)}

    def write(name: str, at: str) -> str:
        terms = []
        for power, c in enumerate(known[name]):
            c = Fraction(c)
            if not c:
                continue
            number = rf"\left(\frac{{{c.numerator}}}{{{c.denominator}}}\right)"
            terms.append(number + (rf" \cdot \left({at}\right)^{{{power}}}" if power else ""))
        return r"\left(" + (" + ".join(terms) or "0") + r"\right)"

    return _read_calls(tex, write)


# The solvers' two functions, not those of the draw.
OTHER_F = [3, 5, 1]
OTHER_G = [11, 1, 0, 2]


def _outermost(tex: str) -> str:
    """The rule the outermost operation of a printed formula calls for."""
    # f and g stand as two functions whose rule the reader knows, whole inside their brackets.
    stand_ins = {"f": "sin", "g": "cos"}
    opaque = _read_calls(tex, lambda name, at: rf"\left(\{stand_ins[name]}\left({at}\right)\right)")
    node = mathread.read_expr(opaque).node

    def holds_x(part) -> bool:
        return part.op == "var" or any(
            holds_x(a) for a in part.args if isinstance(a, mathread.Node)
        )

    if node.op in ("add", "sub") and all(map(holds_x, node.args)):
        return "sum"
    if node.op == "mul" and all(map(holds_x, node.args)):
        return "product"
    if node.op == "div" and all(map(holds_x, node.args)):
        return "quotient"
    if node.op == "pow":
        base, exponent = node.args
        if holds_x(base) and not holds_x(exponent) and base.op != "var":
            return "chain"
        if not holds_x(base) and holds_x(exponent) and exponent.op != "var":
            return "chain"
    if node.op in ("sin", "cos", "ln", "sqrt") and node.args[-1].op != "var":
        return "chain"
    raise ValueError(f"no single rule for the outermost step of {tex!r}")


def _solve_first(q: Printed) -> list[str]:
    intro, middle, last = q.stem
    if plain_text([last]) != FIRST or plain_text([intro]) not in (INTRO_NAMED, INTRO_ABSTRACT):
        raise ValueError("a question this does not know")
    head, _, formula = middle["tex"].partition(" = ")
    if head not in ("f(x)", "h(x)"):
        raise ValueError("a definition this does not know")
    rule = _outermost(formula)
    words = {name: title for name, title in NAMES.items()}
    right = []
    for identifier, content in q.options:
        text = plain_text(content)
        title = text.split(":", 1)[0]
        if title not in words.values():
            raise ValueError(f"an option this does not know: {text!r}")
        if title == words[rule]:
            right.append(identifier)
    return right


def _solve_symbols(q: Printed) -> list[str]:
    intro, middle, last = q.stem
    if plain_text([intro]) != SYMBOL_INTRO or plain_text([last]) != r"Which of these is \(h'(x)\)?":
        raise ValueError("a question this does not know")
    head, _, h = middle["tex"].partition(" = ")
    if head != "h(x)":
        raise ValueError("a definition this does not know")
    function = mathread.read_expr(_as_polynomials(h, OTHER_F, OTHER_G))
    slopes = [mathread.derivative(lambda t: function(x=t), mpmath.mpf(x)) for x in TRIAL_POINTS]
    right = []
    for identifier, content in q.options:
        option = mathread.read_expr(_as_polynomials(content[0]["tex"], OTHER_F, OTHER_G))
        values = [option(x=mpmath.mpf(x)) for x in TRIAL_POINTS]
        if all(mathread.close(v, s) for v, s in zip(values, slopes)):
            right.append(identifier)
    return right


def _through(values: dict, slopes: dict) -> list[Fraction]:
    """Coefficients, constant first, of the polynomial with these values and slopes at 1 to 4."""
    size = 2 * len(values)
    rows = []
    for x in sorted(values):
        rows.append([Fraction(x) ** p for p in range(size)] + [Fraction(values[x])])
        rows.append(
            [Fraction(p * x ** (p - 1)) if p else Fraction(0) for p in range(size)]
            + [Fraction(slopes[x])]
        )
    for col in range(size):
        pivot = next(r for r in range(col, size) if rows[r][col])
        rows[col], rows[pivot] = rows[pivot], rows[col]
        rows[col] = [v / rows[col][col] for v in rows[col]]
        for r in range(size):
            if r != col and rows[r][col]:
                rows[r] = [a - rows[r][col] * b for a, b in zip(rows[r], rows[col])]
    return [rows[r][size] for r in range(size)]


def table_polynomials(block: dict) -> dict:
    """f and g as the polynomials through a printed table."""
    if block["columns"] != list(COLUMNS):
        raise ValueError("unknown columns")
    read = {name: {} for name in ("f", "f'", "g", "g'")}
    for row in block["rows"]:
        for name, cell in zip(read, row[1:], strict=True):
            read[name][int(row[0])] = int(cell)
    return {name: _through(read[name], read[name + "'"]) for name in ("f", "g")}


def _solve_table(q: Printed) -> Fraction:
    intro, values, _, _ = q.stem
    if plain_text([intro]) != TABLE_INTRO:
        raise ValueError("an introduction this does not know")
    definition = re.fullmatch(r"Let \\\(h\(x\) = (.*)\\\)\.", plain_text([q.stem[-2]]))
    asked = re.fullmatch(r"What is \\\(h'\((\d)\)\\\)\?", plain_text([q.stem[-1]]))
    polys = table_polynomials(values)
    function = mathread.read_expr(_as_polynomials(definition[1], polys["f"], polys["g"]))
    slope = mathread.derivative(lambda t: function(x=t), mpmath.mpf(int(asked[1])))
    # A table question has a rational answer with a small denominator.
    exact = Fraction(mpmath.nstr(slope, 25)).limit_denominator(1000)
    if not mathread.close(mpmath.mpf(exact.numerator) / exact.denominator, slope):
        raise ValueError("not a simple number")
    return exact


def _solve_combined(q: Printed):
    if any(block["type"] == "table" for block in q.stem):
        return _solve_table(q)
    return _solve_symbols(q)


# -- machine checks of the hand-written questions --------------------------------


def _options_of(q) -> dict[str, str]:
    return {identifier: content[0]["tex"] for identifier, content in q.options.items()}


def _only(found: list):
    if len(found) != 1:
        raise ValueError(f"{len(found)} answers: {found}")
    return found[0]


def _s01(q) -> str:
    asked = re.fullmatch(
        r"For which of these functions is the (product|quotient|chain|sum) rule applied first\?",
        plain_text([q.stem[-1]]),
    )
    return _only(
        [
            identifier
            for identifier, tex in _options_of(q).items()
            if _outermost(tex.partition(" = ")[2]) == asked[1]
        ]
    )


def _s02(q) -> str:
    """The one rewriting that takes the values of the printed function."""
    if plain_text([q.stem[-1]]) != (
        "Which of these is a correct way to write it before differentiating?"
    ):
        raise ValueError("another question")
    (shown,) = [block["tex"] for block in q.stem if block["type"] == "math-display"]
    original = mathread.read_expr(shown.partition(" = ")[2])
    right = []
    for identifier, tex in _options_of(q).items():
        option = mathread.read_expr(tex.partition(" = ")[2])
        points = [mpmath.mpf(p) for p in ("0.7", "1.6", "3.4")]
        if all(mathread.close(original(x=p), option(x=p)) for p in points):
            right.append(identifier)
    return _only(right)


def _table_question(q) -> tuple:
    (values,) = [block for block in q.stem if block["type"] == "table"]
    return table_polynomials(values), plain_text([q.stem[-2]]), plain_text([q.stem[-1]])


def _s03(q) -> int:
    polys, given, asked = _table_question(q)
    found = re.findall(r"([hk])\(x\) = (.*?)\\\)", given)
    point = re.fullmatch(r"What is \\\(h'\((\d)\) - k'\(\1\)\\\)\?", asked)
    a = mpmath.mpf(int(point[1]))
    slopes = {}
    for name, tex in found:
        function = mathread.read_expr(_as_polynomials(tex, polys["f"], polys["g"]))
        slopes[name] = mathread.derivative(lambda t, f=function: f(x=t), a)
    value = slopes["h"] - slopes["k"]
    return int(mpmath.nint(value))


def _s04(q) -> Fraction:
    """Find the slope of f at 2 that gives h its printed slope."""
    text = plain_text(q.stem)
    f_at = int(re.search(r"f\(2\) = (-?\d+)", text)[1])
    target = int(re.search(r"h'\(2\) = (-?\d+)", text)[1])
    if r"h(x) = \left(x f\left(x\right)\right)^{2}" not in text:
        raise ValueError("another function")
    if plain_text([q.stem[-1]]) != r"What is \(f'(2)\)?":
        raise ValueError("another question")

    def slope(k):
        return mathread.derivative(lambda x: (x * (f_at + k * (x - 2))) ** 2, mpmath.mpf(2))

    base = slope(0)
    k = (target - base) / (slope(1) - base)
    return Fraction(mpmath.nstr(k, 20)).limit_denominator(1000)


CHECKS = {"s01": _s01, "s02": _s02, "s03": _s03, "s04": _s04}

TEMPLATES = [
    Template(
        key,
        1,
        ("easy", "medium", "hard"),
        draw,
        solve,
        est_seconds=seconds,
        author=AUTHOR,
    )
    for key, draw, solve, seconds in (
        ("t1", _first_rule, _solve_first, {"easy": 25, "medium": 40, "hard": 55}),
        ("t2", _combined, _solve_combined, {"easy": 60, "medium": 80, "hard": 100}),
    )
]
