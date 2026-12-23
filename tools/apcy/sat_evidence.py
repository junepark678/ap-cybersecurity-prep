"""Review evidence of the SAT blueprints (#367 R6).

Three files hold it, all strict YAML with closed schemas:

* ``reviews/sat/<form>/blueprint.yaml``: freeze rounds, with a hash of every slot and every path
  inventory (schema ``sat-review-blueprint``);
* ``reviews/sat/<form>/checks.yaml``: draft-stage rows for drafted items (``sat-review-checks``);
* ``reviews/sat/batch/screen.yaml``: duplicate and clue adjudications across forms
  (``sat-review-screen``).

Hashing is ``package.sha256_hex`` on parsed records. These paths avoid the legacy
``reviews/*/ledger.yaml`` lookup of ``apcy council``, and nothing here writes to
``registry/dupe-waivers.yaml``: there is no blanket waiving. Review evidence stays out of package
hashes.
"""

from __future__ import annotations

import copy
import datetime
import re
import unicodedata
from pathlib import Path
from typing import Any

from apcy import sat_blueprint_constants as K
from apcy.blueprint import schema_violations
from apcy.package import sha256_hex
from apcy.rulelib import Violation
from apcy.sat_blueprint import _flow, derive_paths, sort_violations

KIND_OF_FORMAT = {"choice-4": "choice", "spr": "numeric"}
PAIRED = {
    "open": {"pending", "rewrite"},
    "disputed": {"pending", "rewrite"},
    "fixed": {"rechecked"},
    "withdrawn": {"false-positive"},
}
UNRESOLVED = ("open", "disputed")
CLOSED = ("fixed", "withdrawn")

# The schema patterns use ``$``, which also matches before a trailing newline, and ``.``, which
# matches a control character. The metadata of a round is therefore held to the whole string here.
_DATE = re.compile(r"[0-9]{4}-[0-9]{2}-[0-9]{2}")
_TEXT = re.compile(r"\S(.*\S)?")
_REPORT = re.compile(r"(?!.*\.\.)[A-Za-z0-9][A-Za-z0-9._/-]*\.md")

ABSENT: Any = object()


def blueprint_hash(record: dict[str, Any]) -> str:
    """SHA-256 of the parsed blueprint record."""
    return sha256_hex(record)


def slot_hash(record: dict[str, Any], module: dict[str, Any], slot: dict[str, Any]) -> str:
    """Hash of one slot with its parent policy, and without its siblings."""
    policy = {
        key: module[key]
        for key in ("id", "section", "stage", "branch", "minutes", "review", "includes", "tools")
    }
    return sha256_hex(
        {
            "form": record["form"],
            "blueprint_version": record["blueprint_version"],
            "module": policy,
            "slot": slot,
        }
    )


def slot_rows(record: dict[str, Any]) -> list[dict[str, Any]]:
    """One row per authored slot, in module order."""
    rows = []
    for module in record["modules"]:
        for slot in module["slots"]:
            rows.append(
                {
                    "id": slot["id"],
                    "module": module["id"],
                    "number": slot["number"],
                    "skill": slot["skill"],
                    "kind": KIND_OF_FORMAT[slot["format"]],
                    "pretest": slot["pretest"],
                    "slot_hash": slot_hash(record, module, slot),
                }
            )
    return rows


def path_rows(record: dict[str, Any]) -> list[dict[str, Any]]:
    """The four path inventories: ordered item ids and the counts recomputed from them."""
    by_id = {module["id"]: module for module in record["modules"]}
    rows = []
    for label, visited in derive_paths(record["plan"]):
        slots = [slot for name in visited for slot in by_id[name]["slots"]]
        rows.append(
            {
                "id": label,
                "item_ids": [slot["id"] for slot in slots],
                "presented": len(slots),
                "scored": sum(1 for slot in slots if not slot["pretest"]),
                "pretests": [slot["id"] for slot in slots if slot["pretest"]],
                "minutes": sum(by_id[name]["minutes"] for name in visited),
            }
        )
    return rows


