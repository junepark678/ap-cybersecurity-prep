"""Independent recomputations for BC-3 FRQ B Q01 and its table."""

from __future__ import annotations

from fractions import Fraction
from typing import Any

import yaml
from apcy.bc_items import table_alt
from bc_machine_bc1 import record
from bc_machine_forms import _form_items, bound, load, need
from bc_machine_frq import PartConstants, part_of, piece_value, values_of

ID = "bc-3-frq-b-q01"
SHARED = [
    bound(
        "stem",
        r"Let \(P(t)\) be the rate at which a volume changes, in liters per minute, where "
        r"\(t\) is elapsed time in minutes. The function \(P\) is continuous on "
        "the interval shown.",
    ),
    bound("stem", "Time (minutes)", "1.columns.0"),
    *(bound("stem", rf"\(<<t{i}>>\)", f"1.columns.{i + 1}") for i in range(4)),
    bound("stem", "Rate of change (liters per minute)", "1.rows.0.0"),
    *(bound("stem", rf"\(<<p{i}>>\)", f"1.rows.0.{i + 1}") for i in range(4)),
]
IVT = r"Explain why there must be a time \(c\) with "
MVT = r"Explain why there is a time \(d\) with "
TRAPEZOID = (
    r"Estimate the change in volume from \(t=0\) to \(t=10\) "
    "by modeling the rate as linear between consecutive entries"
)
PARTS: PartConstants = {
    "a": (
        IVT + r"\(3 < c < 7\) such that \(P(c)=8\).",
        [bound("stem", IVT + r"\(<<t1>> < c < <<t2>>\) such that \(P(c)=<<target>>\).")],
    ),
    "b": (
        MVT + r"\(0 < d < 10\) such that \(P'(d)=\frac{1}{2}\).",
        [
            bound(
                "stem",
                r"For this part, assume also that \(P\) is differentiable on \((<<t0>>,<<t3>>)\).",
                "0",
            ),
            bound(
                "stem",
                MVT + r"\(<<t0>> < d < <<t3>>\) such that "
                r"\(P'(d)=\frac{<<slope_numerator>>}{<<slope_denominator>>}\).",
                "1",
            ),
        ],
    ),
    "c": (
        TRAPEZOID,
        [
            bound(
                "stem",
                r"Estimate the change in volume from \(t=<<t0>>\) to \(t=<<t3>>\) "
                "by modeling the rate as linear between consecutive entries. "
                "Show the contribution from each subinterval and include units.",
            )
        ],
    ),
    "d": (
        r"Interpret the table entry \(P(3)=10\) in terms of the volume",
        [
            bound(
                "stem",
                r"Interpret the table entry \(P(<<t1>>)=<<p1>>\) in terms of the volume, "
                "including units.",
            )
        ],
    ),
}


def _check_ivt(
    part: dict[str, Any], t1: Fraction, t2: Fraction, p1: Fraction, p2: Fraction, target: Fraction
) -> None:
    # The opposite signs certify the IVT. Solving on the secant checks the placement
    # independently without assigning a time to the unknown function P.
    need((p1 - target) * (p2 - target) < 0, "a: target must be strictly between the endpoint rates")
    secant_crossing = t1 + (target - p1) / ((p2 - p1) / (t2 - t1))
    need(t1 < secant_crossing < t2, "a: the secant crosses the target inside the interval")

    conclusion = rf"\({t1} < c < {t2}\) and \(P(c)={target}\)."
    need(
        part["answer"]
        == {
            "text": "By the Intermediate Value Theorem, there is a time "
            r"\(c\) with " + conclusion
        },
        "a: reference gives the interior IVT conclusion",
    )
    solution = part["solution"][0]["text"]
    need(
        all(
            phrase in solution
            for phrase in (
                rf"continuous on \([{t1},{t2}]\)",
                rf"P({t1})={p1}",
                rf"P({t2})={p2}",
                conclusion,
            )
        ),
        "a: solution uses the correct continuity interval, endpoints and conclusion",
    )
    need(
        part["rubric"][1]["depends"] == {"rule": "requires", "point": "a1"},
        "a: the IVT conclusion requires the hypotheses and endpoint values",
    )


