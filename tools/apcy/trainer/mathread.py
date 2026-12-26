"""Read the TeX that templates print and evaluate it numerically. It never guesses.

A solver sees only the printed question, so this reader is how it gets the numbers back.
``read_expr(tex)`` returns an :class:`Expr`, callable with the free variables. Anything outside
the list below, or anything with two reasonable readings, raises :class:`ReadError` with the
position of the first thing that was not understood.

Read: integers and decimals; one-letter and Greek variables, with subscripts (``a_n``); ``e``,
``\\pi``, ``\\infty`` (bounds only); ``+ - \\cdot \\times / \\div``; juxtaposition (``2x``,
``3(x+1)``); powers, factorials and degrees (``^\\circ``); ``\\frac \\dfrac \\tfrac \\binom``;
``\\sqrt`` and ``\\sqrt[n]``; ``|x|``; ``( ) [ ] \\{ \\}`` and ``\\left \\right``; the circular,
hyperbolic and inverse functions, ``\\ln``, ``\\log_b`` and ``\\exp`` with ``\\sin^2 x`` forms;
definite ``\\int``, ``\\sum``, ``\\lim``, ``\\frac{d}{dx}``; ``cases``.

Refused on purpose, among others: ``\\log`` without a base, ``\\ln(x)^2``, ``1/2x``, mixed
numbers such as ``2\\frac{1}{2}``, ``f(x)`` inside an expression, ``x(t)``, a sum or limit whose
body is followed by ``+`` or ``-``, and a function argument without brackets that may end early,
as in ``\\sin x e^{x}``, ``\\cos x x^{2}`` or ``\\sin x |x|``.

Call an :class:`Expr` by keyword, ``f(x=2, n=3)``: positional values are taken in the
alphabetical order of its variables, which is easy to get wrong.

Numbers are evaluated at 50 digits. A series, integral, limit or derivative that does not pass
its convergence checks raises rather than returning a value.
"""

from __future__ import annotations

import math
import re
from collections.abc import Callable, Sequence
from dataclasses import dataclass
from fractions import Fraction
from functools import lru_cache

import mpmath

DPS = 50
# Two values are the same when this close (relative above 1), and different only when ten times
# further apart. Anything between is a doubt.
TOLERANCE = mpmath.mpf("1e-12")

GREEK = (
    "alpha beta gamma delta epsilon varepsilon zeta eta theta vartheta iota kappa lambda mu nu "
    "xi rho sigma tau upsilon phi varphi chi psi omega"
).split()
FUNCTIONS = "sin cos tan sec csc cot arcsin arccos arctan sinh cosh tanh ln log exp".split()
INVERSES = {"sin": "arcsin", "cos": "arccos", "tan": "arctan"}
SPACES = (",", ":", ";", " ", "quad", "qquad")
OPEN_DELIMITERS = {"(": ")", "[": "]", r"\{": r"\}", "|": "|", r"\lvert": r"\rvert"}
RELATIONS = {
    "=": "=",
    "<": "<",
    ">": ">",
    r"\lt": "<",
    r"\gt": ">",
    r"\le": "<=",
    r"\leq": "<=",
    r"\ge": ">=",
    r"\geq": ">=",
    r"\ne": "!=",
    r"\neq": "!=",
}


class ReadError(ValueError):
    """Something this reader does not know, with where it stands in the formula."""

    def __init__(self, message: str, position: int = 0, tex: str = "") -> None:
        self.position = position
        self.message = message
        self.tex = tex
        super().__init__(f"{message} at position {position} of {tex!r}" if tex else message)


@dataclass(frozen=True)
class Node:
    op: str
    args: tuple
    at: int = 0


@dataclass(frozen=True)
class _Token:
    kind: str  # char, cmd, eof
    value: str
    at: int
    end: int

    @property
    def key(self) -> str:
        return "\\" + self.value if self.kind == "cmd" else self.value


