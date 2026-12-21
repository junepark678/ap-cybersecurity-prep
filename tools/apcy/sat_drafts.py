"""The author-side draft ledger of a SAT form: `reviews/sat/<form>/drafts.yaml`.

One row for each drafted item records what the author's side can know before any solver has seen the
item: its hash and slot hash, the machine record of a Math key (two methods, the independently
derived accepted forms of an spr key), and the seven screens. The screens are *derived* here from
the records, never typed: `ledger_rows` recomputes them, and `check_drafts` requires the committed
file to equal them. Solves stay empty (the sealed blind solves of the draft stage are #370's, which
then moves a row into `reviews/sat/<form>/checks.yaml`).

Editorial checks are events of their own: a reviewer of another model line reads a batch and writes
a report; the event names the reviewer, the author lines it covers and the hash of what was read.

The pilot uses cross-provider evidence. Forms 2–5 can opt into sat-review-drafts/2,
which also supports blind evidence from independent lines of the same provider (#490).
"""

from __future__ import annotations

from pathlib import Path
from typing import Any

from apcy import sat_clues, sat_figures
from apcy import sat_items as I  # noqa: E741
from apcy.blueprint import schema_violations
from apcy.package import sha256_hex
from apcy.review_policy import (
    MODEL_LINES,
    REVISING_OUTCOMES,
    actor_line,
    adjudication_rules,
    has_other_provider,
    shared_seal,
    solver_lines,
)
from apcy.rulelib import Violation
from apcy.sat_evidence import blueprint_hash, slot_hash
from apcy.versioned import numeric_key_value

NO_SOLVES = "sealed blind solves belong to #370"
MODEL_LINE_PROTOCOL = "sat-review-drafts/2"
FUTURE_FORMS = ("sat-2", "sat-3", "sat-4", "sat-5")


def screen(result: str, detail: str = "") -> dict[str, str]:
    return {"result": result, "detail": detail}


def item_screens(
    item: dict[str, Any],
    module: dict[str, Any],
    slot: dict[str, Any],
    base: Path,
    duplicates: list[str],
) -> dict[str, dict[str, str]]:
    """The seven screens of one item, recomputed from its record."""
    structure_problems = I.check_item(item, module, slot, base)
    structure = [v for v in structure_problems if v.rule not in {"item clue"}]
    clues = I.clue_rules([item])
    graphic = slot["stimulus"]["graphic"]
    figure_rules = [v for v in structure_problems if v.rule == "item figure"]
    has_figure = "figure" in item
    accessible = has_figure or graphic == "table" or any(b["type"] == "table" for b in item["stem"])
    return {
        "structure": screen("flagged", f"{len(structure)} problem(s)")
        if structure
        else screen("clear", "every `items check` rule holds"),
        "duplicate": screen("flagged", "; ".join(duplicates)[:300])
        if duplicates
        else screen("clear", "no pair reported by `apcy dupes` over items/sat"),
        "clues": screen("flagged", "; ".join(v.measured for v in clues)[:300])
        if clues
        else screen(
            "clear" if slot["format"] == "choice-4" else "n/a",
            "option length, wording, article and stem-echo screens"
            if slot["format"] == "choice-4"
            else "no options",
        ),
        "figure": screen("flagged", f"{len(figure_rules)} problem(s)")
        if figure_rules
        else screen(
            "clear" if has_figure else "n/a",
            "drawn to its spec, allowlisted, grayscale" if has_figure else "no figure",
        ),
        "accessibility": screen("flagged", "alt text differs")
        if figure_rules
        else screen(
            "clear" if accessible else "n/a",
            "alt and long description generated from the spec or cells"
            if accessible
            else "no graphic",
        ),
        "scope": screen("n/a", NO_SOLVES),
        "time": screen("n/a", NO_SOLVES),
    }


def ledger_rows(
    record: dict[str, Any],
    items: dict[str, dict[str, Any]],
    base: Path,
    machine: dict[str, dict[str, Any]],
    author: dict[str, str] | None,
    duplicates: dict[str, list[str]],
) -> list[dict[str, Any]]:
    """One author-side row per item in blueprint order. Use item provenance when author is None."""
    slots = I.reservations(record)
    hashes = I.hashes(items, base)
    rows = []
    for slot_id, (module, slot) in slots.items():
        if slot_id not in items:
            continue
        item = items[slot_id]
        authorship = author
        if authorship is None:
            source = item["provenance"]["author"]
            authorship = {**source, "line": actor_line(source)}
        rows.append(
            {
                "item": slot_id,
                "response_format": slot["format"],
                "item_hash": hashes[slot_id],
                "slot_hash": slot_hash(record, module, slot),
                "author": dict(authorship),
                "machine": machine.get(slot_id, none_machine()),
                "screens": item_screens(item, module, slot, base, duplicates.get(slot_id, [])),
                "solves": [],
                "status": "drafted",
            }
        )
    return rows


