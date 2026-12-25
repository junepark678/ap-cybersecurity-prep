"""The TeX reader: values worked out by hand, and a refusal for everything it does not know."""

from __future__ import annotations

from fractions import Fraction

import pytest
from apcy.mathtex import check_tex
from apcy.trainer import mathread
from mpmath import mp, mpf

# (formula, variables, value). The value is a fraction, or a closed form evaluated directly.
EXPRESSIONS = [
    ("7", {}, "7"),
    ("-3 + 10", {}, "7"),
    (r"2.5 \cdot 4", {}, "10"),
    (r"3 \times 4 - 5", {}, "7"),
    (r"18 \div 4", {}, "9/2"),
    (r"\frac{3}{4} + \frac{1}{6}", {}, "11/12"),
    (r"\dfrac{5}{8}", {}, "5/8"),
    (r"\tfrac{-7}{2}", {}, "-7/2"),
    (r"\frac{\frac{1}{2}}{\frac{3}{4}}", {}, "2/3"),
    ("2^{10}", {}, "1024"),
    ("-3^2", {}, "-9"),
    ("(-3)^2", {}, "9"),
    ("2^{-3}", {}, "1/8"),
    ("5!", {}, "120"),
    (r"\binom{6}{2}", {}, "15"),
    ("x^2 - 4x + 4", {"x": 7}, "25"),
    ("3(x+1)", {"x": 4}, "15"),
    ("2xy", {"x": 3, "y": 5}, "30"),
    ("(x+1)(x-1)", {"x": 6}, "35"),
    (r"x \left(x - 1\right)", {"x": 5}, "20"),
    (r"\left(\frac{x}{2}\right)^3", {"x": 3}, "27/8"),
    (r"\frac{x^2+1}{x-1}", {"x": 3}, "5"),
    (r"\frac{x^{n}}{n!}", {"x": 2, "n": 4}, "2/3"),
    ("a_1 + a_2", {"a_1": 2, "a_2": 9}, "11"),
    (r"4\theta + 1", {"theta": Fraction(1, 2)}, "3"),
    (r"\left(1 + \frac{1}{4}\right)^{\frac{1}{2}}", {}, lambda: mp.sqrt(5) / 2),
    (r"\sqrt{2}", {}, lambda: mp.sqrt(2)),
    (r"3\sqrt{5}", {}, lambda: mp.sqrt(45)),
    (r"\sqrt[3]{-27}", {}, "-3"),
    (r"\sqrt[4]{81}", {}, "3"),
    (r"\sqrt{x^2 + 9}", {"x": 4}, "5"),
    (r"\frac{\sqrt{3}}{2}", {}, lambda: mp.sqrt(3) / 2),
    ("|2 - 9|", {}, "7"),
    (r"\left| x - 10 \right|", {"x": 3}, "7"),
    (r"\lvert -4 \rvert", {}, "4"),
    (r"\pi", {}, lambda: +mp.pi),
    (r"2\pi r", {"r": 3}, lambda: 6 * mp.pi),
    ("e^{2}", {}, lambda: mp.e**2),
    ("e^{-x}", {"x": 1}, lambda: 1 / mp.e),
    (r"\exp(2)", {}, lambda: mp.e * mp.e),
    (r"\sin\left(\frac{\pi}{6}\right)", {}, "1/2"),
    (r"\cos(\pi)", {}, "-1"),
    (r"\tan\left(\frac{\pi}{4}\right)", {}, "1"),
    (r"\sec\left(\frac{\pi}{3}\right)", {}, "2"),
    (r"\csc\left(\frac{\pi}{2}\right)", {}, "1"),
    (r"\cot\left(\frac{\pi}{4}\right)", {}, "1"),
    (r"\sin^2 x + \cos^2 x", {"x": 3}, "1"),
    (r"\cos^{2}(x)", {"x": 0}, "1"),
    (r"\sin 2x", {"x": 1}, lambda: 2 * mp.sin(1) * mp.cos(1)),
    (r"x \sin x", {"x": 2}, lambda: 4 * mp.sin(1) * mp.cos(1)),
    (r"\sin 30^\circ", {}, "1/2"),
    (r"\arcsin\left(\frac{1}{2}\right)", {}, lambda: mp.pi / 6),
    (r"\arccos(0)", {}, lambda: mp.pi / 2),
    (r"\arctan 1", {}, lambda: mp.pi / 4),
    (r"\sin^{-1}(1)", {}, lambda: mp.pi / 2),
    (r"\sinh(0) + \cosh(0)", {}, "1"),
    (r"\tanh 1", {}, lambda: (mp.e**2 - 1) / (mp.e**2 + 1)),
    (r"\ln(e^3)", {}, "3"),
    (r"\ln 10", {}, lambda: mp.log(2) + mp.log(5)),
    (r"\ln\left(\frac{x+1}{x}\right)", {"x": 1}, lambda: mp.log(2)),
    (r"e^{\ln 7}", {}, "7"),
    (r"\log_2 8", {}, "3"),
    (r"\log_{10}(1000)", {}, "3"),
    (r"\int_0^1 x^2 \, dx", {}, "1/3"),
    (r"\int_{1}^{e} \frac{1}{x} \, dx", {}, "1"),
    (r"\int_0^{\pi} \sin x \, dx", {}, "2"),
    (r"\int_0^2 |x - 1| \, dx", {}, "1"),
    (r"\int_0^1 \frac{4}{1+x^2} \, dx", {}, lambda: +mp.pi),
    (r"\int_0^{\infty} e^{-x} \, dx", {}, "1"),
    (r"\sum_{n=1}^{10} n", {}, "55"),
    (r"\sum_{k=0}^{\infty} \left(\frac{1}{2}\right)^k", {}, "2"),
    (r"\sum_{n=1}^{\infty} \frac{1}{n(n+1)}", {}, "1"),
    (r"\sum_{n=0}^{\infty} \frac{1}{n!}", {}, lambda: +mp.e),
    (r"\sum_{n=0}^{\infty} \frac{(-1)^n}{(2n+1)!}", {}, lambda: mp.sin(1)),
    (r"\sum_{n=1}^{\infty} \frac{1}{n^2}", {}, lambda: mp.pi**2 / 6),
    (r"\sum_{n=1}^{\infty} \frac{(-1)^{n+1}}{n}", {}, lambda: mp.log(2)),
    (r"\sum_{n=1}^{\infty} \frac{n}{2^n}", {}, "2"),
    (r"\sum_{n=10}^{\infty} \frac{n-6}{2^n}", {}, "0.009765625"),
    (r"\sin\left(x\right) e^{x}", {"x": 2}, lambda: mp.sin(2) * mp.e**2),
    (r"|\sin x|", {"x": 4}, lambda: -mp.sin(4)),
    (r"\lim_{x \to 0} \frac{\sin x}{x}", {}, "1"),
    (r"\lim_{x \to 2} \frac{x^2-4}{x-2}", {}, "4"),
    (r"\lim_{x \to \infty} \frac{3x^2 + 1}{x^2 - 5}", {}, "3"),
    (r"\lim_{x \to 0^{+}} x \ln x", {}, "0"),
    (r"\frac{d}{dx}\left(x^3\right)", {"x": 2}, "12"),
    (r"\frac{d^2}{dx^2}\left(\sin x\right)", {"x": 1}, lambda: -mp.sin(1)),
    (r"\frac{d}{dx}\int_0^x e^{t^2} \, dt", {"x": 1}, lambda: +mp.e),
    (r"\begin{cases} x^2 & x < 1 \\ 2x - 1 & x \ge 1 \end{cases}", {"x": 3}, "5"),
    (
        r"\begin{cases} 1, & \text{if } x = 0 \\ \frac{\sin x}{x}, & \text{otherwise} \end{cases}",
        {"x": 0},
        "1",
    ),
]