class _Parser:
    def __init__(self, tex: str) -> None:
        self.tex = tex
        self.pos = 0
        self.depth = 0
        self.bars = 0  # open |...| groups
        self.differential = False  # inside an integrand: d<var> ends it

    def fail(self, message: str, at: int | None = None) -> None:
        raise ReadError(message, self.peek().at if at is None else at, self.tex)

    # -- tokens -------------------------------------------------------------

    def token_at(self, pos: int) -> _Token:
        tex = self.tex
        while pos < len(tex):
            if tex[pos] in " \t\n\r":
                pos += 1
                continue
            if tex[pos] == "\\":
                name = re.compile(r"[A-Za-z]+|.", re.S).match(tex, pos + 1)
                if name is None:
                    raise ReadError("a backslash ends the formula", pos, tex)
                if name[0] in SPACES:
                    pos = name.end()
                    continue
                return _Token("cmd", name[0], pos, name.end())
            return _Token("char", tex[pos], pos, pos + 1)
        return _Token("eof", "", len(tex), len(tex))

    def peek(self) -> _Token:
        return self.token_at(self.pos)

    def take(self) -> _Token:
        token = self.peek()
        self.pos = token.end
        return token

    def accept(self, key: str) -> bool:
        if self.peek().key == key and self.peek().kind != "eof":
            self.take()
            return True
        return False

    def expect(self, key: str, what: str | None = None) -> _Token:
        if self.peek().key != key:
            self.fail(f"expected {what or key!r}")
        return self.take()

    # -- grammar ------------------------------------------------------------

    def enter(self) -> None:
        self.depth += 1
        if self.depth > 40:
            self.fail("the formula nests too deeply")

    def group(self, close: str) -> Node:
        """An expression up to ``close``. Inside brackets, bars and differentials start over."""
        self.enter()
        bars, self.bars = self.bars, 0
        differential, self.differential = self.differential, False
        node = self.expr()
        self.expect(close)
        self.bars, self.differential = bars, differential
        self.depth -= 1
        return node

    def expr(self) -> Node:
        token = self.peek()
        sign = None
        if token.key in ("+", "-"):
            sign = self.take().key
        node = self.term()
        if sign == "-":
            node = Node("neg", (node,), token.at)
        while self.peek().key in ("+", "-"):
            op = self.take()
            node = Node("add" if op.key == "+" else "sub", (node, self.term()), op.at)
        return node

    def term(self) -> Node:
        node = self.factor()
        divided = False
        while True:
            token = self.peek()
            if token.key in (r"\cdot", r"\times"):
                self.take()
                node = Node("mul", (node, self.factor()), token.at)
                divided = False
            elif token.key in ("/", r"\div"):
                self.take()
                node = Node("div", (node, self.factor()), token.at)
                divided = True
            elif self.starts_factor(token):
                if divided:
                    self.fail("a product after a division is ambiguous; add brackets", token.at)
                if token.kind == "char" and token.value.isdigit():
                    self.fail("a number follows a factor with no operator", token.at)
                mixed = token.value in ("frac", "dfrac", "tfrac") and _plain_integer(node)
                right = self.factor()
                if mixed and _numeric_fraction(right):
                    self.fail("a whole number before a fraction may be a mixed number", token.at)
                node = Node("mul", (node, right), token.at)
            else:
                return node

    def starts_factor(self, token: _Token) -> bool:
        if token.kind == "char":
            if self.differential and token.value == "d" and self.differential_at(token) is not None:
                return False
            if token.value == "|":
                return self.bars == 0
            return token.value.isascii() and (token.value.isalnum() or token.value in "([{")
        if token.kind != "cmd":
            return False
        if token.value == "mathrm" and self.differential and self.differential_at(token):
            return False
        return token.value in (
            *GREEK,
            *FUNCTIONS,
            "pi",
            "infty",
            "frac",
            "dfrac",
            "tfrac",
            "binom",
            "sqrt",
            "left",
            "lvert",
            "{",
            "int",
            "sum",
            "lim",
        )

    def differential_at(self, token: _Token) -> tuple[str, int] | None:
        """(variable, end) when ``d x`` or ``\\mathrm{d}x`` stands at ``token``."""
        if token.key == "d":
            after = token.end
        elif token.key == r"\mathrm" and self.tex.startswith("{d}", token.end):
            after = token.end + 3
        else:
            return None
        var = self.token_at(after)
        if var.kind == "char" and var.value.isascii() and var.value.isalpha():
            return var.value, var.end
        if var.kind == "cmd" and var.value in GREEK:
            return var.value, var.end
        return None

    def factor(self) -> Node:
        node = self.primary()
        if self.peek().key == "!":
            at = self.take().at
            node = Node("fact", (node,), at)
        if self.peek().key == "^":
            node = self.power(node)
            if self.peek().key in ("!", "^"):
                self.fail("a second superscript or factorial is ambiguous")
        if self.peek().key in ("'", "_", "!"):
            self.fail("unexpected mark after a factor")
        return node

    def power(self, base: Node) -> Node:
        at = self.expect("^").at
        if self.peek().key == r"\circ" or self.tex.startswith(r"{\circ}", self.peek().at):
            if not self.accept(r"\circ"):
                self.expect("{")
                self.expect(r"\circ")
                self.expect("}")
            return Node("deg", (base,), at)
        return Node("pow", (base, self.argument()), at)

    def argument(self) -> Node:
        """A braced group, or one digit, letter or symbol, as TeX takes it."""
        token = self.peek()
        if token.key == "{":
            self.take()
            return self.group("}")
        if token.kind == "char" and token.value.isascii() and token.value.isalnum():
            self.take()
            if token.value.isdigit():
                return Node("num", (Fraction(int(token.value)),), token.at)
            if token.value == "e":
                return Node("const", ("e",), token.at)
            return Node("var", (token.value,), token.at)
        if token.kind == "cmd" and token.value in ("pi", "infty"):
            self.take()
            return Node("const", ("pi" if token.value == "pi" else "inf",), token.at)
        if token.kind == "cmd" and token.value in GREEK:
            self.take()
            return Node("var", (token.value,), token.at)
        self.fail("this argument needs braces", token.at)

    def number(self) -> Node:
        token = self.peek()
        match = re.compile(r"[0-9]+(?:\.[0-9]+)?").match(self.tex, token.at)
        if match is None:
            self.fail("not a number", token.at)
        self.pos = match.end()
        if self.tex.startswith(("{,}", "."), self.pos):
            self.fail("digit separators are not read", self.pos)
        return Node("num", (Fraction(match[0]),), token.at)

    def subscript(self) -> str:
        if not self.accept("_"):
            return ""
        match = re.compile(r"\{([A-Za-z0-9]+)\}|([A-Za-z0-9])").match(self.tex, self.peek().at)
        if match is None:
            self.fail("unreadable subscript")
        self.pos = match.end()
        return "_" + (match[1] or match[2])

    def variable(self, name: str, at: int) -> Node:
        if name == "d":
            after = self.peek()
            if (after.kind == "char" and after.value.isalpha()) or after.value in GREEK:
                self.fail("d before a letter is differential notation", at)
        name += self.subscript()
        self.check_application(name, at)
        return Node("var", (name,), at)

    def check_application(self, name: str, at: int) -> None:
        """``x(x-1)`` is a product; ``f(x)``, ``x(t)`` and ``v(3)`` are not read."""
        token = self.peek()
        if token.key == "(":
            start = token.end
        elif token.key == r"\left" and self.token_at(token.end).key == "(":
            start = self.token_at(token.end).end
        else:
            return
        lone = re.compile(
            r"\s*-?\s*(?:[A-Za-z]|\\[A-Za-z]+|[0-9]+(?:\.[0-9]+)?)\s*(?:\\right\s*)?\)"
        ).match(self.tex, start)
        if name[0] in "fghFGH" or lone:
            self.fail(f"{name}(...) could be a function, not a product", at)

    def primary(self) -> Node:
        token = self.peek()
        key = token.key
        if token.kind == "eof":
            self.fail("the formula ends early")
        if token.kind == "char":
            if token.value.isascii() and token.value.isdigit():
                return self.number()
            if token.value.isascii() and token.value.isalpha():
                self.take()
                if token.value == "e":
                    return Node("const", ("e",), token.at)
                return self.variable(token.value, token.at)
            if key in ("(", "[", "{"):
                self.take()
                return self.group("}" if key == "{" else OPEN_DELIMITERS[key])
            if key == "|":
                return self.absolute("|", "|")
            self.fail(f"unexpected {key!r}")
        name = token.value
        if name == "pi":
            self.take()
            return Node("const", ("pi",), token.at)
        if name == "infty":
            self.take()
            return Node("const", ("inf",), token.at)
        if name in GREEK:
            self.take()
            return self.variable(name, token.at)
        if name in ("frac", "dfrac", "tfrac"):
            self.take()
            return self.fraction(token.at)
        if name == "binom":
            self.take()
            return Node("binom", (self.argument(), self.argument()), token.at)
        if name == "sqrt":
            self.take()
            return self.root(token.at)
        if name == "{":
            self.take()
            return self.group(r"\}")
        if name == "lvert":
            return self.absolute(r"\lvert", r"\rvert")
        if name == "left":
            return self.left()
        if name in FUNCTIONS:
            self.take()
            return self.function(name, token.at)
        if name == "int":
            self.take()
            return self.integral(token.at)
        if name == "sum":
            self.take()
            return self.series(token.at)
        if name == "lim":
            self.take()
            return self.limit_of(token.at)
        if name == "begin":
            return self.cases()
        self.fail(f"\\{name} is not read", token.at)

    def absolute(self, opening: str, closing: str) -> Node:
        at = self.expect(opening).at
        if self.peek().key == "|":
            self.fail("nested bars are ambiguous")
        self.enter()
        self.bars += 1
        node = self.expr()
        self.expect(closing)
        self.bars -= 1
        self.depth -= 1
        return Node("abs", (node,), at)

    def left(self) -> Node:
        at = self.expect(r"\left").at
        opening = self.take()
        closing = OPEN_DELIMITERS.get(opening.key)
        if closing is None:
            self.fail("this delimiter is not read", opening.at)
        self.enter()
        bars, self.bars = self.bars, 1 if opening.key == "|" else 0
        differential, self.differential = self.differential, False
        node = self.expr()
        self.expect(r"\right")
        self.expect(closing)
        self.bars, self.differential = bars, differential
        self.depth -= 1
        return Node("abs", (node,), at) if opening.key in ("|", r"\lvert") else node

    def root(self, at: int) -> Node:
        index = None
        if self.peek().key == "[":
            self.take()
            index = self.group("]")
        radicand = self.argument()
        if index is None:
            return Node("sqrt", (radicand,), at)
        return Node("root", (index, radicand), at)

    def fraction(self, at: int) -> Node:
        derivative = self.derivative_head()
        if derivative is not None:
            var, order = derivative
            return Node("deriv", (var, order, self.operand("derivative")), at)
        top = self.argument()
        return Node("div", (top, self.argument()), at)

    def derivative_head(self) -> tuple[str, int] | None:
        """``\\frac{d}{dx}`` or ``\\frac{d^2}{dx^2}``. Other forms are read as fractions."""
        start = self.peek().at
        head = re.compile(
            r"\{\s*d\s*(?:\^\{?([1-9])\}?)?\s*\}\s*\{\s*d\s*(\\theta|[A-Za-z])\s*"
            r"(?:\^\{?([1-9])\}?)?\s*\}"
        ).match(self.tex, start)
        if head is None:
            return None
        if head[1] != head[3]:
            self.fail("the orders of this derivative do not agree", start)
        self.pos = head.end()
        return head[2].lstrip("\\"), int(head[1] or 1)

    def operand(self, what: str) -> Node:
        """The single term a derivative, sum or limit applies to."""
        node = self.term()
        if self.peek().key in ("+", "-"):
            self.fail(f"it is unclear whether the {what} covers this; add brackets")
        return node

    def function(self, name: str, at: int) -> Node:
        power = base = None
        if name == "log":
            if not self.accept("_"):
                self.fail(r"\log needs a base", at)
            base = self.argument()
        if self.peek().key == "^":
            self.take()
            exponent = self.argument()
            if exponent.op == "neg" and _integer(exponent.args[0]) == 1:
                if name not in INVERSES:
                    self.fail("an inverse of this function is not read", at)
                name = INVERSES[name]
            elif (_integer(exponent) or 0) >= 2:
                power = exponent
            else:
                self.fail("this function power is not read", at)
        argument = self.function_argument(at)
        node = Node("log", (base, argument), at) if name == "log" else Node(name, (argument,), at)
        return node if power is None else Node("pow", (node, power), at)

    def function_argument(self, at: int) -> Node:
        token = self.peek()
        key = token.key
        after_left = self.token_at(token.end).key if key == r"\left" else ""
        if key in ("(", "[", "{", r"\left", "|", r"\lvert", r"\{"):
            node = self.primary()
            if self.peek().key == "^":
                self.fail("it is unclear whether the power applies to the function")
            if self.peek().key in ("(", r"\left") and after_left not in ("|", r"\lvert"):
                self.fail("it is unclear where the function argument ends")
            return node
        if key in (r"\frac", r"\dfrac", r"\tfrac", r"\sqrt"):
            node = self.primary()
            if self.peek().key == "^" or self.starts_factor(self.peek()):
                self.fail("it is unclear where the function argument ends")
            return node
        # An unbracketed argument: a number and letters, as in \sin 2x or \ln 3\pi t^2.
        node = None
        letters: set[str] = set()
        while True:
            token = self.peek()
            if token.kind == "char" and token.value.isascii() and token.value.isdigit():
                if node is not None:
                    self.fail("a number follows a factor with no operator")
                part = self.number()
            elif token.kind == "char" and token.value.isascii() and token.value.isalpha():
                if self.differential and self.differential_at(token) is not None:
                    break
                self.take()
                if token.value == "d" and self.peek().value.isalpha():
                    self.fail("d before a letter is differential notation", token.at)
                if token.value == "e":
                    part = Node("const", ("e",), token.at)
                else:
                    name = token.value + self.subscript()
                    part = Node("var", (name,), token.at)
            elif token.kind == "cmd" and token.value == "pi":
                self.take()
                part = Node("const", ("pi",), token.at)
            elif token.kind == "cmd" and token.value in GREEK:
                self.take()
                part = Node("var", (token.value,), token.at)
            else:
                break
            if part.op == "const" and part.args[0] == "e" and node is not None:
                self.fail("e may not belong to the function; use brackets", token.at)
            if part.op == "var":
                if part.args[0] in letters:
                    self.fail("a repeated letter may end the argument; use brackets", token.at)
                letters.add(part.args[0])
            if self.peek().key == "^":
                part = self.power(part)
            node = part if node is None else Node("mul", (node, part), token.at)
        if node is None:
            self.fail("the function has no readable argument", at)
        unclear = ("(", "[", "{", "/", "!", r"\div", r"\lvert")
        unclear += (r"\left", r"\frac", r"\dfrac", r"\tfrac", r"\sqrt")
        # A bar ends an argument only when it closes bars that are already open.
        if self.peek().key in unclear or (self.peek().key == "|" and not self.bars):
            self.fail("it is unclear where the function argument ends; use brackets")
        return node

    def scripts(self, what: str) -> tuple[int, int]:
        """Positions of the ``_`` and ``^`` arguments of an integral or sum, in either order."""
        found: dict[str, int] = {}
        for _ in range(2):
            key = self.peek().key
            if key not in ("_", "^") or key in found:
                self.fail(f"a {what} needs a lower and an upper bound")
            self.take()
            found[key] = self.pos
            self.skip_argument()
        return found["_"], found["^"]

    def skip_argument(self) -> None:
        token = self.take()
        if token.key != "{":
            return
        depth = 1
        while depth:
            token = self.take()
            if token.kind == "eof":
                self.fail("a brace is not closed")
            depth += {"{": 1, "}": -1}.get(token.value if token.kind == "char" else "", 0)

    def bound_at(self, start: int) -> Node:
        saved, self.pos = self.pos, start
        node = self.argument()
        self.pos = saved
        return node

    def integrand(self) -> tuple[Node, str]:
        self.enter()
        bars, self.bars = self.bars, 0
        differential, self.differential = self.differential, True
        if self.differential_at(self.peek()) is not None:
            body = Node("num", (Fraction(1),), self.peek().at)
        else:
            body = self.expr()
        found = self.differential_at(self.peek())
        if found is None:
            self.fail("the integral has no differential such as dx")
        var, self.pos = found
        self.bars, self.differential = bars, differential
        self.depth -= 1
        return body, var

    def integral(self, at: int) -> Node:
        low_at, high_at = self.scripts("definite integral")
        low, high = self.bound_at(low_at), self.bound_at(high_at)
        body, var = self.integrand()
        return Node("int", (var, low, high, body), at)

    def series(self, at: int) -> Node:
        low_at, high_at = self.scripts("sum")
        head = re.compile(r"\s*\{\s*([A-Za-z])\s*=").match(self.tex, low_at)
        if head is None:
            self.fail("a sum needs an index such as n=1", low_at)
        saved, self.pos = self.pos, head.end()
        low = self.group("}")
        self.pos = saved
        high = self.bound_at(high_at)
        return Node("sum", (head[1], low, high, self.operand("sum")), at)

    def limit_of(self, at: int) -> Node:
        self.expect("_", "a subscript such as x \\to 0")
        self.expect("{")
        token = self.take()
        if token.kind == "char" and token.value.isascii() and token.value.isalpha():
            var = token.value
        elif token.kind == "cmd" and token.value in GREEK:
            var = token.value
        else:
            self.fail("a limit needs a variable", token.at)
        if self.take().key not in (r"\to", r"\rightarrow"):
            self.fail(r"expected \to", token.end)
        # A trailing ^+ or ^- names the side, so cut it off before reading the target.
        start = self.pos
        depth = 0
        while True:
            token = self.take()
            if token.kind == "eof":
                self.fail("a brace is not closed")
            if token.key == "}" and depth == 0:
                break
            depth += {"{": 1, "}": -1}.get(token.key, 0)
        inner = self.tex[start : token.at]
        side = re.search(r"\^\s*(?:\{\s*([+-])\s*\}|([+-]))\s*$", inner)
        end = start + (side.start() if side else len(inner))
        sub = _Parser(self.tex[:end])
        sub.pos = start
        target = sub.expr()
        sub.finish()
        direction = 0
        if side:
            direction = 1 if (side[1] or side[2]) == "+" else -1
        return Node("lim", (var, target, direction, self.operand("limit")), at)

    def cases(self) -> Node:
        at = self.expect(r"\begin").at
        if not self.tex.startswith("{cases}", self.pos):
            self.fail("only the cases environment is read", at)
        self.pos += len("{cases}")
        rows: list[tuple] = []
        while True:
            value = self.expr()
            self.accept(",")
            self.expect("&")
            rows.append((value, self.condition()))
            if self.accept(r"\\") and self.peek().key != r"\end":
                continue
            self.expect(r"\end")
            if not self.tex.startswith("{cases}", self.pos):
                self.fail("cases does not end here")
            self.pos += len("{cases}")
            return Node("cases", tuple(rows), at)

    def condition(self) -> tuple:
        """``x < 2``, ``1 < x \\le 3``, ``\\text{if } x = 0`` or ``\\text{otherwise}``."""
        word = re.compile(r"\s*\\text\{\s*(if|for|otherwise)?\s*\}").match(self.tex, self.pos)
        if word:
            self.pos = word.end()
            if word[1] == "otherwise":
                self.accept(",")
                return ()
        parts: list = [self.expr()]
        while self.peek().key in RELATIONS:
            parts.append(RELATIONS[self.take().key])
            parts.append(self.expr())
        if len(parts) not in (3, 5):
            self.fail("this condition is not read")
        self.accept(",")
        return tuple(parts)

    def finish(self) -> None:
        if self.peek().kind != "eof":
            self.fail(f"unexpected {self.peek().key!r}")