def _check_mvt(
    part: dict[str, Any], times: list[Fraction], rates: list[Fraction], target: Fraction
) -> None:
    t0, t3, p0, p3 = times[0], times[-1], rates[0], rates[-1]
    secant = (p3 - p0) / (t3 - t0)
    # Average the slopes of the three secants weighted by their elapsed time.
    weights = [(right - left) / (t3 - t0) for left, right in zip(times, times[1:])]
    slopes = [
        (p_right - p_left) / (right - left)
        for left, right, p_left, p_right in zip(times, times[1:], rates, rates[1:])
    ]
    need(
        secant == sum(w * slope for w, slope in zip(weights, slopes, strict=True)) == target,
        "b: endpoint secant, weighted secants and target must agree",
    )
    tex = rf"\frac{{{target.numerator}}}{{{target.denominator}}}"
    need(
        part["answer"]
        == {
            "text": rf"By the Mean Value Theorem, there is a time \(d\) "
            rf"with \({t0} < d < {t3}\) and \(P'(d)={tex}\)."
        },
        "b: reference gives the derivative value at an interior point",
    )
    solution = part["solution"][0]["text"]
    quotient = rf"\frac{{{p3}-{p0}}}{{{t3}-{t0}}}={tex}"
    need(
        all(
            phrase in solution
            for phrase in (
                rf"continuous on \([{t0},{t3}]\)",
                rf"differentiable on \(({t0},{t3})\)",
                rf"in \(({t0},{t3})\)",
                quotient,
            )
        ),
        "b: solution uses the correct MVT hypotheses, secant and open interval",
    )
    need(
        part["rubric"][1]["depends"] == {"rule": "requires", "point": "b1"},
        "b: the MVT application requires the stated hypotheses",
    )


def _check_trapezoids(
    part: dict[str, Any], times: list[Fraction], rates: list[Fraction], table: dict[str, Any]
) -> dict[str, Any]:
    segments = list(zip(times, times[1:], rates, rates[1:]))
    areas = [(right - left) * (p_left + p_right) / 2 for left, right, p_left, p_right in segments]
    total = sum(areas)

    # Midpoint integration of the linear interpolant, using the displayed data.
    vertices = [
        (Fraction(time[2:-2]), Fraction(rate[2:-2]))
        for time, rate in zip(table["columns"][1:], table["rows"][0][1:], strict=True)
    ]
    integral = sum(
        (right - left) * piece_value(vertices, (left + right) / 2)
        for (left, _), (right, _) in zip(vertices, vertices[1:])
    )
    need(total == integral, "c: the trapezoid areas and midpoint integral must agree")
    answer_text = f"The volume increased by approximately {total} liters."
    need(
        part["answer"] == {"value": str(total), "text": answer_text},
        "c: reference gives the computed volume increase in liters",
    )
    terms = [
        rf"\frac{{{right - left}}}{{2}}({p_left}+{p_right})"
        for left, right, p_left, p_right in segments
    ]
    formula = "+".join(terms)
    solution = part["solution"]
    need(
        solution[1]["tex"] == f"{formula}={total}" and solution[2]["text"] == answer_text,
        "c: solution gives the bound trapezoids and the correct total with units",
    )
    c1, c2, c3 = part["rubric"]
    need(
        c1["examples"]["earning"]["response"] == rf"\({formula}\)",
        "c1: the earning example shows the bound trapezoids",
    )
    need(
        c2["depends"] == {"rule": "follows", "point": "c1"}
        and c3["depends"] == {"rule": "follows", "point": "c2"}
        and c3["units"] == "liters",
        "c: arithmetic and units must allow follow-through",
    )
    return record("exact", str(total), ["trapezoid-areas", "linear-interpolant-midpoints"], "0")


def check(item: dict[str, Any]) -> dict[str, dict[str, Any]]:
    need(item["id"] == ID, "the item ID differs from this check's")
    values = values_of(item, SHARED, PARTS, base=_form_items(ID))
    times = [values[f"t{i}"] for i in range(4)]
    rates = [values[f"p{i}"] for i in range(4)]
    need(all(left < right for left, right in zip(times, times[1:])), "times must increase")
    table = item["stem"][1]
    need(table["alt"] == table_alt(table), "the accessible table must agree with its cells")

    _check_ivt(part_of(item, "a"), times[1], times[2], rates[1], rates[2], values["target"])
    denominator = values["slope_denominator"]
    need(denominator != 0, "b: the derivative target must be defined")
    _check_mvt(part_of(item, "b"), times, rates, values["slope_numerator"] / denominator)
    volume = _check_trapezoids(part_of(item, "c"), times, rates, table)

    # A direct parameter lookup and a lookup by the displayed time give the same rate.
    time, rate = times[1], rates[1]
    column = table["columns"].index(rf"\({time}\)")
    need(Fraction(table["rows"][0][column][2:-2]) == rate > 0, "d: read a positive rate at t1")
    interpretation = f"At {time} minutes, the volume is increasing at {rate} liters per minute."
    part_d = part_of(item, "d")
    need(
        part_d["answer"] == {"text": interpretation}
        and part_d["solution"][0]["text"] == interpretation
        and part_d["rubric"][1]["units"] == "liters per minute",
        "d: interpretation must give the instantaneous increase, time, rate and units",
    )
    return {f"{ID}/{letter}": volume if letter == "c" else record("none") for letter in PARTS}


def records() -> dict[str, dict[str, Any]]:
    return check(load(ID))


if __name__ == "__main__":
    print(yaml.safe_dump(records(), sort_keys=False), end="")
