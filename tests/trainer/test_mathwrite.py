"""Printing tidy maths, and the rule that catches untidy maths."""

from __future__ import annotations

from fractions import Fraction

import pytest
from apcy.mathtex import check_tex
from apcy.trainer import mathread, mathwrite

F = Fraction


@pytest.mark.parametrize(
    ("coefficients", "printed"),
    [
        ({2: 1, 1: -1, 0: -3}, "x^{2} - x - 3"),
        ({3: -1, 1: 4}, "-x^{3} + 4x"),
        ({2: F(1, 2), 0: F(-3, 4)}, r"\frac{1}{2}x^{2} - \frac{3}{4}"),
        ({2: 0, 1: 1, 0: 0}, "x"),
        ({1: 0, 0: 0}, "0"),
    ],
)
def test_polynomials_print_tidily(coefficients, printed):
    assert mathwrite.polynomial(coefficients) == printed
    assert mathwrite.faults(printed) == []


def test_every_small_polynomial_is_tidy_and_reads_back():
    values = (-2, -1, 0, 1, 3, F(1, 2), F(-4, 3))
    for a in values:
        for b in values:
            for c in values:
                printed = mathwrite.polynomial([c, b, a])
                assert mathwrite.faults(printed) == [] and check_tex(printed) is None, printed
                found = mathread.read_expr(printed)
                at = {name: 5 for name in found.variables}
                assert found.exact(**at) == 25 * a + 5 * b + c, printed


def test_the_small_helpers():
    assert mathwrite.number(F(-6, 4)) == r"-\frac{3}{2}"
    assert mathwrite.plain(F(-6, 4)) == "-3/2"
    assert mathwrite.power("x", 0) == "1" and mathwrite.power("x", 1) == "x"
    assert mathwrite.term(-1, r"\sin x") == r"-\sin x"
    assert mathwrite.term(3, "2^{x}") == r"3 \cdot 2^{x}"
    assert mathwrite.term(3, "-x") == "-3x" and mathwrite.term(-2, r"-\sin x") == r"2\sin x"
    assert mathwrite.term(3, "-x + 1") == r"3\left(-x + 1\right)"
    assert mathwrite.term(2, "x - 1") == r"2\left(x - 1\right)"
    assert mathwrite.term(-1, "x + 1") == r"-\left(x + 1\right)"
    # A plus or minus that is already inside brackets or braces needs no more.
    for factor in (r"\left(x - 1\right)", r"\sin\left(x + 1\right)", "x^{n - 1}"):
        assert mathwrite.term(2, factor) == f"2{factor}"
    assert mathwrite.shift("x", -2) == "x + 2" and mathwrite.shift("x", 0) == "x"
    assert mathwrite.group("x + 1") == r"\left(x + 1\right)"
    assert mathwrite.group("x^{2}") == "x^{2}"


@pytest.mark.parametrize(
    "tex",
    [
        "1x + 2",
        "0x + 2",
        "x + -3",
        "x - -3",
        "x^1 + 2",
        "x^{0}",
        "x + 0",
        "x + ",
        "+x",
        r"\left(\right)",
        r"\frac{2}{4}",
        r"\frac{x}{1}",
        r"\frac{4x + 2}{6}",
        r"\frac{3}{-4}",
        "6/4",
    ],
)
def test_untidy_maths_is_found(tex):
    assert mathwrite.faults(tex) != []


@pytest.mark.parametrize(
    "tex",
    [
        "10x + 21",
        "x^{10} - 101",
        r"\int_0^1 x \, dx",
        r"\int_{1}^{0} x \, dx",
        r"\sum_{n=1}^{\infty} \frac{1}{n^{2}}",
        r"\lim_{x \to 0^{+}} x \ln x",
        "x = 1",
        r"\int 1 \, dx",
        r"3x + 1 \, dx",
        r"dy = 1 \, d\theta",
        "0.5x + 1.05",
        r"\frac{4x + 3}{6}",
        r"x \le 0 \quad (x > -1)",
        "f(0) = 1",
    ],
)
def test_tidy_maths_passes(tex):
    assert mathwrite.faults(tex) == []


@pytest.mark.parametrize(
    "tex", ["9 - 0 = 9", "5^{0} + 5^{1}", r"\frac{6}{8} = \frac{3}{4}", r"\frac{12 - 4}{4 - 2}"]
)
def test_honest_working_is_tidy_only_in_working(tex):
    assert mathwrite.faults(tex) != []
    assert mathwrite.faults(tex, working=True) == []


def test_working_still_has_no_coefficient_of_1_or_doubled_sign():
    assert mathwrite.faults("1x + -3", working=True) != []
    assert mathwrite.faults(r"1x \, dx") != []
