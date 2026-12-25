"""What the Calculus template modules share. The engine skips a name that starts with ``_``.

To measure the guessing rules of choice families::

    uv run python -m apcy.trainer.templates.bc._shared u4_related_rates _forward _matched
"""

from __future__ import annotations

import importlib
import itertools
import operator
import re
import sys
from collections.abc import Callable, Sequence
from fractions import Fraction
from random import Random

import mpmath

from apcy.package import canonical_json
from apcy.trainer import distract, mathread, mathwrite
from apcy.trainer.template import (
    Choices,
    Draft,
    Numeric,
    Option,
    Printed,
    Reject,
    as_blocks,
    formulas,
    math,
    paragraph,
    plain_text,
)

PI = r"\pi"
INF, MINUS_INF = r"\infty", r"-\infty"
PLAIN_LENGTH = 16  # the longest typed value the app takes, as ``trainer check`` has it


# -- drawing ----------------------------------------------------------------


def drawn(families: Sequence[Callable], rng: Random, level: str) -> Draft:
    """One of the level's forms, redrawn until it gives a question, so a fussy form keeps its
    share."""
    family = rng.choice(families)
    for _ in range(500):
        try:
            return family(rng)
        except Reject:
            continue
    raise Reject(f"{level}: {family.__name__} gives nothing")


def unprinted(family: Callable) -> Callable:
    """The family, redrawn where its typed key is a whole number that the question prints, since a
    student could then copy it."""

    def draw(rng: Random) -> Draft:
        draft = family(rng)
        if isinstance(draft.answer, Numeric):
            value = Fraction(draft.answer.accept)
            text = re.sub(r"\^\{?-?\d+\}?", "", canonical_json(list(draft.stem)).decode())
            if value.denominator == 1 and str(abs(value.numerator)) in re.findall(r"\d+", text):
                raise Reject("the key is printed in the question")
        return draft

    draw.__name__ = family.__name__
    return draw


def nonzero(rng: Random, low: int, high: int) -> int:
    """An integer from ``low`` to ``high`` that is not 0."""
    return rng.choice([n for n in range(low, high + 1) if n])


# -- printing ---------------------------------------------------------------


def terminates(value: Fraction) -> bool:
    """Whether the value has an exact decimal form."""
    rest = value.denominator
    for factor in (2, 5):
        while rest % factor == 0:
            rest //= factor
    return rest == 1


def decimal(value) -> str:
    """A number written as a decimal, such as 3, 1.5 or -4; refused if the decimal never ends."""
    value = Fraction(value)
    if value.denominator == 1:
        return str(value.numerator)
    if not terminates(value):
        raise Reject("no decimal")
    places = next(n for n in itertools.count(1) if (value * 10**n).denominator == 1)
    digits = str(int(abs(value) * 10**places)).rjust(places + 1, "0")
    sign = "-" if value < 0 else ""
    return f"{sign}{digits[:-places]}.{digits[-places:]}"


def bracket(tex: str) -> str:
    """The formula in tall brackets."""
    return rf"\left({tex}\right)"


def operand(value, show: Callable = mathwrite.number) -> str:
    """A number that stands after a sign or a factor: bracketed if it is negative."""
    return bracket(show(value)) if value < 0 else show(value)


def tidy(tex: str) -> str:
    """The formula, or a redraw if it prints something such as ``1x`` or ``+ -``."""
    if mathwrite.faults(tex):
        raise Reject("untidy")
    return tex


def poly(*coefficients) -> str:
    """A polynomial from the highest power down: poly(1, -5, 6) is x^2 - 5x + 6."""
    top = len(coefficients) - 1
    return mathwrite.polynomial({top - i: c for i, c in enumerate(coefficients)})


def roots(a: int, b: int) -> str:
    """(x - a)(x - b), multiplied out."""
    return poly(1, -(a + b), a * b)


def factor(a: int) -> str:
    """The factor x - a, bracketed unless it is just x."""
    return bracket(mathwrite.shift("x", a)) if a else "x"