def _integer(node: Node) -> int | None:
    if node.op == "num" and node.args[0].denominator == 1:
        return node.args[0].numerator
    return None


def _plain_integer(node: Node) -> bool:
    if node.op == "neg":
        return _plain_integer(node.args[0])
    return _integer(node) is not None


def _numeric_fraction(node: Node) -> bool:
    return node.op == "div" and all(_integer(part) is not None for part in node.args)


def _free(node: Node) -> set[str]:
    if node.op == "var":
        return {node.args[0]}
    if node.op in ("int", "sum"):
        var, low, high, body = node.args
        return _free(low) | _free(high) | (_free(body) - {var})
    if node.op == "lim":
        var, target, _, body = node.args
        return _free(target) | (_free(body) - {var})
    if node.op == "deriv":
        var, _, body = node.args
        return _free(body) | {var}
    if node.op == "cases":
        found: set[str] = set()
        for value, condition in node.args:
            found |= _free(value)
            for part in condition[::2]:
                found |= _free(part)
        return found
    found = set()
    for child in node.args:
        if isinstance(child, Node):
            found |= _free(child)
    return found


# -- evaluation ---------------------------------------------------------------


def _real(value, what: str = "the value"):
    if isinstance(value, mpmath.mpc):
        if value.imag != 0:
            raise ReadError(f"{what} is not real")
        value = value.real
    value = mpmath.mpf(value)
    if not mpmath.isfinite(value):
        raise ReadError(f"{what} is not finite")
    return value


