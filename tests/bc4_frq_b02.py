"""Independent recomputations for the four parts of BC-4 FRQ B02."""

from __future__ import annotations

from fractions import Fraction
from math import cbrt
from pathlib import Path
from typing import Any

from apcy.bc_frq import check_frq
from apcy.yamlio import load_yaml
from bc_machine_bc1 import record
from bc_machine_forms import _form_items, bound, load, need
from bc_machine_frq import PartConstants, part_of, values_of
from bc_machine_lib import bisect

ID = "bc-4-frq-b-q02"
BASE = _form_items(ID)
BLUEPRINT = Path("blueprints/calculus-bc/bc-4.yaml")
SHARED = [
    bound(
        "stem",
        r"Let \(u=x-<<shift>>\) and let \(f(x)=u^<<power>>+<<linear>>u+\frac{<<reciprocal>>}{u}\) "
        r"on its natural real domain. Let \(I=[\frac{<<left_num>>}{<<left_den>>},<<right>>]\).",
    ),
]
TASKS = {
    "a": r"Find \(f'(x)\) and the maximal open interval contained in \(I\) on which "
    r"\(f\) is decreasing.",
    "b": r"Find \(f''(x)\) and the maximal open interval in the domain of \(f\) on which "
    r"\(f\) is concave down.",
    "c": r"Find the absolute minimum value of \(f\) on \(I\).",
    "d": r"Give the \(x\)-coordinate of the vertical asymptote of the graph of \(f\).",
}
PARTS: PartConstants = {
    letter: (task, [bound("stem", task + " Justify your answer.")])
    for letter, task in TASKS.items()
}


def _derivative_candidates(
    low: Fraction, high: Fraction, linear: Fraction, reciprocal: Fraction
) -> tuple[Fraction, tuple[Fraction, ...]]:
    """Find the turning point in u and evaluate the closed-interval candidates."""

    # On positive u, 2u increases and -reciprocal/u² increases, so a zero is unique.
    def slope(u: Fraction) -> Fraction:
        return 2 * u + linear - reciprocal / u**2

    need(slope(low) < 0 < slope(high), "a/c: an interior turning point must separate the signs")
    turn = Fraction(bisect(slope, low, high, steps=48)).limit_denominator()
    need(low < turn < high and slope(turn) == 0, "a/c: confirm the turning point exactly")
    return turn, tuple(u**2 + linear * u + reciprocal / u for u in (low, turn, high))


def _secants_and_lower_bound(
    low: Fraction, high: Fraction, linear: Fraction, reciprocal: Fraction
) -> tuple[Fraction, Fraction]:
    """Recover the transition and minimum using algebra on the original function."""
    # Seek F(u)=(u-s)^2 + (linear+2s)u + reciprocal/u - s² with the
    # last two u-dependent terms balanced at u=s. The equation for s is a
    # monic integer cubic for these inputs, so any rational s is integral.
    need(
        (linear / 2).denominator == (reciprocal / 2).denominator == 1,
        "a/c: the balance equation must have integer coefficients",
    )
    candidates = [
        s for s in range(1, int(reciprocal / 2) + 1) if (linear + 2 * s) * s**2 == reciprocal
    ]
    need(len(candidates) == 1, "a/c: the positive quadratic-reciprocal balance is unique")
    turn = Fraction(candidates[0])
    need(low < turn < high, "a/c: the algebraic balance lies inside the interval")
    # A secant between positive u and v has slope u+v+linear-reciprocal/(uv).
    # Relative to the balance, both variable terms are smaller for u<v<=s
    # and both are larger for s<=u<v. This gives the maximal decreasing interval.
    # AM-GM gives (linear+2s)u + reciprocal/u >= 2(linear+2s)s.
    return turn, 2 * (linear + 2 * turn) * turn - turn**2


