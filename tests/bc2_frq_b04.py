"""Recompute the Taylor table and Lagrange remainder records for BC-2 FRQ B4."""

from __future__ import annotations

import math
from fractions import Fraction
from pathlib import Path
from typing import Any

import yaml
from apcy import bc_items
from apcy.yamlio import load_yaml
from bc_machine_bc1 import num, record
from bc_machine_forms import bound, need
from bc_machine_frq import PartConstants, exact_part, fraction_text, part_of, values_of

ID = "bc-2-frq-b-q04"
BASE = Path("items/calculus-bc/bc-2")
DEGREE = 3
SHARED = [
    bound(
        "stem",
        r"Let \(f(x) = e^x\). The table gives values of \(f\) and its derivatives at "
        r"\(x = <<center>>\).",
        "0",
    ),
    bound("stem", "Function", "1.columns.0"),
    *(
        bound("stem", rf"\(f{primes}(<<center>>)\)", f"1.columns.{index}")
        for index, primes in enumerate(("", "'", "''", "'''"), 1)
    ),
    bound("stem", "Value", "1.rows.0.0"),
    *(bound("stem", r"\(<<value>>\)", f"1.rows.0.{index}") for index in range(1, DEGREE + 2)),
]
PARTS: PartConstants = {
    "a": (
        r"Write the third-degree Taylor polynomial for \(f\) centered at \(x = 0\)",
        [
            bound(
                "stem",
                r"Write the third-degree Taylor polynomial for \(f\) centered at "
                r"\(x = <<center>>\). Show how the table values determine the coefficients.",
            ),
        ],
    ),
    "b": (
        r"Find the upper bound on the error in approximating \(f(0.5)\) by \(P(0.5)\)"
        r" that results from using \(2\) as a bound on the magnitude of the fourth derivative",
        [
            bound(
                "stem",
                r"Let \(P\) be the third-degree Taylor polynomial for \(f\) centered at "
                r"\(x = <<center>>\). You may use \(e^{<<target>>} < <<upper>>\).",
                "0",
            ),
            bound(
                "stem",
                r"Find the upper bound on the error in approximating \(f(<<target>>)\) by "
                r"\(P(<<target>>)\) that results from using \(<<upper>>\) as a bound on the "
                "magnitude of the fourth derivative. Justify both bounds.",
                "1",
            ),
        ],
    ),
    "c": (
        r"Write the Taylor series for \(f\) centered at \(x = 0\) and evaluated at \(x = -1\)",
        [
            bound(
                "stem",
                r"Write the Taylor series for \(f\) centered at \(x = <<center>>\) and evaluated "
                r"at \(x = <<input>>\). Does this series sum to \(f(<<input>>)\)?"
                " Justify your answer.",
            ),
        ],
    ),
    "d": (
        r"Find the interval of convergence of the Taylor series for \(f\) centered at \(x = 0\)",
        [
            bound(
                "stem",
                r"Find the interval of convergence of the Taylor series for \(f\) centered at "
                r"\(x = <<center>>\). Justify your answer, including whether any endpoints require "
                "separate tests.",
            ),
        ],
    ),
}


def tex_fraction(value: Fraction) -> str:
    return rf"\frac{{{value.numerator}}}{{{value.denominator}}}"


def check_examples(part: dict[str, Any], expected: dict[str, tuple[str, str]]) -> None:
    """Check the evidence that makes each scoring example earn or miss its point."""
    need([point["id"] for point in part["rubric"]] == list(expected), "rubric point IDs and order")
    for point in part["rubric"]:
        for kind, evidence in zip(("earning", "not_earning"), expected[point["id"]], strict=True):
            need(evidence in point["examples"][kind]["response"], f"{point['id']}: {kind} example")