def _precise():
    """At least DPS digits, and never fewer than the caller is using.

    A finite difference raises the precision; an integral or series inside it must keep it, or
    both sides of the difference round to the same number.
    """
    return mpmath.workdps(max(mpmath.mp.dps, DPS))


def close(first, second) -> bool:
    """True when two numbers are equal within TOLERANCE, False when clearly apart.

    Raises when they are neither: a difference under ten tolerances proves nothing either way.
    """
    with _precise():
        first, second = _mpf(first), _mpf(second)
        scale = max(mpmath.mpf(1), abs(first), abs(second))
        gap = abs(first - second) / scale
        if gap <= TOLERANCE:
            return True
        if gap > 10 * TOLERANCE:
            return False
    raise ReadError(f"{first} and {second} are too close to call")


def _integers(*values) -> list[int]:
    found = []
    for value in values:
        if value != int(value) or value < 0 or value > 100_000:
            raise ReadError("factorials and binomials take small non-negative integers")
        found.append(int(value))
    return found


_CALLS: dict[str, Callable] = {
    "sin": mpmath.sin,
    "cos": mpmath.cos,
    "tan": mpmath.tan,
    "sec": mpmath.sec,
    "csc": mpmath.csc,
    "cot": mpmath.cot,
    "arcsin": mpmath.asin,
    "arccos": mpmath.acos,
    "arctan": mpmath.atan,
    "sinh": mpmath.sinh,
    "cosh": mpmath.cosh,
    "tanh": mpmath.tanh,
    "ln": mpmath.log,
    "exp": mpmath.exp,
    "sqrt": mpmath.sqrt,
}
_HOLDS = {
    "=": lambda a, b: a == b,
    "!=": lambda a, b: a != b,
    "<": lambda a, b: a < b,
    "<=": lambda a, b: a <= b,
    ">": lambda a, b: a > b,
    ">=": lambda a, b: a >= b,
}


