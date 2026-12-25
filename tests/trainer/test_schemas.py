"""Each shared Trainer content sample gets its recorded verdict, and the skill list is current.

app/src/content/trainer-contracts.test.ts asks the generated app validators about the same files.
"""

from __future__ import annotations

from collections import Counter
from pathlib import Path

import pytest
from apcy.schemas import schema_errors
from apcy.trainer.skills import check
from apcy.yamlio import load_json

ROOT = Path(__file__).resolve().parents[2]
SAMPLES = [
    (schema, sample)
    for schema in ("item", "sheet", "skills", "pack", "index")
    for sample in load_json(ROOT / f"schemas/trainer-samples/trainer-{schema}.json")["samples"]
]


@pytest.mark.parametrize(
    ("schema", "sample"), SAMPLES, ids=[f"{schema}: {sample['name']}" for schema, sample in SAMPLES]
)
def test_sample_has_its_recorded_verdict(schema: str, sample: dict) -> None:
    errors = schema_errors(f"trainer-{schema}", sample["value"])
    assert (errors == []) is sample["valid"], errors


def test_skill_list_is_current_with_the_approved_totals() -> None:
    check()
    skills = load_json(ROOT / "trainer/skills.json")["skills"]
    assert Counter(row["program"] for row in skills) == {
        "cy": 24,
        "bc": 74,
        "sat-rw": 10,
        "sat-math": 20,
    }
    assert Counter(program for program, _ in {(r["program"], r["group"]) for r in skills}) == {
        "cy": 5,
        "bc": 10,
        "sat-rw": 4,
        "sat-math": 4,
    }
    for program in ("cy", "bc", "sat-rw", "sat-math"):
        orders = [row["order"] for row in skills if row["program"] == program]
        assert orders == list(range(1, len(orders) + 1))


def test_sat_groups_are_the_profile_domains() -> None:
    domains = load_json(ROOT / "profiles/sat/1.json")["domains"]
    skills = load_json(ROOT / "trainer/skills.json")["skills"]
    assert {(r["group"], r["group_title"]) for r in skills if r["program"].startswith("sat-")} == {
        (f"sat-{d['id'].lower()}", d["label"]) for d in domains
    }
