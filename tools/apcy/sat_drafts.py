"""The author-side draft ledger of a SAT form: `reviews/sat/<form>/drafts.yaml`.

One row for each drafted item records what the author's side can know before any solver has seen the
item: its hash and slot hash, the machine record of a Math key (two methods, the independently
derived accepted forms of an spr key), and the seven screens. The screens are *derived* here from
the records, never typed: `ledger_rows` recomputes them, and `check_drafts` requires the committed
file to equal them. Solves stay empty (the sealed blind solves of the draft stage are #370's, which
then moves a row into `reviews/sat/<form>/checks.yaml`).

Editorial checks are events of their own: a reviewer of another model line reads a batch and writes
a report; the event names the reviewer, the author lines it covers and the hash of what was read.

Solver independence follows the ruling on #357: a solver is a model line; it never solves an item
its own line wrote; every item needs a solve from another family; a hard item needs two solves from
two lines, neither the author's, at least one of another family.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any

from apcy import sat_clues, sat_figures
from apcy import sat_items as I  # noqa: E741
from apcy.blueprint import schema_violations
from apcy.package import sha256_hex
from apcy.rulelib import Violation
from apcy.sat_evidence import blueprint_hash, slot_hash

NO_SOLVES = "sealed blind solves belong to #370"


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
    author: dict[str, str],
    duplicates: dict[str, list[str]],
) -> list[dict[str, Any]]:
    """One author-side row for each drafted item, in blueprint order."""
    slots = I.reservations(record)
    hashes = I.hashes(items, base)
    rows = []
    for slot_id, (module, slot) in slots.items():
        if slot_id not in items:
            continue
        item = items[slot_id]
        rows.append(
            {
                "item": slot_id,
                "response_format": slot["format"],
                "item_hash": hashes[slot_id],
                "slot_hash": slot_hash(record, module, slot),
                "author": dict(author),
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


def new_ledger(record: dict[str, Any], rows: list[dict[str, Any]]) -> dict[str, Any]:
    return {
        "schema_version": 1,
        "form": record["form"],
        "revision": record["blueprint_version"],
        "blueprint_hash": blueprint_hash(record),
        "rows": rows,
        "editorial": [],
        "findings": [],
    }


def refresh_ledger(
    record: dict[str, Any], rows: list[dict[str, Any]], old: Any = None
) -> dict[str, Any]:
    """A ledger of freshly derived `rows` that keeps what only a person or a later stage can write.

    The derived fields (hashes, machine record, screens) come from `rows`. For each item whose hash
    is unchanged, the old row's `author`, `solves` and `status` are kept. Every editorial event and
    every finding is kept as it was: an event whose reviewed hash no longer matches is not erased
    but stays and is reported by `check_drafts` (`source_sha256 differs`) until a reviewer reads
    the new version and a new event is written. Only an item whose hash changed starts over (its
    old solves were of another version)."""
    ledger = new_ledger(record, rows)
    if not isinstance(old, dict):
        return ledger
    prior = {row["item"]: row for row in old.get("rows", [])}
    for row in rows:
        before = prior.get(row["item"])
        if before is not None and before["item_hash"] == row["item_hash"]:
            row["author"] = before["author"]
            row["solves"] = before["solves"]
            row["status"] = before["status"]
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
        found += _solve_rules(name, row, items[name])
    for name in sorted(set(expected) - seen):
        found.append(
            Violation(
                "drafts row", name, "a drafted item with no row", "one row for each drafted item"
            )
        )
    found += _editorial_rules(ledger, items, base)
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


def _editorial_rules(
    ledger: dict[str, Any], items: dict[str, dict[str, Any]], base: Path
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
        covered = [i for i in event["items"] if i in authors]
        if len(covered) != len(event["items"]):
            found.append(
                Violation("drafts editorial", name, "an item with no row", "items of the ledger")
            )
            continue
        lines = {authors[i]["line"] for i in covered}
        families = {authors[i]["family"] for i in covered}
        if sorted(lines) != sorted(event["author_lines"]):
            found.append(
                Violation(
                    "drafts editorial",
                    name,
                    f"author lines {event['author_lines']}",
                    f"the lines of its items {sorted(lines)}",
                )
            )
        if event["reviewer"]["line"] in lines:
            found.append(
                Violation(
                    "drafts editorial",
                    name,
                    "a reviewer of an author's own line",
                    "a reviewer of another model line",
                )
            )
        if event["reviewer"]["family"] in families:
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
        independent = (
            event["reviewer"]["line"] not in lines and event["reviewer"]["family"] not in families
        )
        if event["source_sha256"] != source_hash(hashes, covered):
            stale.append((name, set(covered)))
        elif independent:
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
