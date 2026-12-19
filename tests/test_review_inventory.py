"""Synthetic post-solve review inventory checks."""

from pathlib import Path

import pytest
from apcy.drafted import DraftedExam
from apcy.review_inventory import inventory, main


def sample(name="exam-1"):
    form = DraftedExam(Path(name))
    ref = f"{name}-s01"
    form.stimuli[ref] = {"title": "Trial", "kind": "document", "blocks": ["one"]}
    for n, key in enumerate("BAC", 1):
        item = {
            "id": f"{name}-q{n:02}",
            "key": key,
            "lo": "1.1.A",
            "topic": "1.1",
            "fingerprint": {"concept": "trial"},
        }
        if n != 2:
            item.update(set_id=ref, stimulus={"ref": ref})
        form.items[n] = item
    return form


def test_counts_and_order():
    one, two = sample(), sample("exam-2")
    text = inventory([two, one])
    one.items = dict(reversed(one.items.items()))
    assert text == inventory([one, two])
    assert "Shared source exam-1-s01 — exam-1-q01, exam-1-q03\n" in text
    assert "| Bank | Topic 1.1 | 2 | 2 | 2 | 0 | 6 |" in text
    assert "| exam-2 | Shared | 0 | 1 | 1 | 0 | 2 |" in text
    assert "| Bank | Standalone | 2 | 0 | 0 | 0 | 2 |" in text
    assert "Learning objective 1.1.A — exam-1-q01, exam-1-q02, exam-1-q03, exam-2-q01" in text


def test_resolved_content_affects_digest():
    form = sample()
    before = inventory([form])
    form.stimuli["exam-1-s01"]["blocks"] = ["two"]
    after = inventory([form])
    assert before != after
    assert all(
        "Ordered item hash" in a
        for a, b in zip(before.splitlines(), after.splitlines(), strict=True)
        if a != b
    )


def test_ai_comparisons_cross_topics_and_forms():
    one, two = sample(), sample("exam-2")
    one.items[2]["ai_support"] = "output-review"
    two.items[1].update(ai_support="output-review", topic="2.1", lo="2.1.A")
    two.items[2]["ai_support"] = "none"
    assert "- AI output review — exam-1-q02, exam-2-q01\n" in inventory([two, one])


def test_bad_references_and_keys():
    form = sample()
    form.items[1]["set_id"] = "another"
    with pytest.raises(ValueError, match="inconsistent"):
        inventory([form])
    form = sample()
    form.stimuli.clear()
    with pytest.raises(ValueError, match="inconsistent"):
        inventory([form])
    form = sample()
    form.items[1]["key"] = "AB"
    with pytest.raises(ValueError, match="invalid key"):
        inventory([form])


def test_bad_form():
    form = sample()
    with pytest.raises(ValueError, match="repeated"):
        inventory([form, form])
    form.problems.append("broken record")
    with pytest.raises(ValueError, match="broken record"):
        inventory([form])


def test_incomplete_bank(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    with pytest.raises(SystemExit, match="expected questions"):
        main()
    assert not Path("build/review-inventory.md").exists()
