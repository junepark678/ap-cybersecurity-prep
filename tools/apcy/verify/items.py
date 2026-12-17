"""The parsed item a verification hook receives.

A hook sees what the student sees: the stem, the stimulus blocks and the options in printed order
(A, B, C, D). It does not see the key, the explanation or the option evidence, so a hook cannot
read the answer from anywhere but the printed material.
"""

from __future__ import annotations

from collections.abc import Iterator
from dataclasses import dataclass
from typing import Any

from apcy import blocks as blk

OPTION_LABELS = ("A", "B", "C", "D")


def inline_text(value: Any) -> str:
    """Plain text of an inline value: a string or a list of strings, `em` and `code` runs."""
    if isinstance(value, str):
        return value
    if isinstance(value, list):
        return "".join(inline_text(run) for run in value)
    if isinstance(value, dict):
        for name in ("em", "code"):
            if name in value:
                return str(value[name])
    return ""


def block_text(block: dict[str, Any]) -> str:
    """The text a reader would read in one block (rows and cells on their own lines)."""
    kind = block.get("type")
    if kind == "paragraph":
        return inline_text(block.get("text"))
    if kind == "list":
        return "\n".join(inline_text(entry) for entry in block.get("items", []))
    if kind == "code":
        return str(block.get("text", ""))
    if kind == "log":
        return "\n".join(str(row.get("text", "")) for row in block.get("rows", []))
    if kind == "table":
        lines = [" | ".join(str(c) for c in block.get("columns", []))]
        lines += [" | ".join(inline_text(cell) for cell in row) for row in block.get("rows", [])]
        return "\n".join(lines)
    if kind == "message":
        lines = [f"{h['name']}: {h['value']}" for h in block.get("headers", [])]
        return "\n".join([*lines, blocks_text(block.get("body", []))])
    if kind == "excerpt":
        return "\n".join([str(block.get("title", "")), blocks_text(block.get("body", []))])
    return ""


def blocks_text(blocks: Any) -> str:
    if not isinstance(blocks, list):
        return ""
    return "\n".join(block_text(block) for block in blocks if isinstance(block, dict))


@dataclass(frozen=True)
class Option:
    label: str
    text: str
    blocks: tuple[dict[str, Any], ...]


@dataclass(frozen=True)
class Table:
    columns: tuple[str, ...]
    rows: tuple[tuple[str, ...], ...]
    caption: str


@dataclass(frozen=True)
class LogBlock:
    rows: tuple[tuple[int, str], ...]  # (n, text) exactly as printed
    caption: str


@dataclass(frozen=True)
class ParsedItem:
    """One Section I question as printed."""

    id: str
    number: int
    stem: tuple[dict[str, Any], ...]
    stimulus: tuple[dict[str, Any], ...]
    options: tuple[Option, ...]

    @property
    def stem_text(self) -> str:
        return blocks_text(list(self.stem))

    @property
    def stimulus_text(self) -> str:
        return blocks_text(list(self.stimulus))

    @property
    def printed_text(self) -> str:
        """Stem then stimulus, as one string."""
        return f"{self.stem_text}\n{self.stimulus_text}".strip()

    def _all_blocks(self) -> Iterator[dict[str, Any]]:
        for source in (self.stimulus, self.stem):
            for _, block in blk.iter_blocks(list(source), ""):
                yield block

    def tables(self) -> list[Table]:
        """Every table in the stimulus, then the stem, cells flattened to text."""
        return [
            Table(
                tuple(str(c) for c in block.get("columns", [])),
                tuple(tuple(inline_text(cell) for cell in row) for row in block.get("rows", [])),
                inline_text(block.get("caption")),
            )
            for block in self._all_blocks()
            if block.get("type") == "table"
        ]

    def logs(self) -> list[LogBlock]:
        """Every log block in the stimulus, then the stem."""
        return [
            LogBlock(
                tuple((row["n"], row["text"]) for row in block.get("rows", [])),
                inline_text(block.get("caption")),
            )
            for block in self._all_blocks()
            if block.get("type") == "log"
        ]

    def code_blocks(self) -> list[str]:
        """The text of every code or terminal block, stimulus first."""
        return [str(b.get("text", "")) for b in self._all_blocks() if b.get("type") == "code"]

    def stem_code_runs(self) -> list[str]:
        """Inline `code` runs in the stem, in order. Recipes use them to mark exact values."""
        runs: list[str] = []
        for block in self.stem:
            if block.get("type") == "paragraph":
                runs += _code_runs(block.get("text"))
            elif block.get("type") == "list":
                for entry in block.get("items", []):
                    runs += _code_runs(entry)
        return runs


def _code_runs(value: Any) -> list[str]:
    if isinstance(value, list):
        return [str(run["code"]) for run in value if isinstance(run, dict) and "code" in run]
    return []


def parse_item(item: dict[str, Any], stimuli: dict[str, dict[str, Any]]) -> ParsedItem:
    """Build the hook's view of an item record. Stimulus references are resolved."""
    slot = item.get("stimulus")
    if isinstance(slot, dict) and "ref" in slot:
        record = stimuli.get(slot["ref"])
        blocks = list(record["blocks"]) if record else []
    elif isinstance(slot, dict):
        blocks = list(slot.get("blocks", []))
    else:
        blocks = []
    options = tuple(
        Option(label, blocks_text(item["options"][label]), tuple(item["options"][label]))
        for label in OPTION_LABELS
    )
    return ParsedItem(item["id"], item["number"], tuple(item["stem"]), tuple(blocks), options)
