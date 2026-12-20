"""Write the SAT rejection fixtures under blueprints/sat/fixtures/.

Run ``uv run python tests/sat_fixture_gen.py --write`` after changing a rule or the allocation, and
``--show`` to print what each mutation reports. A test keeps the committed files equal to this
output and requires every fixture to fail exactly as named.

Each case lists its primary expectations by hand: the rule and location the mutation is meant to
break. The other rules a mutation unavoidably trips are recorded from the validator's output (one
location per rule) and are then frozen, so a later change in what a fixture reports shows up as a
test failure. Every path-level diagnostic (``<form>/path <id>``) is recorded at every path it
names, not only the first: a module of the second stage sits on two paths, and a fixture that
named one of them would still pass with the diagnostics of the other removed.
"""

from __future__ import annotations

import sys
from typing import Any

from apcy import sat_blueprint as B
from apcy import sat_evidence as E
from apcy import sat_fixtures as F

OUT = F.FIXTURE_DIR
HEX = F.HEX
FORM = B.build_form(1)
MODULES = {m["id"]: i for i, m in enumerate(FORM["modules"])}


def mod(name: str) -> int:
    return MODULES[name]


def slot(name: str, position: int) -> str:
    return f"/modules/{mod(name)}/slots/{position - 1}"


def replace(path: str, value: Any) -> dict[str, Any]:
    return {"op": "replace", "path": path, "value": value}


def remove(path: str) -> dict[str, Any]:
    return {"op": "remove", "path": path}


def add(path: str, value: Any) -> dict[str, Any]:
    return {"op": "add", "path": path, "value": value}


def slot_at(name: str, position: int) -> dict[str, Any]:
    return FORM["modules"][mod(name)]["slots"][position - 1]


def swap_demand(first: str, second: str, with_mix: bool) -> list[dict[str, Any]]:
    """Give each of two twin modules the other's difficulty and seconds at every position."""
    edits = []
    for position, (a, b) in enumerate(
        zip(FORM["modules"][mod(first)]["slots"], FORM["modules"][mod(second)]["slots"]), start=1
    ):
        for field in ("difficulty", "seconds"):
            edits.append(replace(f"{slot(first, position)}/{field}", b[field]))
            edits.append(replace(f"{slot(second, position)}/{field}", a[field]))
    if with_mix:
        edits.append(replace(f"/modules/{mod(first)}/mix", FORM["modules"][mod(second)]["mix"]))
        edits.append(replace(f"/modules/{mod(second)}/mix", FORM["modules"][mod(first)]["mix"]))
    return edits


def all_slots(name: str, field: str, value: Any) -> list[dict[str, Any]]:
    count = len(FORM["modules"][mod(name)]["slots"])
    return [replace(f"{slot(name, p)}/{field}", value) for p in range(1, count + 1)]


ORPHAN = {
    "id": "r2-middle",
    "section": "rw",
    "stage": 2,
    "branch": "lower",
    "minutes": 32,
    "review": "module",
    "includes": [],
    "tools": {"calculator": {"mode": "off", "onEnter": "keep"}, "reference": False},
    "mix": [0, 0, 0],
    "slots": [],
}

P = tuple[str, str]  # (rule, where)

# The slot hash of q01 in the earlier revision, which the history bases' current round must not use.
EARLIER_SLOT_HASH = E.slot_rows(FORM)[0]["slot_hash"]
LATER_BLUEPRINT_HASH = E.blueprint_hash(F.revised(FORM))

