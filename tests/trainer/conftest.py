"""A throwaway repository holding synthetic Trainer content."""

from __future__ import annotations

import random
import shutil
from pathlib import Path
from typing import Any

import pytest
import yaml
from apcy.trainer import review, templates
from apcy.trainer.check import check
from apcy.trainer.load import load
from apcy.trainer.lock import write_lock

ROOT = Path(__file__).resolve().parents[2]


class Tree:
    def __init__(self, root: Path) -> None:
        self.root = root
        for name in ("trainer/skills.json", "specs/framework", "registry"):
            source, target = ROOT / name, root / name
            target.parent.mkdir(parents=True, exist_ok=True)
            (shutil.copytree if source.is_dir() else shutil.copy)(source, target)

    def directory(self, skill: str) -> Path:
        program = {"cy": "cy", "bc": "bc"}.get(skill.split("-")[0])
        program = program or ("sat-rw" if skill.startswith("sat-rw") else "sat-math")
        return self.root / "trainer/content" / program / skill

    def write(self, skill: str, name: str, value: Any) -> None:
        directory = self.directory(skill)
        directory.mkdir(parents=True, exist_ok=True)
        (directory / name).write_text(yaml.safe_dump(value, sort_keys=False), encoding="utf-8")

    def items(self, skill: str, items: list[dict[str, Any]]) -> None:
        self.write(skill, "items.yaml", {"schema_version": 1, "skill": skill, "items": items})

    def template(self, path: str, source: str) -> None:
        """Add or replace one template module, such as sat_math/seeded.py."""
        module = self.root / "templates" / path
        module.parent.mkdir(parents=True, exist_ok=True)
        module.write_text(source, encoding="utf-8")

    def lock(self, skill: str) -> list[str]:
        bank, _ = load(self.root)
        return write_lock(bank, bank.skills[skill]).problems

    def solve(
        self, skill: str, solver: str = "opus-5.5", source: Path | None = None, **changes: Any
    ) -> list[str]:
        """Answer the solve sheet with the key; `changes` overrides fields of every answer.
        `source` is a pack's directory, in place of the bank."""
        bank, _ = load(self.root, source)
        sheet = yaml.safe_load(review.solve_sheet(bank.skills[skill]))
        by_id = {item.id: item.data for item in bank.skills[skill].items}
        answers = []
        for entry in sheet["items"]:
            answer = by_id[entry["item"]]["answer"]
            if answer["kind"] == "choice":
                order = review.shown_order(by_id[entry["item"]])
                right = next(o["id"] for o in answer["options"] if o["correct"])
                given: Any = "ABCD"[order.index(right)]
            else:
                given = answer["accept"][0]
            answers.append({"item": entry["item"], "hash": entry["hash"], "answer": given})
            answers[-1].update(changes)
        path = self.root / "answers.yaml"
        path.write_text(
            yaml.safe_dump(
                {"schema_version": 1, "skill": skill, "solver": solver, "answers": answers}
            )
        )
        bank, _ = load(self.root, source)
        return review.record_solve(bank, path).problems

    def finish(self, skill: str) -> None:
        assert self.lock(skill) == []
        assert self.solve(skill) == []

    def problems(self, *targets: str) -> list[str]:
        return check(self.root, list(targets))[1].problems


def words(seed: str, count: int) -> str:
    """Pronounceable nonsense, so that synthetic items share no text."""
    rng = random.Random(seed)
    return " ".join(
        "".join(rng.choice("bdfgklmnprstvz") + rng.choice("aeiou") for _ in range(3))
        for _ in range(count)
    )


def paragraph(text: str) -> list[dict[str, str]]:
    return [{"type": "paragraph", "text": text}]


def make_item(skill: str, number: int = 1, **changes: Any) -> dict[str, Any]:
    ident = f"{skill}-s{number:02d}"
    cyber = skill.startswith("cy-")
    topic = skill[3:].replace("-", ".")
    item = {
        "id": ident,
        "rev": 1,
        "difficulty": "medium",
        "est_seconds": 60,
        "tags": {"lo": [f"{topic}.A"], "code": "2.A"} if cyber else {"lo": [], "code": None},
        "passage": None,
        "stem": paragraph(f"Which entry matches {words(ident, 9)}?"),
        "answer": {
            "kind": "choice",
            "order": "shuffle",
            "options": [
                {
                    "id": letter,
                    "correct": letter == "a",
                    "content": paragraph(words(f"{ident}{letter}", 3 if letter == "a" else 4)),
                    "feedback": f"Compare the entry with {words(letter, 2)}.",
                }
                for letter in "abcd"
            ],
        },
        "explanation": paragraph("The first entry fits every stated condition."),
        "origin": {"kind": "authored", "author": "sonnet-5.6"},
        "check": {"kind": "blind"},
    }
    return {**item, **changes}


@pytest.fixture
def tree(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Tree:
    # The repository's templates belong to its bank. A throwaway one has those a test writes.
    monkeypatch.setattr(templates, "ROOT", tmp_path / "templates")
    return Tree(tmp_path)
