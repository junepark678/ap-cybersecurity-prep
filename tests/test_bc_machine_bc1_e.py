"""Check Batch E's computed records and exercise the common role-binding mutations."""

from pathlib import Path

import bc_machine_bc1 as pilot
import bc_machine_bc1_e as batch
import bc_mutations
import pytest
from apcy.yamlio import load_yaml

LEDGER = Path("reviews/calculus-bc/bc-1/checks.yaml")


def test_batch_e_machine_records_match_the_ledger() -> None:
    rows = {row["item"]: row for row in load_yaml(LEDGER)["rows"]}
    for item, record in batch.records().items():
        assert rows[item]["machine"] == record, item


@pytest.mark.parametrize("item_id", sorted(batch.CHECKS))
def test_batch_e_rejects_number_role_and_task_mutations(
    item_id: str, monkeypatch: pytest.MonkeyPatch
) -> None:
    item = pilot.load(item_id)
    spec = pilot.spec_of(item) if "figure" in item else None
    escaped = []
    for label, changed, changed_spec in bc_mutations.mutants(item, spec, options=True):
        monkeypatch.setattr(pilot, "load", lambda _, record=changed: record)
        if spec is not None:
            monkeypatch.setattr(pilot, "spec_of", lambda _, figure=changed_spec: figure)
        try:
            batch.CHECKS[item_id]()
        except pilot.CheckFailure:
            continue
        escaped.append(label)
    assert not escaped