# name -> (description, edits, primary expectations)
BLUEPRINT_CASES: dict[str, tuple[str, list[dict[str, Any]], list[P]]] = {
    "missing-alternative-key-rw": (
        "The Reading and Writing route has no upper alternative.",
        [remove("/plan/1/upper")],
        [("schema", "sat-1 plan[1].upper")],
    ),
    "missing-alternative-key-math": (
        "The Math route has no upper alternative.",
        [remove("/plan/4/upper")],
        [("schema", "sat-1 plan[4].upper")],
    ),
    "missing-alternative-module-rw": (
        "Module r2-upper is deleted while the route still names it.",
        [remove(f"/modules/{mod('r2-upper')}")],
        [
            ("route alternative", "sat-1/plan[1]"),
            ("module use", "sat-1/modules"),
            ("path count", "sat-1/path ul"),
        ],
    ),
    "missing-alternative-module-math": (
        "Module m2-upper is deleted while the route still names it.",
        [remove(f"/modules/{mod('m2-upper')}")],
        [
            ("route alternative", "sat-1/plan[4]"),
            ("module use", "sat-1/modules"),
            ("path count", "sat-1/path lu"),
        ],
    ),
    "module-branch": (
        "r2-upper is labelled as the lower branch.",
        [replace(f"/modules/{mod('r2-upper')}/branch", "lower")],
        [("module shape", "sat-1/r2-upper"), ("route alternative", "sat-1/plan[1]")],
    ),
    "orphan-module": (
        "A seventh module that no route names.",
        [add("/modules/-", ORPHAN)],
        [("module use", "sat-1/modules")],
    ),
    "scoring-tags-count": (
        "A third pretest flag in r1.",
        [replace(f"{slot('r1', 11)}/pretest", True)],
        [
            ("pretest count", "sat-1/r1"),
            ("scorable record", "sat-1/plan[1]"),
            ("totals record", "sat-1/totals"),
            ("path count", "sat-1/path ll"),
        ],
    ),
    "scoring-tags-twin": (
        "One r2-upper pretest flag moved to the next slot; r2-lower keeps its position.",
        [
            replace(f"{slot('r2-upper', 10)}/pretest", False),
            replace(f"{slot('r2-upper', 11)}/pretest", True),
        ],
        [("twin slot", "sat-1/r2-upper/q10")],
    ),
    "scoring-tags-twin-math": (
        "One m2-upper pretest flag moved to another slot; m2-lower keeps its position.",
        [
            replace(f"{slot('m2-upper', 14)}/pretest", False),
            replace(f"{slot('m2-upper', 15)}/pretest", True),
        ],
        [("twin slot", "sat-1/m2-upper/q14")],
    ),
    "scoring-tags-record": (
        "The route records scorable 24; the slots are untouched.",
        [replace("/plan/1/scorable", 24)],
        [("scorable record", "sat-1/plan[1]")],
    ),
    "false-score-label": (
        "A scored tag on a slot: the schema is closed.",
        [add(f"{slot('r1', 5)}/scored", True)],
        [("schema", "sat-1 modules[0].slots[4]")],
    ),
    "pretest-first-slot": (
        "A pretest on the first slot of r1, in place of the one on slot 4.",
        [replace(f"{slot('r1', 1)}/pretest", True), replace(f"{slot('r1', 4)}/pretest", False)],
        [("pretest position", "sat-1/r1/q01")],
    ),
    "unbalanced-path-domain": (
        "One m2-upper slot moves from M-A to M-AM; counts, format and tags still hold.",
        [
            replace(f"{slot('m2-upper', 2)}/domain", "M-AM"),
            replace(f"{slot('m2-upper', 2)}/skill", "M-AM-04"),
        ],
        [("twin slot", "sat-1/m2-upper/q02"), ("path domain", "sat-1/path lu")],
    ),
    "unbalanced-path-skill": (
        "One r2-upper slot moves from RW-E-02 to RW-C-01.",
        [
            replace(f"{slot('r2-upper', 22)}/domain", "RW-C"),
            replace(f"{slot('r2-upper', 22)}/skill", "RW-C-01"),
        ],
        [
            ("twin slot", "sat-1/r2-upper/q22"),
            ("path equality", "sat-1/path ul"),
            ("order", "sat-1/r2-upper/q22"),
        ],
    ),
    "unbalanced-path-count": (
        "The last slot of m2-lower is dropped.",
        [remove(f"{slot('m2-lower', 22)}")],
        [
            ("module size", "sat-1/m2-lower"),
            ("alternative match", "sat-1/m2-upper"),
            ("path count", "sat-1/path ll"),
            ("mix record", "sat-1/m2-lower"),
            ("totals record", "sat-1/totals"),
        ],
    ),
    "unbalanced-path-scored": (
        "One pretest flag cleared in m2-upper.",
        [replace(f"{slot('m2-upper', 13)}/pretest", False)],
        [
            ("pretest count", "sat-1/m2-upper"),
            ("twin slot", "sat-1/m2-upper/q13"),
            ("path count", "sat-1/path lu"),
        ],
    ),
    "bad-response-mix": (
        "One m2-lower slot changes from spr to choice-4.",
        [replace(f"{slot('m2-lower', 4)}/format", "choice-4")],
        [("twin slot", "sat-1/m2-upper/q04"), ("path SPR", "sat-1/path ll")],
    ),
    "spr-share": (
        "Four more spr slots in m1.",
        [replace(f"{slot('m1', p)}/format", "spr") for p in (1, 2, 3, 4)],
        [("path SPR", "sat-1/path ll")],
    ),
    "spr-ineligible": (
        "An M-PDA-07 slot takes spr (both twins) and an M-PDA-05 slot takes choice-4.",
        [replace(f"{slot(m, 19)}/format", "spr") for m in ("m2-lower", "m2-upper")]
        + [replace(f"{slot(m, 4)}/format", "choice-4") for m in ("m2-lower", "m2-upper")],
        [("SPR eligibility", "sat-1/m2-lower/q19")],
    ),
    "fit-as-spr": (
        "The M-PDA-04 slot as spr.",
        [replace(f"{slot('m1', 20)}/format", "spr")],
        [("SPR eligibility", "sat-1/m1/q20"), ("calculator use", "sat-1/m1/q20")],
    ),
    "rw-spr": (
        "A Reading and Writing slot as spr.",
        [replace(f"{slot('r1', 1)}/format", "spr")],
        [("format", "sat-1/r1/q01")],
    ),
    "missing-combination": (
        "paths[1] repeats the modules of paths[0].",
        [replace("/paths/1/modules", FORM["paths"][0]["modules"])],
        [("path enumeration", "sat-1/paths")],
    ),
    "shared-alternative": (
        "Both Math alternatives point to m2-lower.",
        [replace("/plan/4/upper", "m2-lower")],
        [("route alternative", "sat-1/plan[4]"), ("module use", "sat-1/plan")],
    ),
    "alternatives-minutes": (
        "m2-upper runs 40 minutes.",
        [replace(f"/modules/{mod('m2-upper')}/minutes", 40)],
        [
            ("module minutes", "sat-1/m2-upper"),
            ("alternative match", "sat-1/m2-upper"),
            ("path count", "sat-1/path lu"),
        ],
    ),
    "alternatives-minutes-short": (
        "r2-upper runs 34 minutes.",
        [replace(f"/modules/{mod('r2-upper')}/minutes", 34)],
        [("module minutes", "sat-1/r2-upper"), ("alternative match", "sat-1/r2-upper")],
    ),
    "alternatives-tools-mode": (
        "m2-lower calculator mode scientific.",
        [replace(f"/modules/{mod('m2-lower')}/tools/calculator/mode", "scientific")],
        [("module tools", "sat-1/m2-lower"), ("alternative match", "sat-1/m2-upper")],
    ),
    "alternatives-tools-reference": (
        "m2-upper has no reference sheet.",
        [replace(f"/modules/{mod('m2-upper')}/tools/reference", False)],
        [("module tools", "sat-1/m2-upper"), ("alternative match", "sat-1/m2-upper")],
    ),
    "alternatives-tools-on-enter": (
        "m2-upper keeps calculator state on entry.",
        [replace(f"/modules/{mod('m2-upper')}/tools/calculator/onEnter", "keep")],
        [("module tools", "sat-1/m2-upper"), ("alternative match", "sat-1/m2-upper")],
    ),
    "rw-calculator": (
        "r1 allows a switchable calculator.",
        [replace(f"/modules/{mod('r1')}/tools/calculator/mode", "switchable")],
        [("module tools", "sat-1/r1")],
    ),
    "calculator-cas": (
        "m1 names a CAS calculator mode.",
        [replace(f"/modules/{mod('m1')}/tools/calculator/mode", "cas")],
        [("schema", "sat-1 modules[3].tools.calculator.mode")],
    ),
    "threshold-present": (
        "A threshold inside the route rule.",
        [add("/plan/1/rule/threshold", 13)],
        [("schema", "sat-1 plan[1].rule")],
    ),
    "threshold-on-route": (
        "A threshold on the route entry itself.",
        [add("/plan/1/threshold", 13)],
        [("schema", "sat-1 plan[1]")],
    ),
    "break-not-skippable": (
        "The break is not skippable.",
        [replace("/plan/2/skippable", False)],
        [("break", "sat-1/plan[2]")],
    ),
    "break-missing": (
        "The break is removed.",
        [remove("/plan/2")],
        [("plan shape", "sat-1/plan"), ("break", "sat-1/plan")],
    ),
    "first-module-flat": (
        "Every r1 slot is medium; the recorded mix is left alone.",
        all_slots("r1", "difficulty", "medium"),
        [
            ("routing mix", "sat-1/r1"),
            ("routing scored mix", "sat-1/r1"),
            ("mix record", "sat-1/r1"),
        ],
    ),
    "branch-inverted-math": (
        "The band lists of m2-lower and m2-upper are swapped, mix included.",
        swap_demand("m2-lower", "m2-upper", True),
        [
            ("branch mix", "sat-1/m2-lower"),
            ("branch gap", "sat-1/m2-upper"),
            ("twin difficulty", "sat-1/m2-upper"),
        ],
    ),
    "reversed-demand-rw": (
        "The band lists of r2-lower and r2-upper are swapped, mix included.",
        swap_demand("r2-lower", "r2-upper", True),
        [
            ("branch mix", "sat-1/r2-lower"),
            ("branch gap", "sat-1/r2-upper"),
            ("twin difficulty", "sat-1/r2-upper"),
        ],
    ),
    "difficulty-decreases": (
        "A hard slot early in m1, so difficulty drops afterwards.",
        [replace(f"{slot('m1', 2)}/difficulty", "hard")],
        [("order", "sat-1/m1/q03")],
    ),
    "wrong-stimulus-pair": (
        "The cross-text slot r1 q08 as a single text.",
        [replace(f"{slot('r1', 8)}/stimulus/kind", "text")],
        [("stimulus", "sat-1/r1/q08")],
    ),
    "wrong-stimulus-graphic": (
        "A scatter graphic on r1 q12.",
        [replace(f"{slot('r1', 12)}/stimulus/graphic", "scatter")],
        [("schema", "sat-1 modules[0].slots[11].stimulus.graphic")],
    ),
    "rw-graphic-type": (
        "A pie chart on r1 q13.",
        [replace(f"{slot('r1', 13)}/stimulus/graphic", "pie-chart")],
        [("schema", "sat-1 modules[0].slots[12].stimulus.graphic")],
    ),
    "graphic-removed": (
        "Both graphics of r1 are removed.",
        [replace(f"{slot('r1', p)}/stimulus/graphic", "none") for p in (12, 13)],
        [("graphic count", "sat-1/r1")],
    ),
    "literature-on-conventions": (
        "Literature on a conventions slot.",
        [replace(f"{slot('r1', 16)}/subject_area", "literature")],
        [("subject area", "sat-1/r1/q16")],
    ),
    "no-graph-slot": (
        "No graph calculator use in m1.",
        [replace(f"{slot('m1', p)}/calculator_use", "none") for p in (8, 17)],
        [("calculator use", "sat-1/m1")],
    ),
    "no-fit-slot": (
        "The only fit slot of the form is cleared.",
        [replace(f"{slot('m1', 20)}/calculator_use", "none")],
        [("calculator use", "sat-1/path ll")],
    ),
    "math-domain-run": (
        "Three consecutive Algebra slots at the start of m1.",
        [
            replace(f"{slot('m1', p)}/{field}", value)
            for p in (2, 3)
            for field, value in (("domain", "M-A"), ("skill", "M-A-02"))
        ],
        [("order", "sat-1/m1/q03")],
    ),
    "skill-domain": (
        "A Reading and Writing slot with domain RW-I and skill M-A-01.",
        [replace(f"{slot('r1', 1)}/domain", "RW-I"), replace(f"{slot('r1', 1)}/skill", "M-A-01")],
        [("taxonomy", "sat-1/r1/q01")],
    ),
    "domain-skill-pair": (
        "Domain RW-I on a RW-C-01 slot.",
        [replace(f"{slot('r1', 1)}/domain", "RW-I")],
        [("taxonomy", "sat-1/r1/q01")],
    ),
    "duplicate-id": (
        "r2-upper q01 reuses the id of r1 q01.",
        [replace(f"{slot('r2-upper', 1)}/id", "sat-1-r1-q01")],
        [("slot ids", "sat-1/r2-upper/q01")],
    ),
    "slot-id": (
        "One slot id with the wrong module segment.",
        [replace(f"{slot('r2-lower', 5)}/id", "sat-1-r2-upper-q05")],
        [("slot ids", "sat-1/r2-lower/q05")],
    ),
    "timing-over": (
        "Every m2-upper slot plans 130 seconds.",
        all_slots("m2-upper", "seconds", 130),
        [("timing", "sat-1/m2-upper")],
    ),
    "timing-slot": (
        "One slot plans 400 seconds.",
        [replace(f"{slot('r1', 3)}/seconds", 400)],
        [("timing", "sat-1/r1/q03")],
    ),
    "wrong-edition": (
        "Edition 2.",
        [replace("/edition", "2")],
        [("form id", "sat-1")],
    ),
    "wrong-program": (
        "Another program.",
        [replace("/program", "cyber")],
        [("schema", "sat-1 program")],
    ),
    "spec-pin": (
        "A recorded spec object id that is not the certified one.",
        [replace("/spec/0/blob", "0" * 40)],
        [("spec pin", "sat-1/spec")],
    ),
    "totals-record": (
        "The recorded total is wrong.",
        [replace("/totals/authored", 146)],
        [("totals record", "sat-1/totals")],
    ),
    "mix-record": (
        "The recorded mix of r1 does not match its slots.",
        [replace(f"/modules/{mod('r1')}/mix", [8, 11, 8])],
        [("mix record", "sat-1/r1")],
    ),
}

