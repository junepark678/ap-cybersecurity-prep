"""Focused tests for reproducible SAT acceptance table generation."""

from pathlib import Path

import pytest
import sat_acceptance_tables as tables
from apcy.sat_solves import SolveModule


def test_sat2_tables_have_complete_live_evidence() -> None:
    slots = tables.slots_markdown("sat-2")
    blind = tables.blind_results_markdown("sat-2")
    pilot = tables.pilot_markdown("sat-2")
    assert slots.count("| sat-2-") == 147
    assert "Route and demand summary" in slots
    assert "gpt-astra" in blind and "150%" in blind
    assert "Panel presented mean" in pilot


def test_missing_return_fails_closed(monkeypatch: pytest.MonkeyPatch) -> None:
    tables._context.cache_clear()
    original = tables.checked_drafts

    def incomplete(form: str):
        value = original(form)
        value["rows"][0]["solves"] = []
        return value

    monkeypatch.setattr(tables, "checked_drafts", incomplete)
    with pytest.raises(ValueError, match="missing verified blind returns"):
        tables.slots_markdown("sat-2")


def test_cli_writer_requires_new_output_path(tmp_path: Path) -> None:
    output = tmp_path / "new"
    tables.write_tables("sat-2", output)
    assert {path.name for path in output.iterdir()} == {"slots.md", "blind-results.md", "pilot.md"}
    with pytest.raises(FileExistsError):
        tables.write_tables("sat-2", output)


def test_blind_results_uses_current_source_even_with_historical_seals() -> None:
    source = SolveModule.load("sat-2", "r1", repo=tables.ROOT)
    historical = tables.ROOT / "reviews/sat/sat-2/timed/r1"
    other_sources = {path.name for path in historical.iterdir() if path.is_dir()}
    assert any(name != source.source_sha256 for name in other_sources)

    digest, evidence, _ = tables._current_solves("sat-2", "r1")

    assert digest == source.source_sha256
    assert len(evidence["rows"]) == len(source.questions)


def test_blind_results_maps_reordered_answers_by_number(monkeypatch: pytest.MonkeyPatch) -> None:
    original = tables._current_solves

    def marked(form: str, module_id: str):
        source, evidence, answer_files = original(form, module_id)
        for document in answer_files.values():
            document["answers"][0]["issues"] = [{"kind": "regression flag"}]
        return source, evidence, answer_files

    def reordered(form: str, module_id: str):
        source, evidence, answer_files = marked(form, module_id)
        for document in answer_files.values():
            document["answers"].reverse()
        return source, evidence, answer_files

    monkeypatch.setattr(tables, "_current_solves", marked)
    baseline = tables.blind_results_markdown("sat-2")
    monkeypatch.setattr(tables, "_current_solves", reordered)

    assert tables.blind_results_markdown("sat-2") == baseline
    assert "measured" in baseline
    assert "Astra: regression flag" in baseline