def freeze_round(
    record: dict[str, Any], *, date: str, reviewer_model: str, report: str
) -> dict[str, Any]:
    """The mechanically generated round that a reviewer signs after checking the plan."""
    return {
        "revision": record["blueprint_version"],
        "blueprint_hash": blueprint_hash(record),
        "date": date,
        "reviewer_model": reviewer_model,
        "report": report,
        "slots": slot_rows(record),
        "paths": path_rows(record),
        "findings": [],
        "content_count": 0,
        "solve_count": 0,
        "screen_status": "no-content",
    }


def freeze_evidence(
    record: dict[str, Any], *, date: str, reviewer_model: str, report: str
) -> dict[str, Any]:
    """A fresh reviews/sat/<form>/blueprint.yaml record with one round."""
    return {
        "schema_version": K.RECORD_SCHEMA_VERSION,
        "form": record["form"],
        "rounds": [freeze_round(record, date=date, reviewer_model=reviewer_model, report=report)],
    }


def dump_evidence(evidence: dict[str, Any]) -> str:
    """The canonical YAML text of a freeze evidence record: one flow line per slot row.

    Deterministic: key order is the order of the record, and every scalar is written as
    ``dump_yaml`` of the blueprint writes it. A path row is a block mapping whose id list is one
    flow line. Loading the text gives back the record exactly.
    """
    lines = [f"schema_version: {evidence['schema_version']}", f"form: {evidence['form']}"]
    if not evidence["rounds"]:
        lines.append("rounds: []")
    else:
        lines.append("rounds:")
    for entry in evidence["rounds"]:
        first = True
        for key, value in entry.items():
            prefix = "  - " if first else "    "
            first = False
            if key == "slots":
                lines.append(f"{prefix}slots:")
                lines.extend(f"      - {_flow(row)}" for row in value)
            elif key == "paths":
                lines.append(f"{prefix}paths:")
                for row in value:
                    head = "      - "
                    for name, item in row.items():
                        lines.append(f"{head}{name}: {_flow(item)}")
                        head = "        "
            elif key == "findings" and value:
                lines.append(f"{prefix}findings:")
                lines.extend(f"      - {_flow(row)}" for row in value)
            else:
                lines.append(f"{prefix}{key}: {_flow(value)}")
    return "\n".join(lines) + "\n"


def append_freeze(
    record: dict[str, Any],
    existing: Any = ABSENT,
    *,
    date: str,
    reviewer_model: str,
    report: str,
) -> dict[str, Any]:
    """The evidence record after freezing `record`: a new file, or one more round on `existing`.

    `existing` is ``ABSENT`` when there is no file. Anything else is what the file parsed to, and
    it is checked against the schema and the form before any field is read: a null, a list or a
    round without its keys is a ``ValueError``, never a crash and never silently replaced. A
    revision is frozen once: an existing newest round that already carries the blueprint's
    revision (or a later one) is refused, because a changed slot needs a bumped
    ``blueprint_version`` and so a new round, and the earlier rounds stay as history. Findings
    that are still open or disputed in the newest round are carried, unchanged, into the new one.
    """
    fresh = freeze_round(record, date=date, reviewer_model=reviewer_model, report=report)
    if existing is ABSENT:
        return freeze_evidence(record, date=date, reviewer_model=reviewer_model, report=report)
    problems = sort_violations(
        schema_violations(Path("existing evidence"), "sat-review-blueprint", existing)
    )
    if problems:
        raise ValueError(
            f"{record['form']}: the existing evidence is not a valid record "
            f"({len(problems)} problem(s), first: {problems[0]})"
        )
    if existing["form"] != record["form"]:
        raise ValueError(
            f"{record['form']}: the existing evidence is for {existing['form']}, not this form"
        )
    rounds = existing["rounds"]
    if rounds and rounds[-1]["revision"] >= record["blueprint_version"]:
        raise ValueError(
            f"{record['form']}: revision {rounds[-1]['revision']} is already frozen; "
            "bump blueprint_version for a new round"
        )
    if rounds:
        fresh["findings"] = [
            copy.deepcopy(finding)
            for finding in rounds[-1]["findings"]
            if finding["status"] in UNRESOLVED
        ]
    return {**existing, "rounds": [*rounds, fresh]}