def frac(top: str, bottom: str) -> str:
    """A fraction."""
    return rf"\frac{{{top}}}{{{bottom}}}"


def sqrt(tex: str) -> str:
    """A square root."""
    return rf"\sqrt{{{tex}}}"


def absolute(tex: str) -> str:
    """An absolute value."""
    return rf"\left|{tex}\right|"


def pi_term(coefficient, power: int) -> str:
    """``coefficient`` times pi (``power`` 1) or over pi (``power`` -1)."""
    value = Fraction(coefficient)
    if power > 0:
        return mathwrite.term(value, PI)
    sign = "-" if value < 0 else ""
    top, bottom = abs(value.numerator), value.denominator
    return sign + frac(str(top), PI if bottom == 1 else rf"{bottom}{PI}")


def counted(value, one: str, many: str) -> str:
    """A number with its noun: "1 foot" or "3 feet"."""
    return f"{decimal(value)} {one if value == 1 else many}"


def amount(value, unit: str) -> str:
    """A rate with its unit: "1 meter per minute", "3 meters per minute"."""
    if abs(Fraction(value)) == 1:
        head, _, tail = unit.partition(" per ")
        head = head.replace("feet", "foot")
        unit = f"{head.removesuffix('s')} per {tail}"
    return f"{decimal(value)} {unit}"


def work(words: str, *lines: str) -> list:
    """An explanation: a sentence, then display formulas."""
    return [paragraph(words), *(math(line, display=True) for line in lines)]


# -- answers ----------------------------------------------------------------


def typed(
    stem: list,
    key,
    mistakes: Sequence[tuple],
    explanation: list,
    *,
    unit: str | None = None,
    identity: str | None = None,
) -> Draft:
    """A typed number whose near values are every slip ``(value, feedback[, trap])``, likeliest
    first; a key with no exact decimal takes a tolerance."""
    key = Fraction(key)
    rows = [(str(Fraction(value)), *rest) for value, *rest in mistakes]
    rows = [row for row in rows if len(row[0]) <= PLAIN_LENGTH]
    tolerance = None
    if not terminates(key):
        tolerance = "0.001"
        if any(0 < abs(Fraction(value) - key) <= Fraction(1, 100) for value, *_ in rows):
            raise Reject("a slip too near the key")
    return Draft(
        stem=[paragraph(block) if isinstance(block, str) else block for block in stem],
        answer=Numeric(
            str(key),
            distract.near(str(key), rows, most=len(rows)),
            tolerance=tolerance,
            unit=unit,
        ),
        explanation=explanation,
        identity=identity,
    )


def _ties(values: list) -> list[int]:
    """For each value, how many others are 2, 3 or 4 times it, or that part of it."""
    ratios = (2, 3, 4, 1 / 2, 1 / 3, 1 / 4)
    return [
        sum(
            any(abs(a - f * b) <= 1e-9 * abs(a) for f in ratios)
            for j, b in enumerate(values)
            if j != i and a and b
        )
        for i, a in enumerate(values)
    ]


