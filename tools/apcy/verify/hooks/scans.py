"""Check the method and timing of an alert against a printed scan trial table."""

from apcy.verify.helpers import scans
from apcy.verify.items import ParsedItem, Table
from apcy.verify.registry import hook

_CAPTION = "Two scan methods on the same ticket terminal"


@hook("scans.alert-deadline")
def alert_deadline(item: ParsedItem) -> list[bool]:
    if len(item.stimulus) != 1 or item.stimulus[0].get("type") != "table":
        raise ValueError("expected one scan table as the entire stimulus")
    table = Table.from_block(item.stimulus[0])
    if table.caption not in ("", _CAPTION):
        raise ValueError(f"expected the scan table caption {_CAPTION!r}")
    if len(item.stem) != 1 or item.stem[0].get("type") != "paragraph":
        raise ValueError("expected one paragraph for the scan timing question")
    trials = scans.read_trials(table.columns, table.rows)
    expected = scans.alert_result(item.stem_text, trials)
    flags = []
    for option in item.options:
        if len(option.blocks) != 1 or option.blocks[0].get("type") != "paragraph":
            raise ValueError(f"option {option.label}: expected one paragraph with a trial result")
        try:
            flags.append(scans.claim(option.text, trials) == expected)
        except ValueError as error:
            raise ValueError(f"option {option.label}: {error}") from error
    return flags