def _metadata_problem(field: str, value: str) -> str | None:
    """Why `value` cannot be a round's `field`, or None. Whole-string rules, not the schema's."""
    if field == "date":
        try:
            if _DATE.fullmatch(value):
                datetime.date.fromisoformat(value)
                return None
        except ValueError:
            pass
        return "a real calendar day written YYYY-MM-DD"
    if field == "report":
        return None if _REPORT.fullmatch(value) else "a repository-relative .md path"
    if (
        _TEXT.fullmatch(value)
        and len(value.splitlines()) == 1
        and not any(
            unicodedata.category(c) in ("Zl", "Zp") or unicodedata.category(c)[0] == "C"
            for c in value
        )
    ):
        return None
    return "one line of text with no control character and no outer space"


def metadata_violations(
    entry: dict[str, Any], where: str, rule: str = "evidence rounds"
) -> list[Violation]:
    """Violations of the date, reviewer and report of a round or an adjudication row."""
    found = []
    for field in ("date", "reviewer_model", "report"):
        if field in entry:
            problem = _metadata_problem(field, entry[field])
            if problem:
                found.append(Violation(rule, where, f"{field} {entry[field]!r}", problem))
    return found


def _ascending(label: str, rounds: list[dict[str, Any]], out: list[Violation]) -> None:
    for index, entry in enumerate(rounds, start=1):
        out += metadata_violations(entry, f"{label} round {index}")
    for index in range(1, len(rounds)):
        before, now = rounds[index - 1], rounds[index]
        if now["revision"] <= before["revision"]:
            out.append(
                Violation(
                    "evidence rounds",
                    f"{label} round {index + 1}",
                    f"revision {now['revision']} after {before['revision']}",
                    "revisions strictly ascending",
                )
            )
        if now["date"] < before["date"]:
            out.append(
                Violation(
                    "evidence rounds",
                    f"{label} round {index + 1}",
                    f"date {now['date']} after {before['date']}",
                    "dates never decrease",
                )
            )


def _findings(
    label: str, rounds: list[dict[str, Any]], out: list[Violation], record: dict[str, Any]
) -> None:
    """Finding ids are unique, point at something real, and are carried until explicitly closed.

    A finding that is open or disputed in one round must appear in the next, with any status. Only
    a ``fixed`` or ``withdrawn`` entry closes it, and a closed id is never reopened: a new problem
    gets a new id. A finding names an item reservation of the blueprint, a path id or the form.
    Its item and criterion stay fixed from the round that first lists it through its closure: a
    carried or closing entry about another item or criterion is a different concern under a reused
    id, and the original one would vanish unresolved.
    """
    references = {slot["id"] for module in record["modules"] for slot in module["slots"]}
    references |= set(K.PATH_IDS) | {record["form"]}
    previous: dict[str, dict[str, Any]] = {}
    closed: set[str] = set()
    origin: dict[str, dict[str, Any]] = {}
    for number, entry in enumerate(rounds, start=1):
        where = f"{label} round {number}"
        names = [finding["id"] for finding in entry["findings"]]
        for name in sorted({n for n in names if names.count(n) > 1}):
            out.append(
                Violation("evidence rounds", where, f"finding {name} repeated", "unique ids")
            )
        current = {finding["id"]: finding for finding in entry["findings"]}
        for name, finding in sorted(current.items()):
            first = origin.setdefault(name, finding)
            for field in ("item", "criterion"):
                if finding[field] != first[field]:
                    out.append(
                        Violation(
                            "finding carry",
                            f"{where}/{name}",
                            f"{field} {finding[field]} after {first[field]}",
                            f"the same {field} until closed, and a new id for another concern",
                        )
                    )
            if finding["item"] not in references:
                out.append(
                    Violation(
                        "finding reference",
                        f"{where}/{name}",
                        f"item {finding['item']}",
                        "an item id of this blueprint, a path id (ll, lu, ul, uu) or the form id",
                    )
                )
            if name in closed and finding["status"] in UNRESOLVED:
                out.append(
                    Violation(
                        "finding carry",
                        f"{where}/{name}",
                        f"{finding['status']} after it was closed",
                        "a new id for a new problem",
                    )
                )
        for name, before in sorted(previous.items()):
            if before["status"] in UNRESOLVED and name not in current:
                out.append(
                    Violation(
                        "finding carry",
                        f"{where}/{name}",
                        f"{before['status']} finding dropped",
                        "carried forward until fixed or withdrawn",
                    )
                )
        closed |= {name for name, finding in current.items() if finding["status"] in CLOSED}
        previous = current