def _value(node: Node, env: dict):
    """The node's value as an mpf at the current precision."""
    op, args = node.op, node.args
    try:
        if op == "num":
            return mpmath.mpf(args[0].numerator) / args[0].denominator
        if op == "var":
            if args[0] not in env:
                raise ReadError(f"no value for {args[0]}")
            return env[args[0]]
        if op == "const":
            if args[0] == "inf":
                return mpmath.inf
            return +mpmath.pi if args[0] == "pi" else +mpmath.e
        if op == "neg":
            return -_value(args[0], env)
        if op in ("add", "sub", "mul", "div"):
            left, right = _value(args[0], env), _value(args[1], env)
            if op == "add":
                return left + right
            if op == "sub":
                return left - right
            return left * right if op == "mul" else left / right
        if op == "pow":
            base, exponent = _value(args[0], env), _value(args[1], env)
            if base == 0 and exponent <= 0:
                raise ReadError("zero to a power that is not positive")
            return _real(mpmath.power(base, exponent), "the power")
        if op == "abs":
            return abs(_value(args[0], env))
        if op == "deg":
            return _value(args[0], env) * mpmath.pi / 180
        if op == "log":
            base, argument = _value(args[0], env), _value(args[1], env)
            if base <= 0 or base == 1 or argument <= 0:
                raise ReadError("logarithm outside its domain")
            return mpmath.log(argument) / mpmath.log(base)
        if op == "ln" and _value(args[0], env) <= 0:
            raise ReadError("logarithm outside its domain")
        if op in _CALLS:
            return _real(_CALLS[op](_value(args[0], env)), f"the {op}")
        if op == "root":
            index, radicand = _value(args[0], env), _value(args[1], env)
            (order,) = _integers(index)
            if order < 2 or (radicand < 0 and order % 2 == 0):
                raise ReadError("root outside its domain")
            magnitude = mpmath.root(abs(radicand), order)
            return -magnitude if radicand < 0 else magnitude
        if op == "fact":
            return mpmath.factorial(*_integers(_value(args[0], env)))
        if op == "binom":
            return mpmath.binomial(*_integers(_value(args[0], env), _value(args[1], env)))
        if op == "cases":
            matches = [value for value, condition in args if condition and _holds(condition, env)]
            if not matches:
                matches = [value for value, condition in args if not condition]
            if len(matches) != 1:
                raise ReadError("the cases do not give exactly one value here")
            return _value(matches[0], env)
        if op == "int":
            var, low, high, body = args
            return integral(
                lambda t: _value(body, {**env, var: t}),
                _value(low, env),
                _value(high, env),
                points=_breakpoints(body, var, env, _value(low, env), _value(high, env)),
            )
        if op == "sum":
            var, low, high, body = args
            return series(
                lambda n: _value(body, {**env, var: n}), _value(low, env), _value(high, env)
            )
        if op == "lim":
            var, target, side, body = args
            return limit(lambda t: _value(body, {**env, var: t}), _value(target, env), side)
        if op == "deriv":
            var, order, body = args
            if var not in env:
                raise ReadError(f"no value for {var}")
            return derivative(lambda t: _value(body, {**env, var: t}), env[var], order)
    except ZeroDivisionError:
        raise ReadError("division by zero") from None
    raise ReadError(f"cannot evaluate {op}")


def _holds(condition: tuple, env: dict) -> bool:
    values = [_value(part, env) for part in condition[::2]]
    return all(
        _HOLDS[operator](values[i], values[i + 1]) for i, operator in enumerate(condition[1::2])
    )