BLUEPRINT_CASES.update(
    {
        "spr-pretest-misplaced": (
            "The sole SPR pretest moves from m1 q18 to the choice slot q16 of the same domain, and "
            "in both m2 alternatives the pretest at q13 moves onto the SPR slot q18; every count "
            "and domain tally is unchanged.",
            [
                replace(f"{slot('m1', 18)}/pretest", False),
                replace(f"{slot('m1', 16)}/pretest", True),
            ]
            + [
                replace(f"{slot(m, p)}/pretest", flag)
                for m in ("m2-lower", "m2-upper")
                for p, flag in ((13, False), (18, True))
            ],
            [("SPR pretest", "sat-1/m1"), ("SPR pretest", "sat-1/m2-lower")],
        ),
        "paths-repeat-a-tuple": (
            "paths[3] (uu) repeats the modules of paths[0] (ll).",
            [replace("/paths/3/modules", FORM["paths"][0]["modules"])],
            [("path enumeration", "sat-1/paths"), ("path coverage", "sat-1/paths")],
        ),
        "module-id-swap": (
            "The ids r1 and m1 are swapped between the two stage-1 modules, so each module holds "
            "the other section's slots.",
            [replace(f"/modules/{mod('r1')}/id", "m1"), replace(f"/modules/{mod('m1')}/id", "r1")],
            [("module shape", "sat-1/r1"), ("module shape", "sat-1/m1")],
        ),
        "module-list-order": (
            "The first two module records are listed in the other order.",
            [
                {
                    "op": "replace",
                    "path": "/modules/0",
                    "from_form": "sat-1",
                    "from_path": "/modules/1",
                },
                {
                    "op": "replace",
                    "path": "/modules/1",
                    "from_form": "sat-1",
                    "from_path": "/modules/0",
                },
            ],
            [("module use", "sat-1/modules")],
        ),
    }
)