def _check_paths(
    entry: dict[str, Any], record: dict[str, Any], where: str, out: list[Violation]
) -> None:
    """The path inventories of the current round: the written table first, then the recount.

    The ids are compared with ``K.PATH_TABLE`` directly (exactly ll, lu, ul, uu, in that order),
    before and apart from the derivation: a derivation that drops a path or renames it must not
    make the evidence agree with itself.
    """
    wanted = [label for label, _ in K.PATH_TABLE]
    recorded_ids = [row["id"] for row in entry["paths"]]
    if recorded_ids != wanted:
        out.append(
            Violation(
                "evidence paths",
                where,
                ", ".join(recorded_ids) or "none",
                ", ".join(wanted),
                "the fixed path ids of the written path table, in order",
            )
        )
    by_module = {module["id"]: module for module in record["modules"]}
    derived = {row["id"]: row for row in path_rows(record)}
    for label_id, modules in K.PATH_TABLE:
        row = next((row for row in entry["paths"] if row["id"] == label_id), None)
        if row is None:
            continue
        listed = [slot["id"] for name in modules for slot in by_module[name]["slots"]]
        if row["item_ids"] != listed:
            out.append(
                Violation(
                    "evidence paths",
                    f"{where}/path {label_id}",
                    "item_ids differ from the fixed module tuple",
                    f"the ids of {' '.join(modules)} in order",
                    "compared to the written-out path table, not to the plan walk",
                )
            )
        recount = derived.get(label_id)
        if recount is None:
            out.append(
                Violation(
                    "evidence paths",
                    f"{where}/path {label_id}",
                    "no derived inventory",
                    "the derivation covers every written path",
                )
            )
            continue
        for field, value in recount.items():
            if row[field] != value:
                out.append(
                    Violation(
                        "evidence paths",
                        f"{where}/path {label_id}",
                        f"{field} differs",
                        f"{field} recomputed",
                    )
                )


def _check_history(
    rounds: list[dict[str, Any]], record: dict[str, Any], label: str, out: list[Violation]
) -> None:
    """Earlier freeze rounds are history: their hashes are not recomputed, their shape is.

    Every earlier round lists each reserved id of this form once (a row's module and number agree
    with its id) and four path inventories with the written ids, whose items are reserved ids of the
    modules of that path, unique, counted, and with the pretests that the round's own slot rows
    mark. None of this uses a current slot hash: a slot hash includes the revision. A round of an
    earlier revision cannot claim the digest of the current blueprint, which includes the revision
    too.
    """
    reserved = {
        slot["id"]: module["id"] for module in record["modules"] for slot in module["slots"]
    }
    digest = blueprint_hash(record)
    for number, entry in enumerate(rounds, start=1):
        where = f"{label} round {number}"
        if entry["blueprint_hash"] == digest:
            out.append(
                Violation(
                    "evidence hash",
                    where,
                    f"{entry['blueprint_hash'][:12]} (the current blueprint)",
                    "a digest of an earlier revision",
                    "the digest includes the revision, so two revisions cannot share it",
                )
            )
        names = [row["id"] for row in entry["slots"]]
        for name in sorted({n for n in names if names.count(n) > 1}):
            out.append(
                Violation(
                    "evidence slots", f"{where}/{name}", "repeated slot rows", "one row per slot"
                )
            )
        for name in sorted(set(names) - set(reserved)):
            out.append(
                Violation(
                    "evidence slots",
                    f"{where}/{name}",
                    "row for no reserved id of this form",
                    "a reserved item id of this form",
                )
            )
        if not names:
            out.append(
                Violation(
                    "evidence slots",
                    where,
                    "no slot rows",
                    f"one row for each of the {len(reserved)} reserved slots",
                )
            )
        for name in sorted(set(reserved) - set(names) if names else ()):
            out.append(Violation("evidence slots", f"{where}/{name}", "no row", "one row per slot"))
        for row in entry["slots"]:
            if row["id"] in reserved and (
                row["module"] != reserved[row["id"]]
                or not isinstance(row["number"], int)
                or isinstance(row["number"], bool)
                or row["id"] != f"{record['form']}-{row['module']}-q{row['number']:02d}"
            ):
                out.append(
                    Violation(
                        "evidence slots",
                        f"{where}/{row['id']}",
                        f"module {row['module']} number {row['number']}",
                        "a module and number that agree with the id",
                    )
                )
        _history_paths(entry, reserved, where, out)


