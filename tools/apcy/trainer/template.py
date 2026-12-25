"""Deterministic template generation and independent key verification."""

from __future__ import annotations

import hashlib
import importlib.util
import json
import random
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Callable

from apcy.drills.model import Reject

ROOT = Path(__file__).resolve().parents[3]
TEMPLATE_ROOT = Path(__file__).with_name("templates")
LEVELS = {"easy": "e", "medium": "m", "hard": "h"}
CY_TAGS = {
    "cy-3-4": {"lo": ["LO-3.4.B"], "code": "EK-3.4.B.2"},
    "cy-4-2": {"lo": ["LO-4.2.B"], "code": "EK-4.2.B.4"},
    "cy-5-2": {"lo": ["LO-5.2.D"], "code": "EK-5.2.D.2"},
    "cy-5-3": {"lo": ["LO-5.3.A"], "code": "EK-5.3.A.4"},
    "cy-5-4": {"lo": ["LO-5.4.B"], "code": "EK-5.4.B.1"},
    "cy-5-6": {"lo": ["LO-5.6.E"], "code": "EK-5.6.E.1"},
}


@dataclass(frozen=True)
class Printed:
    """Only learner-visible material and answer-format metadata."""

    stem: str
    passage: str | None = None
    options: tuple[tuple[str, str], ...] = ()
    format_hint: str = "short"


@dataclass(frozen=True)
class Draft:
    stem: str
    answer: str | int | float
    explanation: str
    passage: str | None = None
    format_hint: str = "short"
    feedback: tuple[tuple[str, str, str], ...] = ()


@dataclass(frozen=True)
class Template:
    key: str
    version: int
    levels: tuple[str, ...]
    draw: Callable[[random.Random, str], Draft]
    solve: Callable[[Printed], str | int | float]
    est_seconds: int = 60


def _canonical(value: Any) -> str:
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"))


def _source_digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def discover() -> list[tuple[str, Path, Any]]:
    found = []
    for path in sorted(TEMPLATE_ROOT.glob("*/*.py")):
        if path.name.startswith("_"):
            continue
        spec = importlib.util.spec_from_file_location(f"apcy_template_{path.stem}", path)
        if spec is None or spec.loader is None:
            raise ValueError(f"cannot load template {path}")
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        skill = getattr(module, "SKILL", None)
        templates = getattr(module, "TEMPLATES", None)
        if not isinstance(skill, str) or not isinstance(templates, list):
            raise ValueError(f"{path}: expected SKILL and TEMPLATES")
        found.append((skill, path, module))
    return found


def _printed(draft: Draft) -> Printed:
    return Printed(
        draft.stem,
        draft.passage,
        tuple((i, text) for i, text, _ in draft.feedback),
        draft.format_hint,
    )


def _answer(value: str | int | float) -> str:
    return str(value).strip()


