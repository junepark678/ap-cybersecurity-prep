"""The Calculus BC solution-check ledger, `reviews/calculus-bc/<form>/checks.yaml` (bc-checks/1).

`check_ledger` joins a ledger to its blueprint and applies the protocol rules written in
docs/drafting/calculus-bc-blueprint-rules.md. It never judges mathematics. It judges the record:
that every checked item has the solves the protocol requires, from solvers independent of the
author, that the keys equal the plan, that no disagreement is left open and that no hash is stale.
"""

from __future__ import annotations

import re
from collections import Counter
from pathlib import Path
from typing import Any

from apcy import bc_blueprint_constants as K
from apcy.bc_blueprint import (
    Form,
    Strands,
    file_sha256,
    item_records,
    load_form,
    load_strands,
    slot_sha256,
)
from apcy.blueprint import schema_violations
from apcy.rulelib import Violation
from apcy.yamlio import LoadError, load_yaml

ACCEPTED_SCREENS = ("clear", "adjudicated", "n/a")


def load_ledger(path: Path) -> tuple[dict[str, Any] | None, list[Violation]]:
    try:
        data = load_yaml(path)
    except LoadError as error:
        return None, [Violation("schema", str(path), "unreadable", str(error))]
    problems = schema_violations(path, "bc-checks", data)
    return (None if problems else data), problems


def significant_digits(text: str) -> int:
    """Digits of a decimal string from the first nonzero digit (a trailing zero counts)."""
    mantissa = re.split(r"[eE]", text.strip())[0].replace(".", "").lstrip("+-").lstrip("0")
    return len(mantissa) if mantissa.isdigit() else 0


def _plan_of(
    form: Form, item: str, part: str | None
) -> tuple[dict[str, Any], dict[str, Any] | None]:
    """The slot (or question) of an item id and, for a free-response row, its part."""
    for slot in form["slots"]:
        if slot["id"] == item:
            return slot, None
    for question in form["frq"]:
        if question["id"] == item:
            chosen = next((p for p in question["parts"] if p["part"] == part), None)
            return question, chosen
    return {}, None


def _needs_two(plan: dict[str, Any], part: dict[str, Any] | None, row: dict[str, Any]) -> bool:
    if row["response_format"] == "paper":
        return True
    if plan.get("difficulty") == "hard" or plan.get("check") == "editorial":
        return True
    return any(not solve["agrees"] for solve in row["solves"])


def check_ledger(
    ledger: dict[str, Any],
    form: Form,
    strands: Strands,
    blueprint_sha256: str,
    item_hashes: dict[str, str] | None = None,
) -> list[Violation]:
    """Every ledger rule. `ledger` has passed the schema; `form` is the blueprint it belongs to.

    `item_hashes` maps an item id (or `<item>/<part>` for a part) to its current content hash. A
    ledger cannot recompute a hash of content that does not exist yet, so the check runs when the
    caller has the hashes and is otherwise skipped.
    """
    name = ledger["form"]
    found: list[Violation] = []
    if name != form["form"]:
        found.append(Violation("ledger form", f"{name} form", name, form["form"]))
    if ledger["revision"] != K.REVISION:
        found.append(Violation("ledger form", f"{name} revision", ledger["revision"], K.REVISION))
    if ledger["blueprint_sha256"] != blueprint_sha256:
        found.append(
            Violation(
                "ledger blueprint hash",
                f"{name} blueprint_sha256",
                ledger["blueprint_sha256"][:12] + "...",
                blueprint_sha256[:12] + "...",
                "the blueprint changed after the ledger was written",
            )
        )
    records = item_records(form, strands)
    found += _inventory_rules(name, ledger, records)
    state = {entry["id"]: entry["state"] for entry in ledger["inventory"]}
    found += _row_coverage(name, ledger, form, state)
    for row in ledger["rows"]:
        found += _row_rules(name, row, form, item_hashes)
    found += _event_rules(name, ledger, blueprint_sha256)
    for finding in ledger["findings"]:
        if finding["status"] in ("open", "disputed"):
            found.append(
                Violation(
                    "ledger finding",
                    f"{name} {finding['id']}",
                    f"{finding['status']} {finding['kind']} finding on {finding['item']}",
                    "fixed or withdrawn",
                    finding["summary"],
                )
            )
    return found