def _history_paths(
    entry: dict[str, Any], reserved: dict[str, str], where: str, out: list[Violation]
) -> None:
    pretest_ids = {row["id"] for row in entry["slots"] if row["pretest"]}
    wanted = [label for label, _ in K.PATH_TABLE]
    recorded_ids = [row["id"] for row in entry["paths"]]
    if recorded_ids != wanted:
        out.append(
            Violation(
                "evidence paths",
                where,
                ", ".join(recorded_ids) or "none",
                ", ".join(wanted),
                "the fixed path ids of the written path table, in order",
            )
        )
    modules_of = dict(K.PATH_TABLE)
    for row in entry["paths"]:
        here = f"{where}/path {row['id']}"
        ids = row["item_ids"]
        problems = []
        complete = ids
        if row["id"] in modules_of:
            # Every reserved slot of each visited module, in module and number order; the counts
            # below come from this round's own pretest flags, which may differ from the current.
            # ``reserved`` keeps the blueprint's module and slot order.
            complete = [
                name
                for module in modules_of[row["id"]]
                for name, owner in reserved.items()
                if owner == module
            ]
            if ids != complete:
                problems.append(
                    f"{len(ids)} items that are not the {len(complete)} reserved ids of "
                    f"{' '.join(modules_of[row['id']])} in module and number order"
                )
        if not ids:
            problems.append("no items")
        if len(set(ids)) != len(ids):
            problems.append("an item twice")
        if any(name not in reserved for name in ids):
            problems.append("an id that this form does not reserve")
        elif row["id"] in modules_of and any(
            reserved[name] not in modules_of[row["id"]] for name in ids
        ):
            problems.append("an item of a module this path does not visit")
        if row["presented"] != len(complete):
            problems.append(f"presented {row['presented']} for {len(complete)} items")
        if row["pretests"] != [name for name in complete if name in pretest_ids]:
            problems.append("pretests that are not the pretest rows of its slots, in order")
        elif row["scored"] != len(complete) - len(row["pretests"]):
            problems.append(f"scored {row['scored']}")
        if problems:
            out.append(
                Violation(
                    "evidence paths",
                    here,
                    "; ".join(problems),
                    "a complete inventory of reserved ids of the path's modules",
                )
            )


