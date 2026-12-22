"""Review candidates for answer leakage between BC items and the BC study bank.

Run ``PYTHONPATH=tools:tests uv run --offline python tests/bc_bank_screen.py``.
The output is descriptive: it reports item answer/student-facing study-content pairs
with at least one configured signal. No row is an adjudication.
"""

from __future__ import annotations

import re
from collections import Counter
from dataclasses import dataclass
from pathlib import Path

import bc_number_screen
from apcy.dupes.normalize import normalize, tokens
from markdown_it import MarkdownIt

STUDY_ROOT = Path("study-bc")
PROSE_MIN_TOKENS = 6
PROSE_MIN_JACCARD = 0.55
VALUE_MIN_SHARED = 4
EXPR_MIN_CHARS = 8
EXPRESSION = re.compile(r"\\\((.+?)\\\)|\\\[(.+?)\\\]|`([^`]+)`")
NUMBER = re.compile(r"(?<![\w.])[-+]?\d+(?:\.\d+)?(?!\d)")


@dataclass(frozen=True)
class Passage:
    location: str
    text: str


def passages(path: Path) -> list[Passage]:
    """Extract readable Markdown blocks with their starting source line."""
    source = path.read_text(encoding="utf-8")
    result = []
    for token in MarkdownIt("commonmark").parse(source):
        if token.type != "inline" or not token.content.strip():
            continue
        line = (token.map[0] + 1) if token.map else 1
        result.append(Passage(f"{path}:{line}", token.content))
    return result


def expressions(text: str) -> set[str]:
    found = set()
    for match in EXPRESSION.finditer(text):
        value = next((part for part in match.groups() if part is not None), "")
        compact = re.sub(r"\\(?:,|;|!|quad|qquad|enspace|text\s*\{[^}]*\})", "", value)
        compact = re.sub(r"\s+", "", compact).casefold()
        if len(re.sub(r"[^a-z0-9]", "", compact)) >= EXPR_MIN_CHARS:
            found.add(compact)
    return found


def signals(answer: str, passage: str) -> dict[str, str]:
    result: dict[str, str] = {}
    shared_expr = expressions(answer) & expressions(passage)
    if shared_expr:
        result["expression"] = "; ".join(sorted(shared_expr))
    left, right = set(tokens(normalize(answer))), set(tokens(normalize(passage)))
    common = left & right
    union = left | right
    score = len(common) / len(union) if union else 0.0
    if len(common) >= PROSE_MIN_TOKENS and score >= PROSE_MIN_JACCARD:
        result["prose"] = f"{len(common)} tokens; Jaccard {score:.2f}"
    vals_a = {abs(float(value)) for value in NUMBER.findall(answer)}
    vals_b = {abs(float(value)) for value in NUMBER.findall(passage)}
    shared_values = sorted(vals_a & vals_b)
    if (
        len(shared_values) >= VALUE_MIN_SHARED
        and len(shared_values) / max(1, len(vals_a)) >= 0.75
    ):
        result["values"] = ", ".join(f"{value:g}" for value in shared_values)
    return result


def features(text: str) -> tuple[set[str], set[str], set[float]]:
    return (
        expressions(text),
        set(tokens(normalize(text))),
        {abs(float(value)) for value in NUMBER.findall(text)},
    )


def candidates() -> tuple[list[tuple[str, str, dict[str, str]]], dict[str, int]]:
    items = bc_number_screen.item_rows(range(1, 6))
    study_files = sorted(STUDY_ROOT.rglob("*.md"))
    study_passages = [(p, features(p.text)) for path in study_files for p in passages(path)]
    rows = []
    counts: Counter[str] = Counter()
    for item_id, item in items.items():
        answer = item["answer"]
        if not answer.strip():
            continue
        answer_expr, answer_tokens, answer_values = features(answer)
        for passage, (passage_expr, passage_tokens, passage_values) in study_passages:
            found: dict[str, str] = {}
            shared_expr = answer_expr & passage_expr
            if shared_expr:
                found["expression"] = "; ".join(sorted(shared_expr))
            common = answer_tokens & passage_tokens
            union = answer_tokens | passage_tokens
            score = len(common) / len(union) if union else 0.0
            if len(common) >= PROSE_MIN_TOKENS and score >= PROSE_MIN_JACCARD:
                found["prose"] = f"{len(common)} tokens; Jaccard {score:.2f}"
            shared_values = sorted(answer_values & passage_values)
            if (
                len(shared_values) >= VALUE_MIN_SHARED
                and len(shared_values) / max(1, len(answer_values)) >= 0.75
            ):
                found["values"] = ", ".join(f"{value:g}" for value in shared_values)
            if found:
                rows.append((item_id, passage.location, found))
                counts.update(found.keys())
    return rows, {
        "items": len(items),
        "study_files": len(study_files),
        "study_passages": len(study_passages),
        "pairs": len(rows),
        **{f"{key}_signals": counts[key] for key in ("expression", "prose", "values")},
    }


def main() -> int:
    rows, counts = candidates()
    print("# BC item ↔ study-bank answer screening candidates")
    print(
        "# Thresholds: expression ≥8 alphanumeric chars; prose ≥6 shared tokens and "
        "Jaccard ≥0.55; values ≥4 shared distinct magnitudes and ≥75% of answer values."
    )
    print("# Counts: " + ", ".join(f"{key}={value}" for key, value in counts.items()))
    for item_id, location, found in rows:
        detail = " | ".join(f"{key}: {value}" for key, value in found.items())
        base_id = item_id.split("/", 1)[0]
        item_path = f"items/calculus-bc/bc-{base_id.split('-')[1]}/{base_id}.yaml"
        print(f"{item_id}\t{item_path}\t{location}\t{detail}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