def _exact(node: Node, env: dict) -> Fraction:
    """The node's value as an exact fraction, for arithmetic that stays rational."""
    op, args = node.op, node.args
    if op == "num":
        return args[0]
    if op == "var":
        if args[0] not in env:
            raise ReadError(f"no value for {args[0]}")
        return env[args[0]]
    if op == "neg":
        return -_exact(args[0], env)
    if op == "abs":
        return abs(_exact(args[0], env))
    if op in ("add", "sub", "mul", "div", "pow"):
        left, right = _exact(args[0], env), _exact(args[1], env)
        if op == "add":
            return left + right
        if op == "sub":
            return left - right
        if op == "mul":
            return left * right
        if op == "div":
            if right == 0:
                raise ReadError("division by zero")
            return left / right
        if right.denominator != 1 or abs(right) > 1000 or (left == 0 and right <= 0):
            raise ReadError("this power is not exact")
        return left ** int(right)
    if op in ("sqrt", "root"):
        order = 2 if op == "sqrt" else _integers(_exact(args[0], env))[0]
        radicand = _exact(args[-1], env)
        if order >= 2 and radicand >= 0:
            parts = [_iroot(radicand.numerator, order), _iroot(radicand.denominator, order)]
            if None not in parts:
                return Fraction(*parts)
        raise ReadError("this root is not exact")
    if op == "fact":
        return Fraction(math.factorial(*_integers(_exact(args[0], env))))
    if op == "binom":
        return Fraction(math.comb(*_integers(_exact(args[0], env), _exact(args[1], env))))
    raise ReadError(f"{op} has no exact value")


def _iroot(value: int, order: int) -> int | None:
    with mpmath.workdps(max(DPS, len(str(value)) + 10)):
        found = int(mpmath.nint(mpmath.root(value, order)))
    return found if found**order == value else None


# A formula's value depends only on the precision and the arguments, and a solver asks for the same
# points again: it runs once more with the options reversed, and it tries every option.
_values: dict[tuple, mpmath.mpf] = {}
_MOST_VALUES = 500_000


def forget() -> None:
    """Drop the values kept, so that one question's do not stay for the next."""
    _values.clear()


class Expr:
    """A read formula. Call it with its variables, by name or in alphabetical order."""

    def __init__(self, tex: str, node: Node) -> None:
        self.tex = tex
        self.node = node
        self.variables = tuple(sorted(_free(node)))

    def _bind(self, args: Sequence, kwargs: dict) -> dict:
        if args and (kwargs or len(args) != len(self.variables)):
            raise TypeError(f"{self.tex!r} takes {self.variables}")
        given = dict(zip(self.variables, args)) if args else kwargs
        missing = set(self.variables) - set(given)
        if missing:
            raise TypeError(f"{self.tex!r} needs {sorted(missing)}")
        return given

    def __call__(self, *args, **kwargs):
        given = self._bind(args, kwargs)
        with _precise():
            env = {name: _mpf(value) for name, value in given.items()}
            key = (self, mpmath.mp.prec, *(env[name]._mpf_ for name in self.variables))
            found = _values.get(key)
            if found is None:
                if len(_values) >= _MOST_VALUES:
                    _values.clear()
                found = _values[key] = _real(_value(self.node, env))
            return found

    def exact(self, *args, **kwargs) -> Fraction:
        given = self._bind(args, kwargs)
        return _exact(self.node, {name: Fraction(value) for name, value in given.items()})


def _mpf(value):
    if isinstance(value, Fraction):
        return mpmath.mpf(value.numerator) / value.denominator
    return mpmath.mpf(value)


@lru_cache(maxsize=4096)
def read_expr(tex: str) -> Expr:
    parser = _Parser(tex)
    node = parser.expr()
    parser.finish()
    if node.op == "const" and node.args[0] == "inf":
        raise ReadError("infinity is not a value", 0, tex)
    return Expr(tex, node)


def infinity(tex: str) -> int:
    """1 or -1 where ``tex`` is nothing but an infinity, however it is signed or bracketed
    (``\\infty``, ``+\\infty``, ``-(-\\infty)``); else 0."""
    parser = _Parser(tex)
    try:
        node = parser.expr()
        parser.finish()
    except ReadError:
        return 0
    sign = 1
    while node.op == "neg":
        sign, node = -sign, node.args[0]
    return sign if node.op == "const" and node.args[0] == "inf" else 0


def read_relation(tex: str) -> tuple[Expr, str, Expr]:
    """``lhs = rhs`` or an inequality, as (left, operator, right). One relation only."""
    parser = _Parser(tex)
    left = parser.expr()
    token = parser.take()
    if token.key not in RELATIONS:
        parser.fail("expected = or an inequality", token.at)
    right = parser.expr()
    parser.finish()
    return Expr(tex, left), RELATIONS[token.key], Expr(tex, right)


def read_equation(tex: str) -> tuple[Expr, Expr]:
    left, operator, right = read_relation(tex)
    if operator != "=":
        raise ReadError("expected an equation", 0, tex)
    return left, right


_HEAD = re.compile(
    r"\s*(?:([A-Za-z])('{0,2})\s*(?:\\left\s*)?\(\s*(\\theta|[A-Za-z])\s*(?:\\right\s*)?\)"
    r"|([A-Za-z](?:_\{[A-Za-z0-9]+\}|_[A-Za-z0-9])?))\s*="
)


def read_function(tex: str) -> tuple[str, str, Expr]:
    """``f(x) = ...``, ``y = ...`` or ``a_n = ...`` as (name, variable, formula)."""
    head = _HEAD.match(tex)
    if head is None:
        raise ReadError("expected a definition such as f(x) = ...", 0, tex)
    parser = _Parser(tex)
    parser.pos = head.end()
    node = parser.expr()
    parser.finish()
    body = Expr(tex, node)
    if head[1]:
        name, var = head[1] + head[2], head[3].lstrip("\\")
    else:
        name = head[4].replace("{", "").replace("}", "")
        if "_" in name and name.split("_")[1] in body.variables:
            var = name.split("_")[1]
        elif len(body.variables) == 1:
            var = body.variables[0]
        else:
            raise ReadError(f"which variable {name} depends on is unclear", 0, tex)
    return name, var, body


_POINT = re.compile(
    r"\s*([A-Za-z])\s*('*|\^\s*\\prime|\^\s*\{(?:\s*\\prime)+\s*\})\s*(?=\(|\\left\s*\()"
)


def read_point(tex: str) -> tuple[str, int, Expr]:
    """``f'(2)`` or ``g''(-1)`` as (name, order, argument). ``f(2)`` has order 0."""
    head = _POINT.match(tex)
    if head is None:
        raise ReadError("expected a value such as f'(2)", 0, tex)
    parser = _Parser(tex)
    parser.pos = head.end()
    node = parser.primary()
    parser.finish()
    order = head[2].count("'") + head[2].count("prime")
    return head[1], order, Expr(tex, node)