def check_evidence(
    record: dict[str, Any], evidence: Any, label: str | None = None
) -> list[Violation]:
    """Freeze evidence of one form against its blueprint record. Recomputes every row."""
    label = label or f"{record['form']}/evidence"
    problems = schema_violations(Path(label), "sat-review-blueprint", evidence)
    if problems:
        return sort_violations(problems)
    out: list[Violation] = []
    if evidence["form"] != record["form"]:
        out.append(Violation("evidence rounds", label, evidence["form"], f"form {record['form']}"))
    rounds = evidence["rounds"]
    if not rounds:
        out.append(Violation("evidence rounds", label, "no round", "at least one round"))
        return sort_violations(out)
    _ascending(label, rounds, out)
    _findings(label, rounds, out, record)
    _check_history(rounds[:-1], record, label, out)
    last = rounds[-1]
    where = f"{label} round {len(rounds)}"
    if last["revision"] != record["blueprint_version"]:
        out.append(
            Violation(
                "evidence rounds",
                where,
                f"revision {last['revision']}",
                f"blueprint_version {record['blueprint_version']}",
                "refreeze after a slot change",
            )
        )
    if last["blueprint_hash"] != blueprint_hash(record):
        out.append(
            Violation(
                "evidence hash",
                where,
                last["blueprint_hash"][:12],
                f"{blueprint_hash(record)[:12]} (the current blueprint)",
            )
        )
    expected = {row["id"]: row for row in slot_rows(record)}
    recorded = {row["id"]: row for row in last["slots"]}
    for name in sorted(set(expected) - set(recorded)):
        out.append(Violation("evidence slots", f"{where}/{name}", "no row", "one row per slot"))
    for name in sorted(set(recorded) - set(expected)):
        out.append(
            Violation("evidence slots", f"{where}/{name}", "row for no slot", "one row per slot")
        )
    if len(last["slots"]) != len(recorded):
        out.append(Violation("evidence slots", where, "repeated slot rows", "one row per slot"))
    for name in sorted(set(expected) & set(recorded)):
        for field, value in expected[name].items():
            if recorded[name][field] != value:
                out.append(
                    Violation(
                        "evidence slots",
                        f"{where}/{name}",
                        f"{field} {str(recorded[name][field])[:12]}",
                        f"{field} {str(value)[:12]}",
                        "stale row" if field == "slot_hash" else "",
                    )
                )
    if set(expected) == set(recorded) and list(recorded) != list(expected):
        out.append(Violation("evidence slots", where, "rows out of order", "module order"))
    _check_paths(last, record, where, out)
    if last["content_count"] == 0:
        if last["solve_count"] != 0 or last["screen_status"] != "no-content":
            out.append(
                Violation(
                    "evidence content",
                    where,
                    f"solves {last['solve_count']}, screen {last['screen_status']}",
                    "0 solves and screen no-content when no item is authored",
                )
            )
    elif last["screen_status"] == "no-content" or last["solve_count"] > last["content_count"]:
        out.append(
            Violation(
                "evidence content",
                where,
                f"{last['solve_count']} solves of {last['content_count']} items",
                "solves at most the items, and a text screen",
            )
        )
    return sort_violations(out)