def none_machine() -> dict[str, Any]:
    """A Reading and Writing item has no machine key; its mechanical record is `items check`."""
    return {
        "kind": "none",
        "methods": [],
        "reference": None,
        "accepted_forms": [],
        "distractors": "n/a",
        "result": "n/a",
    }


def new_ledger(
    record: dict[str, Any], rows: list[dict[str, Any]], *, protocol: str | None = None
) -> dict[str, Any]:
    if protocol is not None and (
        protocol != MODEL_LINE_PROTOCOL or record["form"] not in FUTURE_FORMS
    ):
        raise ValueError(f"{protocol!r} is unavailable for {record['form']}")
    return {
        "schema_version": 1,
        **({"protocol": protocol} if protocol is not None else {}),
        "form": record["form"],
        "revision": record["blueprint_version"],
        "blueprint_hash": blueprint_hash(record),
        "rows": [{**row, "adjudication": None} for row in rows] if protocol else rows,
        "editorial": [],
        "findings": [],
    }


def refresh_ledger(
    record: dict[str, Any], rows: list[dict[str, Any]], old: Any = None
) -> dict[str, Any]:
    """A ledger of freshly derived `rows` that keeps what only a person or a later stage can write.

    The derived fields (hashes, machine record, screens) come from `rows`. For each item whose hash
    is unchanged, the old row's `author`, `solves` and `status` are kept. Version 2 also
    preserves adjudication and requires the same slot hash and author to carry review evidence.
    Every editorial event and finding is kept. An event of an older item hash is reported by
    `check_drafts` until a later independent event covers the current version."""
    protocol = old.get("protocol") if isinstance(old, dict) else None
    if isinstance(old, dict) and "protocol" in old and protocol is None:
        raise ValueError("invalid null SAT draft review protocol")
    model_lines = protocol == MODEL_LINE_PROTOCOL
    ledger = new_ledger(record, rows, protocol=protocol)
    if not isinstance(old, dict):
        return ledger
    prior = {row["item"]: row for row in old.get("rows", [])}
    for row in ledger["rows"]:
        before = prior.get(row["item"])
        if before is None or before["item_hash"] != row["item_hash"]:
            continue
        if model_lines and (
            before["slot_hash"] != row["slot_hash"]
            or not _same_author(before["author"], row["author"])
        ):
            continue
        row["author"] = before["author"]
        row["solves"] = before["solves"]
        row["status"] = before["status"]
        if model_lines:
            row["adjudication"] = before["adjudication"]
    ledger["editorial"] = list(old.get("editorial", []))
    ledger["findings"] = list(old.get("findings", []))
    return ledger


def source_hash(item_hashes: dict[str, str], ids: list[str]) -> str:
    """The `source_sha256` of an editorial event: the hash of the sorted item hashes the reviewer
    read."""
    return sha256_hex([item_hashes[i] for i in sorted(ids)])


def check_drafts(
    record: dict[str, Any],
    ledger: Any,
    items: dict[str, dict[str, Any]],
    base: Path,
    expected_rows: list[dict[str, Any]],
) -> list[Violation]:
    """The ledger against the blueprint and the records: shape, currency, derived fields, solves and
    editorial events. `expected_rows` is what `ledger_rows` computes now; every derived field of a
    committed row must equal it (the author and the machine record are the row's own claims, and
    equal what the machine check regenerates, which a test holds)."""
    problems = schema_violations(Path("drafts.yaml"), "sat-review-drafts", ledger)
    if problems:
        return [Violation("drafts schema", v.where, v.measured, v.limit, v.note) for v in problems]
    found: list[Violation] = []
    form = record["form"]
    model_lines = ledger.get("protocol") == MODEL_LINE_PROTOCOL
    if model_lines and form not in FUTURE_FORMS:
        found.append(Violation("drafts protocol", form, MODEL_LINE_PROTOCOL, "sat-2 through sat-5"))
    if ledger["form"] != form:
        found.append(Violation("drafts form", form, ledger["form"], form))
    if ledger["revision"] != record["blueprint_version"] or ledger[
        "blueprint_hash"
    ] != blueprint_hash(record):
        found.append(
            Violation(
                "drafts stale",
                form,
                "a ledger of another blueprint revision or digest",
                "the current blueprint",
            )
        )
    expected = {row["item"]: row for row in expected_rows}
    seen: set[str] = set()
    ids = [r["item"] for r in ledger["rows"]]
    order = list(expected)
    slots = I.reservations(record)
    if ids != [i for i in order if i in set(ids)]:
        found.append(
            Violation("drafts order", form, "rows out of blueprint order", "blueprint order")
        )
    for row in ledger["rows"]:
        name = row["item"]
        if name in seen:
            found.append(Violation("drafts row", name, "a repeated row", "one row for each item"))
            continue
        seen.add(name)
        want = expected.get(name)
        if want is None:
            found.append(
                Violation("drafts row", name, "a row with no drafted item", "an item record")
            )
            continue
        for field in ("response_format", "item_hash", "slot_hash"):
            if row[field] != want[field]:
                found.append(
                    Violation(
                        "drafts stale",
                        name,
                        f"{field} {row[field][:12]}",
                        f"{field} {want[field][:12]}",
                    )
                )
        if row["screens"] != want["screens"]:
            changed = sorted(
                k for k in want["screens"] if row["screens"].get(k) != want["screens"][k]
            )
            found.append(
                Violation(
                    "drafts screens",
                    name,
                    "screens differ: " + ", ".join(changed),
                    "the screens `ledger_rows` computes from the record",
                )
            )
        if model_lines:
            found += _model_line_rules(name, row, items[name], slots[name][1])
        else:
            found += _solve_rules(name, row, items[name])
    for name in sorted(set(expected) - seen):
        found.append(
            Violation(
                "drafts row", name, "a drafted item with no row", "one row for each drafted item"
            )
        )
    if model_lines and shared_seal(s for row in ledger["rows"] for s in row["solves"]):
        found.append(
            Violation("drafts solver", form, "one seal shared by lines", "a seal per line")
        )
    found += _editorial_rules(ledger, items, base, model_lines=model_lines)
    return found


