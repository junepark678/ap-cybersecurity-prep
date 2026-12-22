"""Positive and negative regressions for BC bank screening signals."""

from __future__ import annotations

import bc_bank_screen as screen


def signal(exam: str, study: str) -> dict[str, str]:
    return screen.signals(screen.features(exam), screen.features(study))


def test_shared_nontrivial_expression_is_reported() -> None:
    found = signal(r"\(f'(x)=(3x^2-2)\cos x\)", r"Worked example: \(f'(x)=(3x^2-2)\cos x\)")
    assert found["expression"] == "f'(x)=(3x^2-2)\\cosx"


def test_normalized_shared_prose_is_reported() -> None:
    answer = "The derivative is found by applying the product rule to each factor."
    study = "The derivative is found by applying the product rule to each factor!"
    assert "prose" in signal(answer, study)


def test_repeated_nontrivial_values_are_reported() -> None:
    found = signal(
        "The data values are 17, 23, 41, and 59.",
        "Use values 17, 23, 41, and 59 in the example.",
    )
    assert found["values"] == "17, 23, 41, 59"


def test_generic_shared_words_and_single_value_do_not_trigger() -> None:
    assert signal("Find the value of the function.", "Find the value of the function.") == {}
    assert signal("At x=2, the answer is 5.", "At x=2, compute the limit.") == {}


def test_unrelated_expression_is_not_reported() -> None:
    assert "expression" not in signal(r"\(x^2+1\)", r"\(y^3-7\)")
