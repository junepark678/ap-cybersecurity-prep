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


@dataclass(frozen=True)
class Run:
    """A piece of printed text and how it is set: plain `text`, `em`, inline `code`, or a whole
    `codeblock`. Recipes use the kind to tell an exact value from prose."""

    kind: str
    text: str


def flatten_runs(runs: list[Run]) -> tuple[str, list[tuple[int, int, Run]]]:
    """The runs joined into one string, with the span each run occupies."""
    text, spans = "", []
    for run in runs:
        spans.append((len(text), len(text) + len(run.text), run))
        text += run.text
    return text, spans


def inline_runs(value: Any) -> list[Run]:
    """The runs of an inline value, in order."""
    if isinstance(value, str):
        return [Run("text", value)]
    if isinstance(value, list):
        return [run for part in value for run in inline_runs(part)]
    if isinstance(value, dict):
        for name in ("em", "code"):
            if name in value:
                return [Run(name, str(value[name]))]
    return []


def block_runs(block: dict[str, Any]) -> list[Run]:
    kind = block.get("type")
    if kind == "paragraph":
        return inline_runs(block.get("text"))
    if kind == "list":
        runs: list[Run] = []
        for entry in block.get("items", []):
            runs += [*inline_runs(entry), Run("text", "\n")]
        return runs
    if kind == "code":
        return [Run("codeblock", str(block.get("text", "")))]
    if kind in ("message", "excerpt"):
        return blocks_runs(block.get("body", []))
    text = block_text(block)
    return [Run("text", text)] if text else []


def blocks_runs(blocks: Any) -> list[Run]:
    """The runs of a block list, a newline between blocks."""
    if not isinstance(blocks, list):
        return []
    runs: list[Run] = []
    for block in blocks:
        if isinstance(block, dict):
            runs += [*block_runs(block), Run("text", "\n")]
    return runs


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
        lines = [" | ".join(inline_text(c) for c in block.get("columns", []))]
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

    @classmethod
    def from_block(cls, block: dict[str, Any]) -> Table:
        """Flatten every inline value before passing the printed table to a helper."""
        return cls(
            tuple(inline_text(c) for c in block.get("columns", [])),
            tuple(tuple(inline_text(cell) for cell in row) for row in block.get("rows", [])),
            inline_text(block.get("caption")),
        )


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

    def stem_runs(self) -> list[Run]:
        """The stem as runs: which words are prose and which are inline `code`."""
        return blocks_runs(list(self.stem))

    def printed_runs(self) -> list[Run]:
        """Stem then stimulus as runs (code blocks are `codeblock` runs)."""
        return [*blocks_runs(list(self.stem)), *blocks_runs(list(self.stimulus))]

    def _all_blocks(self) -> Iterator[dict[str, Any]]:
        for source in (self.stimulus, self.stem):
            for _, block in blk.iter_blocks(list(source), ""):
                yield block

    def tables(self) -> list[Table]:
        """Every table in the stimulus, then the stem, cells flattened to text."""
        return [Table.from_block(b) for b in self._all_blocks() if b.get("type") == "table"]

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


class StimulusError(ValueError):
    """An item refers to a stimulus the exam does not hold."""


def parse_item(item: dict[str, Any], stimuli: dict[str, dict[str, Any]]) -> ParsedItem:
    """Build the hook's view of an item record. Stimulus references are resolved; a reference
    that does not resolve is an error, not an empty stimulus."""
    slot = item.get("stimulus")
    if isinstance(slot, dict) and "ref" in slot:
        record = stimuli.get(slot["ref"])
        if record is None:
            raise StimulusError(f"{item['id']}: missing stimulus {slot['ref']!r}")
        blocks = list(record["blocks"])
    elif isinstance(slot, dict):
        blocks = list(slot.get("blocks", []))
    else:
        blocks = []
    options = tuple(
        Option(label, blocks_text(item["options"][label]), tuple(item["options"][label]))
        for label in OPTION_LABELS
    )
    return ParsedItem(item["id"], item["number"], tuple(item["stem"]), tuple(blocks), options)