EVIDENCE_CASES: dict[str, tuple[str, list[dict[str, Any]], list[P]]] = {
    "evidence-stale-slot-hash": (
        "A slot row carries a hash of an older slot.",
        [replace("/rounds/0/slots/10/slot_hash", HEX)],
        [("evidence slots", "sat-1/evidence round 1/sat-1-r1-q11")],
    ),
    "evidence-blank-report": (
        "The round names no report.",
        [replace("/rounds/0/report", "")],
        [("schema", "sat-1/evidence rounds[0].report")],
    ),
    "evidence-stale-blueprint-hash": (
        "The round hashes another blueprint.",
        [replace("/rounds/0/blueprint_hash", HEX)],
        [("evidence hash", "sat-1/evidence round 1")],
    ),
    "evidence-missing-slot-row": (
        "A slot has no row.",
        [remove("/rounds/0/slots/146")],
        [("evidence slots", "sat-1/evidence round 1/sat-1-m2-upper-q22")],
    ),
    "evidence-path-drift": (
        "A path inventory lists the wrong presented count.",
        [replace("/rounds/0/paths/2/presented", 97)],
        [("evidence paths", "sat-1/evidence round 1/path ul")],
    ),
    "evidence-path-row-missing": (
        "The round lists three path inventories; uu has none.",
        [remove("/rounds/0/paths/3")],
        [("evidence paths", "sat-1/evidence round 1")],
    ),
    "evidence-path-renamed": (
        "The fourth path inventory is called zz, not uu.",
        [replace("/rounds/0/paths/3/id", "zz")],
        [("evidence paths", "sat-1/evidence round 1")],
    ),
    "evidence-solves-without-items": (
        "Solves are recorded for a form with no authored item.",
        [replace("/rounds/0/solve_count", 3)],
        [("evidence content", "sat-1/evidence round 1")],
    ),
    "evidence-wrong-revision": (
        "The round freezes another revision than the blueprint.",
        [replace("/rounds/0/revision", 2)],
        [("evidence rounds", "sat-1/evidence round 1")],
    ),
    "evidence-wrong-form": (
        "The file belongs to another form.",
        [replace("/form", "sat-2")],
        [("evidence rounds", "sat-1/evidence")],
    ),
    "evidence-closed-schema": (
        "A field the schema does not know.",
        [add("/rounds/0/waived", True)],
        [("schema", "sat-1/evidence rounds[0]")],
    ),
    "evidence-finding-unknown-item": (
        "A finding about an item that no slot reserves.",
        [
            add(
                "/rounds/0/findings/-",
                {
                    "id": "F-9",
                    "item": "sat-1-r1-q99",
                    "criterion": "plan",
                    "summary": "Names a reservation that does not exist.",
                    "status": "open",
                },
            )
        ],
        [("finding reference", "sat-1/evidence round 1/F-9")],
    ),
}

