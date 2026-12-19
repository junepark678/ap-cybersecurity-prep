"""Batch-specific checks beyond the reusable blueprint and registry gates."""

import re
import shutil
from collections import Counter, defaultdict
from pathlib import Path

import pytest
from apcy import blueprint_constants as K
from apcy.blueprint import BLUEPRINT_DIR, FRAMEWORK_DIR, mapping_signature, read_index
from apcy.calibration import concept_matches, normalize
from apcy.content_lint import check_registry
from apcy.yamlio import load_yaml
from blueprint_tables import FORMS, report

CALIBRATION = load_yaml(Path("specs/calibration.yaml"))
SAMPLES = {record["id"]: record for record in CALIBRATION["sample_mcq"]}
MATRIX = load_yaml(BLUEPRINT_DIR / "frq-matrix.yaml")["exams"]
POOLS = load_yaml(Path("registry/scenarios.yaml"))["namespaces"]
STANDALONE_TOPICS = (
    "1.1 1.2 1.3 1.4 1.5",
    "2.1",
    "2.2 2.3 2.4",
    "3.1 3.2 3.3",
    "3.4 3.5",
    "4.1 4.2",
    "4.3 4.4",
    "5.1 5.2 5.3",
    "5.4 5.5 5.6",
)


def slot_at(form: int, number: int) -> dict:
    return next(s for s in FORMS[f"exam-{form}"]["slots"] if s["number"] == number)


@pytest.mark.parametrize(
    ("sample", "concept"),
    [
        ("Q04", "host-priority-outcome"),
        ("Q04", "firewall-rule-priority"),
        ("Q08", "deadline-pressure"),
        ("Q11", "path-escape"),
        ("Q11", "directory-traversal-from-web-log"),
        ("Q18", "request-SQLi-evidence"),
    ],
)
def test_avoid_list_recognizes_reworded_concepts(sample: str, concept: str) -> None:
    avoided = next(row for row in CALIBRATION["avoid"]["mcq"] if row["id"] == sample)
    assert concept_matches(avoided, concept)
    assert not concept_matches(avoided, "unrelated-decision")


def test_avoid_list_has_no_mcq_collisions() -> None:
    # The calibration uses prose directions and its own exhibit names. Reject a superset
    # of the forbidden tuples: same shape with either the sample LO or the named concept,
    # even if the writer changed the exhibit or reversed the reasoning.
    for avoided in CALIBRATION["avoid"]["mcq"]:
        sample = SAMPLES[avoided["id"]]
        assert sample["shape"] == avoided["shape"]
        for exam, form in FORMS.items():
            for slot in form["slots"]:
                fp = slot["fingerprint"]
                if fp["task_shape"] == avoided["shape"]:
                    where = (exam, slot["number"], avoided["id"])
                    assert slot["lo"] != sample["lo"], where
                    assert not concept_matches(avoided, fp["concept"]), where


def test_local_firewall_configuration_avoids_precedence_traces() -> None:
    # Q04 also applies to a local ACL, even under a new concept label.
    avoided = next(row for row in CALIBRATION["avoid"]["mcq"] if row["id"] == "Q04")
    assert not concept_matches(avoided, "alert-priority")
    for exam, form in FORMS.items():
        for slot in form["slots"]:
            if {"3.4.D.3", "4.3.D.2"}.intersection(slot["ek"]):
                assert slot["fingerprint"]["task_shape"] != "trace", (exam, slot["number"])
    local = slot_at(3, 39)
    assert local["skill"] == "2.D"
    assert local["fingerprint"]["task_shape"] == "document"
    assert local["fingerprint"]["concept"] == "local-acl-placement-for-internal-traffic"


def test_section_i_retains_knowledge_coverage() -> None:
    covered = {ek for form in FORMS.values() for slot in form["slots"] for ek in slot["ek"]}
    assert len(covered) >= 298
    assert "5.6.A.3" in covered
    recognition = slot_at(3, 38)
    assert recognition["ek"] == ["5.6.D.2"]
    assert recognition["skill"] == "3.A"
    assert recognition["fingerprint"]["task_shape"] == "locate"


def shared_slots(statements: set[str]) -> dict[str, list[int]]:
    # Count decisions, including set members. One decision may need more than one EK.
    shared = {}
    for exam, form in FORMS.items():
        numbers = sorted(s["number"] for s in form["slots"] if statements.intersection(s["ek"]))
        if len(numbers) > 1:
            shared[exam] = numbers
    return shared


