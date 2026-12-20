"""The closed TeX subset of schema-v2 content (#342, ADR 0005).

This mirrors ``app/src/content/math.ts`` so the compiler refuses exactly the formulas the app
would refuse to load. ``app/src/content/math-corpus.json`` holds both implementations to the same
verdicts. Only validation lives here: the app parses again at load time and draws the formula as
native MathML.

A formula is either the ``tex`` of a ``math-inline`` or ``math-display`` block, or a span of a
content string between ``\\(`` and ``\\)`` (inline) or ``\\[`` and ``\\]`` (display). Outside
math those four pairs are reserved and every other backslash is literal prose.
"""

from __future__ import annotations

import re
from dataclasses import dataclass

LIMITS = {"length": 4000, "depth": 32, "rows": 20, "columns": 20}

GREEK = {
    "alpha", "beta", "gamma", "delta", "epsilon", "varepsilon", "zeta", "eta", "theta", "vartheta",
    "iota", "kappa", "lambda", "mu", "nu", "xi", "pi", "rho", "sigma", "tau", "upsilon", "phi",
    "varphi", "chi", "psi", "omega", "Gamma", "Delta", "Theta", "Lambda", "Xi", "Pi", "Sigma",
    "Upsilon", "Phi", "Psi", "Omega",
}  # fmt: skip
ORDINARY = {"infty", "partial", "nabla", "emptyset", "ell"}
OPERATORS = {
    "pm", "mp", "times", "div", "cdot", "circ", "cup", "cap", "setminus", "land", "lor", "le",
    "leq", "ge", "geq", "ne", "neq", "lt", "gt", "approx", "equiv", "sim", "simeq", "cong",
    "propto", "in", "notin", "subset", "subseteq", "supset", "supseteq", "to", "rightarrow",
    "leftarrow", "Rightarrow", "Leftarrow", "Leftrightarrow", "implies", "iff", "mapsto", "perp",
    "parallel", "mid", "forall", "exists", "neg", "angle", "prime", "ldots", "dots", "cdots",
    "vdots", "ddots", "langle", "rangle", "lvert", "rvert", "lVert", "rVert", "lfloor", "rfloor",
    "lceil", "rceil", "{", "}", "|", "%",
}  # fmt: skip
LARGE = {"sum", "prod", "int", "iint", "iiint", "oint"}
FUNCTIONS = {
    "sin", "cos", "tan", "sec", "csc", "cot", "arcsin", "arccos", "arctan", "sinh", "cosh", "tanh",
    "ln", "log", "exp", "det", "gcd", "lim", "max", "min", "sup", "inf",
}  # fmt: skip
SPACES = {",", ":", ";", " ", "quad", "qquad"}
ACCENTS = {"bar", "hat", "vec"}
STRUCTURES = {
    "frac", "dfrac", "tfrac", "binom", "sqrt", "left", "right", "begin", "end", "text", "mathrm",
    "mathbb", "\\",
}  # fmt: skip
ENVIRONMENTS = {"matrix", "pmatrix", "bmatrix", "Bmatrix", "vmatrix", "cases"}
DELIMITERS = {
    "(", ")", "[", "]", "|", ".", "\\{", "\\}", "\\langle", "\\rangle", "\\lvert", "\\rvert",
    "\\lVert", "\\rVert", "\\|", "\\lfloor", "\\rfloor", "\\lceil", "\\rceil",
}  # fmt: skip
ASCII_OPERATORS = set("+-=<>()[]|/,;:!.")
SPACE_CHARS = " \t\n\r"
TEXT_CHAR = re.compile(r"[^\\{}$\x00-\x1f\x7f]")
MATHRM_CHAR = re.compile(r"[A-Za-z0-9 ]")
MATHBB_CHAR = re.compile(r"[A-Z ]")
ENV_CHAR = re.compile(r"[A-Za-z*]")


@dataclass(frozen=True)
class MathProblem:
    code: str
    at: int
    detail: str


class _Problem(Exception):
    def __init__(self, problem: MathProblem) -> None:
        super().__init__(problem.detail)
        self.problem = problem


def _is_letter(ch: str) -> bool:
    return len(ch) == 1 and ("A" <= ch <= "Z" or "a" <= ch <= "z")


def _is_digit(ch: str) -> bool:
    return len(ch) == 1 and "0" <= ch <= "9"


def _describe(ch: str) -> str:
    code = ord(ch)
    return f"U+{code:04X}" if code < 0x20 or code > 0x7E else f"'{ch}'"


def _is_symbol(name: str) -> bool:
    return (
        name in GREEK or name in ORDINARY or name in OPERATORS or name in LARGE or name in FUNCTIONS
    )


def _known(name: str) -> bool:
    return _is_symbol(name) or name in STRUCTURES or name in SPACES or name in ACCENTS


