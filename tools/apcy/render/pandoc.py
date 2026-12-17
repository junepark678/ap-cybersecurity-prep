"""Pandoc AST builders and the pandoc call.

Prose (paragraphs, lists, inline emphasis and code, captions, cell text) goes to pandoc as AST
nodes, so pandoc does all of its LaTeX escaping. Layout structure goes in as raw LaTeX that calls
the template's macros. Monospaced lines are escaped by `mono.escape` because they need every space
kept and are wrapped before they reach LaTeX.
"""

from __future__ import annotations

import json
import re
import subprocess
from functools import lru_cache
from pathlib import Path
from typing import Any

Node = dict[str, Any]

_WHITESPACE = re.compile(r"(\s+)")


def text(value: str) -> list[Node]:
    """A plain string as Str and Space nodes."""
    nodes: list[Node] = []
    for piece in _WHITESPACE.split(value):
        if not piece:
            continue
        if piece.isspace():
            nodes.append({"t": "SoftBreak"} if "\n" in piece else {"t": "Space"})
        else:
            nodes.append({"t": "Str", "c": piece})
    return nodes


def inline(value: Any) -> list[Node]:
    """Inline text from a record: a string or a list of runs (strings, {em}, {code})."""
    if isinstance(value, str):
        return text(value)
    nodes: list[Node] = []
    for run in value:
        if isinstance(run, str):
            nodes.extend(text(run))
        elif "em" in run:
            nodes.append({"t": "Emph", "c": text(run["em"])})
        else:
            nodes.append({"t": "Code", "c": [["", [], []], run["code"]]})
    return nodes


def raw_inline(latex: str) -> Node:
    return {"t": "RawInline", "c": ["latex", latex]}


def raw(latex: str) -> Node:
    return {"t": "RawBlock", "c": ["latex", latex]}


def para(nodes: list[Node]) -> Node:
    return {"t": "Para", "c": nodes}


def plain(nodes: list[Node]) -> Node:
    return {"t": "Plain", "c": nodes}


def strong(nodes: list[Node]) -> Node:
    return {"t": "Strong", "c": nodes}


def macro(name: str, *arguments: list[Node] | str) -> list[Node]:
    """Inline nodes for \\name{arg}{arg}...; a str argument is raw LaTeX, a list is prose."""
    nodes: list[Node] = [raw_inline("\\" + name)]
    for argument in arguments:
        nodes.append(raw_inline("{"))
        if isinstance(argument, str):
            if argument:
                nodes.append(raw_inline(argument))
        else:
            nodes.extend(argument)
        nodes.append(raw_inline("}"))
    return nodes


def bullet_list(items: list[list[Node]]) -> Node:
    return {"t": "BulletList", "c": [[plain(item)] for item in items]}


def ordered_list(items: list[list[Node]]) -> Node:
    return {
        "t": "OrderedList",
        "c": [[1, {"t": "Decimal"}, {"t": "Period"}], [[plain(item)] for item in items]],
    }


@lru_cache(maxsize=1)
def api_version() -> list[int]:
    """The pandoc-api-version of the installed pandoc, read from its own JSON output."""
    result = subprocess.run(
        ["pandoc", "-f", "markdown", "-t", "json"],
        input="",
        capture_output=True,
        text=True,
        check=True,
    )
    return json.loads(result.stdout)["pandoc-api-version"]


def document(meta: dict[str, list[Node]], blocks: list[Node]) -> dict[str, Any]:
    return {
        "pandoc-api-version": api_version(),
        "meta": {key: {"t": "MetaInlines", "c": value} for key, value in meta.items()},
        "blocks": blocks,
    }


def to_latex(doc: dict[str, Any], template: Path, variables: dict[str, str], output: Path) -> None:
    command = [
        "pandoc",
        "--from=json",
        "--to=latex",
        "--standalone",
        f"--template={template}",
        "--wrap=preserve",
        f"--output={output}",
    ]
    for key, value in variables.items():
        command.append(f"--variable={key}:{value}")
    subprocess.run(
        command,
        input=json.dumps(doc, ensure_ascii=False),
        text=True,
        check=True,
        capture_output=True,
    )
