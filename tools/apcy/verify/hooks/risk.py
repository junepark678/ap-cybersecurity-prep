"""Risk register completion and cost-effective risk avoidance recipes."""

from __future__ import annotations

import re
from collections.abc import Callable

from apcy.verify.helpers import risk
from apcy.verify.items import ParsedItem, Table
from apcy.verify.registry import hook


def _stem(item: ParsedItem) -> str:
    if not item.stem or any(block.get("type") != "paragraph" for block in item.stem):
        raise ValueError("print the risk question in paragraphs")
    return item.stem_text


def _evaluate(item: ParsedItem, satisfies: Callable[[str], bool]) -> list[bool]:
    flags = []
    for option in item.options:
        if len(option.blocks) != 1 or option.blocks[0].get("type") != "paragraph":
            raise ValueError(f"option {option.label} must be one paragraph")
        try:
            flags.append(satisfies(option.text))
        except ValueError as error:
            raise ValueError(f"option {option.label}: {error}") from error
    return flags


@hook("risk.register-completion")
def register_completion(item: ParsedItem) -> list[bool]:
    """Only an exact match for the missing fields completes the printed register."""
    if len(item.stimulus) != 1 or item.stimulus[0].get("type") != "table":
        raise ValueError("print exactly one risk register table as the stimulus")
    table = Table.from_block(item.stimulus[0])
    if table.caption and not re.fullmatch(
        r"(?:[A-Z][a-zA-Z]* )*[Rr]isk register", " ".join(table.caption.split())
    ):
        raise ValueError("caption the table with the organization name and 'risk register'")
    missing = risk.missing_ratings(_stem(item), table.columns, table.rows)
    return _evaluate(item, lambda text: risk.addition(text) == missing)


@hook("risk.upload-avoidance")
def upload_avoidance(item: ParsedItem) -> list[bool]:
    """Keep online reservations, eliminate uploads and spend less than the expected loss."""
    if item.stimulus:
        raise ValueError("print the loss and reservation requirement in the stem alone")
    loss = risk.expected_loss(_stem(item))
    return _evaluate(item, lambda text: risk.plan(text).qualifies(loss))
