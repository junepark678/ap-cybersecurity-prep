"""Check Batch E's computed records and exercise the common role-binding mutations."""

from pathlib import Path

import bc_machine_bc1 as pilot
import bc_machine_bc1_e as batch
import bc_mutations
import pytest
import yaml
from apcy.yamlio import load_yaml

LEDGER = Path("reviews/calculus-bc/bc-1/checks.yaml")


def test_batch_e_machine_records_match_the_ledger() -> None:
    rows = {row["item"]: row for row in load_yaml(LEDGER)["rows"]}
    for item, record in batch.records().items():
        assert rows[item]["machine"] == record, item


@pytest.mark.parametrize("item_id", sorted(batch.CHECKS))
def test_batch_e_rejects_number_role_and_task_mutations(
    item_id: str, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    item = pilot.load(item_id)
    spec = pilot.spec_of(item) if "figure" in item else None
    spec_path = None
    if spec is not None:
        spec_path = tmp_path / item["figure"]["spec"]
        spec_path.parent.mkdir(parents=True)
        monkeypatch.setattr(pilot, "ITEMS", tmp_path)
    escaped = []
    figure_mutations = 0
    for label, changed, changed_spec in bc_mutations.mutants(item, spec, options=True):
        monkeypatch.setattr(pilot, "load", lambda _, record=changed: record)
        if spec_path is not None:
            spec_path.write_text(yaml.safe_dump(changed_spec), encoding="utf-8")
            figure_mutations += changed_spec != spec
        try:
            batch.CHECKS[item_id]()
        except pilot.CheckFailure:
            continue
        escaped.append(label)
    assert not escaped
    if spec_path is not None:
        assert figure_mutations > 0


def test_equal_signed_area_with_different_vertices_fails_q27(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    item = pilot.load("bc-1-mcq-a-q27")
    spec = pilot.spec_of(item)
    # The positive and negative lobe areas change from 10 and 6 to 9 and 5.
    vertices = [[-3, 0], [0, 3], [3, 0], [4, -2], [8, 0]]
    spec["curves"][0]["data"] = vertices
    for mark, (x, y) in zip(spec["points"], vertices, strict=True):
        mark.update(x=x, y=y)
    spec_path = tmp_path / item["figure"]["spec"]
    spec_path.parent.mkdir(parents=True)
    spec_path.write_text(yaml.safe_dump(spec), encoding="utf-8")
    monkeypatch.setattr(pilot, "ITEMS", tmp_path)
    monkeypatch.setattr(pilot, "load", lambda _: item)
    with pytest.raises(pilot.CheckFailure, match="curves.f.data"):
        batch.check_q27()