def _concavity(linear: Fraction, reciprocal: Fraction) -> Fraction:
    # Method 1: f'' = 2(1 + reciprocal/u³). The zero separates the two
    # signs on the negative branch, and the positive branch has positive f''.
    zero = Fraction(cbrt(-reciprocal)).limit_denominator()
    need(zero < 0 and zero**3 == -reciprocal, "b: confirm the exact concavity transition")

    # Method 2: compare consecutive secants with nodes t/2, t, 2t. In general
    # their second divided difference is 1 + reciprocal/(u*v*w), so the sign
    # for any triple wholly on one side of the transition is decided by the
    # product of its nodes. This recovers the transition without differentiating.
    def second_divided_difference(t: int) -> Fraction:
        nodes = (Fraction(t, 2), Fraction(t), Fraction(2 * t))
        a, b, c = nodes
        fa, fb, fc = (u**2 + linear * u + reciprocal / u for u in nodes)
        return ((fc - fb) / (c - b) - (fb - fa) / (b - a)) / (c - a)

    crosses = [t for t in range(-int(reciprocal), 0) if second_divided_difference(t) == 0]
    need(crosses == [zero], "b: derivative and consecutive secants must find the same boundary")
    return zero


def _pole(shift: Fraction, linear: Fraction, reciprocal: Fraction) -> Fraction:
    # The polynomial in u tends to zero as u -> 0, and the nonzero
    # reciprocal term tends to signed infinities from the two sides.
    reciprocal_pole = shift
    # Independently collect the numerator over x-shift and use the rational
    # function criterion: a simple denominator zero and no numerator zero.
    offset = -shift
    coefficients = (
        1,
        3 * offset + linear,
        3 * offset**2 + 2 * linear * offset,
        offset**3 + linear * offset**2 + reciprocal,
    )
    rational_pole = -offset
    numerator = Fraction(0)
    for coefficient in coefficients:
        numerator = numerator * rational_pole + coefficient
    need(
        reciprocal_pole == rational_pole and numerator == reciprocal > 0,
        "d: the rational form must have an uncancelled pole with the same one-sided signs",
    )
    return rational_pole


def _tex(value: Fraction) -> str:
    if value.denominator == 1:
        return str(value)
    return rf"\frac{{{value.numerator}}}{{{value.denominator}}}"


def _interval_answer(part: dict[str, Any], left: Fraction, right: Fraction, derivative: str) -> str:
    interval = rf"\(({_tex(left)},{_tex(right)})\)"
    need(
        part["answer"]
        == {
            "interval": [str(left), str(right)],
            "text": rf"\({derivative}\). The maximal open interval is {interval}.",
        },
        f"{part['part']}: the reference derivative and open interval must match the computation",
    )
    return interval


def _check_scoring(
    item: dict[str, Any],
    evidence: dict[str, tuple[str, ...]],
    rejected: dict[str, str],
) -> None:
    """Keep the reviewed scoring examples tied to their mathematical evidence."""
    for part in item["parts"]:
        for point in part["rubric"]:
            point_id = point["id"]
            dependency = {"rule": "follows", "point": "c1"} if point_id == "c2" else None
            need(point.get("depends") == dependency, f"{point_id}: the scoring dependency changed")
            examples = point["examples"]
            need(
                all(fragment in examples["earning"]["response"] for fragment in evidence[point_id]),
                f"{point_id}: the earning example lost its mathematical evidence",
            )
            need(
                rejected[point_id] in examples["not_earning"]["response"],
                f"{point_id}: the non-earning example lost its intended error",
            )