def check_checks(record: dict[str, Any], checks: Any, label: str | None = None) -> list[Violation]:
    """Draft-stage rows of one form joined to the blueprint's reservations and slot hashes.

    The current (last) round is bound to the current blueprint: its revision is the blueprint's
    ``blueprint_version``, its ``blueprint_hash`` is the digest of the blueprint now, and every
    covered row carries the current slot hash. Earlier rounds are history. They are not compared
    to current hashes, because a slot hash includes the revision and a later revision legitimately
    changes it; they are held to their own order (ascending revisions and dates), to real item ids
    and to the finding carry rules.
    """
    label = label or f"{record['form']}/checks"
    problems = schema_violations(Path(label), "sat-review-checks", checks)
    if problems:
        return sort_violations(problems)
    out: list[Violation] = []
    if checks["form"] != record["form"]:
        out.append(Violation("checks join", label, checks["form"], f"form {record['form']}"))
    rounds = checks["rounds"]
    _ascending(label, rounds, out)
    _findings(label, rounds, out, record)
    hashes = {row["id"]: row["slot_hash"] for row in slot_rows(record)}
    digest = blueprint_hash(record)
    for number, entry in enumerate(rounds, start=1):
        where = f"{label} round {number}"
        current = number == len(rounds)
        if current:
            if entry["revision"] != record["blueprint_version"]:
                out.append(
                    Violation(
                        "checks join",
                        where,
                        f"revision {entry['revision']}",
                        f"blueprint_version {record['blueprint_version']}",
                        "the current round is bound to the current revision",
                    )
                )
            if entry["blueprint_hash"] != digest:
                out.append(
                    Violation(
                        "checks join",
                        where,
                        f"blueprint_hash {entry['blueprint_hash'][:12]}",
                        f"{digest[:12]} (the current blueprint)",
                    )
                )
        elif entry["blueprint_hash"] == digest:
            out.append(
                Violation(
                    "checks join",
                    where,
                    f"blueprint_hash {digest[:12]} (the current blueprint)",
                    "a digest of an earlier revision",
                    "the digest includes the revision, so two revisions cannot share it",
                )
            )
        seen: set[str] = set()
        for row in entry["covered_items"]:
            if row["id"] not in hashes:
                out.append(
                    Violation(
                        "checks join", f"{where}/{row['id']}", "no such slot", "a reserved item id"
                    )
                )
                continue
            if row["id"] in seen:
                out.append(
                    Violation(
                        "checks join", f"{where}/{row['id']}", "covered twice", "once per round"
                    )
                )
            seen.add(row["id"])
            if current and row["slot_hash"] != hashes[row["id"]]:
                out.append(
                    Violation(
                        "checks join",
                        f"{where}/{row['id']}",
                        "stale slot_hash",
                        "the current slot_hash",
                    )
                )
    return sort_violations(out)


def inventory_hash(items: list[dict[str, str]]) -> str:
    return sha256_hex(items)


def _item_arity(row: dict[str, Any]) -> tuple[int, int, str]:
    """(fewest, most, description) of the ids a row of this rule names."""
    if row["rule"] in K.SCREEN_SINGLE_RULES:
        return 1, 1, "one item (an internal clue is about one item)"
    if row["rule"] in K.SCREEN_MANUAL_RULES:
        return 1, 2, "one item or two distinct items"
    kind = "source first" if row["rule"] in K.SCREEN_DIRECTIONAL_RULES else "sorted"
    return 2, 2, f"two distinct items, {kind}"


def _identity(row: dict[str, Any]) -> tuple[str, tuple[str, ...]]:
    """What a row is about: its rule and items (ordered when the rule is directional)."""
    items = tuple(row["items"])
    if row["rule"] not in K.SCREEN_DIRECTIONAL_RULES:
        items = tuple(sorted(items))
    return row["rule"], items


