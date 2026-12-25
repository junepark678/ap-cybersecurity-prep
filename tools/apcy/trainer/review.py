"""Blind solves: the sheet a solver reads, the answers mapped back, and what the gate requires.

The solve sheet leaves out the key, feedback, traps, explanation, difficulty, tags and author, and
shows the options as A to D in an order taken from a digest of the item, so position says nothing.
The solver writes an answers file:

    schema_version: 1
    skill: sat-rw-i-01
    solver: opus-5.5
    answers:
      - item: sat-rw-i-01-s01
        hash: <copied from the sheet>
        answer: B            # a letter, or the typed answer; null if none can be given
        also: [C]            # optional: other options that are also defensible
        note: "why"          # required with `also` or a null answer

`apcy trainer record-solve` turns each answer into a review.yaml row in the item's own option ids.
A row that disagrees needs `ruling: {by, verdict: keep|fix|drop, why}`, written by a third model.
"""

from __future__ import annotations

import re
from fractions import Fraction
from pathlib import Path
from typing import Any

import yaml

from apcy.trainer.load import Bank, Item, Report, Skill, read_yaml
from apcy.trainer.lock import digest, item_hash
from apcy.yamlio import LoadError

LETTERS = "ABCD"
ROW_KEYS = ("item", "rev", "hash", "author", "solver", "given", "agrees", "note", "ruling")
VENDOR_WORDS = {"claude", "gpt", "openai", "anthropic", "low", "medium", "high", "xhigh", "max"}


def model_line(name: str) -> str:
    """`claude-sonnet-5-6` and `sonnet-5.5` are one line, `sonnet`; `gpt-6.3-astra` is `astra`."""
    words = re.findall(r"[a-z]+", name.lower())
    return next((word for word in words if word not in VENDOR_WORDS), words[0] if words else name)


def needs_solve(item: Item) -> bool:
    check = item.data.get("check")
    return item.origin == "authored" and isinstance(check, dict) and check.get("kind") == "blind"


def shown_order(data: dict[str, Any]) -> list[str]:
    """Option ids in the order the solve sheet shows them. The seed includes feedback the solver
    cannot see, so the order cannot be worked back."""
    seed = item_hash(data)
    options = {option["id"]: option for option in data["answer"]["options"]}
    return sorted(options, key=lambda key: digest([seed, options[key]]))


def solve_sheet(skill: Skill) -> str:
    """YAML of every blind item that has no solve at its current hash."""
    rows = _rows(skill)
    items = []
    for item in skill.items:
        data = item.data
        if not needs_solve(item) or any(
            row.get("item") == item.id
            and row.get("hash") == item_hash(data)
            and model_line(str(row.get("solver"))) != _author_line(data)
            for row in rows
        ):
            continue
        entry: dict[str, Any] = {"item": item.id, "hash": item_hash(data)}
        if data.get("passage"):
            entry["passage"] = data["passage"]
        entry["stem"] = data["stem"]
        answer = data["answer"]
        if answer["kind"] == "choice":
            content = {option["id"]: option["content"] for option in answer["options"]}
            entry["options"] = {
                letter: content[key]
                for letter, key in zip(LETTERS, shown_order(data), strict=True)
            }
        elif answer["kind"] == "numeric":
            entry["format"] = "a number" + (f", in {answer['unit']}" if answer.get("unit") else "")
        else:
            entry["format"] = answer["format"]
        items.append(entry)
    sheet = {
        "schema_version": 1,
        "skill": skill.id,
        "instructions": (
            "Solve each question from what is shown. Answer with a letter or the typed value, "
            "null if none can be given. List any other defensible letter under `also`, and give a "
            "`note` whenever you do or answer null. Reply as YAML: {schema_version: 1, skill, "
            "solver: <your model>, answers: [{item, hash, answer, also, note}]}"
        ),
        "items": items,
    }
    return _dump(sheet)


class _Plain(yaml.SafeDumper):
    def ignore_aliases(self, data: Any) -> bool:
        return True


def _dump(value: Any) -> str:
    return yaml.dump(value, Dumper=_Plain, sort_keys=False, allow_unicode=True, width=100)


def _rows(skill: Skill) -> list[dict[str, Any]]:
    review = skill.review
    rows = review.get("reviews") if isinstance(review, dict) else None
    return [row for row in rows if isinstance(row, dict)] if isinstance(rows, list) else []


def _author_line(data: dict[str, Any]) -> str:
    origin = data.get("origin")
    return model_line(str(origin.get("author"))) if isinstance(origin, dict) else ""


def number(text: str) -> Fraction | None:
    try:
        return Fraction(str(text).strip())
    except (ValueError, ZeroDivisionError):
        return None


def normalized(text: str, mode: str) -> str:
    if mode == "case":
        return text.casefold()
    return "".join(text.split()) if mode == "space" else text


def is_correct(answer: dict[str, Any], given: Any) -> bool:
    """Whether `given` (an option id or typed text) is the keyed answer."""
    if given is None:
        return False
    given = str(given)
    if answer["kind"] == "choice":
        return any(o["id"] == given and o["correct"] is True for o in answer["options"])
    if answer["kind"] == "short":
        mode = answer["normalize"]
        return normalized(given, mode) in {normalized(value, mode) for value in answer["accept"]}
    if answer["entry"] == "sat":
        from apcy.versioned import numeric_entry_matches

        if numeric_entry_matches(given.strip(), answer["accept"]):
            return True
    value = number(given)
    tolerance = number(answer.get("tolerance") or "0")
    return value is not None and any(
        abs(value - key) <= tolerance for key in map(number, answer["accept"]) if key is not None
    )