def _inventory_rules(name: str, ledger: dict[str, Any], records: dict[str, Any]) -> list[Violation]:
    found: list[Violation] = []
    counts = Counter(entry["id"] for entry in ledger["inventory"])
    for item, count in sorted(counts.items()):
        if count > 1:
            found.append(
                Violation("ledger inventory", f"{name} {item}", f"{count} entries", "one entry")
            )
        if item not in records:
            found.append(
                Violation(
                    "ledger inventory", f"{name} {item}", "not a slot of the form", "a slot id"
                )
            )
    for item in sorted(set(records) - set(counts)):
        found.append(
            Violation("ledger inventory", f"{name} {item}", "no entry", "one entry per slot")
        )
    for entry in ledger["inventory"]:
        record = records.get(entry["id"])
        if record is not None and entry["slot_sha256"] != slot_sha256(record):
            found.append(
                Violation(
                    "ledger slot hash",
                    f"{name} {entry['id']}",
                    entry["slot_sha256"][:12] + "...",
                    slot_sha256(record)[:12] + "...",
                    "the slot changed after the inventory was written",
                )
            )
    return found


def _row_coverage(
    name: str, ledger: dict[str, Any], form: Form, state: dict[str, str]
) -> list[Violation]:
    found: list[Violation] = []
    seen = Counter((row["item"], row.get("part")) for row in ledger["rows"])
    for (item, part), count in sorted(seen.items(), key=lambda kv: (kv[0][0], kv[0][1] or "")):
        label = f"{item}/{part}" if part else item
        if count > 1:
            found.append(
                Violation("ledger row coverage", f"{name} {label}", f"{count} rows", "one row")
            )
        if item not in state:
            found.append(
                Violation(
                    "ledger row coverage", f"{name} {label}", "no inventory entry", "a slot id"
                )
            )
        elif state[item] == "planned":
            found.append(
                Violation(
                    "ledger row coverage",
                    f"{name} {label}",
                    "a row for a planned item",
                    "state drafted or later",
                )
            )
    needed = {
        item
        for item, value in state.items()
        if K.ITEM_STATES.index(value) >= K.ITEM_STATES.index("checked")
    }
    for slot in form["slots"]:
        if slot["id"] in needed and (slot["id"], None) not in seen:
            found.append(
                Violation(
                    "ledger row coverage",
                    f"{name} {slot['id']}",
                    "no row",
                    "one row per checked item",
                )
            )
    for question in form["frq"]:
        if question["id"] not in needed:
            continue
        for part in question["parts"]:
            if (question["id"], part["part"]) not in seen:
                found.append(
                    Violation(
                        "ledger row coverage",
                        f"{name} {question['id']}/{part['part']}",
                        "no row",
                        "one row per part of a checked question",
                    )
                )
    return found


def _row_rules(
    name: str, row: dict[str, Any], form: Form, item_hashes: dict[str, str] | None
) -> list[Violation]:
    item = row["item"]
    part = row.get("part")
    label = f"{item}/{part}" if part else item
    where = f"{name} {label}"
    plan, part_plan = _plan_of(form, item, part)
    if not plan:
        return []
    found: list[Violation] = []
    paper = row["response_format"] == "paper"
    if paper != ("parts" in plan):
        found.append(
            Violation("ledger key", where, row["response_format"], "paper for a free-response item")
        )
        return found
    if paper and part_plan is None:
        return [Violation("ledger row coverage", where, f"part {part}", "a part of the question")]
    if item_hashes is not None:
        current = item_hashes.get(label)
        if current is None:
            found.append(Violation("ledger item hash", where, "no current hash supplied", "a hash"))
        elif current != row["item_hash"]:
            found.append(
                Violation(
                    "ledger item hash",
                    where,
                    row["item_hash"][:12] + "...",
                    current[:12] + "...",
                    "the item changed after it was checked",
                )
            )
    if paper:
        if "points" not in row or "reference_answer" not in row:
            found.append(Violation("ledger key", where, "no reference answer or points", "both"))
        else:
            wanted = [p["id"] for p in part_plan["points"]]  # type: ignore[index]
            if [p["id"] for p in row["points"]] != wanted:
                found.append(
                    Violation(
                        "ledger key", where, str([p["id"] for p in row["points"]]), str(wanted)
                    )
                )
    else:
        if "key" not in row:
            found.append(Violation("ledger key", where, "no key", "the planned key"))
        elif row["key"] != plan["planned_key"]:
            found.append(
                Violation(
                    "ledger key",
                    where,
                    f"key {row['key']}",
                    f"planned key {plan['planned_key']}",
                    "a key that differs from the blueprint is a blueprint change or a finding",
                )
            )
    found += _solve_rules(where, row, plan, part_plan)
    found += _machine_rules(where, row, plan, part_plan)
    for screen_name in K.SCREENS:
        result = row["screens"][screen_name]["result"]
        if result not in ACCEPTED_SCREENS:
            found.append(
                Violation(
                    "ledger screen", f"{where} {screen_name}", result, "clear, adjudicated or n/a"
                )
            )
        if result == "adjudicated" and row["adjudication"] is None:
            found.append(
                Violation(
                    "ledger screen",
                    f"{where} {screen_name}",
                    "adjudicated without a record",
                    "an adjudication",
                )
            )
    return found