def ranked(
    rng: Random, key: str, mistakes: Sequence[tuple], prefer: Callable | None = None
) -> list:
    """Three of the slips ``(tex, feedback, trap)``, picked so that no rule of guessing finds the
    key: its places by size, length, shared parts, nearness to the average and ties are drawn
    first. For options that are numbers.

    ``prefer`` takes the place of the draw by size: it gets the four values and the four
    formulas, the key's first, and gives a rank, or None to refuse the set. Only the sets of the
    lowest rank are then compared."""
    size = mathread.read_expr(key)()
    seen, below, above = [size], [], []
    for row in mistakes:
        value = mathread.read_expr(row[0])()
        if not any(mathread.close(value, other) for other in seen):
            seen.append(value)
            (below if value < size else above).append((value, row))

    def around(place: int) -> list:
        """The threes with ``place`` wrong values below the key."""
        return [
            [*low, *high]
            for low in itertools.combinations(below, place)
            for high in itertools.combinations(above, 3 - place)
        ]

    def rank(triple: list):
        values = [float(size), *(float(value) for value, _ in triple)]
        return prefer(values, [key, *(row[0] for _, row in triple)])

    places = [n for n in range(4) if n <= len(below) and 3 - n <= len(above)]
    if not places:
        raise Reject("fewer than three different wrong options")
    if prefer is None:
        triples = around(rng.choice(places))
    else:
        found = [(rank(triple), triple) for place in places for triple in around(place)]
        found = [(at, triple) for at, triple in found if at is not None]
        if not found:
            raise Reject("no three slips are wanted")
        best = min(at for at, _ in found)
        triples = [triple for at, triple in found if at == best]
    rng.shuffle(triples)
    wanted = [rng.randrange(4) for _ in range(4)]

    def distance(triple: list) -> float:
        options = [[math(key)], *([math(row[0])] for _, row in triple)]
        values = [float(size), *(float(value) for value, _ in triple)]
        mean = sum(values) / 4
        scores = (
            distract.lengths(options),
            distract.sharing(options),
            [-abs(value - mean) for value in values],
            _ties(values),
        )
        total = 0.0
        for row, place in zip(scores, wanted):
            higher = sum(score > row[0] for score in row)
            total += abs(higher + (sum(score == row[0] for score in row) - 1) / 2 - place)
        return total

    return [row for _, row in min(triples, key=distance)]


def chosen(
    rng: Random,
    stem: list,
    key: str,
    mistakes: Sequence[tuple],
    why: str,
    explanation: list,
    identity: str | None = None,
    prefer: Callable | None = None,
) -> Draft:
    """A choice among numbers in TeX: the key and three slips picked by ``ranked``."""
    stem = [paragraph(block) if isinstance(block, str) else block for block in stem]
    return Draft(
        stem=stem,
        answer=distract.choices(key, ranked(rng, key, mistakes, prefer), why=why, show=math),
        explanation=explanation,
        identity=identity or plain_text(stem),
    )


# -- "which of these best describes this limit" -----------------------------

VALUE = "What is the value of this limit?"
CONSTANT = (
    r"For one value of the constant \(k\) this limit is a finite number. With that \(k\), "
    "what is the limit?"
)
DESCRIBES = "Which of these best describes this limit?"
DEFINED = r"The function \(f\) is defined by the formula below."
NO_SIDES = "It does not exist: the two sides disagree."
NO_VALUE = r"It does not exist: \(f({})\) does not match the values nearby."


def lim(target: str, body: str) -> str:
    """The limit of ``body`` as x goes to ``target``."""
    return rf"\lim_{{x \to {target}}} {body}"


def at(point: int, side: int = 0) -> str:
    """A target such as 3, 3^{+} or 3^{-}."""
    return f"{point}" + ("" if not side else "^{+}" if side > 0 else "^{-}")


def says(tex: str) -> dict:
    """The option "It equals ...", in words: a bare -\\infty option would fail the engine."""
    return paragraph(rf"It equals \({tex}\).")


def says_number(value) -> dict:
    """The option that the limit is a number."""
    return says(mathwrite.number(value))


def says_infinite(sign: int) -> dict:
    """The option that the limit is infinite, with its sign."""
    return says(INF if sign > 0 else MINUS_INF)


def statement(blocks: list, options: Sequence[tuple], explanation: list, identity: str) -> Draft:
    """A choice among statements ``(content, feedback, is key, trap)`` about a limit."""
    if len({str(content) for content, *_ in options}) != 4:
        raise Reject("two options alike")
    return Draft(
        stem=[*blocks, paragraph(DESCRIBES)],
        answer=Choices(tuple(Option(content, fb, key, trap) for content, fb, key, trap in options)),
        explanation=explanation,
        identity=identity,
    )


# -- reading print ----------------------------------------------------------


