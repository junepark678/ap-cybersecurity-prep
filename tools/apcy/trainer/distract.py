"""Distractors explicitly tied to the mistake that produces each value."""

from dataclasses import dataclass
from typing import Any


@dataclass(frozen=True)
class Distractor:
    value: Any
    mistake: str


def options(correct: Any, wrong: list[Distractor]) -> list[dict[str, Any]]:
    if len({str(correct), *(str(row.value) for row in wrong)}) != len(wrong) + 1:
        raise ValueError("distractor values must all differ")
    return [{"id": "correct", "content": str(correct), "correct": True, "feedback": "Correct."}] + [
        {
            "id": f"wrong-{index:02}",
            "content": str(row.value),
            "correct": False,
            "feedback": row.mistake,
        }
        for index, row in enumerate(wrong, 1)
    ]
