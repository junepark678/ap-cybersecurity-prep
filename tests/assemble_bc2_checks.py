"""Assemble BC-2's author-side checks.yaml draft."""

from __future__ import annotations

from typing import Any

import bc_draft_checks as shared
import yaml

ROOT = shared.ROOT
FORM = "bc-2"
ITEMS = ROOT / "items/calculus-bc" / FORM
LEDGER = ROOT / "reviews/calculus-bc" / FORM / "checks.yaml"
SOL_ITEMS = frozenset(
    {f"bc-2-mcq-a-q{n:02}" for n in (*range(1, 8), *range(26, 30))}
    | {"bc-2-mcq-b-q10", "bc-2-mcq-b-q13"}
)
SCREENS = shared.SCREENS


def _records() -> dict[str, dict[str, Any]]:
    return shared.records(FORM)


def author(item_id: str) -> dict[str, str]:
    return shared.author(item_id, SOL_ITEMS)


def draft_screens(ledger: dict[str, Any], hashes: dict[str, str]) -> dict[str, dict[str, Any]]:
    return shared.draft_screens(ledger, hashes, SOL_ITEMS)


def assemble(records: dict[str, dict[str, Any]]) -> dict[str, Any]:
    return shared.assemble(FORM, records, LEDGER, SOL_ITEMS)


def main() -> None:
    print(yaml.safe_dump(assemble(_records()), sort_keys=False, allow_unicode=True), end="")


if __name__ == "__main__":
    main()