def _utf16(text: str, index: int) -> int:
    """The UTF-16 offset of a code-point index, so positions agree with the app.

    ``surrogatepass`` counts an unpaired surrogate as the one unit it is in the app's strings.
    """
    return len(text[:index].encode("utf-16-le", "surrogatepass")) // 2


def _lone_surrogate(text: str) -> int:
    """The code-point index of the first unpaired surrogate, or -1.

    Such a string is not text: it cannot be encoded, so the compiler and the app both refuse it with
    a diagnostic rather than fail or draw half a character.
    """
    index = 0
    while index < len(text):
        code = ord(text[index])
        if 0xDC00 <= code <= 0xDFFF:
            return index
        if 0xD800 <= code <= 0xDBFF:
            following = ord(text[index + 1]) if index + 1 < len(text) else 0
            if not 0xDC00 <= following <= 0xDFFF:
                return index
            index += 1
        index += 1
    return -1


def _collapse(kinds: list[str]) -> str:
    """The kind of a group or cell from its items' kinds, as the app's tree has it.

    The app keeps a lone item as itself and anything else as a row, so ``{\\,}`` is a space and
    ``{}`` or ``{{}}`` is an empty row: "empty" and "space" survive any number of braces.
    """
    if not kinds:
        return "empty"
    return kinds[0] if len(kinds) == 1 else "row"


# A token is (kind, value, start, end) with kind "cmd", "char" or "eof".
Token = tuple[str, str, int, int]


