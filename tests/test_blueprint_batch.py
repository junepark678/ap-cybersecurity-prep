"""The A2.2 batch (#23): the five exam blueprints, the Section II matrix and the study names.

`apcy blueprint check` enforces the A0.6 rules. These tests add what A2.2 owns: no slot repeats a
calibration avoid-list pairing, the FRQ matrix matches the blueprints and varies across exams, the
clusters are complete and capped, the study namespace holds the reserved names, and the README's
skill splits agree with the blueprints.
"""

from __future__ import annotations

import re
from collections import Counter
from pathlib import Path
from typing import Any

import pytest
from apcy.blueprint import default_index_path, load_blueprint, run_check, skill_split
from apcy.yamlio import load_yaml

BLUEPRINTS = Path("blueprints")
EXAMS = [f"exam-{n}" for n in range(1, 6)]
CLUSTER_CAP = 45
STANDALONE_CLUSTERS = {f"A3.{n}" for n in range(1, 10)}
SET_CLUSTERS = {"A3.10", "A3.11"}
MATRIX_CATEGORIES = {
    "password_attack": "variant",
    "second_attack": "variant",
    "firewall_failure": "mode",
    "permission_task": "task",
}

# Concept words that count as the same concept as an MCQ avoid-list entry, beyond the entry's own
# concept in kebab case. A slot collides when it has the entry's task shape and its concept contains
# one of these words (at a word boundary).
AVOID_ALIASES: dict[str, list[str]] = {
    "Q01": ["exposure"],
    "Q02": ["file-mode", "octal", "symbolic", "chmod"],
    "Q03": ["rule-based"],
    "Q04": ["acl-precedence", "precedence", "rule-order", "first-match"],
    "Q05": ["collision"],
    "Q06": ["biometric"],
    "Q08": ["urgency", "urgent"],
    "Q09": ["consensus"],
    "Q10": ["impersonat"],
    "Q11": ["traversal", "dot-dot"],
    "Q12": ["login-record"],
    "Q13": ["signature"],
    "Q14": ["arp"],
    "Q16": ["risk-tier", "physical-risk"],
    "Q17": ["low-skill", "unskilled", "script-kiddie"],
    "Q18": ["sql-injection", "sqli"],
    "Q19": ["input-validation"],
    "Q20": ["sql-injection", "sqli"],
    "Q21": ["location"],
    "Q22": ["nids"],
}

STUDY_RESERVED = {
    "people": "Mira Vale",
    "organizations": "Pinecross Library",
    "usernames": "mvale",
    "hostnames": "desk-01",
    "domains": "pinecross.test",
    "address_blocks": "10.42.0.0/16",
}