@pytest.mark.parametrize(
    "statements",
    [
        pytest.param({"4.4.B.1", "4.4.C.1"}, id="endpoint-resources"),
        pytest.param({"3.5.C.1", "3.5.D.1"}, id="network-speed"),
        pytest.param({"3.5.C.3", "4.4.B.3", "5.6.B.2"}, id="critical-assets"),
        pytest.param({"5.6.A.3", "5.6.D.1", "5.6.D.3"}, id="baseline-comparison"),
        pytest.param({"3.3.A.2", "3.3.B.2"}, id="subnet-isolation"),
        pytest.param({"3.5.C.4", "3.5.D.4"}, id="novel-attack-misses"),
        pytest.param({"4.4.B.2", "5.6.B.1"}, id="central-service-cost"),
        pytest.param({"4.4.D.4", "4.2.B.5"}, id="default-logins"),
        pytest.param({"4.2.B.3", "4.2.B.5"}, id="stolen-credential-reuse"),
        pytest.param({"4.2.B.2", "4.4.D.5"}, id="offline-attempts"),
        pytest.param({"3.5.D.3", "4.4.C.3"}, id="false-alarms"),
    ],
)
def test_mirrored_statements_share_at_most_one_slot_per_form(statements: set[str]) -> None:
    assert shared_slots(statements) == {}


@pytest.mark.parametrize(
    ("statements", "reserved"),
    [
        ({"4.2.B.2", "4.2.D.5"}, {"exam-1": [8, 28]}),
        ({"3.4.B.2", "3.4.D.3"}, {"exam-2": [1, 54]}),
        ({"5.1.B.2", "5.5.B.2"}, {"exam-3": [43, 44], "exam-5": [19, 57]}),
        ({"4.2.D.3", "4.3.A.2"}, {"exam-4": [21, 55]}),
        ({"1.3.A.2", "2.1.B.5"}, {"exam-5": [10, 34]}),
    ],
)
def test_only_reserved_pairs_share_related_facts(
    statements: set[str], reserved: dict[str, list[int]]
) -> None:
    # The README separates these decisions. A third slot or a new pair needs its own review.
    assert shared_slots(statements) == reserved


def test_same_form_decisions_use_distinct_facets_of_broad_statements() -> None:
    # These EKs also cover detector speed and evasion, assessed elsewhere on each form.
    assert slot_at(3, 1)["fingerprint"]["concept"] == "resource-contention"
    assert slot_at(4, 22)["fingerprint"]["concept"] == "low-false-alarm-profile"


def test_mcq_key_bases_leave_frq_decisions_open() -> None:
    covered = {exam: {ek for s in form["slots"] for ek in s["ek"]} for exam, form in FORMS.items()}
    for exam, plan in MATRIX.items():
        assert plan["password_ek"] not in covered[exam], exam
    # Other criteria have LOs and concepts but no explicit EK in the matrix.
    for exam, concept, ek in (
        ("exam-1", "second-factor-and-throttling", "4.2.C.6"),
        ("exam-1", "queue-integrity-monitor", "5.6.B.2"),
        ("exam-4", "absence-of-login-attempts", "4.4.D.5"),
        ("exam-4", "salt-and-length-controls", "4.2.A.6"),
        ("exam-4", "salt-and-length-controls", "4.2.D.2"),
        ("exam-5", "sql-injection", "5.6.E.1"),
        ("exam-5", "exposed-account-reset-policy", "4.4.D.1"),
    ):
        assert any(p["fingerprint"]["concept"] == concept for p in MATRIX[exam]["parts"])
        assert ek not in covered[exam], (exam, concept)


def test_exam_three_reserves_reversed_direction_for_section_two() -> None:
    slot = slot_at(3, 15)
    assert slot["ek"] == ["3.4.B.3"]
    assert slot["fingerprint"]["concept"] == "source-address-and-action-match"
    parts = MATRIX["exam-3"]["parts"]
    diagnosis = next(p for p in parts if (p["part"], p["sub"]) == ("E", "i"))
    assert diagnosis["fingerprint"]["concept"] == "reversed-filter-direction"