class _Parser:
    def __init__(self, src: str) -> None:
        self.src = src
        self.at = 0
        self.depth = 0
        self.prime_scripts: list[tuple[list[int], int, int]] = []

    def fail(self, code: str, detail: str, at: int | None = None) -> None:
        raise _Problem(MathProblem(code, self.at if at is None else at, detail))

    def skip_space(self) -> None:
        while self.at < len(self.src) and self.src[self.at] in SPACE_CHARS:
            self.at += 1

    def peek(self) -> Token:
        self.skip_space()
        src, at = self.src, self.at
        if at >= len(src):
            return ("eof", "", at, at)
        ch = src[at]
        if ch != "\\":
            return ("char", ch, at, at + 1)
        if at + 1 >= len(src):
            self.fail("math.syntax", "a backslash ends the formula", at)
        if not _is_letter(src[at + 1]):
            return ("cmd", src[at + 1], at, at + 2)
        end = at + 1
        while end < len(src) and _is_letter(src[end]):
            end += 1
        return ("cmd", src[at + 1 : end], at, end)

    def take(self) -> Token:
        token = self.peek()
        self.at = token[3]
        return token

    def enter(self, at: int) -> None:
        self.depth += 1
        if self.depth > LIMITS["depth"]:
            self.fail("math.limit", "the formula nests too deeply", at)

    def parse(self) -> None:
        if _utf16(self.src, len(self.src)) > LIMITS["length"]:
            self.fail("math.limit", "the formula is too long", 0)
        lone = _lone_surrogate(self.src)
        if lone >= 0:
            self.fail("math.syntax", f"{_describe(self.src[lone])} is half of a character", lone)
        if all(ch in SPACE_CHARS for ch in self.src):
            self.fail("math.syntax", "the formula is empty", 0)
        self.row(lambda token: False)
        rest = self.peek()
        if rest[0] != "eof":
            self.fail("math.syntax", f"unexpected {rest[1]}", rest[2])

    def row(self, stop) -> list[str]:
        """The kinds of the atoms until ``stop`` accepts the next token or the formula ends."""
        kinds: list[str] = []
        while True:
            token = self.peek()
            if token[0] == "eof" or stop(token):
                return kinds
            kinds.append(self.scripted())

    def scripted(self) -> str:
        start = self.peek()
        base = self.primary()
        has_sub = explicit_sup = primed = False
        primes = []
        while True:
            kind, ch, at, _ = self.peek()
            if kind != "char":
                break
            if ch == "'":
                if explicit_sup:
                    self.fail("math.syntax", "a prime follows a superscript", at)
                self.take()
                primed = True
                primes.append(at)
            elif ch == "^":
                if explicit_sup:
                    self.fail("math.syntax", "double superscript", at)
                self.take()
                explicit_sup = True
                sup_at = at
                self.argument("^")
                if primes:
                    self.prime_scripts.append((primes, sup_at, self.at))
            elif ch == "_":
                if has_sub:
                    self.fail("math.syntax", "double subscript", at)
                self.take()
                has_sub = True
                self.argument("_")
            else:
                break
        if not (has_sub or explicit_sup or primed):
            return base
        if base == "space":
            self.fail("math.syntax", "a script needs a base", start[2])
        return "scripts"

    def argument(self, what: str) -> None:
        kind, value, at, _ = self.peek()
        if kind == "eof":
            self.fail("math.syntax", f"{what} needs an argument", at)
        if kind == "char":
            if value == "{":
                self.group()
                return
            self.take()
            if _is_digit(value) or _is_letter(value):
                return
            self.fail("math.syntax", f"put the argument of {what} in braces", at)
        if not _is_symbol(value):
            if _known(value):
                self.fail("math.syntax", f"put the argument of {what} in braces", at)
            self.fail("math.unsupported", f"\\{value}", at)
        self.take()

    def group(self) -> str:
        open_ = self.take()
        self.enter(open_[2])
        kinds = self.row(lambda token: token[0] == "char" and token[1] == "}")
        close = self.take()
        if close[0] != "char" or close[1] != "}":
            self.fail("math.syntax", "a brace is not closed", open_[2])
        self.depth -= 1
        return _collapse(kinds)

    def primary(self) -> str:
        token = self.peek()
        if token[0] == "eof":
            self.fail("math.syntax", "the formula ends early", token[2])
        if token[0] == "char":
            return self.character(token)
        return self.command(token)

    def character(self, token: Token) -> str:
        _, ch, at, _ = token
        if ch == "{":
            return self.group()
        if _is_digit(ch):
            end = at
            while end < len(self.src) and _is_digit(self.src[end]):
                end += 1
            if end + 1 < len(self.src) and self.src[end] == "." and _is_digit(self.src[end + 1]):
                end += 1
                while end < len(self.src) and _is_digit(self.src[end]):
                    end += 1
            self.at = end
            return "mn"
        if _is_letter(ch) or ch in ASCII_OPERATORS:
            self.take()
            return "atom"
        if ch == "}":
            self.fail("math.syntax", "a closing brace has no opening brace", at)
        if ch in "^_'":
            self.fail("math.syntax", "a script needs a base", at)
        if ch == "&":
            self.fail("math.syntax", "& is used outside a matrix or cases", at)
        self.fail("math.unsupported", _describe(ch), at)
        return ""

    def command(self, token: Token) -> str:
        _, name, at, _ = token
        if _is_symbol(name):
            self.take()
            return "atom"
        if name in SPACES:
            self.take()
            return "space"
        self.take()
        self.enter(at)
        self.structure(name, at)
        self.depth -= 1
        return "structure"

    def structure(self, name: str, at: int) -> None:
        if name in ("frac", "dfrac", "tfrac", "binom"):
            self.argument(f"\\{name}")
            self.argument(f"\\{name}")
        elif name == "sqrt":
            kind, ch, open_at, _ = self.peek()
            if kind == "char" and ch == "[":
                self.take()
                index = self.row(lambda token: token[0] == "char" and token[1] == "]")
                close = self.take()
                if close[0] != "char" or close[1] != "]":
                    self.fail("math.syntax", "the root index is not closed", open_at)
                if not index:
                    self.fail("math.syntax", "the root index is empty", open_at)
            self.argument("\\sqrt")
        elif name == "left":
            self.delimiter("\\left")
            self.row(lambda token: token[0] == "cmd" and token[1] == "right")
            right = self.take()
            if right[0] != "cmd" or right[1] != "right":
                self.fail("math.syntax", "\\left has no \\right", at)
            self.delimiter("\\right")
        elif name == "right":
            self.fail("math.syntax", "\\right has no \\left", at)
        elif name == "begin":
            self.environment(at)
        elif name == "end":
            self.fail("math.syntax", "\\end has no \\begin", at)
        elif name == "\\":
            self.fail("math.syntax", "\\\\ is used outside a matrix or cases", at)
        elif name == "text":
            self.braced("\\text", TEXT_CHAR, at)
        elif name == "mathrm":
            if not self.braced("\\mathrm", MATHRM_CHAR, at).strip(" "):
                self.fail("math.syntax", "\\mathrm is empty", at)
        elif name == "mathbb":
            if len(self.braced("\\mathbb", MATHBB_CHAR, at).strip(" ")) != 1:
                self.fail("math.unsupported", "\\mathbb takes one capital letter", at)
        elif name in ACCENTS:
            self.argument(f"\\{name}")
        else:
            self.fail("math.unsupported", f"\\{name}", at)

    def delimiter(self, what: str) -> None:
        kind, value, at, _ = self.take()
        key = value if kind == "char" else f"\\{value}" if kind == "cmd" else ""
        if key not in DELIMITERS:
            code = "math.unsupported" if kind == "cmd" and not _known(value) else "math.syntax"
            self.fail(code, f"{what} needs a delimiter", at)

    def braced(self, what: str, allowed: re.Pattern[str], at: int) -> str:
        open_ = self.take()
        if open_[0] != "char" or open_[1] != "{":
            self.fail("math.syntax", f"{what} needs a braced argument", at)
        start = end = self.at
        while end < len(self.src) and self.src[end] != "}":
            ch = self.src[end]
            if not allowed.fullmatch(ch):
                self.fail("math.unsupported", f"{what} cannot hold {_describe(ch)}", end)
            end += 1
        if end >= len(self.src):
            self.fail("math.syntax", "a brace is not closed", open_[2])
        self.at = end + 1
        return self.src[start:end]

    def environment(self, at: int) -> None:
        env = self.braced("\\begin", ENV_CHAR, at)
        if env not in ENVIRONMENTS:
            self.fail("math.unsupported", f"environment {env}", at)
        rows = 0
        cells = 0
        while True:
            cell = self.row(
                lambda token: (
                    (token[0] == "char" and token[1] == "&")
                    or (token[0] == "cmd" and token[1] in ("\\", "end"))
                )
            )
            cells += 1
            kind, value, token_at, _ = self.take()
            if kind == "eof":
                self.fail("math.syntax", f"\\begin{{{env}}} has no \\end", at)
            if kind == "char":
                if cells >= (2 if env == "cases" else LIMITS["columns"]):
                    self.fail("math.limit", f"too many columns in {env}", token_at)
                continue
            if value == "\\":
                rows += 1
                cells = 0
                if rows > LIMITS["rows"]:
                    self.fail("math.limit", f"too many rows in {env}", token_at)
                continue
            name = self.braced("\\end", ENV_CHAR, token_at)
            if name != env:
                self.fail("math.syntax", f"\\begin{{{env}}} ends with \\end{{{name}}}", token_at)
            # A trailing \\ leaves one empty cell behind; it adds no row.
            if not (cells == 1 and _collapse(cell) == "empty"):
                rows += 1
            break
        if not rows:
            self.fail("math.syntax", f"{env} is empty", at)
        if rows > LIMITS["rows"]:
            self.fail("math.limit", f"too many rows in {env}", at)


