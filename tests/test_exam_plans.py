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
        pytest.param({"3.5.D.3", "4.4.C.3"}, id="false-alarms"),
    ],
)
def test_mirrored_statements_share_at_most_one_slot_per_form(statements: set[str]) -> None:
    # Count decisions, including set members. One decision may need more than one EK.
    for exam, form in FORMS.items():
        numbers = [s["number"] for s in form["slots"] if statements.intersection(s["ek"])]
        assert len(numbers) <= 1, (exam, numbers)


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
        ("exam-1", "queue-integrity-monitor", "5.6.B.2"),
        ("exam-4", "absence-of-login-attempts", "4.4.D.5"),
        ("exam-4", "salt-and-length-controls", "4.2.A.6"),
        ("exam-5", "exposed-account-reset-policy", "4.4.D.1"),
    ):
        assert any(p["fingerprint"]["concept"] == concept for p in MATRIX[exam]["parts"])
        assert ek not in covered[exam], (exam, concept)


def test_distinctions_that_ek_checks_alone_cannot_protect() -> None:
    # Some statements cover both sides of a distinction. Keep the decisions from #162.
    for exam, number, concept in (
        (1, 24, "geographic-limits-of-radio-interference-evidence"),
        (1, 59, "account-group-scope-of-rapid-attempt-alert"),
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
