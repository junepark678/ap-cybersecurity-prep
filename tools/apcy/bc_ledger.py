"""The Calculus BC solution-check ledger, `reviews/calculus-bc/<form>/checks.yaml` (bc-checks/2).

`check_ledger` joins a ledger to its blueprint and applies the protocol rules written in
docs/drafting/calculus-bc-blueprint-rules.md. It never judges mathematics. It judges the record:
that every checked item has the solves the protocol requires, from solvers independent of the
author, that the keys equal the plan, that no disagreement is left open and that no hash is stale.
"""

from __future__ import annotations

import re
from collections import Counter
from decimal import (
    ROUND_DOWN,
    ROUND_HALF_EVEN,
    ROUND_HALF_UP,
    Decimal,
    InvalidOperation,
    localcontext,
)
from fractions import Fraction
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
from apcy.bc_conform import option_value
from apcy.blueprint import schema_violations
from apcy.rulelib import Violation
from apcy.yamlio import LoadError, load_yaml

ACCEPTED_SCREENS = ("clear", "adjudicated", "n/a")
DECIMAL_TEXT = re.compile(r"^[+-]?(?:[0-9]+(?:\.[0-9]*)?|\.[0-9]+)(?:[eE][+-]?[0-9]+)?$")
SHA256_TEXT = re.compile(r"^[0-9a-f]{64}$")
MAX_EXPONENT = 60
EXACT_NUMBER_FORM = "exact-number"


MODEL_LINES = {
    "claude-fable": (r"claude-fable-[0-9]+(?:[.-][0-9]+)*", "claude"),
    "claude-opus": (r"claude-opus-[0-9]+(?:[.-][0-9]+)*", "claude"),
    "claude-sonnet": (r"claude-sonnet-[0-9]+(?:[.-][0-9]+)*", "claude"),
    "gpt-astra": (r"gpt-[0-9]+(?:[.-][0-9]+)*-astra", "openai"),
    "gpt-sol": (r"gpt-[0-9]+(?:[.-][0-9]+)*-sol", "openai"),
    "gpt-luna": (r"gpt-[0-9]+(?:[.-][0-9]+)*-luna", "openai"),
}


def model_identity(model: str) -> tuple[str, str] | None:
    """Return the registered solver line and provider family for a versioned model id."""
    for line, (pattern, family) in MODEL_LINES.items():
        if re.fullmatch(pattern, model):
            return line, family
    return None


def actor_line(actor: dict[str, str]) -> str | None:
    identity = model_identity(actor["model"])
    return identity[0] if identity and identity[1] == actor["family"] else None


def load_ledger(path: Path) -> tuple[dict[str, Any] | None, list[Violation]]:
    try:
        data = load_yaml(path)
    except LoadError as error:
        return None, [Violation("schema", str(path), "unreadable", str(error))]
    problems = schema_violations(path, "bc-checks", data)
    return (None if problems else data), problems


def parse_decimal(text: object) -> Decimal | None:
    """A finite decimal written as plain text, or None for anything else (never raises)."""
    if not isinstance(text, str):
        return None
    stripped = text.strip()
    if not DECIMAL_TEXT.fullmatch(stripped):
        return None
    try:
        value = Decimal(stripped)
    except InvalidOperation:
        return None
    if not value.is_finite() or abs(value.adjusted()) > MAX_EXPONENT:
        return None
    return value


def significant_digits(text: str) -> int:
    """Digits of a decimal string from the first nonzero digit (a trailing zero counts)."""
    if parse_decimal(text) is None:
        return 0
    mantissa = re.split(r"[eE]", text.strip())[0].replace(".", "").lstrip("+-").lstrip("0")
    return len(mantissa) if mantissa.isdigit() else 0


def _quantized(value: Decimal, rounding: str) -> Decimal:
    with localcontext() as context:
        context.prec = 2 * MAX_EXPONENT + 20
        return value.quantize(Decimal(K.ROUNDING_STEP), rounding=rounding)


def round_reference(value: Decimal) -> Decimal:
    """The reference rounded to the answer step, ties away from zero."""
    return _quantized(value, ROUND_HALF_UP)


def truncate_reference(value: Decimal) -> Decimal:
    """The reference cut toward zero at the answer step."""
    return _quantized(value, ROUND_DOWN)