def check(item: dict[str, Any]) -> dict[str, dict[str, Any]]:
    need(item["id"] == ID, "the item ID differs from this check's")
    values = values_of(item, SHARED, PARTS, base=BASE)
    plan = next(slot for slot in load_yaml(BLUEPRINT)["frq"] if slot["id"] == ID)
    problems = check_frq(item, plan, BASE)
    need(not problems, "; ".join(f"{p.where}: {p.measured}" for p in problems))

    shift, linear, reciprocal = (values[name] for name in ("shift", "linear", "reciprocal"))
    need(
        values["power"] == 2 and linear > 0 and reciprocal > 0, "the bound terms must fit the model"
    )
    need(values["left_den"] != 0, "the left endpoint must be defined")
    left = values["left_num"] / values["left_den"]
    right = values["right"]
    need(shift < left < right, "a/c: I must lie wholly in the positive-u branch")

    low, high = left - shift, right - shift
    turn, candidates = _derivative_candidates(low, high, linear, reciprocal)
    alt_turn, lower_bound = _secants_and_lower_bound(low, high, linear, reciprocal)
    need(turn == alt_turn, "a: derivative signs and exact secants must agree")
    minimum = min(candidates)
    need(
        minimum == lower_bound == candidates[1] and candidates.count(minimum) == 1,
        "c: the candidate comparison and the attained lower bound must agree",
    )

    turn_x = shift + turn
    concavity_start = shift + _concavity(linear, reciprocal)
    pole = _pole(shift, linear, reciprocal)
    first = rf"f'(x)=2u+{linear}-\frac{{{reciprocal}}}{{u^2}}"
    second = rf"f''(x)=2+\frac{{{2 * reciprocal}}}{{u^3}}"
    a_interval = _interval_answer(part_of(item, "a"), left, turn_x, first)
    b_interval = _interval_answer(part_of(item, "b"), concavity_start, pole, second)
    need(
        part_of(item, "c")["answer"]
        == {
            "value": str(minimum),
            "text": rf"The absolute minimum value is \({_tex(minimum)}\), "
            rf"attained at \(x={turn_x}\).",
        },
        "c: the reference must give the minimum value and its location",
    )
    need(
        part_of(item, "d")["answer"]
        == {
            "value": str(pole),
            "text": rf"The vertical asymptote is \(x={pole}\).",
        },
        "d: the reference must give the vertical asymptote",
    )

    endpoint_values = tuple(
        rf"\(f({_tex(x)})={_tex(value)}\)"
        for x, value in zip((left, turn_x, right), candidates, strict=True)
    )
    right_limit = rf"\(\lim_{{x\to {pole}^{{+}}}} f(x)=+\infty\)"
    left_limit = rf"\(\lim_{{x\to {pole}^{{-}}}} f(x)=-\infty\)"
    required_work = {
        "a": (rf"\({first}=", a_interval),
        "b": (rf"\({second}=", b_interval),
        "c": endpoint_values,
        "d": (right_limit,),
    }
    for letter, fragments in required_work.items():
        solution = " ".join(block["text"] for block in part_of(item, letter)["solution"])
        need(
            all(fragment in solution for fragment in fragments), f"{letter}: the worked key changed"
        )

    _check_scoring(
        item,
        {
            "a1": (rf"\({first}\)",),
            "a2": (f"decreases on {a_interval}", rf"sign of \(x-{turn_x}\)"),
            "b1": (rf"\({second}\)",),
            "b2": (rf"\(x<{concavity_start}\)", rf"\(x>{pole}\)", rf"\({second}>0\)"),
            "b3": (f"concave down on {b_interval}", rf"\({second}<0\)"),
            "c1": (rf"\({_tex(minimum)}\)",),
            "c2": endpoint_values,
            "d1": (rf"\(x={pole}\)",),
            "d2": (left_limit,),
        },
        {
            "a1": first.replace(r"-\frac", r"+\frac"),
            "a2": rf"\(f'(x)<0\) at \(x={_tex((left + turn_x) / 2)}\)",
            "b1": second.replace(f"{{{2 * reciprocal}}}", f"{{{reciprocal}}}"),
            "b2": rf"For \(x>{pole}\), \(u>0\)",
            "b3": rf"the answer is \(({concavity_start - shift},0)\)",
            "c1": rf"occurs at \(x={turn_x}\)",
            "c2": rf"\(f'({turn_x})=0\) and {endpoint_values[1]}",
            "d1": r"\(x=0\)",
            "d2": rf"denominator is zero at \(x={pole}\)",
        },
    )

    return {
        f"{ID}/a": record("exact", f"({left}, {turn_x})", ["derivative-sign", "secant-sign"], "0"),
        f"{ID}/b": record(
            "exact",
            f"({concavity_start}, {pole})",
            ["second-derivative-sign", "second-divided-differences"],
            "0",
        ),
        f"{ID}/c": record(
            "exact", str(minimum), ["closed-interval-candidates", "attained-am-gm-bound"], "0"
        ),
        f"{ID}/d": record(
            "exact", str(pole), ["reciprocal-one-sided-limit", "rational-noncancellation"], "0"
        ),
    }


def records() -> dict[str, dict[str, Any]]:
    return check(load(ID))