@pytest.mark.parametrize(
    ("tex", "variables", "value"), EXPRESSIONS, ids=[e[0] for e in EXPRESSIONS]
)
def test_reads_what_a_template_prints(tex, variables, value):
    assert check_tex(tex) is None
    got = mathread.read_expr(tex)(**variables)
    with mp.workdps(50):
        if isinstance(value, str):
            exact = Fraction(value)
            want = mpf(exact.numerator) / exact.denominator
        else:
            want = value()
        assert abs(got - want) <= mpf("1e-20") * max(1, abs(want)), (got, want)


def test_there_are_at_least_80_different_expressions():
    assert len({tex for tex, _, _ in EXPRESSIONS}) >= 80


# (formula, position of the first thing not understood)
REFUSED = [
    (r"\log x", 0),
    (r"\ln(x)^2", 6),
    ("1/2x", 3),
    (r"2\frac{1}{2}", 1),
    ("f(x) + 1", 0),
    ("v(3)", 0),
    ("x(t)", 0),
    (r"5 + \vec{v}", 4),
    (r"\text{speed}", 0),
    ("1,000", 1),
    ("2 +", 3),
    ("x = 2", 2),
    (r"\frac{dy}{dx}", 6),
    ("x!!", 2),
    ("x^2^3", 3),
    (r"\sin x (x+1)", 7),
    (r"\sum_{n=1}^{3} n + 1", 17),
    (r"\lim_{x \to 0} \frac{1}{x}", 0),
    (r"\lim_{x \to \infty} \sin(\pi x)", 0),
    (r"\sum_{n=1}^{\infty} \frac{1}{n}", 0),
    (r"\sum_{n=1}^{\infty} \frac{\sin n}{n^2}", 0),
    (r"\sum_{n=1}^{\infty} \frac{\sin\left(\frac{n\pi}{2}\right)}{n^2}", 0),
    (r"\sin x e^{x}", 7),
    (r"\cos x x^{2}", 7),
    (r"\sin x |x|", 7),
    (r"\sum_{n=1}^{\infty} (-1)^n", 0),
    (r"\int_{-1}^{1} \frac{1}{x^2} \, dx", 0),
    (r"\int_1^{\infty} \frac{1}{x} \, dx", 0),
    (r"\frac{d}{dx} |x|", 0),
    (r"\ln(-1)", 0),
    (r"\frac{1}{0}", 0),
    (r"\infty", 0),
]


