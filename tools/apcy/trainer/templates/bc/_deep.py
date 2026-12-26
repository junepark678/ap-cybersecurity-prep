"""What the checks of the hand-written questions of units 6 and 7 share. The engine skips a name
that starts with ``_``.

Each helper reads the printed question: formulas, sentences, tables and options. None of them
knows a key.
"""

from __future__ import annotations

import hashlib
import re
from collections.abc import Callable

import mpmath

from apcy.trainer import mathread
from apcy.trainer.template import formulas, plain_text
from apcy.trainer.templates.bc._u6 import _CONTENT, _CURVE, _X_TICK, _Y_TICK, _scale


def one(names: list) -> str:
    """The only option that passes."""
    (name,) = names
    return name


def said(q) -> str:
    """The question as one line of words and formulas."""
    return " ".join(plain_text([block]) for block in q.stem if block["type"] != "figure")


def shown(q, pattern: str) -> tuple:
    """The groups of ``pattern`` in the question, refused where it is not there."""
    found = re.search(pattern, said(q))
    if not found:
        raise ValueError(f"the question does not say {pattern!r}")
    return found.groups()


def tex(q) -> list[str]:
    """Every formula of the question, in order."""
    return formulas([block for block in q.stem if block["type"] not in ("figure", "table")])


def option(content: list) -> str:
    """An option as its formula or its sentence."""
    return content[0]["tex"] if "tex" in content[0] else content[0]["text"]


def number(text: str) -> mpmath.mpf:
    return mpmath.mpf(mathread.read_expr(text)())


def function(text: str) -> Callable:
    """A printed formula in one letter as a function of it."""
    expression = mathread.read_expr(text)
    if not expression.variables:
        value = expression()
        return lambda x: value
    (letter,) = expression.variables
    return lambda x: expression(**{letter: x})


def rate(text: str) -> Callable:
    """A printed right side as a function of x and y."""
    expression = mathread.read_expr(text)
    return lambda x, y: expression(
        **{name: {"x": x, "y": y}[name] for name in expression.variables}
    )


def _braced(text: str, start: int) -> tuple[str, int]:
    """The group that begins at ``start``, a brace or one character or command."""
    if text[start] != "{":
        end = re.compile(r"\\[a-z]+|.").match(text, start).end()
        return text[start:end], end
    depth = 0
    for end in range(start, len(text)):
        depth += {"{": 1, "}": -1}.get(text[end], 0)
        if not depth:
            return text[start + 1 : end], end + 1
    raise ValueError("unbalanced braces")


def integral(text: str) -> tuple[str, str, str, str]:
    r"""(lower, upper, integrand, letter) of the first ``\int_a^b ... d x`` in ``text``."""
    at = text.index(r"\int_") + len(r"\int_")
    low, at = _braced(text, at)
    if text[at] != "^":
        raise ValueError("no upper limit")
    high, at = _braced(text, at + 1)
    found = re.compile(r"(.*?)\\,d([a-zA-Z])").match(text, at)
    if not found:
        raise ValueError("no differential")
    return low, high, found[1].strip(), found[2]


def area(f: Callable, start, end, cuts=()) -> mpmath.mpf:
    """The integral by quadrature, split at ``cuts``."""
    if start > end:
        return -area(f, end, start, cuts)
    points = [start, *sorted(c for c in cuts if start < c < end), end]
    return mpmath.quad(f, points)


def definite(text: str, cuts=()) -> mpmath.mpf:
    """The value of the printed definite integral."""
    low, high, body, _ = integral(text)
    return area(function(body), number(low), number(high), cuts)


def rows(q) -> list[list[str]]:
    """The printed table, its heading first, without the dollar signs of TeX."""
    (table,) = [block for block in q.stem if block["type"] == "table"]
    return [
        [cell.removeprefix(r"\(").removesuffix(r"\)") for cell in row]
        for row in (table["columns"], *table["rows"])
    ]


def table(q) -> dict[str, dict[mpmath.mpf, mpmath.mpf]]:
    """``{row name: {x: value}}`` of the printed table."""
    head, *body = rows(q)
    xs = [number(cell) for cell in head[1:]]
    return {row[0]: dict(zip(xs, map(number, row[1:]))) for row in body}


def pick(q, test: Callable) -> str:
    """The only option whose formula or sentence passes ``test``."""
    return one([name for name, content in q.options.items() if test(option(content))])


def pick_value(q, truth, tolerance: str = "1e-6") -> str:
    """The only option whose formula has the value ``truth``."""
    return pick(q, lambda text: abs(number(text) - truth) < mpmath.mpf(tolerance))


# -- figures with smooth curves ----------------------------------------------

_DASHED = re.compile(r'class="dashed-([xy])" data-at="(-?\d+)"')


def drawn_points(skill: str, block: dict) -> tuple:
    """(to values, the curves, the dashed lines) of a figure with smooth curves."""
    raw = (_CONTENT / skill / block["src"]).read_bytes()
    if hashlib.sha256(raw).hexdigest() != block["sha256"]:
        raise ValueError("the figure is not the one printed")
    svg = raw.decode()
    across = _scale(_X_TICK.findall(svg))
    up = _scale([(float(at) - 4, text) for at, text in _Y_TICK.findall(svg) if text != "0"])
    curves = [
        [(across(float(x)), up(float(y))) for x, y in (p.split(",") for p in said.split())]
        for said in _CURVE.findall(svg)
    ]
    return curves, {kind: int(at) for kind, at in _DASHED.findall(svg)}