def match(pattern: str, text: str) -> re.Match:
    """``fullmatch``, or a refusal: a solver reads no sentence it does not know."""
    found = re.fullmatch(pattern, text)
    if found is None:
        raise ValueError(f"a sentence this does not know: {text!r}")
    return found


def read_limit(tex: str) -> tuple:
    """A printed limit as (target, side: -1, 0 or 1, what it is the limit of)."""
    found = match(r"(?s)\\lim_\{x \\to (-?\\infty|-?\d+)(?:\^\{([+-])\})?\} (.*)", tex)
    target, side, body = found.groups()
    target = (
        mpmath.inf if target == INF else -mpmath.inf if target == MINUS_INF else mpmath.mpf(target)
    )
    return target, {"+": 1, "-": -1, None: 0}[side], body


def numerator(tex: str) -> str:
    """The top of a printed fraction."""
    if not tex.startswith(r"\frac{"):
        raise ValueError("expected a fraction")
    depth = 0
    for i in range(len(r"\frac"), len(tex)):
        depth += {"{": 1, "}": -1}.get(tex[i], 0)
        if depth == 0:
            return tex[len(r"\frac{") : i]
    raise ValueError("braces do not close")


def function_of_x(tex: str, **constants) -> Callable:
    """A printed formula as a function of x."""
    expr = mathread.read_expr(tex)
    return lambda x: expr(x=x, **constants)


# -- the limit test ---------------------------------------------------------


def one_side(function: Callable, target, side: int) -> tuple:
    """("inf", sign) where the values keep growing, else ("value", v), from samples on one side.

    Right for quotients of polynomials, roots and absolute values. Oscillation and growth slower
    than the square root are refused, not judged: a logarithm needs another test.
    """
    with mpmath.workdps(200):
        # Uneven factors: at bare powers of ten x sin x happens to keep one sign and to grow.
        factors = [mpmath.sqrt(n) for n in (1, 2, 3, 5, 7, 11, 13)]
        rows = []
        for k in (20, 30, 40):
            if mpmath.isinf(target):
                sign = 1 if target > 0 else -1
                points = [sign * f * mpmath.mpf(10) ** k for f in factors]
            else:
                points = [target + side * f * mpmath.mpf(10) ** -k for f in factors]
            rows.append([function(x) for x in points])
    signs = {mpmath.sign(value) for row in rows for value in row}
    growing = all(
        min(map(abs, late)) > 10**5 * max(map(abs, early)) for early, late in zip(rows, rows[1:])
    )
    if growing and min(map(abs, rows[-1])) > 10**15 and len(signs) == 1:
        return "inf", int(signs.pop())
    return "value", mathread.limit(function, target, side)


def limit_of(function: Callable, target, side: int = 0) -> tuple:
    """The limit: ("value", v), ("inf", sign), or ("none",) where the two sides disagree."""
    if mpmath.isinf(target) or side:
        return one_side(function, target, side)
    below, above = one_side(function, target, -1), one_side(function, target, 1)
    if below[0] != above[0]:
        return ("none",)
    if below[0] == "inf":
        return below if below[1] == above[1] else ("none",)
    return below if mathread.close(below[1], above[1]) else ("none",)


def rate_of(function: Callable) -> mpmath.mpf:
    """The derivative at time 0 of a quantity written as a function of time."""
    return mathread.derivative(function, 0)


def typed_limit(
    tex: str, key, mistakes: Sequence[tuple], explanation: list, question: str = VALUE
) -> Draft:
    """A typed finite limit: the formula, the question line and every slip."""
    stem = [math(tidy(tex), display=True), question]
    return typed(stem, key, mistakes, explanation)


