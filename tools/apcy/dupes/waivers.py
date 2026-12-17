"""Waivers: a reviewed, reasoned exception for exactly one pair of units."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Any

from apcy.yamlio import LoadError, load_yaml

DEFAULT_PATH = Path("registry/dupe-waivers.yaml")


@dataclass(frozen=True)
class Waiver:
    pair: frozenset[str]
    reason: str


def load_waivers(path: Path) -> tuple[list[Waiver], list[str]]:
    """Return (valid waivers, errors). A missing file means no waivers.

    An entry needs `pair` (two different unit ids) and a `reason` with at least one letter or
    digit (blank text and invisible characters such as U+200B do not count). An invalid entry is
    an error and waives nothing; so does a second entry for a pair that is already waived.
    """
    if not path.exists():
        return [], []
    try:
        data = load_yaml(path)
    except LoadError as error:
        return [], [str(error)]
    errors: list[str] = []

    def bad(where: str, message: str) -> None:
        errors.append(f"{path}: {where}: {message}")

    if not isinstance(data, dict):
        return [], [f"{path}: (file): expected a mapping with `waivers`"]
    for name in data:
        if name not in ("schema_version", "waivers"):
            bad(str(name), "unknown field")
    if data.get("schema_version") != 1:
        bad("schema_version", "unknown schema_version")
    entries = data.get("waivers")
    if entries is None:
        entries = []
    if not isinstance(entries, list):
        bad("waivers", "expected a list")
        return [], errors
    waivers: list[Waiver] = []
    seen: set[frozenset[str]] = set()
    for index, entry in enumerate(entries):
        where = f"waivers[{index}]"
        before = len(errors)
        if not isinstance(entry, dict):
            bad(where, "expected a mapping with `pair` and `reason`")
            continue
        for name in entry:
            if name not in ("pair", "reason"):
                bad(f"{where}.{name}", "unknown field")
        pair = _pair(entry.get("pair"))
        if pair is None:
            bad(f"{where}.pair", "expected a list of two different unit ids")
        reason = entry.get("reason")
        if not isinstance(reason, str) or not any(char.isalnum() for char in reason):
            # `strip()` leaves zero-width characters (U+200B and the like) in place, so a reason
            # is only real when it has at least one letter or digit.
            bad(f"{where}.reason", "a waiver needs a non-empty reason with a letter or digit")
        if pair is not None and pair in seen:
            bad(f"{where}.pair", "this pair is already waived above")
        if len(errors) == before and pair is not None and isinstance(reason, str):
            seen.add(pair)
            waivers.append(Waiver(pair, reason.strip()))
    return waivers, errors


def _pair(value: Any) -> frozenset[str] | None:
    if (
        isinstance(value, list)
        and len(value) == 2
        and all(isinstance(entry, str) and entry.strip() for entry in value)
        and value[0] != value[1]
    ):
        return frozenset(entry.strip() for entry in value)
    return None