def _solve_rules(name: str, row: dict[str, Any], item: dict[str, Any]) -> list[Violation]:
    found: list[Violation] = []
    author = row["author"]
    for solve in row["solves"]:
        if solve["solver"]["line"] == author["line"]:
            found.append(
                Violation(
                    "drafts solver",
                    name,
                    f"a solve by the author's line {author['line']}",
                    "a solver never solves its own line's item (#357)",
                )
            )
        if solve["item_hash"] != row["item_hash"]:
            found.append(
                Violation(
                    "drafts solver",
                    name,
                    "a solve of another version of the item",
                    "a solve of the current hash",
                )
            )
    if row["status"] == "drafted" and row["solves"]:
        found.append(
            Violation(
                "drafts status", name, "a drafted row with solves", "status checked once solved"
            )
        )
    if row["status"] == "checked":
        solves = [s for s in row["solves"] if s["blind"]]
        other_family = any(s["solver"]["family"] != author["family"] for s in solves)
        need = 2 if item["slot"]["difficulty"] == "hard" else 1
        lines = {s["solver"]["line"] for s in solves}
        if len(lines) < need or not other_family:
            found.append(
                Violation(
                    "drafts solver",
                    name,
                    f"{len(lines)} solver line(s), another family: {other_family}",
                    f"{need} line(s) not the author's, one of another family (#357)",
                )
            )
    return found


def _same_author(author: dict[str, str], source: dict[str, str]) -> bool:
    return (
        actor_line(author) is not None
        and actor_line(author) == actor_line(source)
        and author["model"].replace(".", "-") == source["model"].replace(".", "-")
    )


def _model_line_rules(
    name: str, row: dict[str, Any], item: dict[str, Any], slot: dict[str, Any]
) -> list[Violation]:
    found: list[Violation] = []
    if not _same_author(row["author"], item["provenance"]["author"]):
        found.append(
            Violation("drafts author", name, str(row["author"]), "registered item authorship")
        )
    author = actor_line(row["author"])
    for solve in row["solves"]:
        line = actor_line(solve["solver"])
        if line is None or line == author:
            found.append(
                Violation("drafts solver", name, str(line), "a registered nonauthor solver line")
            )
        if not solve["blind"] or solve["item_hash"] != row["item_hash"]:
            found.append(
                Violation("drafts solver", name, str(line), "a blind solve of the current hash")
            )
        answer = solve["answer"]
        if slot["format"] == "spr":
            value = numeric_key_value(answer)
            agrees = value is not None and (
                any(value == numeric_key_value(key) for key in item["key"])
                or (
                    row["machine"]["result"] == "pass"
                    and answer in row["machine"]["accepted_forms"]
                )
            )
        else:
            agrees = answer == item["key"]
        if solve["agrees"] != agrees:
            found.append(
                Violation("drafts solver", name, str(line), "an agreement verdict matching the key")
            )
    adjudication = row["adjudication"]
    if row["status"] == "drafted":
        if row["solves"] or adjudication is not None:
            found.append(
                Violation("drafts status", name, "a drafted row with review evidence", "checked")
            )
        return found
    if any(not solve["agrees"] for solve in row["solves"]) and adjudication is None:
        found.append(Violation("drafts outcome", name, "an unresolved dissent", "an adjudication"))
    lines = solver_lines(row, model_lines=True)
    needs_two = (
        not has_other_provider(lines, row["author"]["family"])
        or slot["difficulty"] == "hard"
        or any(not solve["agrees"] for solve in row["solves"])
        or (adjudication is not None and adjudication["outcome"] in REVISING_OUTCOMES)
    )
    need = 2 if needs_two else 1
    if len(lines) < need:
        found.append(
            Violation(
                "drafts solver", name, f"{len(lines)} valid line(s)", f"{need} nonauthor line(s)"
            )
        )
    return found + adjudication_rules(name, row, rule="drafts outcome", model_lines=True)