# Evidence over two revisions: round 1 of the earlier blueprint and round 2 of the current one, with
# one open finding F-1 in both. The unedited base is valid.
HISTORY_EVIDENCE_CASES: dict[str, tuple[str, list[dict[str, Any]], list[P]]] = {
    "evidence-dropped-open-finding": (
        "Round 2 no longer lists F-1, which round 1 left open.",
        [remove("/rounds/1/findings/0")],
        [("finding carry", "sat-1/evidence round 2/F-1")],
    ),
    "evidence-reopened-finding": (
        "F-1 is fixed in round 1 and open again in round 2.",
        [replace("/rounds/0/findings/0/status", "fixed")],
        [("finding carry", "sat-1/evidence round 2/F-1")],
    ),
    "evidence-finding-closed-on-another-item": (
        "F-1 is open against sat-1-r1-q01, then fixed against sat-1-r1-q02.",
        [
            replace("/rounds/1/findings/0/item", "sat-1-r1-q02"),
            replace("/rounds/1/findings/0/status", "fixed"),
        ],
        [("finding carry", "sat-1/evidence round 2/F-1")],
    ),
    "evidence-finding-carried-on-another-item": (
        "F-1 is open against sat-1-r1-q01, then carried against sat-1-r1-q02.",
        [replace("/rounds/1/findings/0/item", "sat-1-r1-q02")],
        [("finding carry", "sat-1/evidence round 2/F-1")],
    ),
    "evidence-finding-closed-on-another-criterion": (
        "F-1 is open under criterion plan, then fixed under criterion 3.",
        [
            replace("/rounds/1/findings/0/criterion", "3"),
            replace("/rounds/1/findings/0/status", "fixed"),
        ],
        [("finding carry", "sat-1/evidence round 2/F-1")],
    ),
    "evidence-history-foreign-slot-id": (
        "An earlier round lists a slot id of another form.",
        [replace("/rounds/0/slots/0/id", "sat-2-r1-q01")],
        [("evidence slots", "sat-1/evidence round 1/sat-2-r1-q01")],
    ),
    "evidence-history-empty-slots": (
        "An earlier round lists no slot.",
        [replace("/rounds/0/slots", [])],
        [("evidence slots", "sat-1/evidence round 1")],
    ),
    "evidence-history-empty-paths": (
        "An earlier round lists no path inventory.",
        [replace("/rounds/0/paths", [])],
        [("evidence paths", "sat-1/evidence round 1")],
    ),
    "evidence-history-path-foreign-item": (
        "An earlier round's path ll names an item of another form.",
        [replace("/rounds/0/paths/0/item_ids/0", "sat-2-r1-q01")],
        [("evidence paths", "sat-1/evidence round 1/path ll")],
    ),
    "evidence-history-claims-current-digest": (
        "An earlier round claims the digest of the current blueprint.",
        [replace("/rounds/0/blueprint_hash", LATER_BLUEPRINT_HASH)],
        [("evidence hash", "sat-1/evidence round 1")],
    ),
}
HISTORY_CHECKS_CASES: dict[str, tuple[str, list[dict[str, Any]], list[P]]] = {
    "checks-dropped-open-finding": (
        "Round 2 no longer lists F-1, which round 1 left open.",
        [remove("/rounds/1/findings/0")],
        [("finding carry", "sat-1/checks round 2/F-1")],
    ),
    "checks-finding-closed-on-another-item": (
        "F-1 is open against sat-1-r1-q01, then fixed against sat-1-r1-q02.",
        [
            replace("/rounds/1/findings/0/item", "sat-1-r1-q02"),
            replace("/rounds/1/findings/0/status", "fixed"),
        ],
        [("finding carry", "sat-1/checks round 2/F-1")],
    ),
    "checks-finding-closed-on-another-criterion": (
        "F-1 is open under criterion 1, then fixed under criterion 2.",
        [
            replace("/rounds/1/findings/0/criterion", "2"),
            replace("/rounds/1/findings/0/status", "fixed"),
        ],
        [("finding carry", "sat-1/checks round 2/F-1")],
    ),
    "checks-history-claims-current-digest": (
        "An earlier round names the digest of the current blueprint and carries an arbitrary "
        "slot hash.",
        [
            replace("/rounds/0/blueprint_hash", LATER_BLUEPRINT_HASH),
            replace("/rounds/0/covered_items/0/slot_hash", HEX),
        ],
        [("checks join", "sat-1/checks round 1")],
    ),
    "checks-history-stale-current-round": (
        "The current round carries the slot hash of the earlier revision.",
        [replace("/rounds/1/covered_items/0/slot_hash", EARLIER_SLOT_HASH)],
        [("checks join", "sat-1/checks round 2/sat-1-r1-q01")],
    ),
}