def margin_distance(value: Decimal) -> Decimal:
    """How far 1000 x value lies from the nearest multiple of 0.5 (the stability margin).

    Every step runs in the high-precision context, so a reference with more digits than the default
    context keeps its distance (28 digits would round 0.04999... up to 0.05).
    """
    half = Decimal("0.5")
    with localcontext() as context:
        context.prec = 2 * MAX_EXPONENT + 20
        scaled = value * 1000
        nearest = (scaled / half).quantize(Decimal(1), rounding=ROUND_HALF_EVEN) * half
        return abs(scaled - nearest)


def show_distance(distance: Decimal) -> str:
    """A margin distance for a diagnostic, cut toward zero at twelve decimals and trimmed. Cutting
    (never rounding) keeps a value just below the limit below it, so 0.04999999999999999999 reads
    0.049999999999 and not 0.0500, which would hide why the check failed."""
    with localcontext() as context:
        context.prec = 2 * MAX_EXPONENT + 20
        cut = distance.quantize(Decimal(1).scaleb(-12), rounding=ROUND_DOWN)
    text = format(cut, "f")
    return text.rstrip("0").rstrip(".") if "." in text else text


def agreement_limit(reference: Decimal) -> Decimal:
    """The widest allowed disagreement of the methods: relative to the value, absolute below one."""
    with localcontext() as context:
        context.prec = 2 * MAX_EXPONENT + 20
        return Decimal(K.REFERENCE_AGREEMENT) * max(Decimal(1), abs(reference))


def load_hashes(path: Path) -> dict[str, str]:
    """The `--hashes` map. Raises ValueError (with a message) when the file is unusable."""
    try:
        data = load_yaml(path)
    except LoadError as error:
        raise ValueError(str(error)) from error
    if not isinstance(data, dict):
        raise ValueError(f"{path}: expected a mapping of item id to hash")
    for key, value in data.items():
        if not isinstance(key, str):
            raise ValueError(f"{path}: {key!r} is not an item id (a string)")
        if not isinstance(value, str) or not SHA256_TEXT.fullmatch(value):
            raise ValueError(f"{path}: the hash of {key} is not 64 lowercase hex digits")
    return dict(data)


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
    adjudication = row["adjudication"]
    if adjudication is not None and adjudication["outcome"] in K.REVISING_OUTCOMES:
        return True
    return any(not solve["agrees"] for solve in row["solves"])


def skeleton_ledger(form: Form, strands: Strands, blueprint_sha256: str) -> dict[str, Any]:
    """A ledger that follows `form` and holds no check yet: every slot `planned`, no event, no
    row, no finding. This is how a ledger is started, and restarted when a revision changes a form.
    It is never a passing ledger: with no editorial plan event `check_ledger` rejects it, and the
    events that follow are written by the people or tools that actually ran the checks."""
    return {
        "schema_version": 1,
        "protocol": K.PROTOCOL,
        "revision": K.REVISION,
        "form": form["form"],
        "blueprint_sha256": blueprint_sha256,
        "inventory": [
            {"id": item, "slot_sha256": slot_sha256(record), "state": "planned"}
            for item, record in item_records(form, strands).items()
        ],
        "events": [],
        "rows": [],
        "findings": [],
    }


def completion_violations(ledger: dict[str, Any]) -> list[Violation]:
    """The completion gate (`bc ledger --complete`, decision log #336, 2026-12-21).

    A form is complete when every slot is `checked` or `accepted`: a ledger that still has an
    inventory entry that is `drafted` (or `planned`) or a row for such an item is not. Author-side
    evidence is not completion; the blind solves are.
    """
    name = ledger["form"]
    state = {entry["id"]: entry["state"] for entry in ledger["inventory"]}
    found = [
        Violation(
            "ledger complete",
            f"{name} {item}",
            f"inventory state {value}",
            "checked or accepted",
            "a form is complete only when no slot is planned or drafted",
        )
        for item, value in state.items()
        if value in ("planned", "drafted")
    ]
    for row in ledger["rows"]:
        if state.get(row["item"]) == "drafted":
            part = f"/{row['part']}" if row.get("part") else ""
            found.append(
                Violation(
                    "ledger complete",
                    f"{name} {row['item']}{part} row",
                    "a row of a drafted item",
                    "no drafted row",
                )
            )
    return found


