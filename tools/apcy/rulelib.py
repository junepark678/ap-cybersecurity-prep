"""Shared result type for the blueprint, conformance and key rules."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class Violation:
    """One broken rule: its name, where it broke, the measured value and the limit."""

    rule: str
    where: str
    measured: str
    limit: str
    note: str = ""

    def __str__(self) -> str:
        text = f"{self.where}: {self.rule}: measured {self.measured}, limit {self.limit}"
        return f"{text}; {self.note}" if self.note else text


def span(low: int, high: int) -> str:
    return f"{low} to {high}"


def check_range(
    rule: str, where: str, value: int, low: int, high: int, note: str = ""
) -> list[Violation]:
    if low <= value <= high:
        return []
    return [Violation(rule, where, str(value), span(low, high), note)]
