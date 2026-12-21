"""Translate contract blocks into Pandoc inlines. Only our layout commands are raw TeX."""

from __future__ import annotations

import re
from collections.abc import Iterable, Sequence
from typing import Any

from apcy.content_text import inline

type Record = dict[str, Any]
type Inline = str | list[str | dict[str, str]]


def _chunks(content: str) -> Iterable[str | None]:
    """Mark discretionary breaks in long runs, including plain-text digests."""
    for i, part in enumerate(re.split(r"(\S{32,})", content)):
        step = 8 if i % 2 else len(part) or 1
        for offset in range(0, len(part), step):
            if offset:
                yield None
            yield part[offset : offset + step]


def text(value: Inline) -> list[Record]:
    result = []
    for run in [value] if isinstance(value, str) else value:
        if isinstance(run, dict) and "em" in run:
            result.append({"t": "Emph", "c": text(run["em"])})
            continue
        # Only the discretionary break is raw. Pandoc still escapes every chunk.
        code = isinstance(run, dict)
        content = run["code"] if code else " ".join(run.splitlines())
        for chunk in _chunks(content):
            if chunk is None:
                result.append({"t": "RawInline", "c": ["latex", r"\literalbreak{}"]})
            elif code:
                result.append({"t": "Code", "c": [["", [], []], chunk]})
            else:
                result.append({"t": "Str", "c": chunk})
    return result


def svg_graphic(source: str, *, width: str, height: int) -> str:
    """Place a converted local SVG using fixed print bounds."""
    if not re.fullmatch(r"(?:figures|assets)/(?:[\w-]+/)*[\w.-]+\.svg", source):
        raise ValueError(f"invalid print figure {source}")
    return (
        rf"\centerline{{\includegraphics[width={width}\linewidth,height={height}mm,"
        "keepaspectratio]{" + source + ".pdf}}"
    )


def _longest_token(cell: Inline) -> int:
    # Styling changes do not separate adjacent runs. Only whitespace and actual
    # discretionary breaks within a run give TeX a place to wrap.
    runs = [cell] if isinstance(cell, str) else cell
    value = "".join(chunk or " " for run in runs for chunk in _chunks(inline([run])))
    return max(map(len, value.split()), default=0)


def _numbered_weights(weights: list[int], columns: list[tuple[Inline, ...]]) -> Sequence[float]:
    """Protect the generated Row header and short identifiers in crowded grids."""
    total = sum(weights)
    shares = [100 * weight / total for weight in weights]
    # On A4, 5.5% leaves about 21 pt after padding for the 19 pt bold header.
    if shares[0] >= 5.5:
        return weights
    # Estimate one percentage point per character plus a small allowance.
    minimum = [5.5, *(max(map(_longest_token, col)) + 0.5 for col in columns[1:])]
    slack = [share - floor for share, floor in zip(shares, minimum, strict=True)]
    needed = sum(-space for space in slack if space < 0)
    donor = slack.index(max(slack))
    # Limit reflow to one donor. If it cannot cover every deficit, leave the
    # original grid to preflight instead of squeezing other columns.
    if slack[donor] < needed:
        return weights
    shares[donor] -= needed
    return [max(share, floor) for share, floor in zip(shares, minimum, strict=True)]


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

    def grid(
        self, header: list[Inline], rows: Iterable[list[Inline]], *, numbered: bool = False
    ) -> None:
        data = [header, *rows]
        columns = list(zip(*data, strict=True))
        weights = [2 + min(36, max(len(inline(cell)) for cell in col)) for col in columns]
        widths = _numbered_weights(weights, columns) if numbered else weights
        self.grid_rows(widths, ([text(cell) for cell in row] for row in data))

    def grid_rows(self, weights: Sequence[float], rows: Iterable[list[list[Record]]]) -> None:
        """Lay out a table of Pandoc inlines, including any links or emphasis in a cell."""
        total = sum(weights)
        columns = "".join(f"L{{{weight / total:.6f}}}" for weight in weights)
        self.line(r"\begin{grid}{" + columns + "}")
        for index, row in enumerate(rows):
            if index % 2 == 0:
                self.line(r"\rowcolor{wash}")
            for column, cell in enumerate(row):
                self.line("&" if column else "", r"\bfseries " if not index else "", cell)
            self.line(r"\\" + (r"\midrule" if not index else ""))
        self.line(r"\end{grid}")

    def literal(self, line: str, label: str = "", *, cells: int = 88) -> None:
        # 9 pt Source Code Pro scaled by 0.92 uses 4.97 pt per cell.
        # On A4, 88 cells and the 31 pt gutter fit inside 172 mm.
        line = line.expandtabs(4)
        mark = label
        while True:
            end = cells
            if label and len(line) > cells:
                # Keep the origin and port together in authentication logs.
                origin = line.rfind(" from ", 0, cells)
                space = line.rfind(" ", 0, cells)
                if origin > 0 and len(line) - origin - 1 <= cells:
                    end = origin + 1
                elif space > 0 and len(line[space + 1 :].partition(" ")[0]) <= cells:
                    # If a token must split anyway, use the full width of this row.
                    end = space + 1
            span, line = line[:end], line[end:]
            content = "".join(
                rf"\char{ord(char)}{{}}" if char in r" \{}$%&#_^~" else char for char in span
            )
            self.line(rf"\literal{{{mark}}}{{{content}}}")
            if not line:
                break
            mark = "→"

    def figure(
        self, source: str, alt: str, *, caption: str | None = None, description: str = ""
    ) -> None:
        self.line(r"\capline{FIGURE}{", text(alt if caption is None else caption), "}")
        self.line(svg_graphic(source, width=".94", height=70))
        if description:
            self.line(text(description), r"\par")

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
                    self.grid(
                        ["Row", *block["columns"]],
                        ([str(n), *row] for n, row in rows),
                        numbered=True,
                    )
                else:
                    self.grid(block["columns"], block["rows"])
            elif kind == "figure":
                # The schema restricts src to figures/<safe basename>.svg.
                self.figure(block["src"], block["alt"], caption=block.get("caption"))
            elif kind == "message":
                self.line(r"\capline{MESSAGE}{}")
                previous = None
                for field in block["headers"]:
                    if previous == "To" and field["name"] == "Subject":
                        self.line(r"\vskip3pt\hairline")
                    self.line(
                        r"{\sffamily\small\textbf{",
                        text(field["name"]),
                        ":} ",
                        text(field["value"]),
                        r"\par}",
                    )
                    previous = field["name"]
                self.blocks(block["body"])
            elif kind == "excerpt":
                self.line(r"\capline{EXCERPT}{", text(block["title"]), "}")
                self.blocks(block["body"])
            else:
                raise ValueError(f"unknown block type {kind!r}")