def record_solve(bank: Bank, path: Path) -> Report:
    """Append the rows of one answers file to its skill's review.yaml, all or nothing."""
    report = Report()
    name = str(path)
    try:
        data = read_yaml(path)
    except LoadError as error:
        report.problems.append(str(error))
        return report
    skill = bank.skills.get(data.get("skill")) if isinstance(data, dict) else None
    solver = data.get("solver") if isinstance(data, dict) else None
    answers = data.get("answers") if isinstance(data, dict) else None
    if skill is None or not isinstance(solver, str) or not isinstance(answers, list):
        report.add(name, "expected {schema_version: 1, skill, solver, answers: [...]}")
        return report
    items = {item.id: item for item in skill.items if needs_solve(item)}
    rows = []
    for index, entry in enumerate(answers):
        item = items.get(entry.get("item")) if isinstance(entry, dict) else None
        if item is None:
            report.add(name, f"answers[{index}]: not a blind item of {skill.id}")
            continue
        current = item_hash(item.data)
        if entry.get("hash") != current:
            report.add(name, "the item changed since the sheet was made; solve it again", item.id)
            continue
        if model_line(solver) == _author_line(item.data):
            report.add(name, f"solver {solver} shares the author's model line", item.id)
            continue
        answer = item.data["answer"]
        given = entry.get("answer")
        also = entry.get("also") or []
        note = str(entry.get("note") or "")
        if answer["kind"] == "choice":
            letters = dict(zip(LETTERS, shown_order(item.data), strict=True))
            unknown = [x for x in [given, *also] if x is not None and x not in letters]
            if unknown:
                report.add(name, f"answer with a letter A to D, not {unknown}", item.id)
                continue
            also = [letters[x] for x in also if x != given]
            given = None if given is None else letters[given]
        else:
            given = None if given is None else str(given)
        if (also or given is None) and not note:
            report.add(name, "`also` and a null answer need a note", item.id)
            continue
        if also:
            note = f"also defensible: {', '.join(map(str, also))}. {note}"
        rows.append(
            dict(
                zip(
                    ROW_KEYS,
                    (
                        item.id,
                        item.data["rev"],
                        current,
                        str(item.data["origin"]["author"]),
                        solver,
                        given,
                        is_correct(answer, given) and not also,
                        note,
                        None,
                    ),
                    strict=True,
                )
            )
        )
    if report.problems or not rows:
        return report
    replaced = {(row["item"], row["hash"], row["solver"]) for row in rows}
    kept = [
        row
        for row in _rows(skill)
        if (row.get("item"), row.get("hash"), row.get("solver")) not in replaced
    ]
    skill.review = {"schema_version": 1, "skill": skill.id, "reviews": [*kept, *rows]}
    (skill.directory / "review.yaml").write_text(_dump(skill.review), encoding="utf-8")
    return report


def _ruling_problem(row: dict[str, Any]) -> str | None:
    ruling = row.get("ruling")
    if not isinstance(ruling, dict):
        return "the solver disagrees and there is no ruling"
    by, verdict, why = (ruling.get(key) for key in ("by", "verdict", "why"))
    if not by or not why or verdict not in ("keep", "fix", "drop"):
        return "a ruling is {by, verdict: keep|fix|drop, why}"
    if model_line(str(by)) in (model_line(str(row["author"])), model_line(str(row["solver"]))):
        return f"the ruling by {by} must come from a third model line"
    if verdict != "keep":
        return f"ruled {verdict}, and the item is unchanged"
    return None


def check_review(skill: Skill, report: Report) -> None:
    path = f"{skill.path}/review.yaml"
    rows = _rows(skill)
    if skill.review is not None and (
        not isinstance(skill.review, dict)
        or not isinstance(skill.review.get("reviews"), list)
        or any(set(row) != set(ROW_KEYS) for row in rows)
    ):
        keys = ", ".join(ROW_KEYS)
        report.add(path, f"expected {{schema_version, skill, reviews: [{{{keys}}}]}}")
        return
    unsolved, same_line = [], []
    for item in skill.items:
        if not needs_solve(item):
            continue
        try:
            current = item_hash(item.data)
            mine = [r for r in rows if r.get("item") == item.id and r.get("hash") == current]
            independent = [
                r for r in mine if model_line(str(r["solver"])) != _author_line(item.data)
            ]
            if not independent:
                (same_line if mine else unsolved).append(item.id.removeprefix(f"{skill.id}-"))
            for row in mine:
                agrees = row["agrees"] is True and is_correct(item.data["answer"], row["given"])
                if not agrees and (problem := _ruling_problem(row)):
                    report.add(path, f"{problem} (solver {row['solver']})", item.id, item.line)
        except (KeyError, TypeError, AttributeError):
            continue  # a malformed item; the schema check names it
    for names, message in (
        (unsolved, "no blind solve at the current hash"),
        (same_line, "solved only by the author's own model line"),
    ):
        if names:
            report.add(
                f"{skill.path}/items.yaml",
                f"{len(names)} items with {message} ({' '.join(names)}); "
                f"see `uv run apcy trainer solve-sheet {skill.id}`",
            )
