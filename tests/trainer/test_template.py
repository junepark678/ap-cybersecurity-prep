from __future__ import annotations

import pytest
from apcy.trainer.template import Draft, Printed, Template, _one_variant, discover, variants


def test_solver_only_receives_printed_fields() -> None:
    received = []

    def solve(question: Printed) -> str:
        received.append(question)
        assert not hasattr(question, "answer")
        assert not hasattr(question, "parameters")
        assert not hasattr(question, "feedback")
        assert not hasattr(question, "explanation")
        return "7"

    template = Template(
        "t1", 1, ("easy",), lambda rng, level: Draft("What is 3 + 4?", "7", "Add."), solve
    )
    assert _one_variant("cy-3-4", template, "easy", 1)["answer"]["accept"] == ["7"]
    assert received == [Printed("What is 3 + 4?")]


def test_deliberately_wrong_key_fails_with_variant_number() -> None:
    template = Template(
        "t1", 1, ("easy",), lambda rng, level: Draft("3 + 4", "8", "Add."), lambda q: "7"
    )
    with pytest.raises(ValueError, match="variant 17.*independent solver"):
        _one_variant("cy-3-4", template, "easy", 17)


def test_choice_with_two_matching_options_fails() -> None:
    draft = Draft(
        "Choose seven",
        "7",
        "Seven.",
        feedback=(
            ("x", "7", "Correct."),
            ("x", "7", "Duplicate value."),
            ("x", "8", "Added the wrong number."),
            ("x", "9", "Added the wrong number."),
        ),
    )
    template = Template("t1", 1, ("easy",), lambda rng, level: draft, lambda q: "7")
    with pytest.raises(ValueError, match="variant 4.*choice has 2 correct options"):
        _one_variant("cy-3-4", template, "easy", 4)


def test_repeated_draw_fails_after_bounded_attempts_with_variant_number() -> None:
    template = Template(
        "t1", 1, ("easy",), lambda rng, level: Draft("same", "7", "Seven."), lambda q: "7"
    )
    prior = _one_variant("cy-3-4", template, "easy", 8)
    reserved = {
        '{"format_hint":"short",'
        '"options":[],"passage":null,"stem":[{"text":"same","type":"paragraph"}]}'
    }
    assert prior["stem"][0]["text"] == "same"
    with pytest.raises(ValueError, match="variant 9.*could not draw unique"):
        _one_variant("cy-3-4", template, "easy", 9, reserved)


def test_existing_ports_have_64_unique_variants_per_level() -> None:
    modules = discover()
    assert len(modules) == 10
    for skill, _, module in modules:
        items = variants(skill)
        expected = sum(
            len(template.levels) * 64
            for candidate_skill, _, candidate in modules
            if candidate_skill == skill
            for template in candidate.TEMPLATES
        )
        assert len(items) == expected
        assert len({item["id"] for item in items}) == len(items)
        assert all(item["skill"] == skill for item in items)


def test_seeded_generation_is_byte_stable() -> None:
    skill, _, module = discover()[0]
    template = module.TEMPLATES[0]
    left = [_one_variant(skill, template, template.levels[0], n) for n in range(1, 4)]
    right = [_one_variant(skill, template, template.levels[0], n) for n in range(1, 4)]
    assert left == right