def test_distinctions_that_ek_checks_alone_cannot_protect() -> None:
    # Some statements cover both sides of a distinction. Keep the decisions from #162.
    for exam, number, concept in (
        (1, 24, "partial-zone-loss-short-of-jamming-pattern"),
        (1, 59, "distributed-source-spray-scope"),
        (1, 54, "removal-deletes-confirmed-malicious-file"),
        (2, 25, "successful-login-outside-stated-hours"),
        (3, 51, "deceptive-network-name"),
        (4, 53, "suspicious-origin-predating-reported-exposure"),
        (4, 54, "deprecated-digest-collision-weakness"),
    ):
        assert slot_at(exam, number)["fingerprint"]["concept"] == concept, (exam, number)
    a_ii = MATRIX["exam-4"]["parts"][1]["fingerprint"]
    assert a_ii["concept"] == "persistent-impersonation-signal-across-scans"
    assert a_ii["evidence_kind"] == "event-sequence"


@pytest.mark.parametrize(
    ("exam", "number", "concept", "evidence", "statements"),
    [
        # Decisions shared with Section II, including the two distinct authentication tasks.
        (1, 8, "lockout-threshold", "table-row", {"4.2.D.5"}),
        (1, 28, "service-lockout-limits", "scenario-fact", {"4.2.B.2"}),
        (
            1,
            37,
            "pre-access-identity-checks-under-recall-and-copying-constraints",
            "scenario-fact",
            {"4.2.C.1", "4.2.C.2", "4.2.C.3"},
        ),
        (
            2,
            30,
            "possession-and-biometric-pair",
            "scenario-fact",
            {"4.2.C.3", "4.2.C.4", "4.2.C.6"},
        ),
        (2, 44, "reuse-across-accounts", "log-line", {"4.2.B.3"}),
        (3, 6, "managed-installation-request", "message-body", {"4.3.A.3"}),
        (3, 22, "known-malware-containment", "scenario-fact", {"4.3.B.1", "4.3.B.2"}),
        (4, 21, "predictable-replacements-under-mandatory-expiry", "config-setting", {"4.2.D.3"}),
        (4, 55, "password-policy-revision", "policy-clause", {"4.3.A.2"}),
        (5, 44, "retrospective-review-limit", "command-output", {"5.6.C.2"}),
        (5, 57, "boundary-validation-change", "config-setting", {"5.5.B.2"}),
        # Related decisions within one form.
        (2, 1, "explicit-final-denial", "table-row", {"3.4.D.3"}),
        (2, 54, "protocol-mismatched-outbound-deny", "config-setting", {"3.4.B.2"}),
        (3, 43, "unsafe-character-filtering", "message-body", {"5.5.B.1", "5.5.B.2"}),
        (3, 44, "unchecked-input-boundary", "policy-clause", {"5.1.B.2"}),
        (5, 10, "organized-financial-motive", "scenario-fact", {"2.1.B.5"}),
        (5, 34, "adversary-motivation", "scenario-fact", {"1.3.A.2"}),
        (5, 19, "input-trust-assumption", "message-body", {"5.1.B.1", "5.1.B.2"}),
        # Related decisions across forms in README order.
        (1, 30, "atypical-login-cluster", "log-line", {"1.2.A.2"}),
        (2, 23, "guessing-warning-pattern", "event-sequence", {"1.2.A.1", "1.2.A.2"}),
        (1, 39, "proposed-access-restriction", "config-setting", {"1.5.A.1"}),
        (2, 31, "unreviewed-detection-rule", "message-body", {"1.5.A.3"}),
        (5, 18, "code-review-accountability", "message-body", {"1.5.A.2"}),
        (3, 18, "corrective-versus-detective", "scenario-fact", {"2.1.F.3"}),
        (4, 35, "control-type-and-function", "config-setting", {"2.1.F.2", "2.1.F.3"}),
        (1, 40, "open-records-room-rating", "message-body", {"2.2.C.1", "2.2.C.2"}),
        (4, 51, "uncontrolled-entry-rating", "scenario-fact", {"2.2.C.2"}),
        (3, 55, "secondary-access-foothold", "diagram-element", {"2.2.C.1", "2.2.C.3"}),
        (5, 47, "indirect-physical-risk", "table-row", {"2.2.C.3"}),
        (4, 36, "guard-coverage-plan", "table-row", {"2.4.B.4"}),
        (
            5,
            16,
            "stationary-guard-at-vestibule-chokepoint",
            "diagram-element",
            {"2.4.B.3", "2.4.B.4"},
        ),
        (2, 6, "motion-alert-corroboration", "alert-detail", {"2.4.C.2"}),
        (5, 8, "closed-zone-breaker-tampering", "log-line", {"2.4.C.2"}),
        (1, 19, "screened-subnet-role", "diagram-element", {"3.3.A.1"}),
        (
            3,
            13,
            "screened-zone-between-public-and-private-networks",
            "diagram-element",
            {"3.3.A.1"},
        ),
        (4, 4, "public-zone-versus-internal-segment", "scenario-fact", {"3.3.A.1", "3.3.A.2"}),
        (5, 3, "largest-subnet-sets-breach-reach", "diagram-element", {"3.3.A.2"}),
        (2, 60, "all-internet-boundaries", "scenario-fact", {"3.4.C.3"}),
        (5, 12, "uncovered-egress-path", "diagram-element", {"3.4.C.3"}),
        (1, 34, "server-port-inbound-exception", "config-setting", {"3.4.D.1", "3.4.D.2"}),
        (4, 38, "required-source-boundary", "config-setting", {"3.4.D.1", "3.4.D.2"}),
        (2, 11, "inline-automatic-blocking", "scenario-fact", {"3.5.A.3"}),
        (3, 40, "passive-sensor-cannot-stop-attempts", "log-line", {"3.5.A.2"}),
        (5, 46, "sensor-and-blocker-events", "log-line", {"3.5.A.2", "3.5.A.3"}),
        (1, 26, "model-cutoff-misses", "alert-detail", {"3.5.B.3", "3.5.B.4"}),
        (4, 52, "lowered-alarm-threshold", "alert-detail", {"3.5.B.4"}),
        (3, 23, "maliciousness-probability", "alert-detail", {"3.5.B.2", "3.5.B.3"}),
        (5, 58, "model-score-interpretation", "log-line", {"3.5.B.3"}),
        (1, 45, "clean-traffic-baseline", "table-row", {"3.5.C.2"}),
        (5, 28, "baseline-suitability", "log-line", {"3.5.C.2"}),
        (2, 9, "persistent-script-effect", "log-line", {"5.1.B.5", "5.1.B.6"}),
        (4, 17, "repeated-viewer-exposure", "event-sequence", {"5.1.B.6"}),
        (1, 9, "sensitive-record-loss", "scenario-fact", {"5.1.C.1", "5.1.C.2"}),
        (5, 52, "regulated-file-loss", "scenario-fact", {"5.1.C.2"}),
        (1, 36, "public-encryption-role", "scenario-fact", {"5.4.A.2", "5.4.A.4"}),
        (5, 7, "recipient-key-requirement", "scenario-fact", {"5.4.A.1", "5.4.A.2"}),
        (1, 56, "data-entry-checks", "scenario-fact", {"5.5.B.2"}),
        (4, 41, "rejected-untrusted-data", "scenario-fact", {"5.5.B.2"}),
        (2, 45, "why-decoy-access-is-unusual", "scenario-fact", {"5.6.A.2"}),
        (5, 59, "which-file-event-triggers-decoy-alert", "scenario-fact", {"5.6.A.2"}),
        (2, 58, "live-and-late-alerts", "log-line", {"5.6.C.1", "5.6.C.2"}),
        (4, 5, "decoy-notification-timing", "log-line", {"5.6.C.1"}),
        (3, 45, "immediate-review-benefit", "message-body", {"5.6.C.2"}),
        (1, 53, "unchanged-copy-blind-spot", "alert-detail", {"5.6.C.3"}),
        (1, 60, "baseline-digest-mismatch", "command-output", {"5.6.D.1", "5.6.D.3"}),
        (2, 46, "modified-release-file", "table-row", {"5.6.D.3"}),
        (3, 37, "digest-inventory-signal", "log-line", {"5.6.A.3"}),
        (1, 4, "excessive-request-length", "log-line", {"5.6.E.3"}),
        (5, 29, "oversized-cookie-report-claim", "alert-detail", {"5.6.E.3"}),
    ],
)
def test_reserved_mcq_decisions(
    exam: int, number: int, concept: str, evidence: str, statements: set[str]
) -> None:
    slot = slot_at(exam, number)
    assert slot["fingerprint"]["concept"] == concept
    assert slot["fingerprint"]["evidence_kind"] == evidence
    assert set(slot["ek"]) == statements


