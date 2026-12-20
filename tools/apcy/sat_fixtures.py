"""Rejection fixtures of the SAT blueprint tooling (#367 R7).

A fixture is a strict-YAML mutation record under blueprints/sat/fixtures/::

    base: sat-1                     # a generated form (or, for evidence, the form it belongs to)
    target: blueprint               # blueprint (default) | evidence | checks | screen
    batch: [sat-1]                  # optional: other forms generated and checked together
    description: one line
    edits:                          # JSON Pointer paths, zero-based list indexes
      - {op: replace, path: /plan/1/scorable, value: 24}
    expect:                         # every rule the mutation reports, each at a named location
      - {rule: scorable record, where: "sat-1/plan[1]"}

The mutated copy must fail on each named rule at each named location, and on no other rule: a
fixture never passes on generic digest drift. In PR A the base is generated in memory; once the
manifests are committed (PR B) the generated form and the file are the same bytes.
"""

from __future__ import annotations

import copy
from pathlib import Path
from typing import Any

from apcy import sat_blueprint as B
from apcy.rulelib import Violation
from apcy.sat_evidence import (
    check_checks,
    check_evidence,
    check_screen,
    freeze_evidence,
    inventory_hash,
    slot_rows,
)
from apcy.yamlio import load_yaml

FIXTURE_DIR = B.REPO / "blueprints" / "sat" / "fixtures"
TARGETS = ("blueprint", "evidence", "checks", "screen")
OPS = ("add", "replace", "remove")
KEYS = {"base", "target", "batch", "description", "edits", "expect"}
EVIDENCE_DATE = "2027-01-04"
HEX = "0123456789abcdef" * 4


class FixtureError(Exception):
    """A fixture file is malformed or an edit does not apply."""


def _parts(pointer: str) -> list[str]:
    if pointer == "":
        return []
    if not pointer.startswith("/"):
        raise FixtureError(f"pointer {pointer!r} must start with '/'")
    return [part.replace("~1", "/").replace("~0", "~") for part in pointer[1:].split("/")]


def _walk(document: Any, parts: list[str]) -> Any:
    node = document
    for part in parts:
        node = node[int(part)] if isinstance(node, list) else node[part]
    return node


def _rename(value: Any, old: str, new: str) -> Any:
    if isinstance(value, str):
        return value.replace(old, new)
    if isinstance(value, list):
        return [_rename(item, old, new) for item in value]
    if isinstance(value, dict):
        return {key: _rename(item, old, new) for key, item in value.items()}
    return value


def apply_edits(document: Any, edits: list[dict[str, Any]]) -> Any:
    """A deep copy of `document` with the edits applied in order."""
    result = copy.deepcopy(document)
    for index, edit in enumerate(edits):
        op, pointer = edit.get("op"), edit.get("path")
        if op not in OPS or not isinstance(pointer, str):
            raise FixtureError(f"edit {index}: needs op {'/'.join(OPS)} and a path")
        parts = _parts(pointer)
        if not parts:
            raise FixtureError(f"edit {index}: the whole document cannot be edited")
        try:
            parent = _walk(result, parts[:-1])
            last = parts[-1]
            if op != "remove":
                value = copy.deepcopy(edit["value"]) if "value" in edit else None
                if "from_form" in edit:
                    donor = B.build_form(int(edit["from_form"].rsplit("-", 1)[1]))
                    value = _rename(
                        _walk(donor, parts), edit["from_form"] + "-", result["form"] + "-"
                    )
            if isinstance(parent, list):
                if op == "add":
                    parent.insert(len(parent) if last == "-" else int(last), value)
                elif op == "replace":
                    parent[int(last)] = value
                else:
                    del parent[int(last)]
            elif op == "remove":
                del parent[last]
            elif op == "add" and last in parent:
                raise FixtureError(f"edit {index}: add over existing {pointer}")
            elif op == "replace" and last not in parent:
                raise FixtureError(f"edit {index}: replace of missing {pointer}")
            else:
                parent[last] = value
        except (KeyError, IndexError, ValueError, TypeError) as error:
            raise FixtureError(f"edit {index}: {pointer} does not resolve ({error!r})") from error
    return result


def load_fixture(path: Path) -> dict[str, Any]:
    data = load_yaml(path)
    if not isinstance(data, dict) or not {"base", "edits", "expect"} <= set(data):
        raise FixtureError(f"{path.name}: needs base, edits and expect")
    if set(data) - KEYS:
        raise FixtureError(f"{path.name}: unknown field(s) {sorted(set(data) - KEYS)}")
    if data.get("target", "blueprint") not in TARGETS:
        raise FixtureError(f"{path.name}: target must be one of {', '.join(TARGETS)}")
    for entry in data["expect"]:
        if not isinstance(entry, dict) or set(entry) != {"rule", "where"}:
            raise FixtureError(f"{path.name}: each expect entry is {{rule, where}}")
    return data


def fixture_files(directory: Path = FIXTURE_DIR) -> list[Path]:
    return sorted(directory.glob("*.yaml"))


