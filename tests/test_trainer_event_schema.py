"""The Trainer's event schema gives each shared sample its recorded verdict (ADR 0010 section 3.6).

app/src/trainer/fixtures.test.ts asks the generated app validator the same about the same file.
"""

from __future__ import annotations

from pathlib import Path

import pytest
from apcy.schemas import schema_errors
from apcy.yamlio import load_json

SAMPLES = load_json(Path("schemas/trainer-samples/trainer-event.json"))["samples"]
TYPES = {
    record["$ref"].rsplit("/", 1)[1].removesuffix("_event")
    for record in load_json(Path("schemas/trainer-event.schema.json"))["oneOf"]
}


@pytest.mark.parametrize("sample", SAMPLES, ids=[s["name"] for s in SAMPLES])
def test_sample_has_its_recorded_verdict(sample: dict) -> None:
    assert (schema_errors("trainer-event", sample["event"]) == []) is sample["valid"]


def test_every_record_type_has_a_valid_and_an_invalid_sample() -> None:
    assert len(TYPES) == 9
    for valid in (True, False):
        assert {s["event"]["type"] for s in SAMPLES if s["valid"] is valid} >= TYPES