@pytest.mark.parametrize(
    ("exam", "criterion", "concept", "sources"),
    [
        (1, "B(i)", "temporary-lockout-purpose", ["S2"]),
        (1, "B(ii)", "second-factor-and-throttling", ["S1", "S2"]),
        (1, "C(iii)", "remove-other-write", ["S2", "S5"]),
        (2, "C(i)", "credential-stuffing", ["S4", "S5"]),
        (2, "C(iii)", "independent-proof-of-possession", ["S4", "S5"]),
        (3, "A(i)", "installation-approval-boundary", ["S1"]),
        (3, "A(ii)", "unapproved-plugin-impact", ["S1", "S3"]),
        (3, "C(iii)", "approval-plus-scanning", ["S1", "S3"]),
        (3, "D(ii)", "grant-owner-execute", ["S1", "S2"]),
        (4, "B(iii)", "salt-and-length-controls", ["S4"]),
        (5, "A(iii)", "live-query-event-review", ["S2"]),
        (5, "A(iv)", "input-check-and-restricted-role", ["S1", "S2"]),
        (5, "D(ii)", "add-group-write", ["S1", "S4"]),
    ],
)
def test_reserved_frq_decisions(
    exam: int, criterion: str, concept: str, sources: list[str]
) -> None:
    parts = {f"{p['part']}({p['sub']})": p for p in MATRIX[f"exam-{exam}"]["parts"]}
    assert parts[criterion]["fingerprint"]["concept"] == concept
    assert parts[criterion]["source_refs"] == sources