def _editorial_rules(
    ledger: dict[str, Any], items: dict[str, dict[str, Any]], base: Path, *, model_lines: bool
) -> list[Violation]:
    found: list[Violation] = []
    authors = {r["item"]: r["author"] for r in ledger["rows"]}
    hashes = I.hashes(items, base)
    last_id = ""
    stale: list[tuple[str, set[str]]] = []
    valid: list[tuple[str, set[str]]] = []  # events that read the current hash and are independent
    for event in ledger["editorial"]:
        name = event["id"]
        if name <= last_id:
            found.append(Violation("drafts editorial", name, "an id out of order", "ascending ids"))
        last_id = name
        covered = [i for i in event["items"] if i in authors and i in hashes]
        if len(covered) != len(event["items"]):
            found.append(
                Violation("drafts editorial", name, "an item with no row", "items of the ledger")
            )
            continue
        lines = {authors[i]["line"] for i in covered}
        families = {authors[i]["family"] for i in covered}
        current = event["source_sha256"] == source_hash(hashes, covered)
        claimed = set(event["author_lines"])
        reviewer = event["reviewer"]
        if model_lines and (actor_line(reviewer) is None or not claimed <= MODEL_LINES.keys()):
            found.append(
                Violation(
                    "drafts editorial",
                    name,
                    "an unknown reviewer or author line",
                    "registered lines",
                )
            )
        if (current or not model_lines) and sorted(lines) != sorted(event["author_lines"]):
            found.append(
                Violation(
                    "drafts editorial",
                    name,
                    f"author lines {event['author_lines']}",
                    f"the lines of its items {sorted(lines)}",
                )
            )
        reviewed_lines = claimed if model_lines and not current else lines
        if reviewer["line"] in reviewed_lines:
            found.append(
                Violation(
                    "drafts editorial",
                    name,
                    "a reviewer of an author's own line",
                    "a reviewer of another model line",
                )
            )
        if not model_lines and reviewer["family"] in families:
            found.append(
                Violation(
                    "drafts editorial",
                    name,
                    f"a reviewer of the family {event['reviewer']['family']}, which an author of "
                    "the batch is from",
                    "a reviewer independent of every author the batch covers: another model "
                    "line, and another family wherever an author is of the reviewer's (#357)",
                )
            )
        independent = reviewer["line"] not in lines and (
            (actor_line(reviewer) is not None and sorted(lines) == sorted(event["author_lines"]))
            if model_lines
            else reviewer["family"] not in families
        )
        if not current:
            stale.append((name, set(covered)))
        elif independent and (not model_lines or event["verdict"] == "pass"):
            valid.append((name, set(covered)))
    # An event whose reviewed hash is not the current one stays in the history; it is a finding
    # only while an item it covered has no later event that read the current version and passes the
    # independence rules (a re-read by an author's own line or family does not count).
    for name, covered_items in stale:
        covered_later: set[str] = set()
        for later, later_items in valid:
            if later > name:
                covered_later |= later_items
        open_items = sorted(covered_items - covered_later)
        if open_items:
            found.append(
                Violation(
                    "drafts editorial",
                    name,
                    f"source_sha256 differs ({', '.join(open_items)} changed since it)",
                    "the hash of the item hashes now, or a later event that read the new version",
                )
            )
    return found


def duplicate_pairs(root: Path, registry: Path) -> dict[str, list[str]]:
    """The pairs `apcy dupes` reports or fails over the item records under `root`, by item id."""
    from apcy.dupes import checks, registry_entries
    from apcy.dupes.bank import load_bank
    from apcy.dupes.normalize import registry_masks

    entries, _ = registry_entries(registry)
    bank = load_bank([root], [], registry_masks(entries), skip_fixtures=False)
    out: dict[str, list[str]] = {}
    for finding in checks.compare(bank.units, checks.REPORT_AT, checks.FAIL_AT, False):
        text = f"{finding.a.id} and {finding.b.id}: score {finding.score:.2f}"
        for unit in (finding.a, finding.b):
            out.setdefault(unit.id, []).append(text)
    return out


__all__ = ["check_drafts", "ledger_rows", "new_ledger", "sat_clues", "sat_figures"]