def solve_value(q: Printed) -> mpmath.mpf:
    """Solver for a typed two-sided limit under ``VALUE`` or ``CONSTANT``."""
    (tex,) = formulas(q.stem[:-1])
    question = plain_text([q.stem[-1]])
    target, side, body = read_limit(tex)
    if side:
        raise ValueError("this asks only two-sided limits")
    constants = {}
    if question == CONSTANT:
        top = mathread.read_expr(numerator(body))
        at_zero, at_one = top(x=target, k=0), top(x=target, k=1)
        k = -at_zero / (at_one - at_zero)
        if not mathread.close(top(x=target, k=k), 0):
            raise ValueError("no constant makes the top vanish")
        constants["k"] = k
    elif question != VALUE:
        raise ValueError("a question this does not know")
    kind, *value = limit_of(function_of_x(body, **constants), target)
    if kind != "value":
        raise ValueError("no finite limit")
    return value[0]


def solve_statement(q: Printed) -> list[str]:
    """Solver for ``statement``: the options that are true of the printed limit."""
    if plain_text([q.stem[-1]]) != DESCRIBES:
        raise ValueError("a question this does not know")
    found = formulas(q.stem[:-1])
    if len(found) == 1:
        target, side, body = read_limit(found[0])
        function = function_of_x(body)
    else:
        defined, asked = found[-2], found[-1]
        if plain_text([q.stem[0]]) != DEFINED:
            raise ValueError("an introduction this does not know")
        target, side, body = read_limit(asked)
        if body != "f(x)":
            raise ValueError("a limit of something else")
        _, _, expr = mathread.read_function(defined)

        def function(x):
            return expr(x=x)

    truth = limit_of(function, target, side)
    right = []
    for identifier, content in q.options:
        text = plain_text(content)
        stated = re.fullmatch(r"It equals \\\((.*)\\\)\.", text)
        if stated is None:
            if text == NO_SIDES:
                holds = truth == ("none",)
            else:
                match(
                    r"It does not exist: \\\(f\(-?\d+\)\\\) does not match the values nearby\.",
                    text,
                )
                holds = False  # a limit does not depend on the value at the point
        elif stated[1] in (INF, MINUS_INF):
            holds = truth == ("inf", 1 if stated[1] == INF else -1)
        else:
            value = mathread.read_expr(stated[1])()
            holds = truth[0] == "value" and mathread.close(value, truth[1])
        if holds:
            right.append(identifier)
    return right


# -- formulas as options ----------------------------------------------------

SAMPLE_POINTS = (0.37, 0.81, 1.23, 1.9, 2.6, 3.4, 4.7, -0.55, -1.3, -2.9)


def values_at(function: Callable, points: Sequence = SAMPLE_POINTS) -> list:
    """The function at each point, with None where it is not defined there."""
    found = []
    for x in points:
        try:
            found.append(function(mpmath.mpf(str(x))))
        except (ValueError, ZeroDivisionError):
            found.append(None)
    return found


def agree(first: Callable, second: Callable, points: Sequence = SAMPLE_POINTS) -> bool:
    """Whether two functions take the same values where the first is defined."""
    pairs = [
        (a, b) for a, b in zip(values_at(first, points), values_at(second, points)) if a is not None
    ]
    if len(pairs) < 3:
        raise ValueError("too few points to compare")
    return all(b is not None and mathread.close(a, b) for a, b in pairs)


def formula_choice(
    rng: Random,
    stem: list,
    key: str,
    mistakes: Sequence[tuple],
    why: str,
    explanation: list,
    identity: str | None = None,
) -> Draft:
    """A choice among formulas in x: the key and three slips ``(tex, feedback, trap)`` that differ
    from it and from each other as functions."""
    seen = [function_of_x(key)]
    kept = []
    for row in mistakes:
        function = function_of_x(row[0])
        if not any(agree(other, function) for other in seen):
            seen.append(function)
            kept.append(row)
    stem = [paragraph(block) if isinstance(block, str) else block for block in stem]
    return Draft(
        stem=stem,
        answer=distract.choices(tidy(key), kept, why=why, show=math, rng=rng),
        explanation=explanation,
        identity=identity or plain_text(stem),
    )


