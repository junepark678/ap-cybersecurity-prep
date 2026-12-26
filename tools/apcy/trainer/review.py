"""Blind solves: the sheet a solver reads, the answers mapped back, and what the gate requires.

The solve sheet leaves out the key, feedback, traps, explanation, difficulty, tags and author, and
shows the options as A to D in an order taken from a digest of what is shown, so position says
nothing. The solver writes an answers file:

    schema_version: 1
    skill: sat-rw-i-01
    solver: opus-5.5
    answers:
      - item: sat-rw-i-01-s01
        hash: <the 12 digits from the sheet>
        answer: B            # a letter, or the typed answer; null if none can be given
        also: [C]            # optional: other options that are also defensible
        note: "why"          # required with `also` or a null answer

The sheet's hash covers only what the solver sees, so it cannot be used to test a guess at the key.
`apcy trainer record-solve` turns each answer into a review.yaml row in the item's own option ids.
The row's `hash` covers what the solver saw and the key (`solve_hash`): correcting feedback, an
explanation or a trap costs no new solve. A row is never replaced. A row that disagrees needs
`ruling: {by, verdict: keep|fix|drop, why}`, written by a third model.

Hand-written items with a blind check are each solved. Of a template, one variant is solved for
each level and each question the level asks (`_question`): of those, the one whose `[id, rev]` has
the smallest SHA-256, so the choice is the same on every machine and moves when `VERSION` rises.
Its row holds the variant's id and the template version as `rev`, and counts only for that
version. The author is the template's `author`.

A solver, an author and a ruler are told apart by model line: the one of `MODEL_LINES` in the name.
"""

from __future__ import annotations

import re
from fractions import Fraction
from pathlib import Path
from typing import Any

import yaml

from apcy.trainer.load import Bank, Item, Report, Skill, read_yaml
from apcy.trainer.lock import digest
from apcy.yamlio import LoadError

LETTERS = "ABCD"
ROW_KEYS = ("item", "rev", "hash", "author", "solver", "given", "agrees", "note", "ruling")
MODEL_LINES = ("sonnet", "opus", "haiku", "fable", "astra", "sol", "luna")
ONE_LINE = f"one of {', '.join(MODEL_LINES)}"
HASH_DIGITS = 12


def model_line(name: str) -> str | None:
    """`Claude Code (Sonnet 5.6)` and `sonnet-5.5` are the line `sonnet`. None when a name holds no
    line or more than one, since it then cannot show who is independent of whom."""
    words = set(re.findall(r"[a-z]+", name.lower()))
    found = [line for line in MODEL_LINES if line in words]
    return found[0] if len(found) == 1 else None


def _independent(solver: Any, item: Item) -> bool:
    line, author = model_line(str(solver)), _author_line(item)
    return line is not None and author is not None and line != author


def needs_solve(item: Item) -> bool:
    """Whether a hand-written item needs a blind solve."""
    check = item.data.get("check")
    return item.origin == "authored" and isinstance(check, dict) and check.get("kind") == "blind"


def _question(data: dict[str, Any]) -> str:
    """What a variant asks: the last paragraph of its stem, or else its last formula, with the
    numbers blanked."""
    stem = data.get("stem") or []
    asked = [block["text"] for block in stem if block["type"] == "paragraph"]
    asked = asked or [block["tex"] for block in stem if "tex" in block]
    return re.sub(r"\d+(?:[.,:]\d+)*", "#", str(asked[-1])) if asked else ""


def chosen_variants(skill: Skill) -> list[Item]:
    """The variants a blind solver is asked: one for each level of each template and each question
    that level asks. A withdrawn variant is not asked, and the next one stands for its question."""

    def rank(item: Item) -> str:
        return digest([item.id, item.data.get("rev")])

    chosen: dict[tuple[str, str], Item] = {}
    for item in skill.of("template"):
        if item.withdrawn:
            continue
        asked = (item.id.rsplit("-", 1)[0], _question(item.data))
        if asked not in chosen or rank(item) < rank(chosen[asked]):
            chosen[asked] = item
    return [chosen[asked] for asked in sorted(chosen)]


def blind_items(skill: Skill) -> list[Item]:
    return [*filter(needs_solve, skill.items), *chosen_variants(skill)]


def _solves(row: dict[str, Any], item: Item) -> bool:
    """Whether a row is about this question and key; a template's also about this version."""
    return (
        row.get("item") == item.id
        and row.get("hash") == solve_hash(item.data)
        and (item.origin != "template" or row.get("rev") == item.data["rev"])
    )


def _format(answer: dict[str, Any]) -> str:
    """What the sheet says about a typed answer."""
    if answer["kind"] == "numeric":
        return "a number" + (f", in {answer['unit']}" if answer.get("unit") else "")
    return answer["format"]


