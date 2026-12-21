"""Flatten and tokenize authored SAT text for the supplemental pair screen."""

from __future__ import annotations

import re
import unicodedata
from dataclasses import dataclass
from pathlib import Path
from typing import Any
from xml.etree import ElementTree

from apcy.dupes.normalize import RegistryMasks, block_lines, formula_tokens
from apcy.sat_items import passage_blocks, stem_blocks

_FORMULA = re.compile(r"\\\((.*?)\\\)|\\\[(.*?)\\\]", re.DOTALL)
_TEX_TEXT = re.compile(r"\\(?:text|mathrm)\{([^{}]+)\}")
NUMBER = r"(?:\d+(?:\.\d+)?|\.\d+)"
_NUMBER_TOKEN = re.compile(NUMBER)
_WORD = r"[^\W\d_][\w]*(?:['’][^\W\d_][\w]*)*"
_TOKEN = re.compile(rf"<name>|{NUMBER}|{_WORD}|_+|[^\s]")
# Preserve the script before NFKC flattens superscript and subscript characters.
_SCRIPTS = (
    ("^", "⁰¹²³⁴⁵⁶⁷⁸⁹⁺⁻ⁿ"),
    ("_", "₀₁₂₃₄₅₆₇₈₉₊₋"),
)
_MINUS = str.maketrans({"−": "-", "﹣": "-", "－": "-"})
_MATH_SYMBOL = {
    "le": "≤",
    "ge": "≥",
    "leqslant": "≤",
    "geqslant": "≥",
    "ne": "≠",
    "neq": "≠",
    "<div>": "/",
    "lvert": "|",
    "rvert": "|",
    "vert": "|",
    "pm": "±",
    "×": "*",
    "·": "*",
}
# A simple unmarked equation in a label, option, or prose. TeX is handled separately.
_OPERAND = rf"(?:{NUMBER}[a-z]*|[a-z](?![\w]))"
_EXPR = rf"[+-]?\s*{_OPERAND}(?:\s*[-+*/^]\s*{_OPERAND})*"
_PLAIN_EQUATION = re.compile(rf"(?<![\w.])({_EXPR}\s*=\s*{_EXPR}(?:\s*=\s*{_EXPR})*)(?!\w)")


def _fold(text: str) -> str:
    for marker, alphabet in _SCRIPTS:
        text = re.sub(
            f"[{alphabet}]+",
            lambda m: marker + "{" + unicodedata.normalize("NFKC", m[0]) + "}",
            text,
        )
    return unicodedata.normalize("NFKC", text).translate(_MINUS).casefold()


def _prose(text: str, *, masked: bool = False, masks: RegistryMasks | None = None) -> list[str]:
    if masked and masks is not None:
        text = masks.pattern.sub("<name>", text)
    tokens = _TOKEN.findall(text)
    if masked:
        tokens = ["<n>" if is_number(t) else t for t in tokens]
    return tokens


def is_number(token: str) -> bool:
    return _NUMBER_TOKEN.fullmatch(token) is not None


def _math(source: str, *, masked: bool = False) -> tuple[str, ...]:
    # TeX text in a formula can be a unit or an axis label. Read it as text.
    parts = _TEX_TEXT.split(source)
    return tuple(
        _MATH_SYMBOL.get(t, t)
        for index, part in enumerate(parts)
        for t in (
            _prose(part, masked=masked) if index % 2 else formula_tokens(part, literal=not masked)
        )
    )


@dataclass(frozen=True)
class Text:
    literal: tuple[str, ...]
    masked: tuple[str, ...]
    templates: tuple[tuple[str, ...], ...]
    equations: tuple[tuple[str, ...], ...]


def tokenize(text: str, masks: RegistryMasks | None) -> Text:
    """Prepare the two similarity streams and capture the literal equations."""
    literal: list[str] = []
    masked: list[str] = []
    templates: list[tuple[str, ...]] = []
    equations: list[tuple[str, ...]] = []
    for index, part in enumerate(_FORMULA.split(_fold(text))):
        if part is None:  # one capture for each TeX delimiter pair
            continue
        if index % 3:
            expression = _math(part)
            template = _math(part, masked=True)
            literal.extend(expression)
            masked.extend(template)
            if template:
                templates.append(template)
            if "=" in expression:
                equations.append(expression)
        else:
            literal.extend(_prose(part))
            masked.extend(_prose(part, masked=True, masks=masks))
            equations.extend(_math(match[0]) for match in _PLAIN_EQUATION.finditer(part))
    return Text(tuple(literal), tuple(masked), tuple(templates), tuple(equations))


Line = tuple[str, str]


def _lines(block: dict[str, Any], field: str, labels: list[str]) -> list[Line]:
    lines = [(field, text) for text in block_lines([block])]
    if block["type"] == "figure":
        return [
            ("figure alt", block["alt"]),
            ("figure description", block["long_description"]),
            *(("figure label", label) for label in labels),
        ]
    elif block["type"] in ("table", "math-inline", "math-display") and "alt" in block:
        lines.append((f"{field} alt", block["alt"]))
    return lines


def item_lines(
    item: dict[str, Any], base: Path
) -> tuple[list[Line], list[Line], list[Line], list[Line]]:
    """Return stimulus, prompt in display order, stem-only text, and rationale."""
    labels: list[str] = []
    if figure := item.get("figure"):
        root = ElementTree.parse(base / figure["svg"]).getroot()
        labels = ["".join(element.itertext()) for element in root.iterfind(".//{*}text")]
    stimulus = (
        [line for block in passage_blocks(item, base) for line in _lines(block, "stimulus", labels)]
        if "passage" in item
        else []
    )
    prompt = list(stimulus)
    stem: list[Line] = []
    for block in stem_blocks(item, base):
        field = "stem table" if block["type"] == "table" else "stem"
        lines = _lines(block, field, labels)
        prompt.extend(lines)
        # A graphic within a math stem has both a stimulus view and an in-place prompt view.
        if block["type"] in ("figure", "table"):
            stimulus.extend(lines)
        else:
            stem.extend(lines)
    rationale = [line for block in item["rationale"] for line in _lines(block, "rationale", [])]
    return stimulus, prompt, stem, rationale
