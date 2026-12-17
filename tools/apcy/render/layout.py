"""Optional page-break hints: exams/<exam>/layout.yaml (schema: schemas/layout.schema.json)."""

from __future__ import annotations

import json
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from jsonschema import Draft202012Validator

from apcy.schemas import format_path, schema_dir
from apcy.yamlio import load_yaml

LAYOUT_FILE = "layout.yaml"


@dataclass(frozen=True)
class Layout:
    section1_breaks: frozenset[int] = field(default_factory=frozenset)
    section2_breaks: frozenset[str] = field(default_factory=frozenset)


def _validator() -> Draft202012Validator:
    schema = json.loads((schema_dir() / "layout.schema.json").read_text(encoding="utf-8"))
    return Draft202012Validator(schema)


def check_layout(data: Any, package: dict[str, Any]) -> list[str]:
    """Problems with a layout record, as `<field>: <message>` strings."""
    problems = [
        f"{format_path(error.absolute_path) or '(root)'}: {error.message}"
        for error in sorted(_validator().iter_errors(data), key=lambda e: list(e.absolute_path))
    ]
    if problems:
        return problems
    if data["exam"] != package["exam"]:
        problems.append(f"exam: {data['exam']!r} does not match {package['exam']!r}")
    numbers = {question["number"] for question in package["section1"]["questions"]}
    for index, number in enumerate(data.get("section1", {}).get("break_before", [])):
        if number not in numbers:
            problems.append(f"section1.break_before[{index}]: no question {number}")
    sources = {source["id"] for source in package["section2"]["sources"]}
    for index, source in enumerate(data.get("section2", {}).get("break_before", [])):
        if source not in sources:
            problems.append(f"section2.break_before[{index}]: no source {source}")
    return problems


def load_layout(exam_dir: Path, package: dict[str, Any]) -> Layout:
    path = exam_dir / LAYOUT_FILE
    if not path.exists():
        return Layout()
    data = load_yaml(path)
    problems = check_layout(data, package)
    if problems:
        raise ValueError("\n".join(f"{path}: {problem}" for problem in problems))
    return Layout(
        frozenset(data.get("section1", {}).get("break_before", [])),
        frozenset(data.get("section2", {}).get("break_before", [])),
    )