def _solve_rules(
    where: str, row: dict[str, Any], plan: dict[str, Any], part_plan: dict[str, Any] | None
) -> list[Violation]:
    found: list[Violation] = []
    author = row["author"]["family"]
    solves = row["solves"]
    key = row.get("key")
    for index, solve in enumerate(solves, start=1):
        at = f"{where} solve {index}"
        if not solve["blind"]:
            found.append(Violation("ledger blind", at, "not blind", "a blind, sealed solve"))
        if solve["solver"]["family"] == author:
            found.append(
                Violation(
                    "ledger family",
                    at,
                    f"solver family {author} equals the author's",
                    "a family other than the author's",
                )
            )
        if key is not None and solve["agrees"] != (solve["answer"] == key):
            found.append(
                Violation(
                    "ledger solve",
                    at,
                    f"agrees {str(solve['agrees']).lower()} with answer {solve['answer']}",
                    f"agrees {str(solve['answer'] == key).lower()} against key {key}",
                )
            )
    disagreeing = [s for s in solves if not s["agrees"]]
    if disagreeing and row["adjudication"] is None:
        found.append(
            Violation(
                "ledger solve",
                where,
                f"{len(disagreeing)} solve(s) disagree with the key",
                "an adjudication; a key disagreement is never waived",
            )
        )
    if row["status"] == "disputed":
        found.append(Violation("ledger solve", where, "status disputed", "agree or adjudicated"))
    if row["status"] == "adjudicated" and row["adjudication"] is None:
        found.append(
            Violation("ledger solve", where, "adjudicated without a record", "an adjudication")
        )
    if row["status"] == "agree" and disagreeing:
        found.append(
            Violation("ledger solve", where, "status agree with a disagreeing solve", "adjudicated")
        )
    others = {s["solver"]["family"] for s in solves if s["solver"]["family"] != author}
    if _needs_two(plan, part_plan, row):
        if len(solves) < K.SOLVES_STRICT or len(others) < K.SOLVES_STRICT:
            found.append(
                Violation(
                    "ledger solve count",
                    where,
                    f"{len(solves)} solves from {len(others)} other families",
                    f"{K.SOLVES_STRICT} solves from {K.SOLVES_STRICT} families other than "
                    "the author's",
                    "hard slots, editorial checks, free-response parts and disputed items",
                )
            )
    elif not solves:
        found.append(Violation("ledger solve count", where, "no solve", "at least 1"))
    adjudication = row["adjudication"]
    if adjudication is not None and adjudication["outcome"] == "solver-error":
        agreeing = {
            s["solver"]["family"] for s in solves if s["agrees"] and s["solver"]["family"] != author
        }
        if len(agreeing) < K.SOLVES_STRICT:
            found.append(
                Violation(
                    "ledger outcome",
                    where,
                    f"solver-error with {len(agreeing)} agreeing family",
                    f"{K.SOLVES_STRICT} agreeing solves from other families",
                )
            )
    return found