def _check(tex: str) -> MathProblem | None:
    """The first problem with one formula, its offset a code-point index into ``tex``."""
    try:
        _Parser(tex).parse()
    except _Problem as error:
        return error.problem
    return None


def check_tex(tex: str) -> MathProblem | None:
    """The formula's first problem, at a UTF-16 offset, or None when it is inside the subset."""
    problem = _check(tex)
    if problem is None:
        return None
    return MathProblem(problem.code, _utf16(tex, problem.at), problem.detail)


def explicit_prime_scripts(tex: str) -> str:
    """Join adjacent apostrophes and an explicit superscript for TeX rendering."""
    parser = _Parser(tex)
    parser.parse()
    edits = []
    for primes, caret, end in parser.prime_scripts:
        edits.extend((at, at + 1, "") for at in primes)
        edits.append((caret + 1, caret + 1, "{" + r"\prime " * len(primes)))
        edits.append((end, end, "}"))
    for start, end, value in sorted(edits, reverse=True):
        tex = tex[:start] + value + tex[end:]
    return tex


def split_math(text: str) -> list[tuple[bool, str, int]] | MathProblem:
    """Formulas of a content string as (display, tex, start), or the first delimiter problem."""
    found: list[tuple[bool, str, int]] = []
    at = 0
    while at < len(text):
        if text[at] != "\\":
            at += 1
            continue
        after = text[at + 1 : at + 2]
        if after in (")", "]"):
            return MathProblem("math.delimiter", _utf16(text, at), f"\\{after} closes no formula")
        if after not in ("(", "["):
            at += 1
            continue
        close = "]" if after == "[" else ")"
        end = at + 2
        stop = -1
        while end < len(text):
            if text[end] != "\\":
                end += 1
                continue
            following = text[end + 1 : end + 2]
            if following == close:
                stop = end
                break
            if following in ("(", "[", ")", "]"):
                return MathProblem(
                    "math.delimiter", _utf16(text, end), f"\\{following} inside \\{after}"
                )
            end += 2
        if stop < 0:
            return MathProblem("math.delimiter", _utf16(text, at), f"\\{after} is not closed")
        found.append((after == "[", text[at + 2 : stop], at))
        at = stop + 2
    return found


def check_math_text(text: str) -> MathProblem | None:
    """The first problem with the formulas of a content string, or None."""
    split = split_math(text)
    if isinstance(split, MathProblem):
        return split
    for _, tex, start in split:
        problem = _check(tex)
        if problem is not None:
            # Code points throughout, then one conversion of the whole offset to UTF-16 units.
            return MathProblem(problem.code, _utf16(text, start + 2 + problem.at), problem.detail)
    return None