@pytest.mark.parametrize(("tex", "position"), REFUSED, ids=[row[0] for row in REFUSED])
def test_refuses_instead_of_guessing(tex, position):
    with pytest.raises(mathread.ReadError) as refused:
        expression = mathread.read_expr(tex)
        expression(**{name: 0 for name in expression.variables})
    assert refused.value.position == position, refused.value


def test_printed_statements_are_taken_apart():
    name, order, at = mathread.read_point("f'(2)")
    assert (name, order, at.exact()) == ("f", 1, 2)
    assert mathread.read_point(r"g^{\prime\prime}\left(-1\right)")[1] == 2
    assert mathread.read_point("h(3)")[1] == 0
    name, variable, f = mathread.read_function("f(x) = 3x^2 - 1")
    assert (name, variable, f(2)) == ("f", "x", 11)
    assert mathread.read_function("a_n = 2n + 1")[:2] == ("a_n", "n")
    left, right = mathread.read_equation("3x + 5 = 20")
    assert (left.exact(5), right.exact()) == (20, 20)
    assert mathread.read_relation(r"2x \le 7")[1] == "<="
    assert mathread.read_ode(r"\frac{dy}{dx} = xy")(3, 4) == 12
    assert [part.exact() for part in mathread.read_tuple("(3, -2)")] == [3, -2]
    body, variable = mathread.read_integrand(r"\int x^2 \, dx")
    assert (variable, body(3)) == ("x", 9)
    assert mathread.read_integral(r"\int_0^3 x \, dx") == mpf("4.5")
    assert mathread.read_sum(r"\sum_{k=1}^{4} k^2") == 30
    assert abs(mathread.read_limit(r"\lim_{h \to 0} \frac{(3+h)^2 - 9}{h}") - 6) < mpf("1e-20")
    assert mathread.read_derivative(r"\frac{d}{dx}\left(x^2\right)")(5) == 10
    assert mathread.read_expr(r"\frac{1}{3} + x").exact(Fraction(1, 6)) == Fraction(1, 2)


@pytest.mark.parametrize(
    ("tex", "zero_at"),
    [
        # Zero at every third index: the sum is sqrt(3)/3, and mpmath would give 0.568.
        (r"\sum_{n=0}^{\infty} \frac{\sin(n\pi/3)}{2^n}", 0),
        (r"\sum_{n=1}^{\infty} \frac{\sin(n\pi/3)}{2^n}", 3),
        (r"\sum_{n=1}^{\infty} \frac{n(n-3)(n-6)(n-9)}{3^n}", 3),
        (r"\sum_{n=0}^{\infty} \frac{n-3}{2^n}", 3),
        # The sum is -10; taking one method's failure as a miss gave -10.03125.
        (r"\sum_{n=0}^{\infty} \frac{n-6}{2^n}", 6),
    ],
)
def test_a_series_with_a_zero_term_is_refused_with_advice(tex, zero_at):
    with pytest.raises(mathread.ReadError) as found:
        mathread.read_sum(tex)
    assert f"term at n = {zero_at} is zero" in found.value.message
    assert "closed form, or start the sum after" in found.value.message


def test_two_numbers_that_are_almost_equal_are_a_doubt():
    assert mathread.close(1, 1 + mpf("1e-13"))
    assert not mathread.close(1, 1 + mpf("1e-10"))
    with pytest.raises(mathread.ReadError, match="too close to call"):
        mathread.close(1, 1 + mpf("5e-12"))


def test_a_derivative_lost_to_rounding_is_refused():
    def rounded(x):
        with mp.workdps(30):
            return +(x**2)

    with pytest.raises(mathread.ReadError, match="derivative"):
        mathread.derivative(rounded, 3)