def _machine_rules(
    where: str, row: dict[str, Any], plan: dict[str, Any], part_plan: dict[str, Any] | None
) -> list[Violation]:
    machine = row["machine"]
    source = part_plan if part_plan is not None else plan
    check = source["check"]
    found: list[Violation] = []
    wanted_kind = "none" if check == "editorial" else check
    if machine["kind"] != wanted_kind:
        found.append(
            Violation(
                "ledger machine",
                where,
                f"kind {machine['kind']}",
                f"kind {wanted_kind}",
                f"plan check {check}",
            )
        )
    if machine["kind"] != "none" and machine["result"] != "pass":
        found.append(Violation("ledger machine", where, f"result {machine['result']}", "pass"))
    if machine["kind"] == "numeric":
        reference = machine["reference"]
        if reference is None or significant_digits(reference) < K.REFERENCE_DIGITS:
            found.append(
                Violation(
                    "ledger reference",
                    where,
                    f"reference {reference}",
                    f"at least {K.REFERENCE_DIGITS} significant digits",
                )
            )
        if len(machine["methods"]) < 2:
            found.append(
                Violation(
                    "ledger reference",
                    where,
                    f"{len(machine['methods'])} method(s)",
                    "two different methods",
                )
            )
    active = source["calculator"]["class"] == "active"
    if active and machine["calc_path"] == "n/a":
        found.append(Violation("ledger machine", where, "calc_path n/a", "pending or verified"))
    if not active and machine["calc_path"] != "n/a":
        found.append(Violation("ledger machine", where, f"calc_path {machine['calc_path']}", "n/a"))
    if source["answer_form"] == K.DECIMAL_FORM and "key" in row:
        if machine["margin_ok"] is not True:
            found.append(
                Violation(
                    "ledger rounding",
                    where,
                    f"margin_ok {machine['margin_ok']}",
                    "true",
                    "the fourth decimal would decide between two answers; change the numbers",
                )
            )
        if machine["rounded"] is None or machine["rounded"] != row.get("key_value"):
            found.append(
                Violation(
                    "ledger rounding",
                    where,
                    f"rounded {machine['rounded']}",
                    f"the keyed option {row.get('key_value')}",
                )
            )
    return found


def _event_rules(name: str, ledger: dict[str, Any], blueprint_sha256: str) -> list[Violation]:
    found: list[Violation] = []
    events = ledger["events"]
    counts = Counter(event["id"] for event in events)
    for event_id, count in sorted(counts.items()):
        if count > 1:
            found.append(
                Violation("ledger event", f"{name} {event_id}", f"{count} events", "unique ids")
            )
    ids = {finding["id"] for finding in ledger["findings"]}
    for event in events:
        where = f"{name} {event['id']}"
        if event["author"]["family"] == event["reviewer"]["family"]:
            found.append(
                Violation(
                    "ledger family",
                    where,
                    "reviewer family equals the author's",
                    "an independent reviewer",
                )
            )
        for finding in event["findings"]:
            if finding not in ids:
                found.append(
                    Violation(
                        "ledger event", where, f"finding {finding}", "a finding of this ledger"
                    )
                )
    plan = [event for event in events if event["phase"] == "plan"]
    if not any(event["kind"] == "editorial" for event in plan):
        found.append(
            Violation(
                "ledger event",
                f"{name} events",
                "no editorial plan event",
                "one independent editorial check",
            )
        )
    if plan:
        latest = plan[-1]
        if latest["source_sha256"] != blueprint_sha256:
            found.append(
                Violation(
                    "ledger event",
                    f"{name} {latest['id']}",
                    "reviewed " + latest["source_sha256"][:12] + "...",
                    "current " + blueprint_sha256[:12] + "...",
                    "the blueprint changed after the latest plan review",
                )
            )
        if latest["verdict"] != "pass":
            found.append(
                Violation(
                    "ledger event", f"{name} {latest['id']}", f"verdict {latest['verdict']}", "pass"
                )
            )
    return found


def run_ledger_check(
    ledger_path: Path, root: Path, hashes_path: Path | None = None
) -> tuple[list[str], int]:
    """Load a ledger and the blueprint it names, then check it. Returns (problems, rows)."""
    ledger, problems = load_ledger(ledger_path)
    if ledger is None:
        return sorted({str(p) for p in problems}), 0
    form_path = root / f"{ledger['form']}.yaml"
    form, errors = load_form(form_path) if form_path.exists() else (None, [])
    if not form_path.exists():
        return [
            str(
                Violation(
                    "ledger form",
                    str(ledger_path),
                    f"form {ledger['form']}",
                    "a blueprint of the batch",
                )
            )
        ], 0
    strands, strand_errors = load_strands(root / "strands.yaml")
    problems = [*errors, *strand_errors]
    if form is None or strands is None:
        return sorted({str(p) for p in problems}), 0
    item_hashes = None
    if hashes_path is not None:
        data = load_yaml(hashes_path)
        item_hashes = dict(data) if isinstance(data, dict) else {}
    problems += check_ledger(ledger, form, strands, file_sha256(form_path), item_hashes)
    return sorted({str(p) for p in problems}), len(ledger["rows"])
