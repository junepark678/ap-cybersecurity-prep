"""Verify purchases, local monitoring and transfer priorities from printed quantities."""

from collections.abc import Callable

from apcy.verify.helpers import capacity
from apcy.verify.items import ParsedItem, Table
from apcy.verify.registry import hook


def _stem(item: ParsedItem, *, quotes: bool = False) -> str:
    if len(item.stem) != 1 or item.stem[0].get("type") != "paragraph":
        raise ValueError("print the question in one paragraph")
    if not quotes and item.stimulus:
        raise ValueError("print all conditions in the stem alone")
    return " ".join(item.stem_text.split())


def _choices[T](item: ParsedItem, read: Callable[[str], T], *, exact: bool = False) -> list[T]:
    if len(item.options) != 4:
        raise ValueError("print four options")
    choices = []
    for option in item.options:
        if len(option.blocks) != 1 or option.blocks[0].get("type") != "paragraph":
            raise ValueError(f"option {option.label}: expected one paragraph")
        text = option.text.strip() if exact else " ".join(option.text.split()).removesuffix(".")
        try:
            choices.append(read(text))
        except ValueError as error:
            raise ValueError(f"option {option.label}: {error}") from error
    return choices


@hook("capacity.licence-cost")
def licence_cost(item: ParsedItem) -> list[bool]:
    """Require complete device coverage at the minimum annual price."""
    return _choices(item, capacity.licence_quote(_stem(item)).cheapest)


@hook("capacity.integrity-cost")
def integrity_cost(item: ParsedItem) -> list[bool]:
    """Check both totals for complete monitoring of the production files."""
    stem = _stem(item)
    costs = capacity.integrity_cost(stem)
    paired = stem.endswith(capacity.PAIRED_COST_QUESTION)
    claims = _choices(
        item, lambda text: capacity.integrity_claim(text, paired=paired), exact=paired
    )
    if len(set(claims)) != 4:
        raise ValueError("print four distinct cost comparisons")
    return [claim == costs for claim in claims]


@hook("capacity.detector-reserves")
def detector_reserves(item: ParsedItem) -> list[bool]:
    """Check each recommendation's resource claims and both audio reserves."""
    return _choices(item, capacity.broadcast(_stem(item)).assessment)


def _price_table(item: ParsedItem, caption: str) -> Table:
    if len(item.stimulus) != 1 or item.stimulus[0].get("type") != "table":
        raise ValueError("print one table of annual monitoring quotes")
    table = Table.from_block(item.stimulus[0])
    if table.caption != caption:
        raise ValueError(f"caption the table '{caption}'")
    return table


@hook("capacity.console-budget")
def console_budget(item: ParsedItem) -> list[bool]:
    """Match the best central quote and its actual unspent balance."""
    table = _price_table(item, "Annual endpoint monitoring quotes")
    offers, best = capacity.console_budget(_stem(item, quotes=True), table.columns, table.rows)
    claims = _choices(item, capacity.offer_claim)
    for option, (name, _) in zip(item.options, claims, strict=True):
        if name not in offers:
            raise ValueError(f"option {option.label}: unknown or repeated offer {name}")
        offers.remove(name)
    return [claim == best for claim in claims]


@hook("capacity.console-coverage")
def console_coverage(item: ParsedItem) -> list[bool]:
    """Maximize central coverage while paying for monitoring on the remaining devices."""
    table = _price_table(item, "Annual monitoring prices per computer")
    names, best = capacity.console_coverage(_stem(item, quotes=True), table.columns, table.rows)
    choices = _choices(item, capacity.console_groups)
    seen = set()
    for option, groups in zip(item.options, choices, strict=True):
        if not groups <= names or groups in seen:
            raise ValueError(f"option {option.label}: unknown group or repeated assignment")
        seen.add(groups)
    return [groups == best for groups in choices]


@hook("capacity.unsent-orders")
def unsent_orders(item: ParsedItem) -> list[bool]:
    """Compare what each proposed action can still protect."""
    stem = _stem(item)
    if capacity.local_copies(stem):
        transfers = _choices(item, capacity.copy_response)
    else:
        capacity.check_disclosure(stem)
        transfers = _choices(item, capacity.unsent_orders)
    seen = set()
    for option, (name, _) in zip(item.options, transfers, strict=True):
        if name in seen:
            raise ValueError(f"option {option.label}: repeated computer {name}")
        seen.add(name)
    most = max(protected for _, protected in transfers)
    return [protected == most for _, protected in transfers]