def test_named_only_slots_stay_at_recognition() -> None:
    named = {
        ek["id"]
        for path in FRAMEWORK_DIR.glob("unit-*.yaml")
        for topic in load_yaml(path)["topics"]
        for lo in topic["learning_objectives"]
        for ek in lo["essential_knowledge"]
        if ek["depth"] == "named-only"
    }
    assert "3.3.A.3" in named
    for exam, form in FORMS.items():
        for slot in form["slots"]:
            if named.intersection(slot["ek"]):
                fp = slot["fingerprint"]
                assert fp["task_shape"] in {"choose", "classify", "locate"}, (exam, slot["number"])
                assert fp["direction"] in {"forward", "inverse"}, (exam, slot["number"])


def test_cluster_ownership_and_shared_evidence() -> None:
    assignments = {
        topic: cluster
        for cluster, topics in zip(K.CLUSTERS_STANDALONE, STANDALONE_TOPICS, strict=True)
        for topic in topics.split()
    }
    owners = Counter()
    for exam, form in FORMS.items():
        categories = defaultdict(set)
        exhibits = set()
        for slot in form["slots"]:
            expected = assignments[slot["topic"]]
            if sid := slot["set_id"]:
                categories[sid].add(slot["skill"][0])
                kind = slot["stimulus_type"]
                exhibits.add(kind)
                if kind == "message-document":
                    expected = "A3.10"
                else:
                    assert kind in {"config-table", "log", "command-output"}
                    expected = "A3.11"
            assert slot["cluster"] == expected, (exam, slot["number"])
            owners[expected] += 1
        assert {"log", "config-table", "message-document"} <= exhibits
        for sid, skills in categories.items():
            assert len(skills) >= 2, sid
    assert set(owners) == {*K.CLUSTERS_STANDALONE, *K.CLUSTERS_IN_SETS}
    assert max(owners.values()) <= K.CLUSTER_SLOT_CAP


def test_demand_and_calibration_links() -> None:
    for exam, form in FORMS.items():
        text = (BLUEPRINT_DIR / f"{exam}.yaml").read_text(encoding="utf-8")
        demand = dict(re.findall(r"^  - number: (\d+)  # (\w+)$", text, re.M))
        assert Counter(demand.values()) == {"recognition": 20, "application": 20, "judgment": 20}
        for slot in form["slots"]:
            if slot["ai_support"] != "none":
                assert slot["stimulus_type"] != K.STEM_ONLY
            anchor = slot["calibration_anchor"]
            assert anchor == "none" or anchor in {
                f"formats.{name}" for name in CALIBRATION["formats"]
            }
        assert sum(s["fingerprint"]["direction"] == "inverse" for s in form["slots"]) >= 3