def check(item: dict[str, Any]) -> dict[str, dict[str, Any]]:
    values = values_of(item, SHARED, PARTS, base=BASE)
    center, value = values["center"], values["value"]
    table = item["stem"][1]
    need(table["alt"] == bc_items.table_alt(table), "table: the generated alternative text")
    need(center == 0 and value == 1, "the exponential and all its derivatives are one at zero")

    # (a) Divide the printed derivative values by factorials. Independently match
    # coefficients in P' = P through degree two with constant term exp(center).
    printed = [Fraction(bc_items.plain_option(cell)) for cell in table["rows"][0][1:]]
    coefficients = [derivative / math.factorial(k) for k, derivative in enumerate(printed)]
    recurrence = [Fraction(1)]
    for k in range(1, DEGREE + 1):
        recurrence.append(recurrence[-1] / k)
    need(coefficients == recurrence, "a: derivative table and exponential recurrence disagree")

    part_a = part_of(item, "a")
    constant, _, quadratic, cubic = coefficients
    terms = (
        rf"{constant} + x + \frac{{x^2}}{{{quadratic.denominator}}} + "
        rf"\frac{{x^3}}{{{cubic.denominator}}}"
    )
    polynomial = f"P(x) = {terms}"
    setup = r"P(x) = f(0) + f'(0)x + \frac{f''(0)x^2}{2!} + \frac{f'''(0)x^3}{3!}"
    need(part_a["answer"] == {"text": rf"\({polynomial}\)"}, "a: reference polynomial")
    need(
        [block["tex"] for block in part_a["solution"] if block["type"] == "math-display"]
        == [setup, polynomial],
        "a: the worked setup and polynomial",
    )
    check_examples(
        part_a,
        {
            "a1": (rf"\({setup}\)", r"\(P(x) = f(0) + f'(0)x + f''(0)x^2 + f'''(0)x^3\)"),
            "a2": (
                r"\(P(x) = 1 + 1x + \frac{1x^2}{2!} + \frac{1x^3}{3!}\)",
                r"\(P(x) = 0 + 1x + \frac{1x^2}{2!} + \frac{1x^3}{3!}\)",
            ),
            "a3": (rf"\({polynomial}\)", rf"\({polynomial} + \cdots\)"),
        },
    )
    a_reference = f"P(x) = {constant} + x + x^2/{quadratic.denominator} + x^3/{cubic.denominator}"
    a_record = record(
        "structural",
        a_reference,
        ["table-and-factorials", "exponential-coefficient-recurrence"],
        "0",
    )

    # (b) Compare the Lagrange formula with the exact area of the integral
    # remainder envelope, integrating the expanded cubic kernel term by term.
    part_b = part_of(item, "b")
    target, upper = values["target"], values["upper"]
    need(center < target and math.exp(float(target)) < upper, "b: the supplied exponential bound")
    distance = target - center
    remainder = upper * distance ** (DEGREE + 1) / math.factorial(DEGREE + 1)
    integrated = (
        sum(
            math.comb(3, k) * distance ** (3 - k) * (-1) ** k * distance ** (k + 1) / (k + 1)
            for k in range(4)
        )
        * upper
        / 6
    )
    need(remainder == integrated, "b: Lagrange bound and integrated envelope disagree")
    bound_tex = tex_fraction(remainder)
    error = rf"\left|f({num(target)}) - P({num(target)})\right|"
    calculation = rf"{error} \le \frac{{{upper}({tex_fraction(distance)})^4}}{{4!}} = {bound_tex}"
    need(
        part_b["answer"]
        == {
            "text": rf"The absolute error is at most \({bound_tex}\).",
            "value": fraction_text(remainder),
        },
        "b: exact reference bound",
    )
    need(part_b["solution"][1]["tex"] == calculation, "b: worked remainder bound")
    derivative_bound = rf"\left|f^{{(4)}}(t)\right| = e^t \le e^{{{num(target)}}} < {upper}"
    check_examples(
        part_b,
        {
            "b1": (
                rf"\({derivative_bound}\) for \(0 \le t \le {num(target)}\)",
                rf"\(f^{{(4)}}(0) = 1 < {upper}\)",
            ),
            "b2": (
                rf"\({calculation}\)",
                rf"\({error} \le \frac{{{upper}({tex_fraction(distance)})^3}}{{3!}}"
                rf" = {tex_fraction(upper * distance**3 / math.factorial(3))}\)",
            ),
        },
    )
    b_record = exact_part(
        fraction_text(remainder), ["lagrange-formula", "integral-remainder-envelope"]
    )

    # (c) Check the editorial equality with partial sums and the remainder estimate.
    part_c = part_of(item, "c")
    x = values["input"]
    need(x == -1, "c: the evaluation input of the alternating exponential series")
    order = 12
    partial = sum(x**n / math.factorial(n) for n in range(order + 1))
    need(
        abs(float(partial) - math.exp(float(x))) <= 1 / math.factorial(order + 1),
        "c: the reference equality agrees with the remainder estimate",
    )
    series = rf"\sum_{{n=0}}^{{\infty}} \frac{{({x})^n}}{{n!}}"
    equality = rf"e^{{{x}}} = f({x})"
    need(
        part_c["answer"] == {"text": rf"Yes. The series \({series}\) sums to \({equality}\)."},
        "c: editorial answer and Taylor series",
    )
    need(
        series in part_c["solution"][0]["text"]
        and equality in part_c["solution"][1]["text"]
        and r"\frac{1}{(n + 1)!}" in part_c["solution"][1]["text"],
        "c: the series and its equality justified by the remainder",
    )
    check_examples(
        part_c,
        {
            "c1": (rf"\({series}\)", r"\(\sum_{n=0}^{\infty} \frac{1}{n!}\)"),
            "c2": (r"\(\frac{1}{(n + 1)!}\)", "by the alternating series test"),
        },
    )

    # (d) The factorial ratio tends to zero for each fixed nonzero x, and at zero
    # all positive-degree terms vanish. The editorial record carries no number.
    part_d = part_of(item, "d")
    ratio = r"\frac{|x|}{n + 1}"
    interval = r"\((-\infty, \infty)\)"
    domain = f"The interval is {interval}. There are no finite endpoints to test."
    need(part_d["answer"] == {"text": domain}, "d: editorial interval and explanation")
    domain_work = part_d["solution"][0]["text"]
    need(
        ratio in domain_work
        and r"At \(x = 0\), all terms after the constant term are zero." in domain_work
        and interval in part_d["solution"][1]["text"],
        "d: the ratio-test argument and convergence at the center",
    )
    check_examples(
        part_d,
        {
            "d1": (rf"\({ratio} \to 0\)", r"\((-1, 1)\)"),
            "d2": ("there are no finite endpoints to test", r"\(x = -\infty\) and \(x = \infty\)"),
        },
    )

    return {
        f"{ID}/a": a_record,
        f"{ID}/b": b_record,
        f"{ID}/c": record("none"),
        f"{ID}/d": record("none"),
    }


def records() -> dict[str, dict[str, Any]]:
    return check(load_yaml(BASE / f"{ID}.yaml"))


if __name__ == "__main__":
    print(yaml.safe_dump(records(), sort_keys=False), end="")
