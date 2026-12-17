"""Checks on content blocks that a JSON Schema cannot express."""

from __future__ import annotations

from collections.abc import Iterator
from pathlib import Path
from typing import Any

Problem = tuple[str, str]  # (field path, message)


def iter_blocks(blocks: Any, field: str) -> Iterator[tuple[str, dict[str, Any]]]:
    """Yield (field path, block) for every block, descending into message and excerpt bodies."""
    if not isinstance(blocks, list):
        return
    for index, block in enumerate(blocks):
        if not isinstance(block, dict):
            continue
        here = f"{field}[{index}]"
        yield here, block
        if block.get("type") in ("message", "excerpt"):
            yield from iter_blocks(block.get("body"), f"{here}.body")


def artifact_kinds(*block_lists: Any) -> set[str]:
    """Artifact kinds present: code, terminal, log, table, figure, message, excerpt."""
    kinds: set[str] = set()
    for blocks in block_lists:
        for _, block in iter_blocks(blocks, ""):
            kind = block.get("type")
            if kind == "code":
                kinds.add("terminal" if block.get("variant") == "terminal" else "code")
            elif kind in ("log", "table", "figure", "message", "excerpt"):
                kinds.add(kind)
    return kinds


def row_numbers(blocks: Any) -> list[int]:
    """Every stable row number a reader can cite in these blocks, in document order."""
    numbers: list[int] = []
    for _, block in iter_blocks(blocks, ""):
        if block.get("type") == "log":
            numbers.extend(row["n"] for row in block.get("rows", []) if _is_int(row.get("n")))
        elif block.get("type") == "table" and block.get("row_numbers"):
            first = block.get("first_row", 1)
            if _is_int(first):
                numbers.extend(range(first, first + len(block.get("rows", []))))
    return numbers


def check_blocks(blocks: Any, field: str, base_dir: Path | None) -> list[Problem]:
    """Table widths, ascending log row numbers and figure files."""
    problems: list[Problem] = []
    for here, block in iter_blocks(blocks, field):
        kind = block.get("type")
        if kind == "table":
            width = len(block.get("columns", []))
            for index, row in enumerate(block.get("rows", [])):
                if isinstance(row, list) and len(row) != width:
                    problems.append(
                        (f"{here}.rows[{index}]", f"row has {len(row)} cells, header has {width}")
                    )
            if "first_row" in block and not block.get("row_numbers"):
                problems.append((f"{here}.first_row", "first_row needs row_numbers: true"))
        elif kind == "log":
            previous = 0
            for index, row in enumerate(block.get("rows", [])):
                number = row.get("n") if isinstance(row, dict) else None
                if _is_int(number):
                    if number <= previous:
                        problems.append(
                            (f"{here}.rows[{index}].n", "row numbers must increase within a log")
                        )
                    previous = number
        elif kind == "figure" and base_dir is not None:
            source = block.get("src")
            if isinstance(source, str) and not (base_dir / source).is_file():
                problems.append((f"{here}.src", f"figure file {source} does not exist"))
    return problems


def check_unique_rows(blocks: Any, field: str) -> list[Problem]:
    """Row numbers must be unique across all blocks of one stimulus or source."""
    seen: set[int] = set()
    problems: list[Problem] = []
    for number in row_numbers(blocks):
        if number in seen:
            problems.append((field, f"row number {number} appears more than once in this source"))
        seen.add(number)
    return problems


def _is_int(value: Any) -> bool:
    return isinstance(value, int) and not isinstance(value, bool)