CHECKS_CASES: dict[str, tuple[str, list[dict[str, Any]], list[P]]] = {
    "checks-arbitrary-blueprint-hash": (
        "The round names a digest that is not the blueprint's.",
        [replace("/rounds/0/blueprint_hash", HEX)],
        [("checks join", "sat-1/checks round 1")],
    ),
    "checks-wrong-revision": (
        "The round is for another revision than the blueprint's.",
        [replace("/rounds/0/revision", 2)],
        [("checks join", "sat-1/checks round 1")],
    ),
    "checks-unknown-item": (
        "A covered row names an item the blueprint does not reserve.",
        [replace("/rounds/0/covered_items/0/id", "sat-1-r1-q99")],
        [("checks join", "sat-1/checks round 1/sat-1-r1-q99")],
    ),
    "checks-stale-slot-hash": (
        "A covered row carries a slot hash of an older slot.",
        [replace("/rounds/0/covered_items/0/slot_hash", HEX)],
        [("checks join", "sat-1/checks round 1/sat-1-r1-q01")],
    ),
    "checks-not-original": (
        "A provenance other than original.",
        [replace("/rounds/0/covered_items/0/provenance", "adapted")],
        [("schema", "sat-1/checks rounds[0].covered_items[0].provenance")],
    ),
}

