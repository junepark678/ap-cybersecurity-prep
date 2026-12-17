"""Translate contract blocks into Pandoc inlines. Only our layout commands are raw TeX."""

from __future__ import annotations

import re
from collections.abc import Iterable
from typing import Any

type Record = dict[str, Any]
type Inline = str | list[str | dict[str, str]]


def text(value: Inline) -> list[Record]:
    result = []
    for run in [value] if isinstance(value, str) else value:
        if isinstance(run, dict) and "em" in run:
            result.append({"t": "Emph", "c": text(run["em"])})
            continue
        # Give TeX break points inside long tokens, including plain-text digests.
        # Only the discretionary break is raw. Pandoc still escapes every chunk.
        code = isinstance(run, dict)
        content = run["code"] if code else " ".join(run.splitlines())
        for i, part in enumerate(re.split(r"(\S{32,})", content)):
            step = 8 if i % 2 else len(part) or 1
            for offset in range(0, len(part), step):
                if offset:
                    result.append({"t": "RawInline", "c": ["latex", r"\literalbreak{}"]})
                chunk = part[offset : offset + step]
                if code:
                    result.append({"t": "Code", "c": [["", [], []], chunk]})
                else:
                    result.append({"t": "Str", "c": chunk})
    return result


class Document:
    def __init__(self, title: str, section: str, heading: str = "", summary: str = ""):
        self.inlines: list[Record] = []
        self.line(r"\folio{", text(title), "}{", text(section), "}")
        if heading:
            self.line(r"\heading{", text(heading), "}{", text(summary), "}")

    def line(self, *parts: str | list[Record]) -> None:
        for part in (*parts, "\n"):
            if isinstance(part, str):
                self.inlines.append({"t": "RawInline", "c": ["latex", part]})
            else:
                self.inlines.extend(part)

    def pandoc(self, version: list[int]) -> Record:
        return {
            "pandoc-api-version": version,
            "meta": {},
            "blocks": [{"t": "Plain", "c": self.inlines}],
        }

    def grid(self, header: list[Inline], rows: Iterable[list[Inline]]) -> None:
        def width(cell: Inline) -> int:
            if isinstance(cell, str):
                return len(cell)
            return sum(len(s if isinstance(s, str) else next(iter(s.values()))) for s in cell)

        data = [header, *rows]
        weights = [2 + min(36, max(map(width, column))) for column in zip(*data, strict=True)]
        self.grid_rows(weights, ([text(cell) for cell in row] for row in data))

    def grid_rows(self, weights: list[int], rows: Iterable[list[list[Record]]]) -> None:
        """Lay out a table of Pandoc inlines, including any links or emphasis in a cell."""
        columns = "".join(f"L{{{weight / sum(weights):.6f}}}" for weight in weights)
        self.line(r"\begin{grid}{" + columns + "}")
        for index, row in enumerate(rows):
            if index % 2 == 0:
                self.line(r"\rowcolor{wash}")
            for column, cell in enumerate(row):
                self.line("&" if column else "", r"\bfseries " if not index else "", cell)
            self.line(r"\\" + (r"\midrule" if not index else ""))
        self.line(r"\end{grid}")

    def literal(self, line: str, label: str = "", *, cells: int = 76) -> None:
        # Source Code Pro at 9 pt, 5.4 pt per cell. Even on A4, 76 cells leave
        # room for the 31 pt number gutter and a right inset. Keep spaces literal.
        line = line.expandtabs(4)
        for offset in range(0, max(1, len(line)), cells):
            span = line[offset : offset + cells]
            content = "".join(
                rf"\char{ord(char)}{{}}" if char in r" \{}$%&#_^~" else char for char in span
            )
            mark = "→" if offset else label
            self.line(rf"\literal{{{mark}}}{{{content}}}")

    def blocks(self, blocks: list[Record]) -> None:
        for block in blocks:
            kind = block["type"]
            if kind == "paragraph":
                self.line(text(block["text"]), r"\par")
            elif kind == "list":
                for i, item in enumerate(block["items"], 1):
                    label = f"{i}." if block["style"] == "ordered" else "•"
                    self.line(rf"\choice{{{label}}}", text(item), r"\par")
            elif kind == "code":
                self.line(
                    r"\capline{",
                    text(block.get("variant", "code").upper()),
                    "}{",
                    text(block.get("lang", "")),
                    "}",
                )
                for line in block["text"].split("\n"):
                    self.literal(line)
            elif kind == "log":
                self.line(r"\capline{LOG}{", text(block.get("caption", "")), "}")
                for row in block["rows"]:
                    for i, line in enumerate(row["text"].split("\n")):
                        self.literal(line, "→" if i else str(row["n"]))
            elif kind == "table":
                self.line(r"\capline{TABLE}{", text(block.get("caption", "")), "}")
                if block.get("row_numbers"):
                    rows = enumerate(block["rows"], block.get("first_row", 1))
                    self.grid(["Row", *block["columns"]], ([str(n), *row] for n, row in rows))
                else:
                    self.grid(block["columns"], block["rows"])
            elif kind == "figure":
                # The schema restricts src to figures/<safe basename>.svg.
                self.line(r"\capline{FIGURE}{", text(block.get("caption", block["alt"])), "}")
                self.line(
                    r"\centerline{\includegraphics[width=.62\linewidth,height=28mm,"
                    r"keepaspectratio]{" + block["src"] + ".pdf}}"
                )
            elif kind == "message":
                self.line(r"\capline{MESSAGE}{}")
                for field in block["headers"]:
                    self.line(
                        r"{\sffamily\small\textbf{",
                        text(field["name"]),
                        r"}\quad ",
                        text(field["value"]),
                        r"\par}",
                    )
                self.blocks(block["body"])
            elif kind == "excerpt":
                self.line(r"\capline{EXCERPT}{", text(block["title"]), "}")
                self.blocks(block["body"])
            else:
                raise ValueError(f"unknown block type {kind!r}")
