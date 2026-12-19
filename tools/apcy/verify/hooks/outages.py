"""Annual outage frequency and loss recipe."""

from __future__ import annotations

import re

from apcy.verify.helpers import outages
from apcy.verify.items import ParsedItem, Table
from apcy.verify.registry import hook

_QUESTION = re.compile(
    r"Which entry records both the expected frequency and the total annual cost of "
    r"sorting delays(?: to (?P<company>[A-Z][a-zA-Z]*(?: [A-Z][a-zA-Z]*)*))?\?"
)


@hook("outages.annual-loss")
def annual_loss(item: ParsedItem) -> list[bool]:
    """Match the count, annual amount and type of cost in each printed entry."""
    if len(item.stimulus) != 1 or item.stimulus[0].get("type") != "table":
        raise ValueError("print exactly one outage estimates table as the stimulus")
    table = Table.from_block(item.stimulus[0])
    question = _QUESTION.fullmatch(" ".join(item.stem_text.split()))
    if len(item.stem) != 1 or item.stem[0].get("type") != "paragraph" or not question:
        raise ValueError("ask for both expected frequency and total annual cost of sorting delays")
    company = question["company"]
    prefix = f"{company} estimates" if company else "Estimates"
    caption = f"{prefix} for attacks that halt sorting"
    if table.caption and " ".join(table.caption.split()) != caption:
        raise ValueError("the outage table caption must describe the same sorting delays")

    expected = outages.annual_loss(table.columns, table.rows)
    flags = []
    for option in item.options:
        if len(option.blocks) != 1 or option.blocks[0].get("type") != "paragraph":
            raise ValueError(f"option {option.label} must be one outage entry in one paragraph")
        try:
            entry = outages.annual_entry(option.text)
        except ValueError as error:
            raise ValueError(f"option {option.label}: {error}") from error
        flags.append(entry == expected)
    return flags
