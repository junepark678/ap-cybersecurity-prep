from __future__ import annotations

import mpmath
import pytest
from apcy.trainer.mathread import derivative, integral, limit, partial_sum, read_expr, root, roots


@pytest.mark.parametrize("coefficient", range(1, 81))
def test_numeric_reader_polynomial_corpus(coefficient: int) -> None:
    expression = f"{coefficient}*x + 2"
    assert abs(read_expr(expression)(mpmath.mpf("0.25")) - (coefficient / 4 + 2)) < mpmath.mpf(
        "1e-20"
    )


def test_numeric_helpers() -> None:
    assert derivative("x^2", 3) == 6
    assert abs(integral("x", 0, 2) - 2) < mpmath.mpf("1e-20")
    assert limit("x + 1", 0, 2) == 3
    assert partial_sum("x", 1, 3) == 6
    assert root(27, 3) == 3
    assert roots("x^2 - 1", [-2, 2]) == [-1, 1]


def test_unknown_construct_is_rejected() -> None:
    with pytest.raises(ValueError, match="unsupported TeX"):
        read_expr(r"\sin(x)")