def check_screen(screen: Any, label: str = "reviews/sat/batch/screen") -> list[Violation]:
    """Integrity of the cross-form screening ledger: ids, arity, pairing, hashes, supersession.

    Each rule fixes how many distinct items a row names. A row that supersedes another must be
    about the same rule and the same items, and a predecessor is superseded once, while it is open
    or disputed: a closing row is the history of one candidate, not of an unrelated one.
    """
    problems = schema_violations(Path(label), "sat-review-screen", screen)
    if problems:
        return sort_violations(problems)
    out: list[Violation] = []
    _ascending(label, screen["rounds"], out)
    seen: set[str] = set()
    last_id_number: int | None = None
    earlier: dict[str, dict[str, Any]] = {}
    superseded: dict[str, str] = {}
    for number, entry in enumerate(screen["rounds"], start=1):
        where = f"{label} round {number}"
        items = entry["items"]
        ids = [row["id"] for row in items]
        if ids != sorted(set(ids)):
            out.append(
                Violation(
                    "screen integrity", where, "items unsorted or repeated", "sorted unique ids"
                )
            )
        if entry["inventory_hash"] != inventory_hash(items):
            out.append(Violation("screen integrity", where, "inventory_hash", "the hash of items"))
        pairs = len(items) * (len(items) - 1) // 2
        if entry["pair_count"] != pairs:
            out.append(
                Violation(
                    "screen integrity", where, f"{entry['pair_count']} pairs", f"{pairs} pairs"
                )
            )
        hash_of = {row["id"]: row["hash"] for row in items}
        for row in entry["adjudications"]:
            here = f"{where}/{row['id']}"
            out += metadata_violations(row, here, "screen integrity")
            if row["id"] in seen:
                out.append(
                    Violation("screen integrity", here, "id repeated", "unique, never reused")
                )
            id_number = int(row["id"][6:])
            if row["id"] not in seen and last_id_number is not None and id_number < last_id_number:
                out.append(Violation("screen integrity", here, "id out of order", "ascending ids"))
            if row["decision"] not in PAIRED[row["status"]]:
                out.append(
                    Violation(
                        "screen integrity",
                        here,
                        f"status {row['status']} with decision {row['decision']}",
                        f"{row['status']} with {' or '.join(sorted(PAIRED[row['status']]))}",
                    )
                )
            if len(row["hashes"]) != len(row["items"]):
                out.append(
                    Violation("screen integrity", here, "hashes", "one hash per item, aligned")
                )
            fewest, most, wanted = _item_arity(row)
            if not fewest <= len(row["items"]) <= most:
                out.append(
                    Violation(
                        "screen integrity",
                        here,
                        f"{len(row['items'])} item(s) for {row['rule']}",
                        wanted,
                    )
                )
            elif len(set(row["items"])) != len(row["items"]):
                out.append(
                    Violation(
                        "screen integrity",
                        here,
                        f"{row['rule']} names {row['items'][0]} twice",
                        wanted,
                    )
                )
            if (
                row["items"] != sorted(row["items"])
                and len(row["items"]) == 2
                and row["rule"] not in K.SCREEN_DIRECTIONAL_RULES
            ):
                out.append(
                    Violation(
                        "screen integrity", here, "pair unsorted", "sorted ids for a symmetric rule"
                    )
                )
            for name, digest in zip(row["items"], row["hashes"], strict=False):
                if name not in hash_of:
                    out.append(
                        Violation(
                            "screen integrity",
                            here,
                            f"{name} not in the inventory",
                            "inventory item",
                        )
                    )
                elif hash_of[name] != digest:
                    out.append(
                        Violation(
                            "screen integrity", here, f"stale hash for {name}", "the inventory hash"
                        )
                    )
            if row["status"] in ("fixed", "withdrawn") and row["supersedes"] is None:
                out.append(
                    Violation(
                        "screen integrity",
                        here,
                        "closing row without supersedes",
                        "a predecessor id",
                    )
                )
            if row["supersedes"] is not None and row["supersedes"] not in seen:
                out.append(
                    Violation(
                        "screen integrity",
                        here,
                        f"supersedes {row['supersedes']}",
                        "an earlier row",
                    )
                )
            elif row["supersedes"] is not None:
                before = earlier[row["supersedes"]]
                if _identity(before) != _identity(row):
                    out.append(
                        Violation(
                            "screen integrity",
                            here,
                            f"supersedes {row['supersedes']}, which is about "
                            f"{before['rule']} of {', '.join(before['items'])}",
                            f"the same rule and items ({row['rule']} of {', '.join(row['items'])})",
                        )
                    )
                if before["status"] in CLOSED:
                    out.append(
                        Violation(
                            "screen integrity",
                            here,
                            f"supersedes {row['supersedes']}, already {before['status']}",
                            "an open or disputed predecessor",
                        )
                    )
                if row["supersedes"] in superseded:
                    out.append(
                        Violation(
                            "screen integrity",
                            here,
                            f"{row['supersedes']} already superseded by "
                            f"{superseded[row['supersedes']]}",
                            "one successor per row",
                        )
                    )
                superseded.setdefault(row["supersedes"], row["id"])
            if (
                row["rule"] in ("prompt-similarity", "stimulus-similarity")
                and row["score_ppm"] is None
            ):
                out.append(
                    Violation(
                        "screen integrity", here, "no score_ppm", "a score for a similarity rule"
                    )
                )
            seen.add(row["id"])
            last_id_number = id_number
            earlier.setdefault(row["id"], row)
    return sort_violations(out)