SCREEN_CASES: dict[str, tuple[str, list[dict[str, Any]], list[P]]] = {
    "screen-status-decision": (
        "A fixed row that is still pending.",
        [
            replace("/rounds/0/adjudications/1/status", "fixed"),
            replace("/rounds/0/adjudications/1/decision", "pending"),
        ],
        [("screen integrity", "reviews/sat/batch/screen round 1/sat-d-0002")],
    ),
    "screen-stale-hash": (
        "A row cites a hash the inventory no longer has.",
        [replace("/rounds/0/adjudications/0/hashes/0", "d" * 64)],
        [("screen integrity", "reviews/sat/batch/screen round 1/sat-d-0001")],
    ),
    "screen-closing-without-predecessor": (
        "A closing row that supersedes nothing.",
        [replace("/rounds/0/adjudications/1/supersedes", None)],
        [("screen integrity", "reviews/sat/batch/screen round 1/sat-d-0002")],
    ),
    "screen-pair-count": (
        "The pair count does not follow from the inventory.",
        [replace("/rounds/0/pair_count", 4)],
        [("screen integrity", "reviews/sat/batch/screen round 1")],
    ),
    "screen-reused-id": (
        "A row id is used twice.",
        [replace("/rounds/0/adjudications/1/id", "sat-d-0001")],
        [("screen integrity", "reviews/sat/batch/screen round 1/sat-d-0001")],
    ),
}

_S = F.synthetic_screen()["rounds"][0]
_IDS = [row["id"] for row in _S["items"]]
_HASH = [row["hash"] for row in _S["items"]]
_ROW = "/rounds/0/adjudications"
_AT = "reviews/sat/batch/screen round 1"
SCREEN_CASES.update(
    {
        "screen-one-item-similarity": (
            "A prompt-similarity row names one item; the rule compares two.",
            [replace(f"{_ROW}/0/items", [_IDS[0]]), replace(f"{_ROW}/0/hashes", [_HASH[0]])],
            [("screen integrity", f"{_AT}/sat-d-0001")],
        ),
        "screen-repeated-item": (
            "A similarity row names the same item twice.",
            [
                replace(f"{_ROW}/0/items", [_IDS[0], _IDS[0]]),
                replace(f"{_ROW}/0/hashes", [_HASH[0], _HASH[0]]),
            ],
            [("screen integrity", f"{_AT}/sat-d-0001")],
        ),
        "screen-internal-clue-pair": (
            "An internal-clue row names two items; an internal clue is about one.",
            [replace(f"{_ROW}/0/rule", "internal-clue"), replace(f"{_ROW}/0/score_ppm", None)],
            [("screen integrity", f"{_AT}/sat-d-0001")],
        ),
        "screen-unrelated-predecessor": (
            "The closing row is about other items than the row it supersedes.",
            [
                replace(f"{_ROW}/1/items", [_IDS[1], _IDS[2]]),
                replace(f"{_ROW}/1/hashes", [_HASH[1], _HASH[2]]),
            ],
            [("screen integrity", f"{_AT}/sat-d-0002")],
        ),
        "screen-other-rule-predecessor": (
            "The closing row is about another rule than the row it supersedes.",
            [replace(f"{_ROW}/1/rule", "stimulus-similarity")],
            [("screen integrity", f"{_AT}/sat-d-0002")],
        ),
    }
)

