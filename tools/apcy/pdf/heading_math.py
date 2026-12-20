"""Linear text for PDF heading destinations and extraction."""

from __future__ import annotations

import re

from apcy.mathtex import FUNCTIONS, LARGE, SPACES, check_tex

_TOKEN = re.compile(r"\\[A-Za-z]+|\\.|[0-9]+(?:\.[0-9]+)?|[^\s]", re.DOTALL)
_REL = dict(zip(
    "le leq ge geq ne neq lt gt approx equiv sim simeq cong propto in notin subset subseteq "
    "supset supseteq to rightarrow leftarrow Rightarrow Leftarrow Leftrightarrow implies iff "
    "mapsto perp parallel mid".split(),
    "<= <= >= >= != != < > ~= == ~ ≃ ≅ ∝ ∈ ∉ ⊂ ⊆ ⊃ ⊇ -> -> <- => <= <=> => <=> |-> ⊥ ∥ ∣".split(),
    strict=True,
))
_SYMBOL = {
    "pm": "+-", "mp": "-+", "times": "*", "cdot": "*", "div": "/", "infty": "inf",
    "partial": "d", "nabla": " grad ", "forall": " forall ", "exists": " exists ",
    "cup": " union ", "cap": " intersect ", "land": " and ", "lor": " or ", "neg": "not ",
    "ell": "ell", "emptyset": "{}", "prime": "'", "ldots": "...", "dots": "...", "cdots": "...",
    "langle": "<", "rangle": ">", "lvert": "|", "rvert": "|", "lVert": "||", "rVert": "||",
    "lfloor": "floor(", "rfloor": ")", "lceil": "ceil(", "rceil": ")", "|": "||",
    "circ": "composed with", "setminus": "set minus", "angle": "angle",
    "vdots": "vertical dots", "ddots": "diagonal dots",
}
_BINARY = {"pm", "mp", "times", "div", "cdot", "circ", "cup", "cap", "setminus", "land", "lor"}


class _LinearHeading:
    def __init__(self, tex: str):
        self.tex = tex
        self.tokens = list(_TOKEN.finditer(tex))
        self.at = 0

    def peek(self) -> str:
        return self.tokens[self.at][0] if self.at < len(self.tokens) else ""

    def take(self) -> str:
        token = self.peek()
        self.at += 1
        return token

    def argument(self) -> tuple[str, bool]:
        if self.peek() == "{":
            self.take()
            value, count = self.row({"}"})
            self.take()
            return value, count <= 1
        return self.atom()

    def atom(self) -> tuple[str, bool]:
        if self.peek() == "{":
            return self.argument()
        token = self.take()
        if not token.startswith("\\"):
            return token, True
        cmd = token[1:]
        if cmd in {"text", "mathrm", "mathbb"}:
            start = self.tokens[self.at].end()
            self.take()
            while self.peek() != "}":
                self.take()
            value = self.tex[start:self.tokens[self.at].start()]
            self.take()
            if cmd == "mathbb":
                value = value.strip()
                if value not in "RNZQC":
                    value = chr(0x1D538 + ord(value) - ord("A")) if value not in "HP" else (
                        "ℍ" if value == "H" else "ℙ"
                    )
            return value, bool(re.fullmatch(r"\w+", value))
        if cmd in {"frac", "tfrac", "dfrac", "binom"}:
            first, second = self.argument(), self.argument()
            if cmd == "binom":
                return f"C({first[0]}, {second[0]})", True
            return f"{self.grouped(first)}/{self.grouped(second)}", False
        if cmd == "sqrt":
            index = None
            if self.peek() == "[":
                self.take()
                index = self.row({"]"})[0]
                self.take()
            value = self.argument()[0]
            return (f"sqrt({value})" if index is None else f"root({index}, {value})"), True
        if cmd in {"bar", "hat", "vec"}:
            return f"{cmd}({self.argument()[0]})", True
        if cmd == "left":
            left = self.atom()[0]
            body = self.row({r"\right"})[0]
            self.take()
            right = self.atom()[0]
            return (left if left != "." else "") + body + (right if right != "." else ""), True
        if cmd == "begin":
            env = self.argument()[0]
            rows = []
            while self.peek() != r"\end":
                cells = [self.row({"&", r"\\", r"\end"})[0]]
                while self.peek() == "&":
                    self.take()
                    cells.append(self.row({"&", r"\\", r"\end"})[0])
                if self.peek() == r"\\":
                    self.take()
                rows.append(cells)
            self.take()
            self.argument()
            if env == "cases":
                def case(cells: list[str]) -> str:
                    if len(cells) < 2 or not cells[1]:
                        return cells[0]
                    value, condition = cells
                    if re.match(r"[,;:.](?!\d)", condition):
                        return value + condition
                    worded = re.match(r"^(if|when|for|otherwise|else|unless)\b", condition)
                    lead = " " if worded else " if "
                    return value + lead + condition
                return "{ " + "; ".join(map(case, rows)) + " }", True
            body = ", ".join("[" + ", ".join(row) + "]" for row in rows)
            return ("det" if env == "vmatrix" else "") + "[" + body + "]", True
        if cmd in SPACES:
            return " ", False
        if cmd in _REL:
            return f" {_REL[cmd]} ", True
        if cmd in {"{", "}", "%"}:
            return cmd, True
        if cmd in {"varepsilon", "vartheta", "varphi"}:
            cmd = cmd[3:]
        return _SYMBOL.get(cmd, cmd), True

    @staticmethod
    def grouped(atom: tuple[str, bool]) -> str:
        value, single = atom
        return value if single or not value else f"({value})"

    def row(self, stop: set[str]) -> tuple[str, int]:
        parts = []
        previous_operand = False
        while (token := self.peek()) and token not in stop:
            cmd = token.removeprefix("\\")
            atom = self.atom()
            written = atom[0]
            scripts = {}
            primes = ""
            while self.peek() in {"'", "_", "^"}:
                marker = self.take()
                if marker == "'":
                    primes += "'"
                else:
                    scripts[marker] = self.grouped(self.argument())
            if primes or scripts:
                written = self.grouped(atom) + primes + "".join(
                    marker + scripts[marker] for marker in ("_", "^") if marker in scripts
                )
            nxt = self.peek()
            named = cmd in FUNCTIONS or cmd in LARGE
            relation = cmd in _REL or token in {"=", "<", ">", ":"}
            binary = cmd in _BINARY or token in {"+", "-"}
            if relation or binary and previous_operand:
                written = f" {written.strip()} "
            elif token == ",":
                written = ", "
            elif named or (primes or scripts) and nxt and nxt[0].isalnum():
                if named and previous_operand:
                    written = " " + written
                if nxt not in {"(", "["}:
                    written += " "
            parts.append(written)
            previous_operand = not (relation or binary or token in {"(", "[", ",", ";"})
        return re.sub(r" {2,}", " ", "".join(parts)).strip(), len(parts)


def heading_linear(tex: str) -> str:
    """Use the app's linear notation for PDF heading labels."""
    if problem := check_tex(tex):
        raise ValueError(f"{problem.code} at {problem.at}: {problem.detail}")
    return _LinearHeading(tex).row(set())[0]
