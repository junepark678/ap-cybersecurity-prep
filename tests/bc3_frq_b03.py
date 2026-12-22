"""Independent recomputations for BC-3 FRQ B Q03."""

from __future__ import annotations

import math
from fractions import Fraction
from typing import Any

import yaml
from bc_machine_bc1 import record
from bc_machine_forms import _form_items, bound, load, need
from bc_machine_frq import PartConstants, part_of, values_of
from bc_machine_lib import agreement_text, gauss_kronrod, relative_gap, romberg

ID = "bc-3-frq-b-q03"
SHARED = [
    bound(
        "stem",
        r"Consider the curve \(y=\frac{<<arc_num>>}{<<arc_den>>}x^{<<power_num>>/<<power_den>>}\) "
        r"for \(<<arc_left>> \leq x \leq <<arc_right>>\).",
    )
]
B_TASK = (
    r"Determine whether the improper integral \(\int_2^\infty \frac{1}{x^2}\,dx\) "
    "converges, and if it does, find its value"
)
C_TASK = (
    r"Determine whether the improper integral \(\int_0^4 \frac{1}{\sqrt{x}(2+\sqrt{x})}\,dx\) "
    "converges or diverges"
)
PARTS: PartConstants = {
    "a": (
        "Find the exact length of the curve",
        [bound("stem", "Find the exact length of the curve. Show your work.")],
    ),
    "b": (
        B_TASK,
        [
            bound(
                "stem",
                r"Determine whether the improper integral "
                r"\(\int_<<b_lower>>^\infty \frac{<<b_numerator>>}{x^<<b_power>>}\,dx\) converges, "
                "and if it does, find its value. Justify your answer.",
            )
        ],
    ),
    "c": (
        C_TASK,
        [
            bound(
                "stem",
                r"Determine whether the improper integral \(\int_0^<<c_upper>> "
                r"\frac{<<c_numerator>>}{\sqrt{x}(2+\sqrt{x})}\,dx\) "
                "converges or diverges. "
                "Justify your conclusion.",
            )
        ],
    ),
}


def _exact_square_root(value: Fraction) -> Fraction:
    root = Fraction(math.isqrt(value.numerator), math.isqrt(value.denominator))
    need(root * root == value, f"a: the endpoint radical must have an exact rational root: {value}")
    return root


def _check_length(part: dict[str, Any], values: dict[str, Fraction]) -> dict[str, Any]:
    start, stop = values["arc_left"], values["arc_right"]
    need(
        values["arc_den"] > 0 and values["arc_num"] > 0 and values["power_den"] > 0,
        "a: the written curve must have a positive coefficient and defined exponent",
    )
    coefficient = values["arc_num"] / values["arc_den"]
    power = values["power_num"] / values["power_den"]
    need(0 <= start < stop, "a: arc interval must be ordered and nonnegative")
    need(power == Fraction(3, 2), "a: the squared derivative must be linear")

    # Method 1: integrate sqrt(1 + k*x) at its rational endpoint values.
    k = (coefficient * power) ** 2
    left, right = (_exact_square_root(1 + k * x) for x in (start, stop))
    exact = 2 * (right**3 - left**3) / (3 * k)

    # Method 2: parametrize the original curve by x=u^2 and integrate its speed.
    def speed(u: float) -> float:
        x_prime = 2 * u
        y_prime = float(2 * power * coefficient) * u ** float(2 * power - 1)
        return math.hypot(x_prime, y_prime)

    numeric = gauss_kronrod(speed, math.sqrt(start), math.sqrt(stop))
    gap = relative_gap(float(exact), numeric)
    need(gap < 1e-12, "a: exact endpoint evaluation and parametric speed must agree")

    tex = rf"\frac{{{exact.numerator}}}{{{exact.denominator}}}"
    need(
        part["answer"] == {"text": rf"The length is \({tex}\).", "value": str(exact)},
        "a: reference gives the exact arc length",
    )
    need(k == 1, "a: the shown derivative and integrand require a unit coefficient")
    solution = part["solution"]
    need(
        r"\(dy/dx=\sqrt{x}\)" in solution[0]["text"]
        and solution[1]["tex"]
        == rf"L=\int_{start}^{stop}\sqrt{{1+(\sqrt{{x}})^2}}\,dx="
        rf"\int_{start}^{stop}\sqrt{{1+x}}\,dx"
        and solution[2]["tex"]
        == rf"\left[\frac{{2}}{{3}}(1+x)^{{3/2}}\right]_{start}^{stop}={tex}",
        "a: solution gives the derivative, definite integral and exact endpoint evaluation",
    )
    need(
        part["rubric"][2]["depends"] == {"rule": "follows", "point": "a2"},
        "a: exact evaluation can follow the student's own arc length work",
    )
    return record(
        "exact",
        str(exact),
        ["arc-length-antiderivative", "parametric-speed-quadrature"],
        agreement_text(gap),
    )