def test_frq_matrix_matches_each_form_and_uses_every_source() -> None:
    assert MATRIX.keys() == FORMS.keys()
    index = read_index(FRAMEWORK_DIR)
    for exam, plan in MATRIX.items():
        assert plan["host"] in POOLS[exam]["hostnames"]
        assert plan["row_numbered"] is True
        assert FORMS[exam]["frq"] == {
            "device": plan["device"],
            "points_split": plan["points_split"],
            "sources": [{"kind": s["kind"]} for s in plan["sources"]],
            "parts": plan["parts"],
        }
        parts = plan["parts"]
        sources = plan["sources"]
        assert [s["id"] for s in sources] == [f"S{i + 1}" for i in range(len(sources))]
        assert len({s["role"] for s in sources}) == len(sources)
        assert {ref for p in parts for ref in p["source_refs"]} == {s["id"] for s in sources}
        assert {p["verb"] for p in parts} == set(K.FRQ_VERBS)
        # One subpart per binary criterion. The generic gate checks only the split totals.
        assert [(p["part"], p["sub"]) for p in parts] == [
            (letter, sub)
            for letter, count in zip(K.FRQ_PARTS, plan["points_split"], strict=True)
            for sub in ("i", "ii", "iii", "iv")[:count]
        ]
        by_concept = {p["fingerprint"]["concept"]: p for p in parts}
        attack = by_concept[plan["password_attack"]]
        assert index.ek_lo[plan["password_ek"]] in attack["lo"]
        assert attack["skill"] == by_concept[plan["second_attack"]]["skill"] == "3.D"
        assert "4.3.D" in by_concept[plan["firewall_failure"]]["lo"]
        command = by_concept[plan["permission_task"]]
        assert command["verb"] == "Write" and command["skill"] == "2.D"
        assert "5.2.D" in command["lo"]


def test_frq_diversity_and_avoid_pairing() -> None:
    avoided = CALIBRATION["avoid"]["frq"]
    for field in (
        "device",
        "password_attack",
        "password_ek",
        "second_attack",
        "firewall_failure",
        "permission_task",
    ):
        assert len({plan[field] for plan in MATRIX.values()}) == K.EXAMS, field
    assert len({mapping_signature(plan) for plan in MATRIX.values()}) == K.EXAMS
    # Exclude the entire device role and second attack, even separately.
    for plan in MATRIX.values():
        assert not plan["device"].endswith(normalize(avoided["device"]).removeprefix("linux-"))
        assert normalize(avoided["attacks"][1]) not in plan["second_attack"]


def test_registry_in_isolation(tmp_path: Path) -> None:
    shutil.copytree("registry", tmp_path / "registry")
    assert check_registry(tmp_path) == 0
    for name in (*FORMS, "study"):
        assert all(POOLS[name].values()), name
    for category, value in {
        "organizations": "Pinecross Library",
        "people": "Mira Vale",
        "usernames": "mvale",
        "hostnames": "desk-01",
        "domains": "pinecross.test",
        "address_blocks": "10.42.0.0/16",
    }.items():
        assert value in POOLS["study"][category]


def test_count_and_fingerprint_tables_are_current() -> None:
    actual = (BLUEPRINT_DIR / "README.md").read_text(encoding="utf-8")
    assert actual.endswith(report()), "Run uv run python tests/blueprint_tables.py"


def test_planned_fingerprints_clear_the_duplicate_gate_across_both_sections() -> None:
    from apcy.dupes.bank import Unit
    from apcy.dupes.checks import compare

    units = []
    for exam, form in FORMS.items():
        for record in form["slots"] + form["frq"]["parts"]:
            item = "number" in record
            label = f"q{record['number']:02}" if item else f"{record['part']}-{record['sub']}"
            units.append(
                Unit(
                    id=f"{exam}-{label}",
                    kind="item" if item else "frq-part",
                    exam=exam,
                    bank="exam",
                    path=f"{exam}.yaml",
                    lo=(record["lo"],) if item else tuple(record["lo"]),
                    fingerprint=record["fingerprint"],
                    group=None,
                    context=[],
                    body=[],
                    options=[],
                    options_light=[],
                )
            )
    assert len(units) == 370
    assert not [pair for pair in compare(units) if pair.fingerprint_equal]