def check_ledger(
    ledger: dict[str, Any],
    form: Form,
    strands: Strands,
    blueprint_sha256: str,
    item_hashes: dict[str, str] | None = None,
    complete: bool = False,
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
    if ledger["protocol"] != K.PROTOCOL:
        found.append(Violation("ledger protocol", name, ledger["protocol"], K.PROTOCOL))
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
        found += _row_rules(
            name, row, form, item_hashes, ledger["findings"], state.get(row["item"]) == "drafted"
        )
    found += _event_rules(name, ledger, blueprint_sha256)
    if complete:
        found += completion_violations(ledger)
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
    name: str,
    row: dict[str, Any],
    form: Form,
    item_hashes: dict[str, str] | None,
    findings: list[dict[str, Any]],
    drafted: bool = False,
) -> list[Violation]:
    """The rules of one row. A `drafted` item (author-side evidence: the machine check and the
    screens) may have no solve yet; only the solve-count rule is exempt (see `_solve_rules`)."""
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
                    str(current)[:12] + "...",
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
            found += _point_rules(where, row, findings_of(findings, item))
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
    found += _solve_rules(where, row, plan, part_plan, drafted)
    found += _adjudication_rules(where, row)
    found += _machine_rules(where, row, plan, part_plan)
    found += _screen_rules(where, row, plan, part_plan, findings_of(findings, item))
    return found


def findings_of(findings: list[dict[str, Any]], item: str) -> list[dict[str, Any]]:
    return [f for f in findings if f["item"] == item and f["status"] != "withdrawn"]