def _check_convergent(part: dict[str, Any], values: dict[str, Fraction]) -> dict[str, Any]:
    lower, numerator, power = (values[name] for name in ("b_lower", "b_numerator", "b_power"))
    need(
        lower > 0 and power >= 2 and power.denominator == 1,
        "b: the interval and exponent must give a proper finite endpoint and convergent tail",
    )

    # Method 1: evaluate the antiderivative at the finite endpoint and take the tail limit.
    exact = numerator / ((power - 1) * lower ** (int(power) - 1))

    # Method 2: with u=1/x the integral is over [0,1/lower] with integrand numerator*u^(p-2).
    numeric = romberg(lambda u: float(numerator) * u ** int(power - 2), 0.0, float(1 / lower))
    gap = relative_gap(float(exact), numeric)
    need(gap < 1e-12, "b: exact endpoint limit and reciprocal substitution must agree")

    tex = rf"\frac{{{exact.numerator}}}{{{exact.denominator}}}"
    need(
        part["answer"] == {"text": rf"The integral converges to \({tex}\).", "value": str(exact)},
        "b: reference gives convergence and the exact value",
    )
    need(
        power == 2 and numerator == 1, "b: the shown antiderivative requires the reciprocal square"
    )
    solution = part["solution"]
    integrand = rf"\frac{{{numerator}}}{{x^{power}}}\,dx"
    need(
        solution[0]["tex"]
        == rf"\int_{lower}^\infty{integrand}=\lim_{{b\to\infty}}"
        rf"\int_{lower}^b{integrand}"
        and solution[1]["tex"]
        == rf"\int_{lower}^b{integrand}=\left[-\frac{{1}}{{x}}\right]"
        rf"_{lower}^b=-\frac{{1}}{{b}}+{tex}"
        and rf"\(1/b\to0\) as \(b\to\infty\), the integral converges to \({tex}\)."
        in solution[2]["text"],
        "b: solution includes the improper limit, correct finite work and convergence",
    )
    need(
        part["rubric"][2]["depends"] == {"rule": "follows", "point": "b2"},
        "b: the finite limit can follow a student's endpoint arithmetic",
    )
    return record(
        "exact",
        str(exact),
        ["improper-antiderivative-limit", "reciprocal-substitution-quadrature"],
        agreement_text(gap),
    )


def _check_convergent_root(part: dict[str, Any], values: dict[str, Fraction]) -> None:
    upper, numerator = values["c_upper"], values["c_numerator"]
    need(
        upper > 0 and upper == 4 and numerator == 1,
        "c: the root-integrand interval must end at four",
    )

    # Substitution u=sqrt(x) gives 2/(2+u), with integral 2 ln 2.
    exact = 2 * math.log(2)
    numeric = romberg(lambda u: 2.0 / (2.0 + u), 0.0, 2.0)
    gap = relative_gap(exact, numeric)
    need(gap < 1e-12, "c: substitution and numerical quadrature must agree")
    # Independently, the integrand is bounded above by 1/(2 sqrt(x)).
    upper_bound_integral = romberg(lambda x: 1.0 / (2.0 * math.sqrt(x)), 1e-12, 4.0)
    need(upper_bound_integral < math.inf, "c: the comparison integral is finite")

    need(part["answer"] == {"text": "The integral converges."},
         "c: reference concludes convergence")
    solution = part["solution"]
    need(
        solution[0]["tex"]
        == (r"\int_0^4\frac{1}{\sqrt{x}(2+\sqrt{x})}\,dx="
            r"\lim_{a\to0^{+}}\int_a^4\frac{1}{\sqrt{x}(2+\sqrt{x})}\,dx")
        and solution[1]["tex"]
        == (r"u=\sqrt{x},\quad dx=2u\,du,\quad "
            r"\int_a^4\frac{dx}{\sqrt{x}(2+\sqrt{x})}=\int_{\sqrt{a}}^2\frac{2}{2+u}\,du")
        and solution[2]["tex"]
        == r"\lim_{a\to0^{+}}\int_{\sqrt{a}}^2\frac{2}{2+u}\,du=\left[2\ln(2+u)\right]_0^2=2\ln 2"
        and r"0<\frac{1}{\sqrt{x}(2+\sqrt{x})}\leq\frac{1}{2\sqrt{x}}" in solution[3]["text"],
        "c: solution gives the one-sided substitution evaluation and integrable upper bound",
    )
    c1, c2, c3 = part["rubric"]
    need(
        c1["skill_group"] == "2.C-2.E"
        and c2["kind"] == "justification"
        and "one-sided limit" in c1["earns"]
        and "direct-comparison" in c2["methods"]
        and "limit-comparison" in c2["methods"]
        and c2["depends"] == {"rule": "follows", "point": "c1"}
        and c3["depends"] == {"rule": "requires", "point": "c2"},
        "c: score singular-endpoint setup, convergence justification, then conclusion",
    )


def check(item: dict[str, Any]) -> dict[str, dict[str, Any]]:
    need(item["id"] == ID, "the item ID differs from this check's")
    values = values_of(item, SHARED, PARTS, base=_form_items(ID))
    length = _check_length(part_of(item, "a"), values)
    integral = _check_convergent(part_of(item, "b"), values)
    _check_convergent_root(part_of(item, "c"), values)
    return {f"{ID}/a": length, f"{ID}/b": integral, f"{ID}/c": record("none")}


def records() -> dict[str, dict[str, Any]]:
    return check(load(ID))


if __name__ == "__main__":
    print(yaml.safe_dump(records(), sort_keys=False), end="")
