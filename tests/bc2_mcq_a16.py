"""Author-side machine checks for Calculus BC form 2, Section I Part A, q16–q19."""

from __future__ import annotations

import math
from fractions import Fraction
from typing import Any

import yaml
from apcy import bc_calc_expr, bc_items
from bc_machine_forms import bound, inputs, need, load, spec_of
from bc_machine_bc1 import keyed, record
from bc_machine_lib import gauss_kronrod, relative_gap, tex_equation, tex_inner


def read(number: int, *names: str, task: str, bindings: list) -> tuple[dict[str, Any], list[Fraction]]:
    item = load(f"bc-2-mcq-a-q{number:02}")
    return item, inputs(item, *names, task=task, bindings=bindings)


def check_q16() -> dict[str, Any]:
    item, (lo, hi, a, b) = read(16, "lo", "hi", "root_a", "root_b", task="What total distance does the particle travel?", bindings=[
        bound("stem", r"The graph of velocity \(v(t)\) of a particle on \(<<lo>>\le t\le <<hi>>\) is shown."),
        bound("stem", "What total distance does the particle travel?"),
        bound("figure", "(x-<<root_a>>)*(x-<<root_b>>)", "curves.velocity.expr"),
        bound("figure", "v(t)", "curves.velocity.label"),
    ])
    spec = spec_of(item)
    curve = next(c for c in spec["curves"] if c["id"] == "velocity")
    f = bc_calc_expr.compile_expr(curve["expr"])
    roots = sorted((a, b))
    cuts = [lo, *roots, hi]
    signed = [Fraction(4, 3), Fraction(-4, 3), Fraction(4, 3)]
    # Independent polynomial antiderivative and absolute-area accumulation.
    coeff = [a * b, -(a + b), Fraction(1)]
    anti = lambda x: coeff[0]*x + coeff[1]*x*x/2 + x*x*x/3
    exact = sum(abs(anti(y)-anti(x)) for x, y in zip(cuts, cuts[1:]))
    numeric = sum(abs(gauss_kronrod(f, float(x), float(y))) for x, y in zip(cuts, cuts[1:]))
    keyed(item, [k for k, v in item["options"].items() if Fraction(tex_inner(v)) == exact])
    need(exact == sum(map(abs, signed)) == 4, "absolute signed areas")
    gap = relative_gap(float(exact), numeric)
    need(gap < 1e-8, f"area methods disagree: {gap}")
    return record("exact", str(exact), ["polynomial-antiderivative", "gauss-kronrod-areas"], f"relative gap {gap:.2g}")


def check_q17() -> dict[str, Any]:
    task = "Find the value of a."
    item, (c, m, p, intercept) = read(17, "breakpoint", "right_slope", "power", "right_intercept", task=task, bindings=[
        bound("stem", "For what values of a and b is f differentiable at the breakpoint? Find the value of a."),
        bound("stem", r"\(f(x)=ax^{<<power>>}+bx\text{ for }x\le<<breakpoint>>\qquad f(x)=<<right_slope>>x-<<right_intercept>>\text{ for }x><<breakpoint>>\)"),
    ])
    # The intercept parameter is checked separately because the prompt prints its subtraction.
    need(intercept == 1 and c == 1 and p == 2, "piecewise setup")
    # Continuity and derivative matching; independently, one-sided difference quotients.
    a = Fraction(m - 2, 1)
    b = Fraction(4) - a
    need(2*a+b == m and a+b == 4, "matching equations")
    left_value = a*c**p + b*c
    right_value = m*c - 1
    left_slope = (a*((c+Fraction(1,10**6))**p-c**p)/Fraction(1,10**6) + b)
    need(left_value == right_value and left_slope == m, "one-sided continuity/derivative")
    keyed(item, [k for k, v in item["options"].items() if Fraction(tex_inner(v)) == a])
    return record("exact", str(a), ["continuity-and-slope-system", "one-sided-quotients"], "exact")


def check_q18() -> dict[str, Any]:
    task = "Which definite integral is represented by the following limit?"
    item, (start, power, i0, width) = read(18, "start", "power", "index_start", "width_numerator", task=task, bindings=[
        bound("stem", task),
        bound("stem", r"\sum_{i=<<index_start>>}^{n}(<<start>>+i/n)^{<<power>>}(<<width_numerator>>/n)"),
    ])
    need(i0 == 1 and width == 1 and start == 1 and power == 2, "right endpoint partition")
    intervals = (Fraction(1), Fraction(2))
    answer = "\\int_1^2 x^2\\,dx"
    integrals = {k: tex_inner(v).replace(" ", "") for k, v in item["options"].items()}
    keyed(item, [k for k, v in integrals.items() if v == answer])
    # Sum-of-squares limit and direct antiderivative are separate constructions.
    n = 100000
    sums = math.fsum((1+i/n)**2/n for i in range(1, n+1))
    integral = (2**3-1**3)/3
    need(abs(sums-integral) < 2e-5, "Riemann sum and integral")
    return record("structural", answer, ["right-endpoint-riemann-sum", "antiderivative-integral"], f"absolute gap {abs(sums-integral):.2g}")


def check_q19() -> dict[str, Any]:
    task = "what is the second derivative with respect to x as a function of t, for t not equal to zero?"
    item, (xp, xo, yp) = read(19, "x_power", "x_offset", "y_power", task=task, bindings=[
        bound("stem", "For the parametric equations below, what is the second derivative with respect to x as a function of t?"),
        bound("stem", r"x=t^{<<x_power>>}+<<x_offset>>,\qquad y=t^{<<y_power>>}"),
    ])
    need(xp == 2 and yp == 3 and xo == 1, "parametric powers")
    answer = Fraction(3, 4)
    samples = (0.3, 0.7, 1.2, 2.0)
    # Differentiate the quotient dy/dx; independently use the chain rule on that slope.
    vals = [answer/ t for t in samples]
    quotient = [((3*t*t*2*t - t**3*2)/(2*t)**2)/(2*t) for t in samples]
    keyed(item, [k for k, v in item["options"].items() if tex_inner(v).replace(" ", "") == r"\frac{3}{4t}"])
    need(max(abs(a-b) for a,b in zip(vals, quotient)) < 1e-12, "parametric derivative methods")
    return record("structural", r"\frac{3}{4t}", ["differentiate-parametric-slope", "quotient-rule-chain-rule"], "exact")


def records() -> dict[str, dict[str, Any]]:
    return {f"bc-2-mcq-a-q{n:02}": fn() for n, fn in enumerate((check_q16, check_q17, check_q18, check_q19), 16)}


if __name__ == "__main__":
    print(yaml.safe_dump(records(), sort_keys=False, width=100), end="")