def _solve_rules(
    where: str,
    row: dict[str, Any],
    plan: dict[str, Any],
    part_plan: dict[str, Any] | None,
    drafted: bool = False,
) -> list[Violation]:
    """The solve rules of a row. Decision log #336 (2026-12-21): a `drafted` row with no solve is
    exempt from the solve-count rule and from nothing else (status, adjudication, hash and family
    rules all still apply); a drafted row that holds a solve is counted like any other."""
    found: list[Violation] = []
    author = actor_line(row["author"])
    solves = row["solves"]
    key = row.get("key")
    for index, solve in enumerate(solves, start=1):
        at = f"{where} solve {index}"
        if not solve["blind"]:
            found.append(Violation("ledger blind", at, "not blind", "a blind, sealed solve"))
        line = actor_line(solve["solver"])
        if line is None or line == author:
            found.append(
                Violation(
                    "ledger family",
                    at,
                    str(line),
                    "a registered solver line distinct from the author's",
                )
            )
        scorer = solve.get("scorer")
        if row["response_format"] == "paper":
            scorer_line = actor_line(scorer) if scorer is not None else None
            if scorer_line is None or scorer_line == author:
                found.append(
                    Violation(
                        "ledger scorer", at, str(scorer), "a registered independent scorer line"
                    )
                )
        elif scorer is not None:
            found.append(
                Violation("ledger scorer", at, str(scorer), "scorer only for free response")
            )
        if solve["item_hash"] != row["item_hash"]:
            found.append(
                Violation(
                    "ledger solve",
                    at,
                    f"a solve of item {solve['item_hash'][:12]}...",
                    f"a solve of the current item {row['item_hash'][:12]}...",
                    "evidence about an older version of the item does not count",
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
    if row["status"] == "agree" and row["adjudication"] is not None:
        found.append(
            Violation(
                "ledger solve", where, "status agree with an adjudication record", "adjudicated"
            )
        )
    others = {actor_line(s["solver"]) for s in solves} - {None, author}
    if author is None:
        found.append(Violation("ledger family", where, str(row["author"]), "a registered author"))
    if solves and not any(
        actor_line(s["solver"]) in others and s["solver"]["family"] != row["author"]["family"]
        for s in solves
    ):
        found.append(
            Violation(
                "ledger family", where, "no independent provider", "a solve from another family"
            )
        )
    if drafted and not solves:
        return found
    if _needs_two(plan, part_plan, row):
        if len(others) < K.SOLVES_STRICT:
            found.append(
                Violation(
                    "ledger solve count",
                    where,
                    f"{len(solves)} solves from {len(others)} other lines",
                    f"{K.SOLVES_STRICT} solves from {K.SOLVES_STRICT} lines other than "
                    "the author's",
                    "hard slots, editorial checks, free-response parts, revised items and "
                    "disputed items",
                )
            )
    elif not solves:
        found.append(Violation("ledger solve count", where, "no solve", "at least 1"))
    return found


def _adjudication_rules(where: str, row: dict[str, Any]) -> list[Violation]:
    """The decision table of the protocol, applied to the recorded outcome and solves.

    * `agree`: no solve dissents and no item was replaced.
    * `solver-error`: one line dissents, the machine check passes and two other lines agree.
    * `key-corrected`, `item-revised`, `slot-change`, `withdrawn-replaced`: the item was replaced,
      so `supersedes_hash` names the old hash and differs from the current one, and the solves on
      the row are fresh (of the current hash) and all agree.
    """
    adjudication = row["adjudication"]
    if adjudication is None:
        return []
    found: list[Violation] = []
    outcome = adjudication["outcome"]
    at = f"{where} adjudication {adjudication['id']}"
    solves = row["solves"]
    author = actor_line(row["author"])
    dissent = [s for s in solves if not s["agrees"]]
    dissenting_lines = {actor_line(s["solver"]) for s in dissent}
    replaced = outcome in K.REVISING_OUTCOMES
    original_dissenters = adjudication.get("superseded_dissenting_lines")
    if replaced:
        if original_dissenters is None or any(
            line not in MODEL_LINES for line in original_dissenters
        ):
            found.append(
                Violation(
                    "ledger outcome",
                    at,
                    str(original_dissenters),
                    "the registered dissenting lines from the superseded evidence (empty if none)",
                )
            )
    elif original_dissenters is not None:
        found.append(
            Violation(
                "ledger outcome",
                at,
                str(original_dissenters),
                "superseded dissenting lines only for revising outcomes",
            )
        )
    excluded = dissenting_lines | {author} | set(original_dissenters or [])
    for model in adjudication["by"]:
        identity = model_identity(model)
        if identity is None or identity[0] in excluded:
            found.append(
                Violation(
                    "ledger outcome",
                    at,
                    model,
                    "an adjudicator line distinct from the author and dissenters",
                )
            )
    old = adjudication["supersedes_hash"]
    if replaced:
        if old is None or old == row["item_hash"]:
            found.append(
                Violation(
                    "ledger outcome",
                    at,
                    f"{outcome} with supersedes_hash {str(old)[:12] + '...' if old else 'null'}",
                    "the hash of the replaced item, different from the current item_hash",
                    "a revised item has a new hash",
                )
            )
        if dissent:
            found.append(
                Violation(
                    "ledger outcome",
                    at,
                    f"{outcome} with {len(dissent)} dissenting solve(s) on the current item",
                    "fresh solves of the revised item, all agreeing",
                    "every check is repeated on the revised item by a solver who did not see the "
                    "old key",
                )
            )
    else:
        if old is not None:
            found.append(
                Violation(
                    "ledger outcome",
                    at,
                    f"{outcome} with a supersedes_hash",
                    "null unless the item was replaced",
                )
            )
        if outcome == "agree" and dissent:
            found.append(
                Violation(
                    "ledger outcome",
                    at,
                    f"agree with {len(dissent)} dissenting solve(s)",
                    "no dissenting solve; a key disagreement is never waived",
                    "adjudicate the dissent as solver-error or revise the item",
                )
            )
    if outcome == "solver-error":
        agreeing = (
            {actor_line(s["solver"]) for s in solves if s["agrees"]}
            - dissenting_lines
            - {None, author}
        )
        cross_family = any(
            actor_line(s["solver"]) in agreeing and s["solver"]["family"] != row["author"]["family"]
            for s in solves
        )
        if not dissent:
            found.append(
                Violation(
                    "ledger outcome", at, "solver-error with no dissenting solve", "one dissent"
                )
            )
        elif len(dissenting_lines) > 1:
            found.append(
                Violation(
                    "ledger outcome",
                    at,
                    f"solver-error with {len(dissenting_lines)} dissenting lines",
                    "one dissenting line; otherwise the item is ambiguous and revised",
                )
            )
        if len(agreeing) < K.SOLVES_STRICT or not cross_family:
            found.append(
                Violation(
                    "ledger outcome",
                    where,
                    f"solver-error with {len(agreeing)} agreeing lines",
                    f"{K.SOLVES_STRICT} agreeing lines including one from another family",
                )
            )
        machine = row["machine"]
        if machine["kind"] == "none" or machine["result"] != "pass":
            found.append(
                Violation(
                    "ledger outcome",
                    at,
                    f"solver-error with machine kind {machine['kind']}, result {machine['result']}",
                    "a machine check that passed",
                    "an editorial check that the solvers do not both confirm is item-revised",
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
    reference: Decimal | None = None
    if machine["kind"] == "numeric":
        reference, problems = _numeric_rules(
            where, machine, digits=source["answer_form"] == K.DECIMAL_FORM
        )
        found += problems
    claim = machine.get("claim")
    needs_claim = source["answer_form"] == "statement" and check == "numeric"
    if needs_claim and (claim is None or reference is None or not claim_holds(reference, claim)):
        found.append(
            Violation(
                "ledger claim",
                where,
                f"{reference} with {claim}",
                "a satisfied numeric statement claim",
            )
        )
    elif not needs_claim and claim is not None:
        found.append(
            Violation("ledger claim", where, str(claim), "claim only on numeric statements")
        )
    active = source["calculator"]["class"] == "active"
    if active and machine["calc_path"] == "n/a":
        found.append(Violation("ledger machine", where, "calc_path n/a", "pending or verified"))
    if not active and machine["calc_path"] != "n/a":
        found.append(Violation("ledger machine", where, f"calc_path {machine['calc_path']}", "n/a"))
    if source["answer_form"] == K.DECIMAL_FORM and machine["kind"] == "numeric":
        found += _rounding_rules(where, row, machine, reference)
    if source["answer_form"] == EXACT_NUMBER_FORM and "key" in row:
        if machine["kind"] == "exact":
            # An exact check names its answer as a number too (`3`, `2.2`): the keyed option is
            # compared with it like a numeric reference (a q05 row keyed `4` against `3` fails).
            reference = parse_decimal(machine["reference"])
            if reference is None:
                found.append(
                    Violation(
                        "ledger reference",
                        where,
                        f"reference {machine['reference']!r}",
                        "a finite decimal number",
                        "an exact-number answer has a numeric reference",
                    )
                )
        if machine["kind"] in ("numeric", "exact"):
            found += _exact_key_rules(where, row, reference, machine)
    return found


def claim_holds(reference: Decimal, claim: dict[str, str]) -> bool:
    """Strict comparisons need clearance beyond tolerance; closed bounds include tolerance."""
    tolerance = Fraction(agreement_limit(reference))
    value = Fraction(reference)
    kind = claim["kind"]
    if kind == "sign":
        return {
            "positive": value > tolerance,
            "negative": value < -tolerance,
            "zero": abs(value) <= tolerance,
        }[claim["sign"]]
    if kind == "threshold":
        threshold = parse_decimal(claim["value"])
        if threshold is None:
            return False
        difference = value - Fraction(threshold)
        return difference > tolerance if claim["direction"] == "above" else difference < -tolerance
    lower, upper = parse_decimal(claim["lower"]), parse_decimal(claim["upper"])
    if lower is None or upper is None or lower > upper:
        return False
    if kind == "order":
        # The reference is the numerical difference upper - lower.
        difference = Fraction(upper) - Fraction(lower)
        return difference > tolerance and value > tolerance and abs(value - difference) <= tolerance
    return Fraction(lower) - tolerance <= value <= Fraction(upper) + tolerance


def _numeric_rules(
    where: str, machine: dict[str, Any], digits: bool
) -> tuple[Decimal | None, list[Violation]]:
    """A numeric reference: finite, two distinct methods that agree to tolerance and, for a
    `decimal-3` answer (`digits`), ten significant digits. An exact-number reference is compared by
    value, so an exact integer is written as itself and exact zero as `0` (any spelling of zero is
    the same value and has no significant digits to count)."""
    found: list[Violation] = []
    reference = parse_decimal(machine["reference"])
    if reference is None:
        found.append(
            Violation(
                "ledger reference",
                where,
                f"reference {machine['reference']!r}",
                "a finite decimal number",
            )
        )
    elif digits and significant_digits(machine["reference"]) < K.REFERENCE_DIGITS:
        found.append(
            Violation(
                "ledger reference",
                where,
                f"reference {machine['reference']} has {significant_digits(machine['reference'])}"
                " significant digits",
                f"at least {K.REFERENCE_DIGITS} significant digits",
            )
        )
    normalized = [m.strip().lower() for m in machine["methods"]]
    if any(not m for m in normalized):
        found.append(
            Violation(
                "ledger reference",
                where,
                f"{sum(1 for m in normalized if not m)} blank method name(s)",
                "every method named",
                "a blank name is not a method",
            )
        )
    methods = {m for m in normalized if m}
    if len(methods) < 2:
        found.append(
            Violation(
                "ledger reference",
                where,
                f"{len(methods)} distinct method(s)",
                "two different methods",
            )
        )
    agreement = parse_decimal(machine["agreement"])
    if agreement is None or agreement < 0:
        found.append(
            Violation(
                "ledger reference",
                where,
                f"agreement {machine['agreement']!r}",
                "a non-negative decimal number",
            )
        )
    elif reference is not None:
        tolerance = agreement_limit(reference)
        if agreement > tolerance:
            found.append(
                Violation(
                    "ledger reference",
                    where,
                    f"the methods agree to {machine['agreement']}",
                    f"at most {tolerance:g}",
                    "relative to the value, absolute below one",
                )
            )
    return reference, found


def _exact_key_rules(
    where: str, row: dict[str, Any], reference: Decimal | None, machine: dict[str, Any]
) -> list[Violation]:
    """The keyed option of an exact-number multiple-choice row equals the machine reference."""
    if reference is None:
        return []
    keyed = option_value(row.get("key_value") or "")
    if keyed is None:
        return [
            Violation(
                "ledger exact key",
                where,
                f"keyed option {row.get('key_value')!r}",
                "a plain number (a decimal or a fraction) equal to the reference",
            )
        ]
    limit = Fraction(agreement_limit(reference))
    if abs(keyed - Fraction(reference)) > limit:
        return [
            Violation(
                "ledger exact key",
                where,
                f"keyed option {row.get('key_value')!r}",
                f"the reference {machine['reference']} (within {float(limit):g})",
                "an exact-number key is compared with the reference directly",
            )
        ]
    return []


def _rounding_rules(
    where: str, row: dict[str, Any], machine: dict[str, Any], reference: Decimal | None
) -> list[Violation]:
    """Rounded, truncated, margin and the keyed option of a three-decimal answer."""
    if reference is None:
        return []
    found: list[Violation] = []
    rounded = round_reference(reference)
    for label, text, wanted in (
        ("rounded", machine["rounded"], rounded),
        ("truncated", machine["truncated"], truncate_reference(reference)),
    ):
        value = parse_decimal(text)
        if value is None or value != wanted:
            found.append(
                Violation(
                    "ledger rounding",
                    where,
                    f"{label} {text!r}",
                    f"{label} {wanted} (the reference {machine['reference']} at {K.ROUNDING_STEP})",
                )
            )
    distance = margin_distance(reference)
    if machine["margin_ok"] is not True or distance < Decimal(str(K.STABILITY_MARGIN)):
        found.append(
            Violation(
                "ledger rounding",
                where,
                f"margin_ok {machine['margin_ok']}, 1000 x value is {show_distance(distance)} "
                "from a multiple of 0.5",
                f"true, with at least {K.STABILITY_MARGIN} to the nearest multiple of 0.5",
                "the fourth decimal would decide between two answers; change the numbers",
            )
        )
    if "key" in row:
        keyed = parse_decimal(row.get("key_value"))
        if keyed is None or keyed != rounded:
            found.append(
                Violation(
                    "ledger rounding",
                    where,
                    f"keyed option {row.get('key_value')!r}",
                    f"the reference rounded to {K.ROUNDING_STEP}: {rounded}",
                )
            )
    return found


def _point_rules(
    where: str, row: dict[str, Any], findings: list[dict[str, Any]]
) -> list[Violation]:
    """Per-point evidence of a free-response part: one result per solve, and no unexplained gap."""
    found: list[Violation] = []
    solves = row["solves"]
    excused = any(f["kind"] == "rubric" for f in findings)
    for point in row["points"]:
        at = f"{where} point {point['id']}"
        if len(point["solvers"]) != len(solves):
            found.append(
                Violation(
                    "ledger point",
                    at,
                    f"{len(point['solvers'])} solver result(s) for {len(solves)} solve(s)",
                    "one result per solve",
                )
            )
            continue
        if point["reference"] is not True and not excused:
            found.append(
                Violation(
                    "ledger point",
                    at,
                    "the reference solution does not earn the point",
                    "a point the reference earns, or a rubric finding on the question",
                )
            )
        for index, (solve, got) in enumerate(zip(solves, point["solvers"], strict=True), start=1):
            if solve["agrees"] and got != point["reference"] and not excused:
                found.append(
                    Violation(
                        "ledger point",
                        f"{at} solve {index}",
                        f"a correct solve earns {str(got).lower()}, the reference "
                        f"{str(point['reference']).lower()}",
                        "equal results, or a rubric finding on the question",
                        "a point the reference earns and a correct solver does not, or the "
                        "reverse, is a finding against the rubric",
                    )
                )
    return found


def _screen_rules(
    where: str,
    row: dict[str, Any],
    plan: dict[str, Any],
    part_plan: dict[str, Any] | None,
    findings: list[dict[str, Any]],
) -> list[Violation]:
    found: list[Violation] = []
    source = part_plan if part_plan is not None else plan
    mandatory = set(K.MANDATORY_SCREENS)
    if plan.get("figure", "none") != "none":
        mandatory.add("figure")
    if plan.get("scope") == "ab-common":
        mandatory.add("scope")
    for screen_name in K.SCREENS:
        result = row["screens"][screen_name]["result"]
        if result not in ACCEPTED_SCREENS:
            found.append(
                Violation(
                    "ledger screen", f"{where} {screen_name}", result, "clear, adjudicated or n/a"
                )
            )
        if result == "n/a" and screen_name in mandatory:
            found.append(
                Violation(
                    "ledger screen",
                    f"{where} {screen_name}",
                    "n/a",
                    "clear or adjudicated",
                    "this screen is mandatory for this row",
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
    allowance = source["seconds"]
    limit = K.SOLVE_TIME_FACTOR * allowance
    has_finding = any(f["kind"] == "time" for f in findings)
    screen = row["screens"]["time"]["result"]
    for index, solve in enumerate(row["solves"], start=1):
        if solve["seconds"] > limit and (not has_finding or screen != "adjudicated"):
            found.append(
                Violation(
                    "ledger time",
                    f"{where} solve {index}",
                    f"{solve['seconds']} s",
                    f"at most {limit:g} s ({K.SOLVE_TIME_FACTOR} x the planned {allowance} s)",
                    "a longer solve is a `time` finding and the time screen is adjudicated",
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
        validator = event["kind"] == "structural" and event["reviewer"] == {
            "model": "apcy blueprint bc check",
            "family": "apcy-validator",
        }
        if (
            actor_line(event["author"]) is None
            or (not validator and actor_line(event["reviewer"]) is None)
            or event["author"]["family"] == event["reviewer"]["family"]
        ):
            found.append(
                Violation(
                    "ledger family",
                    where,
                    "an unknown actor or a reviewer from the author's family",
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
    for kind in ("editorial", "structural"):
        reviews = [event for event in plan if event["kind"] == kind]
        if not reviews:
            continue
        latest = max(reviews, key=lambda e: (e["date"], e["id"]))
        if latest["source_sha256"] != blueprint_sha256:
            found.append(
                Violation(
                    "ledger event",
                    f"{name} {latest['id']}",
                    "reviewed " + latest["source_sha256"][:12] + "...",
                    "current " + blueprint_sha256[:12] + "...",
                    f"the blueprint changed after the latest {kind} plan review",
                )
            )
        if latest["verdict"] != "pass":
            found.append(
                Violation(
                    "ledger event",
                    f"{name} {latest['id']}",
                    f"verdict {latest['verdict']}",
                    "pass",
                    f"the latest {kind} plan review is the one that counts",
                )
            )
    return found


def run_ledger_check(
    ledger_path: Path,
    root: Path,
    item_hashes: dict[str, str] | None = None,
    complete: bool = False,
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
    problems += check_ledger(ledger, form, strands, file_sha256(form_path), item_hashes, complete)
    return sorted({str(p) for p in problems}), len(ledger["rows"])
