"""Canonical TeX for the validated math grammar and its outer atom boundaries."""

from collections.abc import Callable
from dataclasses import dataclass

from apcy.mathtex import ACCENTS, SPACES, STRUCTURES, Token, _is_digit, _Parser, _Problem, _utf16

_TEXT_ESCAPE = str.maketrans({
    "#": r"\#", "&": r"\&", "_": r"\_", "%": r"\%",
    "^": r"\textasciicircum{}", "~": r"\textasciitilde{}",
})
_COMMANDS = {"lt": "<", "gt": ">", "setminus": r"\smallsetminus "}
_BREAKS = {
    "+", "-", "=", "<", ">", r"\lt", r"\gt", r"\le", r"\leq", r"\ge", r"\geq",
    r"\ne", r"\neq", r"\approx", r"\equiv", r"\sim", r"\simeq", r"\cong",
    r"\propto", r"\pm", r"\mp", r"\in", r"\notin", r"\subset", r"\subseteq",
    r"\supset", r"\supseteq", r"\cup", r"\cap", r"\setminus", r"\land", r"\lor",
}
_FENCES = {
    "(": ")", "[": "]", r"\{": r"\}", r"\langle": r"\rangle", r"\lvert": r"\rvert",
    r"\lVert": r"\rVert", r"\lfloor": r"\rfloor", r"\lceil": r"\rceil",
    "|": "|", r"\|": r"\|",
}


@dataclass(frozen=True)
class PrintMath:
    tex: str
    breaks: tuple[int, ...]


class _PrintParser(_Parser):
    def __init__(self, src: str, literal: Callable[[str], str]):
        super().__init__(src)
        self.literal = literal
        self.output: list[tuple[int, str]] = []
        self.cuts: list[int] = []
        self.fences: list[str] = []
        self.operand = False
        self.literal_error: ValueError | None = None

    def emit(self, at: int, tex: str) -> None:
        self.output.append((at, tex))

    def take(self) -> Token:
        token = super().take()
        kind, name, at, _ = token
        if kind == "cmd":
            separator = " " if name.isalpha() and name not in STRUCTURES | ACCENTS else ""
            tex = _COMMANDS.get(name, "\\" + name + separator)
            if name == "\\" and self.peek()[:2] == ("char", "["):
                tex += r"\relax "
            self.emit(at, tex)
        elif kind == "char":
            self.emit(at, name)
        return token

    def character(self, token: Token) -> str:
        kind = super().character(token)
        if _is_digit(token[1]):
            self.emit(token[2], self.src[token[2]:self.at])
        return kind

    def braced(self, what, allowed, at):
        value = super().braced(what, allowed, at)
        if what == r"\text":
            try:
                value = self.literal(value)
            except ValueError as error:
                self.literal_error = self.literal_error or error
                value = ""
        self.emit(self.at - 1, value)
        self.emit(self.at - 1, "}")
        return value

    def root_index(self) -> None:
        start = len(self.output)
        super().root_index()
        # TeX's optional argument scanner stops at the first ungrouped ].
        self.output.insert(start + 1, (self.output[start][0], "{"))
        self.output.insert(len(self.output) - 1, (self.output[-1][0], "}"))

    def argument(self, what: str) -> None:
        kind, name, start, _ = self.peek()
        bare = (kind, name) != ("char", "{")
        if bare:
            self.emit(start, "{")
        super().argument(what)
        if bare:
            self.emit(self.at - 1, "}")

    def finish_scripts(self, scripts: list[tuple[str, int]]) -> None:
        # The base and all arguments were consumed by the same grammar as validation.
        start = scripts[0][1]
        suffix = []
        while self.output and self.output[-1][0] >= start:
            suffix.append(self.output.pop())
        fragments = dict.fromkeys(("_", "^"), "")
        primes = 0
        for index, (mark, at) in enumerate(scripts):
            if mark == "'":
                primes += 1
                continue
            stop = scripts[index + 1][1] if index + 1 < len(scripts) else self.at
            fragments[mark] = "".join(
                value for pos, value in reversed(suffix) if at < pos < stop
            )
        if fragments["_"]:
            self.emit(start, "_" + fragments["_"])
        if primes:
            explicit = fragments["^"]
            content = explicit[1:-1] if explicit else ""
            self.emit(start, "^{" + r"\prime " * primes + content + "}")
        elif fragments["^"]:
            self.emit(start, "^" + fragments["^"])

    def after_atom(self, token: Token) -> None:
        if self.depth:
            return
        kind, name, at, _ = token
        value = "\\" + name if kind == "cmd" else name
        if kind == "cmd" and name in SPACES:
            return
        symmetric = value in {"|", r"\|"}
        if self.fences and self.fences[-1] == value and (not symmetric or self.operand):
            self.fences.pop()
            self.operand = True
        elif value in _FENCES:
            self.fences.append(_FENCES[value])
            self.operand = False
        elif value in _FENCES.values():
            # Unmatched fences are allowed by the grammar. Only a matching fence
            # can close a protection region.
            self.operand = True
        elif value in _BREAKS:
            if self.operand and not self.fences:
                self.cuts.append(at)
            self.operand = False
        else:
            self.operand = value not in {",", ";", ":", "/", "."}

    def result(self) -> PrintMath:
        cuts = iter(self.cuts)
        upcoming = next(cuts, None)
        offsets = []
        length = 0
        for at, value in self.output:
            if upcoming is not None and at >= upcoming:
                offsets.append(length)
                upcoming = next(cuts, None)
            length += len(value)
        return PrintMath("".join(value for _, value in self.output), tuple(offsets))


def print_math(tex: str, literal: Callable[[str], str]) -> PrintMath:
    parser = _PrintParser(tex, literal)
    try:
        parser.parse()
    except _Problem as error:
        problem = error.problem
        offset = _utf16(tex, problem.at)
        raise ValueError(f"{problem.code} at {offset}: {problem.detail}") from None
    if parser.literal_error:
        raise parser.literal_error
    return parser.result()


def escape_literal(value: str) -> str:
    return value.translate(_TEXT_ESCAPE)
