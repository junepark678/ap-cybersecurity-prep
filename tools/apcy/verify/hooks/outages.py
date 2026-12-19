"""Outage costs and service dependencies."""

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


@hook("outages.subnet-services")
def subnet_services(item: ParsedItem) -> list[bool]:
    """A permitted request still needs a reachable server on the far end."""
    question = re.fullmatch(
        r"(?:[A-Z][A-Za-z]* )+has separate checkout and wardrobe subnets\. "
        r"Only label requests and replies can cross between them\. "
        r"A desk on the wardrobe subnet uses a server on the (checkout|wardrobe) subnet "
        r"to create labels "
        r"and a server on the (checkout|wardrobe) subnet to reprint saved labels\. "
        r"A compromised till floods the checkout subnet with unrelated traffic, "
        r"cutting off devices there\. "
        r"What can the wardrobe desk do during the flood\?",
        item.stem_text,
    )
    if item.stimulus or len(item.stem) != 1 or item.stem[0]["type"] != "paragraph" or not question:
        raise ValueError("describe both server locations and the checkout outage in one stem")
    available = tuple(subnet != "checkout" for subnet in question.groups())
    outcomes = {
        "It can create labels and reprint saved labels.": (True, True),
        "It can create labels but cannot reprint saved labels.": (True, False),
        "It can neither create labels nor reprint saved labels.": (False, False),
        "It can reprint saved labels but cannot create labels.": (False, True),
    }
    flags = []
    for option in item.options:
        outcome = outcomes.pop(option.text, None)
        if outcome is None or len(option.blocks) != 1 or option.blocks[0]["type"] != "paragraph":
            raise ValueError(f"option {option.label}: expected a distinct pair of service outcomes")
        flags.append(outcome == available)
    if outcomes:
        raise ValueError("print all four pairs of service outcomes")
    return flags