def _seen(data: dict[str, Any]) -> dict[str, Any]:
    """What a solver is asked. Nothing in it tells which answer is keyed, or in what order the
    options were written."""
    answer = data["answer"]
    asked = {"passage": data.get("passage"), "stem": data["stem"], "kind": answer["kind"]}
    if answer["kind"] == "choice":
        asked["options"] = sorted((o["content"] for o in answer["options"]), key=digest)
    else:
        asked["format"] = _format(answer)
    return asked


def sheet_hash(data: dict[str, Any]) -> str:
    """The digest a solve sheet shows: the question as asked."""
    return digest(_seen(data))


def solve_hash(data: dict[str, Any]) -> str:
    """The digest a review row binds to: the question as asked, and its key."""
    answer = data["answer"]
    if answer["kind"] == "choice":
        key: Any = sorted(
            ({name: o[name] for name in ("id", "content", "correct")} for o in answer["options"]),
            key=lambda option: option["id"],
        )
    else:
        names = ("tolerance", "entry", "unit", "normalize", "format")
        key = {name: answer.get(name) for name in names}
        key["accept"] = sorted(map(str, answer["accept"]))
    return digest([_seen(data), key])


def shown_order(data: dict[str, Any]) -> list[str]:
    """Option ids in the order the solve sheet shows them. It depends only on what the sheet shows,
    so it holds while feedback is corrected and says nothing about the ids."""
    content = {option["id"]: option["content"] for option in data["answer"]["options"]}
    seed = sheet_hash(data)
    return sorted(content, key=lambda key: digest([seed, content[key]]))


def solve_sheet(skill: Skill) -> str:
    """YAML of every blind item that has no independent solve of its question and key."""
    rows = _rows(skill)
    items = []
    for item in blind_items(skill):
        data = item.data
        if any(_solves(row, item) and _independent(row.get("solver"), item) for row in rows):
            continue
        entry: dict[str, Any] = {"item": item.id, "hash": sheet_hash(data)[:HASH_DIGITS]}
        if data.get("passage"):
            entry["passage"] = data["passage"]
        entry["stem"] = data["stem"]
        answer = data["answer"]
        if answer["kind"] == "choice":
            content = {option["id"]: option["content"] for option in answer["options"]}
            entry["options"] = {
                letter: content[key] for letter, key in zip(LETTERS, shown_order(data), strict=True)
            }
        else:
            entry["format"] = _format(answer)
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


def _author(item: Item) -> str:
    if item.origin == "template":
        return item.template_author
    origin = item.data.get("origin")
    return str(origin.get("author")) if isinstance(origin, dict) else ""


def _author_line(item: Item) -> str | None:
    return model_line(_author(item))


def _nameless(item: Item) -> str:
    field = "Template.author" if item.origin == "template" else "origin.author"
    return f"{field} {_author(item)!r} must name exactly {ONE_LINE}"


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


def _malformed(skill: Skill) -> bool:
    review = skill.review
    if review is None:
        return False
    if not isinstance(review, dict) or not isinstance(review.get("reviews"), list):
        return True
    return any(not isinstance(row, dict) or set(row) != set(ROW_KEYS) for row in review["reviews"])


def _row(item: Item, entry: dict[str, Any], solver: str) -> dict[str, Any] | str:
    """The review row for one answer, or why it is refused."""
    data = item.data
    shown = sheet_hash(data)
    given_hash = str(entry.get("hash") or "").strip().lower()
    if len(given_hash) < HASH_DIGITS or not shown.startswith(given_hash):
        return (
            f"hash {given_hash!r} is not this question's; copy the {HASH_DIGITS} digits from a "
            "current solve sheet"
        )
    if _author_line(item) is None:
        return _nameless(item)
    if model_line(solver) == _author_line(item):
        return f"solver {solver} shares the author's model line"
    answer = data["answer"]
    given = entry.get("answer")
    also = entry.get("also") or []
    also = [also] if isinstance(also, str) else list(also)
    note = str(entry.get("note") or "")
    if answer["kind"] == "choice":
        letters = dict(zip(LETTERS, shown_order(data), strict=True))
        given = None if given is None else str(given).strip().upper()
        also = [str(x).strip().upper() for x in also]
        unknown = [x for x in [given, *also] if x is not None and x not in letters]
        if unknown:
            return f"answer with a letter A to D, not {unknown}"
        also = [letters[x] for x in also if x != given]
        given = None if given is None else letters[given]
    elif given is not None:
        given = str(given)
        if not any("\u2212" in str(value) for value in answer["accept"]):
            given = given.replace("\u2212", "-")  # a typeset minus sign
    if (also or given is None) and not note:
        return "`also` and a null answer need a note"
    if also:
        note = f"also defensible: {', '.join(map(str, also))}. {note}"
    values = (
        item.id,
        data["rev"],
        solve_hash(data),
        _author(item),
        solver,
        given,
        is_correct(answer, given) and not also,
        note,
        None,
    )
    return dict(zip(ROW_KEYS, values, strict=True))


