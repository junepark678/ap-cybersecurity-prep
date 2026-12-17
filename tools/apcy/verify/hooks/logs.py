"""Log recipes. The log is the question's own `log` block(s); the pattern is the stem's first
inline code run; an optional window is written `between HH:MM:SS and HH:MM:SS` in the stem."""

from __future__ import annotations

import re
from datetime import time

from apcy.verify.helpers import logs as lg
from apcy.verify.items import ParsedItem
from apcy.verify.registry import hook

_WINDOW = re.compile(
    r"\bbetween\s+(\d{2}:\d{2}:\d{2})\s+and\s+(\d{2}:\d{2}:\d{2})\b(?:\s+inclusive)?", re.IGNORECASE
)


def _rows(item: ParsedItem) -> list[lg.LogRow]:
    blocks = item.logs()
    if not blocks:
        raise lg.LogError("no log block is printed with the question")
    printed = [row for block in blocks for row in block.rows]
    return lg.parse_rows(printed)


def _pattern(item: ParsedItem) -> str | None:
    runs = item.stem_code_runs()
    return runs[0] if runs else None


def _window(item: ParsedItem) -> tuple[time, time] | None:
    match = _WINDOW.search(item.stem_text)
    if not match:
        return None
    return time.fromisoformat(match[1]), time.fromisoformat(match[2])


@hook("logs.count-matching")
def count_matching(item: ParsedItem) -> list[bool]:
    """Count the log rows that contain the stem's first inline code run, inside the window the stem
    gives (`between 18:47:00 and 18:47:30`, ends included; no window means the whole log). Each
    option holds one whole number; the option satisfied is the count."""
    pattern = _pattern(item)
    if pattern is None:
        raise lg.LogError("the text to count must be an inline code run in the stem")
    expected = lg.count_matching(_rows(item), pattern, _window(item))
    flags = []
    for option in item.options:
        numbers = re.findall(r"(?<![\w.])\d+(?![\w.])", option.text)
        flags.append(len(numbers) == 1 and int(numbers[0]) == expected)
    return flags


def _top(item: ParsedItem, key: str) -> list[bool]:
    rows = lg.select(_rows(item), _pattern(item), _window(item))
    leaders = lg.top(lg.group_by(rows, key))
    if len(leaders) != 1:
        raise lg.LogError(f"the most frequent {key} is not unique in the log: {leaders}")
    flags = []
    for option in item.options:
        flags.append(leaders[0] in re.findall(r"[A-Za-z0-9_.-]+", option.text))
    return flags


@hook("logs.top-source")
def top_source(item: ParsedItem) -> list[bool]:
    """Among the rows matching the stem's inline code run (all rows when it has none) and the
    window, group by source address. Each option holds one address; the option satisfied is the
    address with the most rows. A tie is a defect in the question and is reported."""
    return _top(item, "source")


@hook("logs.top-account")
def top_account(item: ParsedItem) -> list[bool]:
    """As `top-source`, grouping by account name (`for root`, `invalid user admin`, ...)."""
    return _top(item, "account")
