"""The calculator expression checker of the Calculus BC item records (ADR 0004 subset)."""

from __future__ import annotations

import math

import pytest
from apcy import bc_calc_expr as expr


@pytest.mark.parametrize(
    ("text", "x", "expected"),
    [
        ("x^2+1", 3.0, 10.0),
        ("-x^2", 3.0, -9.0),
        ("2^3^2", 0.0, 512.0),  # right-associative power
        ("2^-x", 1.0, 0.5),
        ("exp(x/2)", 2.0, math.e),
        ("ln(x)", math.e, 1.0),
        ("log(x)", 100.0, 2.0),
        ("sqrt(x)+abs(-x)", 4.0, 6.0),
        ("pi*x", 2.0, 2 * math.pi),
        ("(2+3*cos(x))^2", 0.0, 25.0),
        ("-(x+3)*(x-1)*(x-3)^2/40", 1.0, 0.0),
        ("atan(1)*4", 0.0, math.pi),
    ],
)
def test_an_expression_evaluates_as_written(text: str, x: float, expected: float) -> None:
    assert expr.compile_expr(text)(x) == pytest.approx(expected)


def test_a_slope_field_expression_uses_x_and_y() -> None:
    assert expr.compile_expr("x*(y-1)", ("x", "y"))(2.0, 3.0) == 4.0
    assert expr.problems("x*(y-1)") != []  # y is not a variable of a one-variable expression


@pytest.mark.parametrize(
    ("text", "fragment"),
    [
        ("2x", "implicit"),
        ("x y", "implicit"),
        ("sin x", "parentheses"),
        ("sqrt(x", "not closed"),
        ("foo(x)", "unknown name"),
        ("a+1", "unknown name"),
        ("", "empty"),
        ("x**2", "unexpected"),
        ("x+", ""),
        ("(x", ""),
        ("x)", ""),
    ],
)
def test_an_expression_outside_the_subset_is_reported(text: str, fragment: str) -> None:
    found = expr.problems(text)
    assert found and all(fragment in line for line in found[:1])


def test_the_limits_of_adr_0004_are_enforced() -> None:
    assert expr.problems("x+" * 300 + "x")  # over 512 characters
    assert expr.problems("(" * 40 + "x" + ")" * 40)  # deeper than 32
    assert expr.problems("+".join(["x"] * 200))  # more than 256 nodes
    assert expr.problems("x+1") == []


def test_a_function_call_does_not_nest_an_operation_name() -> None:
    assert expr.problems("sin(cos(x))") == []


def test_an_undefined_value_raises_instead_of_returning_nan() -> None:
    with pytest.raises((expr.ExprError, ValueError, ZeroDivisionError)):
        expr.compile_expr("ln(x)")(-1.0)
    with pytest.raises((expr.ExprError, ValueError, ZeroDivisionError)):
        expr.compile_expr("1/x")(0.0)
