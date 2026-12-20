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

from pathlib import Path
from typing import Any

from apcy import sat_blueprint_constants as K
from apcy.blueprint import schema_violations
from apcy.package import sha256_hex
from apcy.rulelib import Violation
from apcy.sat_blueprint import derive_paths, sort_violations

KIND_OF_FORMAT = {"choice-4": "choice", "spr": "numeric"}
PAIRED = {
    "open": {"pending", "rewrite"},
    "disputed": {"pending", "rewrite"},
    "fixed": {"rechecked"},
    "withdrawn": {"false-positive"},
}
UNRESOLVED = ("open", "disputed")
CLOSED = ("fixed", "withdrawn")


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


def _ascending(label: str, rounds: list[dict[str, Any]], out: list[Violation]) -> None:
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
    """
    references = {slot["id"] for module in record["modules"] for slot in module["slots"]}
    references |= set(K.PATH_IDS) | {record["form"]}
    previous: dict[str, dict[str, Any]] = {}
    closed: set[str] = set()
    for number, entry in enumerate(rounds, start=1):
        where = f"{label} round {number}"
        names = [finding["id"] for finding in entry["findings"]]
        for name in sorted({n for n in names if names.count(n) > 1}):
            out.append(
                Violation("evidence rounds", where, f"finding {name} repeated", "unique ids")
            )
        current = {finding["id"]: finding for finding in entry["findings"]}
        for name, finding in sorted(current.items()):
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
    by_module = {module["id"]: module for module in record["modules"]}
    for label_id, modules in K.PATH_TABLE:
        recorded_row = next((row for row in last["paths"] if row["id"] == label_id), None)
        listed = [slot["id"] for name in modules for slot in by_module[name]["slots"]]
        if recorded_row is not None and recorded_row["item_ids"] != listed:
            out.append(
                Violation(
                    "evidence paths",
                    f"{where}/path {label_id}",
                    "item_ids differ from the fixed module tuple",
                    f"the ids of {' '.join(modules)} in order",
                    "compared to the written-out path table, not to the plan walk",
                )
            )
    derived = {row["id"]: row for row in path_rows(record)}
    recorded_paths = {row["id"]: row for row in last["paths"]}
    if sorted(derived) != sorted(recorded_paths) or len(last["paths"]) != len(recorded_paths):
        out.append(
            Violation(
                "evidence paths", where, ", ".join(recorded_paths) or "none", ", ".join(derived)
            )
        )
    for name in sorted(set(derived) & set(recorded_paths)):
        for field, value in derived[name].items():
            if recorded_paths[name][field] != value:
                out.append(
                    Violation(
                        "evidence paths",
                        f"{where}/path {name}",
                        f"{field} differs",
                        f"{field} recomputed",
                    )
                )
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
    seen: list[str] = []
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
            if row["id"] in seen:
                out.append(
                    Violation("screen integrity", here, "id repeated", "unique, never reused")
                )
            elif seen and row["id"] < seen[-1]:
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
            seen.append(row["id"])
            earlier.setdefault(row["id"], row)
    return sort_violations(out)