def kebab(text: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")


def contains_word(concept: str, word: str) -> bool:
    """True when `word` starts at a hyphen boundary of `concept`."""
    return f"-{word}" in f"-{concept}"


@pytest.fixture(scope="module")
def batch() -> dict[str, dict[str, Any]]:
    exams = {}
    for exam in EXAMS:
        data, errors = load_blueprint(BLUEPRINTS / f"{exam}.yaml")
        assert errors == []
        assert data is not None
        exams[exam] = data
    return exams


@pytest.fixture(scope="module")
def matrix() -> dict[str, Any]:
    data = load_yaml(BLUEPRINTS / "frq-matrix.yaml")
    assert isinstance(data, dict)
    return data


@pytest.fixture(scope="module")
def avoid() -> dict[str, Any]:
    data = load_yaml(Path("specs/calibration.yaml"))
    assert isinstance(data, dict)
    return data["avoid"]


def test_batch_passes_blueprint_check() -> None:
    problems, _notices, count = run_check(
        [BLUEPRINTS], default_index_path(), BLUEPRINTS / "vocab.yaml", 5
    )
    assert problems == []
    assert count == 5


def test_every_avoid_entry_has_aliases(avoid: dict[str, Any]) -> None:
    assert {entry["id"] for entry in avoid["mcq"]} == set(AVOID_ALIASES)


def test_no_slot_matches_an_avoid_entry(
    batch: dict[str, dict[str, Any]], avoid: dict[str, Any]
) -> None:
    hits = []
    for entry in avoid["mcq"]:
        words = [kebab(entry["concept"]), *AVOID_ALIASES[entry["id"]]]
        for exam, data in batch.items():
            for slot in data["slots"]:
                fingerprint = slot["fingerprint"]
                if fingerprint["task_shape"] != entry["shape"]:
                    continue
                if any(contains_word(fingerprint["concept"], word) for word in words):
                    hits.append(f"{exam} q{slot['number']} ~ {entry['id']}")
    assert hits == []


def test_avoid_matcher_catches_a_seeded_collision(avoid: dict[str, Any]) -> None:
    entry = next(e for e in avoid["mcq"] if e["id"] == "Q11")
    words = [kebab(entry["concept"]), *AVOID_ALIASES["Q11"]]
    assert any(contains_word("directory-traversal-from-web-log", word) for word in words)
    assert not any(contains_word("ai-labeling-at-log-volume", word) for word in words)


def test_matrix_repeats_the_blueprint_frq(
    batch: dict[str, dict[str, Any]], matrix: dict[str, Any]
) -> None:
    assert set(matrix["exams"]) == set(EXAMS)
    for exam, data in batch.items():
        row = matrix["exams"][exam]
        frq = data["frq"]
        assert row["device"] == frq["device"]
        assert row["points_split"] == frq["points_split"]
        assert row["sources"] == frq["sources"]
        assert row["parts"] == frq["parts"]


def part_label(part: dict[str, Any]) -> str:
    return f"{part['part']}({part['sub']})"


def test_matrix_names_real_parts(matrix: dict[str, Any]) -> None:
    for exam, row in matrix["exams"].items():
        parts = {part_label(part): part for part in row["parts"]}
        for category in MATRIX_CATEGORIES:
            named = row[category]
            assert named["part"] in parts, f"{exam} {category}"
            assert parts[named["part"]]["fingerprint"]["concept"] == named["concept"]


def test_matrix_source_mapping_matches_parts(matrix: dict[str, Any]) -> None:
    for exam, row in matrix["exams"].items():
        mapping: dict[str, set[str]] = {}
        for part in row["parts"]:
            kinds = {row["sources"][int(ref[1:]) - 1]["kind"] for ref in part["source_refs"]}
            mapping.setdefault(part["part"], set()).update(kinds)
        assert {k: sorted(v) for k, v in mapping.items()} == row["source_mapping"], exam


def test_matrix_varies_across_exams(matrix: dict[str, Any]) -> None:
    rows = matrix["exams"]
    devices = [row["device"] for row in rows.values()]
    assert len(set(devices)) == len(devices)
    for category, field in MATRIX_CATEGORIES.items():
        values = [row[category][field] for row in rows.values()]
        assert len(set(values)) == len(values), category
    splits = [tuple(row["points_split"]) for row in rows.values()]
    assert splits[:3] == [(2, 2, 3, 3, 4)] * 3
    assert len({splits[0], splits[3], splits[4]}) == 3


def test_no_exam_equals_the_avoid_pairing(matrix: dict[str, Any], avoid: dict[str, Any]) -> None:
    frq_avoid = avoid["frq"]
    device = kebab(frq_avoid["device"])
    attacks = [kebab(attack) for attack in frq_avoid["attacks"]]
    assert matrix["avoid"] == {"device": device, "attacks": attacks}
    for exam, row in matrix["exams"].items():
        assert row["device"] != device, exam
        assert "web-server" not in row["device"], exam
        used = {row["password_attack"]["variant"], row["second_attack"]["variant"]}
        assert not used & set(attacks), exam
        assert not any("traversal" in variant for variant in used), exam


def test_every_slot_has_a_cluster_under_the_cap(batch: dict[str, dict[str, Any]]) -> None:
    totals: Counter[str] = Counter()
    for exam, data in batch.items():
        for slot in data["slots"]:
            cluster = slot["cluster"]
            expected = SET_CLUSTERS if slot["set_id"] else STANDALONE_CLUSTERS
            assert cluster in expected, f"{exam} q{slot['number']}"
            totals[cluster] += 1
    assert sum(totals.values()) == 300
    assert sum(totals[c] for c in SET_CLUSTERS) == 80
    assert set(totals) == STANDALONE_CLUSTERS | SET_CLUSTERS
    assert max(totals.values()) <= CLUSTER_CAP


def test_set_clusters_follow_the_stimulus(batch: dict[str, dict[str, Any]]) -> None:
    for exam, data in batch.items():
        for slot in data["slots"]:
            if not slot["set_id"]:
                continue
            want = "A3.10" if slot["stimulus_type"] == "message-document" else "A3.11"
            assert slot["cluster"] == want, f"{exam} q{slot['number']}"


def test_study_namespace_holds_the_reserved_names() -> None:
    registry = load_yaml(Path("registry/scenarios.yaml"))
    assert isinstance(registry, dict)
    namespaces = registry["namespaces"]
    assert set(EXAMS) | {"study"} <= set(namespaces)
    study = namespaces["study"]
    for category, name in STUDY_RESERVED.items():
        assert name in study[category], category
        for exam in EXAMS:
            assert name not in namespaces[exam].get(category, []), f"{exam} {category}"


def test_readme_skill_splits_match(batch: dict[str, dict[str, Any]]) -> None:
    readme = (BLUEPRINTS / "README.md").read_text(encoding="utf-8")
    found = re.search(r"- Skill splits \(categories 1/2/3\): (.+)\.", readme)
    assert found is not None
    stated = dict(re.findall(r"Exam (\d) (\d+/\d+/\d+)", found.group(1)))
    for exam, data in batch.items():
        split = "/".join(str(n) for n in skill_split(data["slots"]))
        assert stated[exam.split("-")[1]] == split, exam