def read_ode(tex: str) -> Expr:
    """The right side of ``\\frac{dy}{dx} = ...``, a function of x and y."""
    head = re.match(r"\s*\\[dt]?frac\s*\{\s*d([A-Za-z])\s*\}\s*\{\s*d([A-Za-z])\s*\}\s*=", tex)
    if head is None:
        raise ReadError(r"expected \frac{dy}{dx} = ...", 0, tex)
    parser = _Parser(tex)
    parser.pos = head.end()
    node = parser.expr()
    parser.finish()
    return Expr(tex, node)


def read_tuple(tex: str) -> tuple[Expr, ...]:
    """A point ``(3, -2)`` or a vector ``\\langle t^2, 1 \\rangle``."""
    parser = _Parser(tex)
    sized = parser.accept(r"\left")
    opening = parser.take()
    closing = {"(": ")", r"\langle": r"\rangle"}.get(opening.key)
    if closing is None:
        parser.fail("expected a point or vector", opening.at)
    parts = [parser.expr()]
    while parser.accept(","):
        parts.append(parser.expr())
    if sized:
        parser.expect(r"\right")
    parser.expect(closing)
    parser.finish()
    if len(parts) < 2:
        raise ReadError("a point or vector has at least two parts", 0, tex)
    return tuple(Expr(tex, part) for part in parts)


def read_integrand(tex: str) -> tuple[Expr, str]:
    """``\\int f(x) \\, dx`` without bounds, as (integrand, variable)."""
    parser = _Parser(tex)
    parser.expect(r"\int")
    body, var = parser.integrand()
    parser.finish()
    return Expr(tex, body), var


def _construct(tex: str, op: str, what: str) -> Expr:
    found = read_expr(tex)
    if found.node.op != op:
        raise ReadError(f"expected {what}", 0, tex)
    return found


def read_integral(tex: str) -> mpmath.mpf:
    return _construct(tex, "int", "a definite integral")()


def read_sum(tex: str) -> mpmath.mpf:
    return _construct(tex, "sum", "a sum")()


def read_limit(tex: str) -> mpmath.mpf:
    return _construct(tex, "lim", "a limit")()


def read_derivative(tex: str) -> Expr:
    """``\\frac{d}{dx}(...)`` as a function that differentiates numerically."""
    return _construct(tex, "deriv", "a derivative")


# -- numeric tools, also for solvers ------------------------------------------


def derivative(function: Callable, at, order: int = 1) -> mpmath.mpf:
    """The derivative at a point, refused where the two sides disagree."""
    with _precise():
        at = _mpf(at)
        right = _real(mpmath.diff(function, at, order, direction=1), "the derivative")
        left = _real(mpmath.diff(function, at, order, direction=-1), "the derivative")
        if abs(left - right) > mpmath.mpf("1e-25") * max(1, abs(left)):
            raise ReadError(f"not differentiable at {at}")
        # A coarse difference must say the same, or the fine one was lost to rounding.
        step = mpmath.mpf("1e-12")
        coarse = mpmath.fsum(
            (-1) ** k * math.comb(order, k) * function(at + (mpmath.mpf(order) / 2 - k) * step)
            for k in range(order + 1)
        ) / (step**order)
        if abs(coarse - right) > mpmath.mpf("1e-8") * max(1, abs(right)):
            raise ReadError(f"the derivative at {at} could not be confirmed")
        return right


def _breakpoints(body: Node, var: str, env: dict, low, high) -> list:
    """Where an integrand may have a corner: zeros under bars and the edges of cases."""
    inner: list[Node] = []
    edges: list[Node] = []

    def walk(node: Node) -> None:
        if node.op == "abs" and var in _free(node):
            inner.append(node.args[0])
        if node.op == "cases":
            for _, condition in node.args:
                parts = condition[::2]
                edges.extend(part for part in parts if var not in _free(part))
        for child in node.args:
            if isinstance(child, Node):
                walk(child)
            elif isinstance(child, tuple):
                for part in child:
                    if isinstance(part, Node):
                        walk(part)
                    elif isinstance(part, tuple):
                        for piece in part:
                            if isinstance(piece, Node):
                                walk(piece)

    walk(body)
    if not (inner or edges):
        return []
    if not (mpmath.isfinite(low) and mpmath.isfinite(high)):
        raise ReadError("corners on an unbounded integral are not handled")
    points = [_value(edge, env) for edge in edges]
    for node in inner:
        points.extend(roots(lambda t: _value(node, {**env, var: t}), low, high))
    first, last = sorted((low, high))
    return sorted({p for p in points if first < p < last}, reverse=low > high)


def integral(function: Callable, low, high, points: Sequence = ()) -> mpmath.mpf:
    """Quadrature over [low, high]; ``points`` splits it at corners.

    Two different subdivisions must agree and report a small error, or the integral is refused.
    """
    with _precise():
        low, high = _mpf(low), _mpf(high)
        if low == high:
            return mpmath.mpf(0)
        knots = [low, *points, high]
        refined = [knots[0]]
        for left, right in zip(knots, knots[1:]):
            if mpmath.isfinite(left) and mpmath.isfinite(right):
                refined.append(left + (right - left) * mpmath.mpf("0.3819"))
            elif mpmath.isfinite(left):
                refined.append(left + 2)
            elif mpmath.isfinite(right):
                refined.append(right - 2)
            else:
                refined.append(mpmath.mpf("0.3819"))
            refined.append(right)
        results = []
        for subdivision in (knots, refined):
            try:
                value, error = mpmath.quad(function, subdivision, error=True)
            except ZeroDivisionError:
                raise ReadError("the integrand is undefined inside the interval") from None
            value = _real(value, "the integral")
            if error > mpmath.mpf("1e-22") * max(1, abs(value)):
                raise ReadError("the integral does not converge to the needed accuracy")
            results.append(value)
        if abs(results[0] - results[1]) > mpmath.mpf("1e-22") * max(1, abs(results[0])):
            raise ReadError("the integral does not converge")
        return results[1]


# (method, first batch, most terms). Every batch is one first batch longer than the one before, so
# a method looks after 10, 30, 60, ... terms (11, 33, 66, ...; 7, 21, 42, ...). nsum takes a batch
# that ends on a zero term for convergence, strict or not. series() refuses zero terms before it
# gets there, and the different sizes keep two methods from stopping at the same place.
_METHODS = (("levin", 10, None), ("r+s", 11, None), ("euler-maclaurin", 7, 60))