def synthetic_checks(record: dict[str, Any]) -> dict[str, Any]:
    """A valid draft-stage record covering one item, for the join rules."""
    row = slot_rows(record)[0]
    return {
        "schema_version": 1,
        "form": record["form"],
        "rounds": [
            {
                "revision": record["blueprint_version"],
                "blueprint_hash": HEX,
                "date": EVIDENCE_DATE,
                "reviewer_model": "synthetic-reviewer",
                "report": "reviews/sat/synthetic-checks.md",
                "covered_items": [
                    {
                        "id": row["id"],
                        "hash": HEX,
                        "full_solve": True,
                        "slot_hash": row["slot_hash"],
                        "author": "synthetic-author",
                        "provenance": "original",
                        "fingerprint": {
                            "task_shape": "synthetic-shape",
                            "concept": "synthetic-concept",
                            "evidence_kind": "synthetic-evidence",
                            "direction": "forward",
                        },
                        "blind_result_ref": "reviews/sat/synthetic-blind.md",
                        "elapsed_seconds": 40,
                        "review_band": "easy",
                        "answer_ok": True,
                        "rationale_ok": True,
                        "independence_ok": True,
                        "accessibility_ok": True,
                        "clue_ok": True,
                    }
                ],
                "findings": [],
            }
        ],
    }


def synthetic_screen() -> dict[str, Any]:
    """A valid screening ledger over three items with one open and one closed row."""
    ids = ["sat-1-r1-q01", "sat-1-r1-q02", "sat-2-r1-q01"]
    hashes = ["a" * 64, "b" * 64, "c" * 64]
    items = [{"id": name, "hash": digest} for name, digest in zip(ids, hashes, strict=True)]
    return {
        "schema_version": 1,
        "rounds": [
            {
                "revision": 1,
                "date": EVIDENCE_DATE,
                "reviewer_model": "synthetic-reviewer",
                "inventory_hash": inventory_hash(items),
                "items": items,
                "pair_count": 3,
                "detector_version": 1,
                "report": "reviews/sat/batch/synthetic-screen.md",
                "adjudications": [
                    {
                        "id": "sat-d-0001",
                        "rule": "prompt-similarity",
                        "items": [ids[0], ids[2]],
                        "hashes": [hashes[0], hashes[2]],
                        "evidence": "reviews/sat/batch/synthetic-screen.md line 4",
                        "score_ppm": 540000,
                        "status": "open",
                        "decision": "pending",
                        "reason": "Shared frame sentence only; passages and keys differ.",
                        "reviewer_model": "synthetic-reviewer",
                        "date": EVIDENCE_DATE,
                        "supersedes": None,
                    },
                    {
                        "id": "sat-d-0002",
                        "rule": "prompt-similarity",
                        "items": [ids[0], ids[2]],
                        "hashes": [hashes[0], hashes[2]],
                        "evidence": "reviews/sat/batch/synthetic-screen.md line 9",
                        "score_ppm": 540000,
                        "status": "withdrawn",
                        "decision": "false-positive",
                        "reason": "A generic stem; the stimuli share nothing.",
                        "reviewer_model": "synthetic-reviewer",
                        "date": EVIDENCE_DATE,
                        "supersedes": "sat-d-0001",
                    },
                ],
            }
        ],
    }


def run_fixture(fixture: dict[str, Any]) -> list[Violation]:
    """The diagnostics the mutated copy of the fixture's base produces."""
    target = fixture.get("target", "blueprint")
    base = fixture["base"]
    number = int(base.rsplit("-", 1)[1])
    record = B.build_form(number)
    if target == "blueprint":
        mutated = apply_edits(record, fixture["edits"])
        found = B.check_form(mutated, stem=base, spec_root=B.REPO)
        if "batch" in fixture:
            forms = {mutated["form"]: mutated}
            for other in fixture["batch"]:
                forms[other] = B.build_form(int(other.rsplit("-", 1)[1]))
            found = [*found, *B.check_batch(forms, expected=len(forms))]
        return B.sort_violations(found)
    if target == "evidence":
        evidence = freeze_evidence(
            record,
            date=EVIDENCE_DATE,
            reviewer_model="synthetic-reviewer",
            report="reviews/sat/synthetic-freeze.md",
        )
        return check_evidence(record, apply_edits(evidence, fixture["edits"]))
    if target == "checks":
        return check_checks(record, apply_edits(synthetic_checks(record), fixture["edits"]))
    return check_screen(apply_edits(synthetic_screen(), fixture["edits"]))


def evaluate(fixture: dict[str, Any], violations: list[Violation]) -> list[str]:
    """Empty when the fixture fails exactly as named; otherwise what differs."""
    problems = []
    reported = {(v.rule, v.where) for v in violations}
    for entry in fixture["expect"]:
        if (entry["rule"], entry["where"]) not in reported:
            problems.append(f"missing {entry['rule']} at {entry['where']}")
    named = {entry["rule"] for entry in fixture["expect"]}
    for rule in sorted({v.rule for v in violations} - named):
        problems.append(
            f"unnamed rule {rule}: {next(str(v) for v in violations if v.rule == rule)}"
        )
    if not violations:
        problems.append("the mutated record passed")
    return problems