def record_solve(bank: Bank, path: Path) -> Report:
    """Append the rows of one answers file to its skill's review.yaml. A refused answer is named
    and the others are still recorded."""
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
    if model_line(solver) is None:
        report.add(name, f"solver {solver!r} must name exactly {ONE_LINE}")
        return report
    if _malformed(skill):
        report.add(f"{skill.path}/review.yaml", "is malformed; nothing was added to it")
        return report
    items = {item.id: item for item in blind_items(skill)}
    old, new = _rows(skill), []
    for index, entry in enumerate(answers):
        ident = entry.get("item") if isinstance(entry, dict) else None
        item = items.get(ident) if isinstance(ident, str) else None
        if item is None:
            report.add(name, f"answers[{index}]: not a blind item of {skill.id}", ident)
            continue
        try:
            row = _row(item, entry, solver)
        except (KeyError, TypeError, ValueError, AttributeError):
            row = "the item is malformed; run `uv run apcy trainer check`"
        if isinstance(row, str):
            report.add(name, row, item.id)
            continue
        earlier = [
            other
            for other in (*old, *new)
            if (other["item"], other["hash"]) == (row["item"], row["hash"])
            and (item.origin != "template" or other["rev"] == row["rev"])
            and model_line(str(other["solver"])) == model_line(solver)
        ]
        # The same answer in other words is the same solve.
        if not earlier:
            new.append(row)
        elif any((o["given"], o["agrees"]) != (row["given"], row["agrees"]) for o in earlier):
            report.add(
                name,
                f"{solver} already answered this question differently; a row is never replaced",
                item.id,
            )
    if new:
        skill.review = {"schema_version": 1, "skill": skill.id, "reviews": [*old, *new]}
        skill.directory.mkdir(parents=True, exist_ok=True)
        (skill.directory / "review.yaml").write_text(_dump(skill.review), encoding="utf-8")
    report.warnings.append(f"added {len(new)} rows from {len(answers)} answers")
    return report


def _ruling_problem(row: dict[str, Any], author: str | None) -> str | None:
    ruling = row.get("ruling")
    if not isinstance(ruling, dict):
        return "the solver disagrees and there is no ruling"
    by, verdict, why = (ruling.get(key) for key in ("by", "verdict", "why"))
    if not by or not why or verdict not in ("keep", "fix", "drop"):
        return "a ruling is {by, verdict: keep|fix|drop, why}"
    if model_line(str(by)) is None:
        return f"the ruling's by {by!r} must name exactly {ONE_LINE}"
    solved = [model_line(str(row[name])) for name in ("author", "solver")]
    if model_line(str(by)) in (author, *solved):
        return f"the ruling by {by} must come from a third model line"
    if verdict != "keep":
        return (
            f"ruled {verdict}, and the question and key are unchanged (if only feedback or the "
            "explanation needed work, the verdict is keep)"
        )
    return None


def _row_line(text: str, rows: list[dict[str, Any]], row: dict[str, Any]) -> int | None:
    """The line of review.yaml on which `row` names its item."""
    name = re.escape(str(row.get("item")))
    starts = [m.start() for m in re.finditer(rf"\bitem:\s*['\"]?{name}(?![\w-])", text)]
    nth = [other for other in rows if other.get("item") == row.get("item")].index(row)
    return text.count("\n", 0, starts[nth]) + 1 if nth < len(starts) else None


def check_review(skill: Skill, report: Report) -> None:
    path = f"{skill.path}/review.yaml"
    rows = _rows(skill)
    if _malformed(skill):
        keys = ", ".join(ROW_KEYS)
        report.add(path, f"expected {{schema_version, skill, reviews: [{{{keys}}}]}}")
        return
    file = skill.directory / "review.yaml"
    text = file.read_text(encoding="utf-8") if rows else ""
    unsolved, same_line = [], []
    for item in blind_items(skill):
        try:
            mine = [r for r in rows if _solves(r, item)]
            if _author_line(item) is None:
                report.add(item.path, _nameless(item), item.id, item.line)
            elif not any(_independent(r["solver"], item) for r in mine):
                (same_line if mine else unsolved).append(item.id.removeprefix(f"{skill.id}-"))
            for row in mine:
                agrees = row["agrees"] is True and is_correct(item.data["answer"], row["given"])
                if not agrees and (problem := _ruling_problem(row, _author_line(item))):
                    message = f"{problem} (solver {row['solver']})"
                    report.add(path, message, item.id, _row_line(text, rows, row))
        except (KeyError, TypeError, AttributeError, ValueError):
            continue  # a malformed item; the schema check names it
    for names, message in (
        (unsolved, "no blind solve of the current question and key"),
        (same_line, "no solve from a model line other than the author's"),
    ):
        if names:
            report.add(
                f"{skill.path}/review.yaml"
                if skill.document is None
                else f"{skill.path}/items.yaml",
                f"{len(names)} items with {message} ({' '.join(names)}); "
                f"see `uv run apcy trainer solve-sheet {skill.id}`",
            )