def formula_options(q: Printed, truth: Callable, points: Sequence = SAMPLE_POINTS) -> list[str]:
    """The options whose formula in x equals ``truth``: the solver of a ``formula_choice``."""
    right = []
    for identifier, content in q.options:
        (block,) = content
        if agree(truth, function_of_x(block["tex"]), points):
            right.append(identifier)
    return right


# -- functions defined by cases ---------------------------------------------


def cases(rows: Sequence[tuple[str, str]], name: str = "f") -> str:
    """A definition by cases from rows ``(formula, condition)``."""
    body = r" \\ ".join(f"{formula} & {condition}" for formula, condition in rows)
    return rf"{name}(x) = \begin{{cases}} {body} \end{{cases}}"


def read_cases(tex: str) -> tuple[str, list[tuple[str, str]]]:
    """A printed definition by cases as its name and rows ``(formula, condition)``."""
    found = match(r"(\w)\(x\) = \\begin\{cases\} (.*) \\end\{cases\}", tex)
    rows = [tuple(part.strip() for part in row.split("&")) for row in found[2].split(r"\\")]
    if any(len(row) != 2 for row in rows):
        raise ValueError("a row that is not a formula and a condition")
    return found[1], rows


def holds(condition: str, x) -> bool:
    """Whether x meets a printed condition such as ``x < 2``, ``x \\ne 2`` or ``0 \\le x < 3``."""
    signs = {"<": "lt", r"\le": "le", ">": "gt", r"\ge": "ge", "=": "eq", r"\ne": "ne"}
    parts = condition.split()
    if len(parts) not in (3, 5):
        raise ValueError(f"a condition this does not know: {condition!r}")
    for i in range(0, len(parts) - 2, 2):
        left, sign, right = parts[i : i + 3]
        a, b = (x if term == "x" else mpmath.mpf(term) for term in (left, right))
        if not getattr(operator, signs[sign])(a, b):
            return False
    return True


def by_cases(rows: Sequence[tuple[str, str]], **constants) -> Callable:
    """The function that rows of cases define; a value of x in no row is outside its domain, and
    so is one in two rows."""
    pieces = [(mathread.read_expr(formula), condition) for formula, condition in rows]

    def function(x):
        found = [expr for expr, condition in pieces if holds(condition, x)]
        if len(found) != 1:
            raise ValueError(f"{len(found)} rows hold here")
        return found[0](x=x, **constants)

    return function


# -- graphs of straight segments, read from their long description -----------


def segments(description: str) -> list[tuple]:
    """The pieces a figure's long description states, as ``(x1, y1, x2, y2, left, right)`` where
    ``left`` and ``right`` say whether that end belongs to the graph."""
    text = description.replace("−", "-")
    end = r"\((-?\d+), (-?\d+)\)"
    said = r"(?:(closed|open) at its {} end)"
    found = []
    for part in text.split(": ", 1)[1].rstrip(".").split("; "):
        if single := re.fullmatch(rf"a single closed point at {end}", part):
            x, y = (Fraction(v) for v in single.groups())
            found.append((x, y, x, y, True, True))
            continue
        row = match(
            rf"from {end} to {end}(?:, {said.format('left')}(?: and {said.format('right')})?)?"
            rf"(?:, {said.format('right')})?",
            part,
        )
        ends = [Fraction(v) for v in row.groups()[:4]]
        left, right, alone = row.groups()[4:]
        found.append((*ends, left != "open", (right or alone) != "open"))
    return found


def graph_value(pieces: list, x) -> Fraction | None:
    """The value of the graph at x, or None where it has none."""
    found = set()
    for x1, y1, x2, y2, left, right in pieces:
        if x1 < x < x2:
            found.add(y1 + (y2 - y1) * (x - x1) / (x2 - x1))
        else:
            found |= {
                y for at_, y, drawn_ in ((x1, y1, left), (x2, y2, right)) if at_ == x and drawn_
            }
    if len(found) > 1:
        raise ValueError("two values at one point")
    return found.pop() if found else None