BATCH_CASE = (
    "batch-duplicate-form",
    "Form sat-2 carries the modules of sat-1 under renamed ids.",
    {"base": "sat-2", "batch": ["sat-1"]},
    [{"op": "replace", "path": "/modules", "from_form": "sat-1"}],
    [("form distinct", "sat-1, sat-2")],
)
SWAPPED_BATCH_CASE = (
    "batch-swapped-modules",
    "Form sat-2 is sat-1 under renamed ids with its first two module records swapped, so a "
    "comparison that follows the list order sees a different form.",
    {"base": "sat-2", "batch": ["sat-1"]},
    [
        {"op": "replace", "path": "/modules", "from_form": "sat-1"},
        {"op": "replace", "path": "/modules/0", "from_form": "sat-1", "from_path": "/modules/1"},
        {"op": "replace", "path": "/modules/1", "from_form": "sat-1", "from_path": "/modules/0"},
    ],
    [("form distinct", "sat-1, sat-2"), ("module use", "sat-2/modules")],
)


def cases() -> list[dict[str, Any]]:
    out: list[dict[str, Any]] = []
    for target, history, table in (
        ("blueprint", False, BLUEPRINT_CASES),
        ("evidence", False, EVIDENCE_CASES),
        ("evidence", True, HISTORY_EVIDENCE_CASES),
        ("checks", False, CHECKS_CASES),
        ("checks", True, HISTORY_CHECKS_CASES),
        ("screen", False, SCREEN_CASES),
    ):
        for name, (description, edits, primary) in table.items():
            case = {
                "name": name,
                "base": "sat-1",
                "target": target,
                "description": description,
                "edits": edits,
                "primary": primary,
            }
            if history:
                case["history"] = True
            out.append(case)
    for name, description, extra, edits, primary in (BATCH_CASE, SWAPPED_BATCH_CASE):
        out.append(
            {
                "name": name,
                "base": extra["base"],
                "batch": extra["batch"],
                "target": "blueprint",
                "description": description,
                "edits": edits,
                "primary": primary,
            }
        )
    return out


def build(case: dict[str, Any]) -> tuple[dict[str, Any], list[Any]]:
    """The fixture record of a case and the diagnostics it produces."""
    fixture: dict[str, Any] = {"base": case["base"]}
    if case["target"] != "blueprint":
        fixture["target"] = case["target"]
    if "batch" in case:
        fixture["batch"] = case["batch"]
    if case.get("history"):
        fixture["history"] = True
    fixture["description"] = case["description"]
    fixture["edits"] = case["edits"]
    fixture["expect"] = []
    violations = F.run_fixture({**fixture, "expect": []})
    expect = [{"rule": rule, "where": where} for rule, where in case["primary"]]
    named = {rule for rule, _ in case["primary"]}
    for rule in dict.fromkeys(v.rule for v in violations):
        if rule not in named:
            first = next(v for v in violations if v.rule == rule)
            expect.append({"rule": rule, "where": first.where})
    listed = {(entry["rule"], entry["where"]) for entry in expect}
    for v in violations:  # every path a diagnostic names, not only the first
        if "/path " in v.where and (v.rule, v.where) not in listed:
            expect.append({"rule": v.rule, "where": v.where})
            listed.add((v.rule, v.where))
    fixture["expect"] = expect
    return fixture, violations


def render(fixture: dict[str, Any]) -> str:
    lines = [f"base: {fixture['base']}"]
    if "target" in fixture:
        lines.append(f"target: {fixture['target']}")
    if "batch" in fixture:
        lines.append(f"batch: {B._flow(fixture['batch'])}")
    if fixture.get("history"):
        lines.append("history: true")
    lines.append(f"description: {B._scalar(fixture['description'])}")
    lines.append("edits:")
    lines += [f"  - {B._flow(edit)}" for edit in fixture["edits"]]
    lines.append("expect:")
    lines += [f"  - {B._flow(entry)}" for entry in fixture["expect"]]
    return "\n".join(lines) + "\n"


def main(argv: list[str]) -> int:
    mode = argv[0] if argv else "--show"
    wanted = set(OUT.glob("*.yaml")) if OUT.exists() else set()
    written = set()
    for case in cases():
        fixture, violations = build(case)
        text = render(fixture)
        path = OUT / f"{case['name']}.yaml"
        written.add(path)
        if mode == "--show":
            print(f"== {case['name']}")
            for entry in fixture["expect"]:
                print(f"   expect {entry['rule']} @ {entry['where']}")
            for v in violations:
                print(f"   - {v}")
        elif mode == "--write":
            OUT.mkdir(parents=True, exist_ok=True)
            path.write_text(text, encoding="utf-8")
        elif mode == "--check":
            if not path.exists() or path.read_text(encoding="utf-8") != text:
                print(f"{path}: out of date", file=sys.stderr)
                return 1
    if mode == "--write":
        for stale in wanted - written:
            stale.unlink()
    if mode == "--check" and wanted - written:
        print(
            f"unexpected fixture file(s): {sorted(p.name for p in wanted - written)}",
            file=sys.stderr,
        )
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