def _one_variant(
    skill: str,
    template: Template,
    level: str,
    number: int,
    reserved: set[str] | None = None,
) -> dict[str, Any]:
    rng = random.Random(f"{skill}/{template.key}{level}/{template.version}/{number}")
    seen: set[str] = set()
    for attempt in range(512):
        try:
            draft = template.draw(rng, level)
            if not isinstance(draft, Draft):
                raise TypeError("draw must return Draft")
            printed = _printed(draft)
            visible = _canonical(
                {
                    "stem": [{"type": "paragraph", "text": printed.stem}],
                    "passage": (
                        [{"type": "paragraph", "text": printed.passage}]
                        if printed.passage
                        else None
                    ),
                    "options": [text for _, text in printed.options],
                    "format_hint": printed.format_hint,
                }
            )
            if visible in seen or (reserved is not None and visible in reserved):
                continue
            seen.add(visible)
            solved = _answer(template.solve(printed))
            expected = _answer(draft.answer)
            if solved != expected:
                raise ValueError(
                    f"independent solver returned {solved!r}, generator key is {expected!r}"
                )
            if draft.feedback:
                option_rows = []
                correct_count = 0
                if len(draft.feedback) != 4:
                    raise ValueError(f"choice has {len(draft.feedback)} options, expected four")
                for index, (_option_id, content, reason) in enumerate(draft.feedback):
                    correct = _answer(content) == expected
                    correct_count += correct
                    option_rows.append(
                        {
                            "id": "abcd"[index],
                            "content": [{"type": "paragraph", "text": content}],
                            "correct": correct,
                            "feedback": "Correct." if correct else reason,
                        }
                    )
                if correct_count != 1:
                    raise ValueError(f"choice has {correct_count} correct options")
                answer: dict[str, Any] = {
                    "kind": "choice",
                    "order": "shuffle",
                    "options": option_rows,
                }
            else:
                answer = {
                    "kind": "short",
                    "accept": [expected],
                    "normalize": "exact",
                    "format": draft.format_hint,
                    "keyboard": "text",
                    "near": [],
                }
            ident = f"{skill}-{template.key}{LEVELS[level]}-{number:03d}"
            return {
                "id": ident,
                "skill": skill,
                "rev": template.version,
                "difficulty": level,
                "est_seconds": template.est_seconds,
                "tags": CY_TAGS.get(skill, {"lo": [], "code": None}),
                "passage": (
                    [{"type": "paragraph", "text": draft.passage}] if draft.passage else None
                ),
                "stem": [{"type": "paragraph", "text": draft.stem}],
                "answer": answer,
                "explanation": [{"type": "paragraph", "text": draft.explanation}],
                "origin": {"kind": "drill", "from": template.key},
                "check": {"kind": "machine", "hook": f"{skill}:{template.key}"},
            }
        except Reject:
            continue
        except Exception as exc:
            raise ValueError(f"{skill} {template.key} {level} variant {number}: {exc}") from exc
    raise ValueError(
        f"{skill} {template.key} {level} variant {number}: "
        "could not draw unique variant in 512 attempts"
    )


def variants(skill: str) -> list[dict[str, Any]]:
    output = []
    for found_skill, path, module in discover():
        if found_skill != skill:
            continue
        for template in module.TEMPLATES:
            for level in template.levels:
                printed_seen: set[str] = set()
                for number in range(1, 65):
                    item = _one_variant(skill, template, level, number, printed_seen)
                    printed = _canonical(
                        {
                            "stem": item["stem"],
                            "passage": item["passage"],
                            "options": [
                                option["content"] for option in item["answer"].get("options", [])
                            ],
                            "format_hint": item["answer"].get("format"),
                        }
                    )
                    if printed in printed_seen:
                        raise ValueError(
                            f"{skill} {template.key} {level} variant {number}: "
                            "repeated printed question"
                        )
                    printed_seen.add(printed)
                    output.append(item)
    if not output:
        raise ValueError(f"no templates for skill {skill}")
    return output


def verify() -> list[str]:
    failures = []
    for skill, path, module in discover():
        for template in module.TEMPLATES:
            for level in template.levels:
                rendered: set[str] = set()
                for number in range(1, 65):
                    try:
                        item = _one_variant(skill, template, level, number, rendered)
                        printed = _canonical({"stem": item["stem"], "passage": item["passage"]})
                        if printed in rendered:
                            raise ValueError("repeated printed question")
                        rendered.add(printed)
                        if (
                            item["answer"]["kind"] == "choice"
                            and sum(o["correct"] for o in item["answer"]["options"]) != 1
                        ):
                            raise ValueError("choice does not have exactly one correct option")
                    except Exception as exc:
                        failures.append(f"{skill} {template.key} {level} variant {number}: {exc}")
    return failures


def verify_main() -> int:
    failures = verify()
    if failures:
        print("\n".join(failures))
        return 1
    print("template verification passed")
    return 0