def graph_side(pieces: list, x, side: int) -> Fraction | None:
    """The limit of the graph at x from one side (-1 left, 1 right), or None off the graph."""
    for x1, y1, x2, y2, _, _ in pieces:
        if x1 < x2 and (x1 < x <= x2 if side < 0 else x1 <= x < x2):
            return y1 + (y2 - y1) * (x - x1) / (x2 - x1)
    return None


# -- guessing ---------------------------------------------------------------

PLACES = ("smallest", "second smallest", "second largest", "largest")


def _number(content) -> float | None:
    blocks = as_blocks(content)
    tex = blocks[0].get("tex")
    if tex is None:
        stated = re.fullmatch(r"It equals \\\((.*)\\\)\.", str(blocks[0].get("text", "")))
        tex = stated[1] if stated else None
    if tex is None or "infty" in tex:
        return None
    try:
        expr = mathread.read_expr(tex)
        return None if expr.variables else float(expr())
    except ValueError:
        return None


def _guesses(options: list) -> dict[str, list[int]]:
    """The options each rule of guessing would pick; an empty list where it picks none."""
    contents = [as_blocks(option.content) for option in options]
    picks = {}
    for name, score in distract.RULES:
        scores = score(contents)
        picks[name] = [i for i, s in enumerate(scores) if s == max(scores)]
    values = [_number(option.content) for option in options]
    known = [i for i, v in enumerate(values) if v is not None]
    if len(known) == 4:
        ordered = sorted(known, key=values.__getitem__)
        picks.update({name: [ordered[n]] for n, name in enumerate(PLACES)})
        mean = sum(values) / 4
        near = min(abs(v - mean) for v in values)
        picks["nearest the average"] = [
            i for i in known if abs(values[i] - mean) <= near * 1.000001
        ]

    def same(a: float, b: float) -> bool:
        return abs(a - b) <= 1e-9 * max(1, abs(a), abs(b))

    ties = _ties(values) if len(known) == 4 else [0] * 4
    picks["tied to most by a factor of 2, 3 or 4"] = [
        i for i in range(4) if max(ties) and ties[i] == max(ties)
    ]
    picks["its negative is there"] = [
        i for i in known if values[i] and any(same(values[j], -values[i]) for j in known)
    ]
    picks["the sum of two others"] = [
        i
        for i in known
        if any(
            same(values[i], values[j] + values[k])
            for j, k in itertools.combinations([n for n in known if n != i], 2)
        )
    ]
    for name, negative in (("the only negative", True), ("the only positive", False)):
        lone = [i for i in known if values[i] and (values[i] < 0) == negative]
        picks[name] = lone if len(lone) == 1 else []
    return picks


def measure(family: Callable, draws: int = 800) -> dict[str, float]:
    """The percent of one choice family's draws that each rule of guessing wins.

    An option that holds a variable, such as a derivative in x, has no value. The rules about
    values pick nothing in such a draw, which counts as a blind guess, and the rules about length
    and shared parts still measure it."""
    wins, made = {}, 0
    for seed in range(20 * draws):
        try:
            draft = family(Random(seed))
        except Reject:
            continue
        options = list(draft.answer.options)
        Random(seed).shuffle(options)
        key = next(i for i, option in enumerate(options) if option.correct)
        for name, picked in _guesses(options).items():
            won = 0.25 if not picked else (key in picked) / len(picked)
            wins[name] = wins.get(name, 0) + won
        made += 1
        if made == draws:
            break
    return {name: 100 * total / made for name, total in wins.items()}


if __name__ == "__main__":
    module = importlib.import_module(f"apcy.trainer.templates.bc.{sys.argv[1]}")
    for name in sys.argv[2:]:
        shares = sorted(measure(getattr(module, name)).items(), key=lambda row: -row[1])
        print(name, ", ".join(f"{rule} {share:.0f}" for rule, share in shares[:5]))