def series(term: Callable, low, high) -> mpmath.mpf:
    """A finite or infinite sum. An infinite one must be seen to converge."""
    with _precise():
        low = _mpf(low)
        high = _mpf(high)
        if low != int(low):
            raise ReadError("a sum starts at an integer")
        start = int(low)
        if mpmath.isfinite(high):
            if high != int(high) or not 0 <= int(high) - start < 100_000:
                raise ReadError("a sum needs an integer upper bound not far above the lower")
            total = mpmath.fsum(
                _real(term(mpmath.mpf(n)), "a term") for n in range(start, int(high) + 1)
            )
            return _real(total, "the sum")
        _check_decay(term, start)
        _check_gaps(term, start)
        found: list = []
        for method, batch, most in _METHODS:
            try:
                value = mpmath.nsum(
                    term,
                    [start, mpmath.inf],
                    method=method,
                    strict=True,
                    steps=range(batch, 10**9, batch),
                    maxterms=most or mpmath.mp.dps * 10,
                )
            except mpmath.mp.NoConvergence:
                continue
            value = _real(value, "the sum")
            for other in found:
                if abs(value - other) <= mpmath.mpf("1e-22") * max(1, abs(value)):
                    return value
            found.append(value)
        raise ReadError("the series does not converge to the needed accuracy")


def _check_gaps(term: Callable, start: int) -> None:
    """Refuse a zero term, or one vanishing beside its neighbours, among the first sixty."""
    sizes = [abs(_real(term(mpmath.mpf(start + i)), "a term")) for i in range(61)]
    for i in range(60):
        if sizes[i] <= max(sizes[max(i - 1, 0)], sizes[i + 1]) * mpmath.mpf("1e-40"):
            raise ReadError(
                f"the term at n = {start + i} is zero or nearly so, which can pass for "
                "convergence: give the closed form, or start the sum after that term"
            )


def _check_decay(term: Callable, start: int) -> None:
    """Refuse a series whose terms do not fall fast enough to be sure it converges.

    Alternating terms need only shrink towards zero. Others must shrink faster than about
    n to the power -1.3 (the harmonic series and 1/(n ln n) are refused).
    """
    base = max(start, 0) + 10_000

    def size(n: int):
        return _real(term(mpmath.mpf(n)), "a term")

    near = [size(base + i) for i in range(4)]
    far = [size(2 * base + i) for i in range(4)]
    biggest_near = max(map(abs, near))
    biggest_far = max(map(abs, far))
    if biggest_near == 0:
        raise ReadError("cannot see whether the series converges")
    alternating = all(a * b < 0 for a, b in zip(near, near[1:])) and all(
        a * b < 0 for a, b in zip(far, far[1:])
    )
    limit_ratio = mpmath.mpf("0.95") if alternating else mpmath.mpf("0.4")
    if biggest_far >= biggest_near * limit_ratio or biggest_near > mpmath.mpf("0.1"):
        raise ReadError("the series is divergent or converges too slowly to be sure")


def limit(function: Callable, target, side: int = 0) -> mpmath.mpf:
    """The limit at ``target`` (or infinity), from samples that must settle.

    ``side`` is 1 from above, -1 from below, 0 both ways. Samples use uneven factors so that a
    function which oscillates cannot look steady by landing on the same phase.
    """
    with mpmath.workdps(200):
        target = mpmath.mpf(target)
        factors = (mpmath.mpf(1), mpmath.sqrt(2), 1 / mpmath.sqrt(3))
        if mpmath.isinf(target):
            sign = 1 if target > 0 else -1
            samples = [sign * f * mpmath.mpf(10) ** k for k in (30, 37) for f in factors]
        else:
            sides = (side,) if side else (1, -1)
            samples = [
                target + s * f * mpmath.mpf(10) ** -k
                for s in sides
                for k in (30, 37)
                for f in factors
            ]
        values = []
        for sample in samples:
            try:
                values.append(_real(function(sample), "a sample near the limit"))
            except ZeroDivisionError:
                raise ReadError("undefined next to the limit point") from None
        scale = max(1, abs(values[-1]))
        if max(values) - min(values) > mpmath.mpf("1e-24") * scale:
            raise ReadError("the limit does not settle")
        result = values[-1]
        # A limit of zero arrives as a tiny number.
        return mpmath.mpf(0) if abs(result) < mpmath.mpf("1e-24") else result


def roots(function: Callable, low, high, samples: int = 200) -> list[mpmath.mpf]:
    """Every root in [low, high] found by a sign change between samples.

    A dip to nearly zero without a sign change (a double root, or two roots between samples) is
    refused rather than missed.
    """
    with _precise():
        low, high = sorted((_mpf(low), _mpf(high)))
        step = (high - low) / samples
        xs = [low + i * step for i in range(samples)] + [high]
        ys = [_real(function(x), "a sample") for x in xs]
        found = [x for x, y in zip(xs, ys) if y == 0]
        for i in range(samples):
            if ys[i] * ys[i + 1] < 0:
                found.append(_bisect(function, xs[i], xs[i + 1], ys[i]))
        for i in range(1, samples):
            left, here, right = ys[i - 1], ys[i], ys[i + 1]
            if here and left * here > 0 and right * here > 0:
                if abs(here) <= abs(left) and abs(here) <= abs(right):
                    if _lowest(function, xs[i - 1], xs[i + 1]) < mpmath.mpf("1e-9"):
                        raise ReadError(f"a root may be missed near {mpmath.nstr(xs[i], 8)}")
        return sorted(found)


def root(function: Callable, low, high) -> mpmath.mpf:
    """The one root in [low, high]."""
    found = roots(function, low, high)
    if len(found) != 1:
        raise ReadError(f"expected one root, found {len(found)}")
    return found[0]


def _bisect(function: Callable, low, high, low_value):
    for _ in range(170):
        middle = (low + high) / 2
        value = function(middle)
        if value == 0:
            return middle
        if (value < 0) == (low_value < 0):
            low = middle
        else:
            high = middle
    return (low + high) / 2


def _lowest(function: Callable, low, high):
    """The smallest |f| found by ternary search between low and high."""
    for _ in range(80):
        first, second = low + (high - low) / 3, high - (high - low) / 3
        if abs(function(first)) < abs(function(second)):
            high = second
        else:
            low = first
    return abs(function(low))


def same(first: Callable, second: Callable, points: Sequence) -> bool:
    """Whether two one-variable functions agree at every point. Doubt raises."""
    with _precise():
        return all([close(first(x), second(x)) for x in points])
