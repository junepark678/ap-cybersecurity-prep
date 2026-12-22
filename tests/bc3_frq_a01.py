"""Recompute the BC-3 service-cart FRQ from its bound stem and calculator inputs."""

from __future__ import annotations

import math
from copy import deepcopy
from fractions import Fraction
from pathlib import Path
from typing import Any

import bc_mutations
import pytest
import yaml
from apcy import bc_calc_expr, bc_frq
from apcy.yamlio import load_yaml
from bc_machine_bc1 import num, record
from bc_machine_forms import CheckFailure, bound, need
from bc_machine_frq import PartConstants, decimal_part, filled, follow, part_of, values_of
from bc_machine_lib import bisect, derivative, gauss_kronrod, round_half, rounded_text

ID = "bc-3-frq-a-q01"
BASE = Path("items/calculus-bc/bc-3")
PATH = BASE / f"{ID}.yaml"
MODEL = "x^<<v_power>>-<<v_b>>*x+<<v_c>>"
SHARED = [
    bound(
        "stem",
        r"A service cart moves along a straight aisle in a greenhouse. Its velocity \(v(t)\), in "
        r"meters per second, \(t\) seconds after it leaves the propagation bench, is modeled by "
        r"\(v(t)=t^<<v_power>>-<<v_b>>t+<<v_c>>\) for \(<<t_start>>\le t\le <<t_end>>\).",
        "0",
    )
]
FIRST = "Find the first time when the cart is momentarily at rest."
SECONDS = " Give your answer to the nearest thousandth of a second."
DECIMAL = " Give your answer to the nearest thousandth."
DIRECTIONS = (
    r"On the open interval \(0 < t < 4\), when is the cart moving in the positive direction, "
    "and when is it moving in the negative direction? At what times does it change direction?"
)
DISPLACEMENT = "Find the cart’s displacement, in meters, from "
ACCELERATION = "Find the cart’s acceleration at "
PARTS: PartConstants = {
    "a": (FIRST, [bound("stem", FIRST + SECONDS), bound("path", MODEL)]),
    "b": (
        DISPLACEMENT + r"\(t=0\) to \(t=4\).",
        [
            bound("stem", DISPLACEMENT + r"\(t=<<t_start>>\) to \(t=<<t_end>>\)." + DECIMAL),
            bound("path", MODEL),
        ],
    ),
    "c": (
        DIRECTIONS,
        [
            bound(
                "stem",
                DIRECTIONS.replace("0 < t < 4", "<<t_start>> < t < <<t_end>>")
                + " Justify your answers.",
            )
        ],
    ),
    "d": (
        ACCELERATION + r"\(t=2\) seconds, in meters per second squared.",
        [
            bound(
                "stem",
                ACCELERATION + r"\(t=<<accel_time>>\) seconds, in meters per second squared. "
                "Show your setup and give your answer to the nearest thousandth.",
            ),
            bound("path", MODEL),
        ],
    ),
}


def _examples(point: dict[str, Any], earning: str, rejected: str, *, reason: str) -> None:
    examples = point["examples"]
    need(
        examples["earning"]["response"] == earning
        and examples["not_earning"]["response"] == rejected
        and examples["earning"]["verdict"].startswith("Earned:")
        and examples["not_earning"]["verdict"].startswith("Not earned:")
        and reason in examples["not_earning"]["verdict"],
        f"{point['id']}: rubric examples and verdicts must match the computed evidence",
    )


def _check_rest(
    part: dict[str, Any],
    lo: Fraction,
    hi: Fraction,
    linear: Fraction,
    constant: Fraction,
    expr: str,
) -> tuple[dict[str, Any], tuple[Fraction, Fraction], tuple[float, float]]:
    # The quadratic formula gives both exact roots. Bisection of the typed function on
    # the two halves of the time interval recovers them without using the discriminant.
    square = linear**2 - 4 * constant
    need(square > 0, "a: two distinct roots")
    discriminant = Fraction(math.isqrt(square.numerator), math.isqrt(square.denominator))
    need(discriminant**2 == square, "a: the draft has exact rational roots")
    first, second = (linear - discriminant) / 2, (linear + discriminant) / 2
    split = (lo + hi) / 2
    need(lo < first < split < second < hi, "a: each half of the time interval contains a root")

    step = follow(part, "root", expr)
    need(step["interval"] == [num(lo), num(split)], "a: the path brackets the first stop only")
    velocity = bc_calc_expr.compile_expr(step["expr"])
    lower, upper = map(float, step["interval"])
    need(velocity(lower) * velocity(upper) < 0, "a: the root step must bracket a sign change")
    early = bisect(velocity, lower, upper)
    late = bisect(velocity, upper, float(hi))
    need(
        abs(late - float(second)) <= 1e-9,
        "a: the independent root finders disagree at the later stop",
    )
    value = rounded_text(early)
    need(
        step["reads"] == f"first time at rest in seconds, {value} to 3 decimal places",
        "a: calculator must read the first stop in seconds",
    )
    result = decimal_part(part, float(first), early, ["quadratic-formula", "typed-bisection"], None)

    first_tex, second_tex = map(num, (first, second))
    polynomial = f"t^2-{num(linear)}t+{num(constant)}"
    equation = rf"\({polynomial}=0\)"
    factor = f"(t-{num(first)})(t-{num(second)})"
    answer = rf"The cart is first momentarily at rest at approximately \(t={value}\) seconds."
    need(
        part["answer"]["text"] == answer
        and part["solution"][1]["tex"] == f"{polynomial}={factor}=0"
        and part["solution"][2]["text"]
        == rf"The zeros in the modeled interval are \(t={first_tex}\) and \(t={second_tex}\). "
        + answer,
        "a: solution must find both roots and identify the first",
    )
    a1, a2 = part["rubric"]
    need(
        equation in a1["earns"]
        and a2["depends"] == {"rule": "requires", "point": "a1"}
        and rf"\(t={value}\)" in a2["earns"],
        "a: the earliest root requires the velocity equation",
    )
    _examples(a1, equation, "Set the cart’s position equal to zero.", reason="tests location")
    _examples(
        a2,
        equation + rf" gives zeros at \(t={first_tex}\) and \(t={second_tex}\). "
        rf"The first is at approximately \(t={value}\) seconds.",
        equation + rf", so the first stop is at \(t={rounded_text(late)}\) seconds.",
        reason="later stop",
    )
    return result, (first, second), (early, late)


def _check_displacement(
    part: dict[str, Any],
    lo: Fraction,
    hi: Fraction,
    linear: Fraction,
    constant: Fraction,
    expr: str,
) -> dict[str, Any]:
    step = follow(part, "integral", expr)
    need(
        (step["from"], step["to"]) == (num(lo), num(hi)), "b: the path uses the full time interval"
    )

    def other_terms(t: Fraction) -> Fraction:
        return -linear * t**2 / 2 + constant * t

    cubic_difference = hi**3 - lo**3
    displacement = cubic_difference / 3 + other_terms(hi) - other_terms(lo)
    numerical = gauss_kronrod(
        bc_calc_expr.compile_expr(step["expr"]), float(step["from"]), float(step["to"])
    )
    premature = round_half(1 / 3) * float(cubic_difference) + float(
        other_terms(hi) - other_terms(lo)
    )
    result = decimal_part(
        part,
        float(displacement),
        numerical,
        ["exact-antiderivative", "typed-quadrature"],
        premature,
    )
    need(
        step["reads"] == f"signed displacement in meters, {numerical:.7f} to 7 decimal places",
        "b: the readout must report the signed integral in meters",
    )
    value, early = rounded_text(float(displacement)), rounded_text(premature)
    integral = rf"\int_{num(lo)}^{num(hi)} v(t)\,dt"
    primitive = rf"\frac{{t^3}}{{3}}-{num(linear / 2)}t^2+{num(constant)}t"
    exact = rf"\frac{{{displacement.numerator}}}{{{displacement.denominator}}}"
    answer = rf"The cart’s displacement is approximately \({value}\) meters."
    arithmetic = (
        lo == 0
        and hi == 4
        and linear == Fraction(41252, 10000)
        and constant == Fraction(33756, 10000)
    )
    need(
        part["answer"]["text"] == answer
        and part["solution"][0]["tex"]
        == integral + rf"=\left[{primitive}\right]_{num(lo)}^{num(hi)}"
        and (
            not arithmetic
            or (
                part["solution"][1]["tex"]
                == (
                    rf"-{num(linear / 2)}({num(hi**2 - lo**2)})+"
                    rf"{num(constant)}({num(hi-lo)})=-33.0016+13.5024=-19.4992"
                )
                and part["solution"][2]["tex"]
                == (
                    rf"\frac{{{num(cubic_difference)}}}{{3}}-19.4992={exact}="
                    rf"1.834133\ldots\approx {value}"
                )
            )
        )
        and part["solution"][3]["text"] == answer,
        "b: solution must show the signed integral, endpoint terms, and correct arithmetic",
    )
    b1, b2 = part["rubric"]
    need(
        rf"\({integral}\)" in b1["earns"]
        and b2["depends"] == {"rule": "requires", "point": "b1"}
        and b2["units"] == "meters"
        and rf"\({value}\) meters" in b2["earns"]
        and rf"\({early}\) meters" in b2["not_earned"]
        and "correct signed integral with an arithmetic error" in b2["not_earned"]
        and "earns b1 but not b2" in b2["not_earned"],
        "b: the displacement with units needs the signed integral and full precision",
    )
    _examples(
        b1, rf"\({integral}\)", rf"\({integral.replace('v(t)', '|v(t)|')}\)", reason="distance"
    )
    _examples(
        b2,
        rf"\({integral}\approx {value}\) meters.",
        rf"\({integral}\approx {early}\) meters.",
        reason="coefficient early",
    )
    return result


def _check_directions(
    part: dict[str, Any],
    lo: Fraction,
    hi: Fraction,
    roots: tuple[Fraction, Fraction],
    numerical_roots: tuple[float, float],
    expr: str,
) -> None:
    # Factor signs give the directions exactly. Independently evaluate the typed polynomial
    # between the numerically located roots. Continuity keeps each sign until the next root.
    first, second = roots
    ends = (lo, first, second, hi)
    midpoints = [(left + right) / 2 for left, right in zip(ends, ends[1:])]
    factored = [(time - first) * (time - second) for time in midpoints]
    numeric_ends = (float(lo), *numerical_roots, float(hi))
    velocity = bc_calc_expr.compile_expr(expr)
    sampled = [velocity((left + right) / 2) for left, right in zip(numeric_ends, numeric_ends[1:])]
    need(
        all(
            abs(float(value) - other) <= 1e-9
            for value, other in zip(factored, sampled, strict=True)
        ),
        "c: the interval sign methods disagree",
    )
    need(factored[0] > 0 > factored[1] and factored[2] > 0, "c: both zeros reverse the motion")
    lo_tex, first, second, hi_tex = map(num, ends)
    left, middle, right = (
        rf"\(({lo_tex},{first})\)",
        rf"\(({first},{second})\)",
        rf"\(({second},{hi_tex})\)",
    )
    turns = rf"\(t={first}\) and \(t={second}\)"
    directions = (
        f"The cart moves in the positive direction on {left} and {right} "
        f"and in the negative direction on {middle}."
    )
    reversal = f"It changes direction at {turns} seconds."
    factor = f"(t-{first})(t-{second})"
    need(
        part["answer"] == {"text": f"{directions} {reversal}"},
        "c: reference direction and reversals",
    )
    solution = part["solution"][0]["text"]
    need(
        all(
            phrase in solution
            for phrase in (
                rf"\(v(t)={factor}\)",
                rf"\(t<{first}\)",
                rf"\(t>{second}\)",
                rf"\({first}<t<{second}\)",
                directions.replace("The cart", "the cart", 1),
                f"The signs switch at both zeros, so it changes direction at {turns} seconds.",
            )
        ),
        "c: solution must explain all signs and both reversals",
    )
    c1, c2, c3 = part["rubric"]
    need(
        f"positive motion on {left} and {right} and negative motion on {middle}" in c1["earns"]
        and "nearest thousandth" in c1["earns"]
        and "inconsistent with the zero to the reported precision" in c1["not_earned"]
        and turns in c2["earns"]
        and rf"t={round_half(float(first), 3):.3f}" in c2["earns"]
        and "velocity changes sign at each time" in c2["earns"]
        and c2["depends"] == {"rule": "requires", "point": "c1"}
        and "testing within each interval" in c3["earns"]
        and "depends" not in c3,
        "c: the rubric distinguishes directions, reversals, and evidence for the signs",
    )
    _examples(
        c1,
        (
            f"Positive on \\((0,{round_half(float(first), 3):.3f})\\) and "
            f"\\(({second},4)\\), negative on "
            f"\\(({round_half(float(first), 3):.3f},{second})\\)."
        ),
        rf"Positive on {left}, negative on \(({first},{hi_tex})\).",
        reason="final positive interval",
    )
    _examples(
        c2,
        (
            rf"On \((0,{round_half(float(first), 3):.3f})\), "
            rf"\(({round_half(float(first), 3):.3f},{second})\), and {right}, "
            r"the signs of velocity are \(+,-,+\). "
            f"It reverses at \\(t={round_half(float(first), 3):.3f}\\) "
            f"and \\(t={second}\\) because velocity changes sign at both times."
        ),
        rf"The cart changes direction at {turns} because \(v({first})=v({second})=0\).",
        reason="zero alone",
    )
    example_times = [lo + (hi - lo) * Fraction(n, 8) for n in (1, 4, 7)]
    need(
        all(left < t < right for left, t, right in zip(ends, example_times, ends[1:])),
        "c: each rubric test time must lie within its sign interval",
    )
    r1, r2 = roots
    samples = [rf"\(v({num(t)})={num((t - r1) * (t - r2))}\)" for t in example_times]
    _examples(
        c3,
        rf"The continuous function \(v(t)={factor}\) has zeros only at \({first}\) and "
        rf"\({second}\). The test values {samples[0]}, {samples[1]}, and {samples[2]} "
        "give the signs on the successive intervals.",
        r"The velocity signs are \(+,-,+\) on the successive intervals.",
        reason="no evidence",
    )


def _check_acceleration(
    part: dict[str, Any],
    lo: Fraction,
    hi: Fraction,
    time: Fraction,
    linear: Fraction,
    constant: Fraction,
    expr: str,
) -> dict[str, Any]:
    step = follow(part, "derivative", expr)
    need(lo < time < hi and step["at"] == num(time), "d: the path evaluates at the requested time")
    analytic = 2 * time - linear
    sampled = derivative(bc_calc_expr.compile_expr(step["expr"]), float(step["at"]))
    result = decimal_part(
        part, float(analytic), sampled, ["power-rule", "typed-centered-differences"], None
    )
    unit = "meters per second squared"
    when, value = num(time), rounded_text(float(analytic))
    need(
        step["reads"] == f"acceleration in {unit} at t = {when}, {value} to 3 decimal places"
        and abs(float(value) - sampled) < 0.0005,
        "d: the derivative readout and units",
    )
    answer = rf"The cart’s acceleration at \(t={when}\) is \({value}\) {unit}."
    need(
        part["answer"]["text"] == answer
        and part["solution"][0]["tex"]
        == rf"a(t)=v'(t)=2t-{num(linear)},\qquad a({when})={num(analytic)}"
        and part["solution"][1]["text"] == answer,
        "d: the solution shows velocity differentiation and the acceleration with units",
    )
    d1, d2 = part["rubric"]
    need(
        rf"\(v'({when})\)" in d1["earns"]
        and rf"\({value}\)" in d1["earns"]
        and "bare value" in d1["not_earned"]
        and d2["units"] == unit
        and d2["depends"] == {"rule": "follows", "point": "d1"}
        and "even if its value is incorrect" in d2["earns"],
        "d: the answer point includes the derivative setup and the units allow follow-through",
    )
    velocity = time**2 - linear * time + constant
    _examples(
        d1,
        rf"\(a({when})=v'({when})=2({when})-{num(linear)}\approx {value}\)",
        rf"\(v({when})={num(velocity)}\)",
        reason="velocity in place of its derivative",
    )
    _examples(
        d2,
        rf"My acceleration at \(t={when}\) is \({rounded_text(float(value) + 0.001)}\) {unit}.",
        rf"The acceleration at \(t={when}\) is \({value}\) meters per second.",
        reason="velocity units",
    )
    return result


def check(item: dict[str, Any]) -> dict[str, dict[str, Any]]:
    need(item["id"] == ID, "the item ID differs from this check’s")
    need(
        item["scenario"]
        == {
            "setting": "greenhouse service-cart aisle",
            "objects": ["service cart", "propagation bench"],
        },
        "the scenario differs from the greenhouse cart draft",
    )
    values = values_of(item, SHARED, PARTS, base=BASE)
    need(values["v_power"] == 2, "the model must be quadratic")
    lo, hi, linear, constant = (values[k] for k in ("t_start", "t_end", "v_b", "v_c"))
    expr = filled(MODEL, values)
    a, roots, numeric_roots = _check_rest(part_of(item, "a"), lo, hi, linear, constant, expr)
    b = _check_displacement(part_of(item, "b"), lo, hi, linear, constant, expr)
    _check_directions(part_of(item, "c"), lo, hi, roots, numeric_roots, expr)
    d = _check_acceleration(
        part_of(item, "d"), lo, hi, values["accel_time"], linear, constant, expr
    )
    return {f"{ID}/a": a, f"{ID}/b": b, f"{ID}/c": record("none"), f"{ID}/d": d}


def records() -> dict[str, dict[str, Any]]:
    return check(load_yaml(PATH))


@pytest.mark.parametrize("letter", [None, *PARTS], ids=["shared", *PARTS])
def test_rejects_mutated_stem_numbers_roles_and_tasks(letter: str | None) -> None:
    original = load_yaml(PATH)
    if letter is None:
        scope = bc_frq.shared_scope(original)
        scope["params"] = original["params"]
        scope["task"] = original["stem"][0]["text"]
    else:
        part = part_of(original, letter)
        scope = bc_frq.part_scope(original, part)
        scope["params"] = {**original["params"], **part["params"]}

    mutants = list(bc_mutations.mutants(scope, None, options=False))
    assert mutants
    escaped = []
    for label, changed, _ in mutants:
        item = deepcopy(original)
        target = item if letter is None else part_of(item, letter)
        target["stem"] = changed["stem"]
        for params in (item["params"], target["params"]):
            for name in params:
                params[name] = changed["params"][name]
        try:
            check(item)
        except CheckFailure:
            continue
        escaped.append(label)
    assert escaped == []


@pytest.mark.parametrize(
    ("letter", "keys", "replacement"),
    [
        ("a", ("calculator_path", 0, "interval"), ["2", "4"]),
        ("a", ("calculator_path", 0, "reads"), "first time at rest in seconds, 3.000"),
        ("a", ("answer", "value"), "3.000"),
        ("a", ("rubric", 1, "depends", "rule"), "follows"),
        ("b", ("calculator_path", 0, "to"), "3"),
        ("b", ("solution", 0, "tex"), r"\int_0^4 |v(t)|\,dt"),
        ("b", ("solution", 1, "tex"), r"-33.0016+13.5024=-19.4982"),
        ("b", ("rubric", 1, "rounding", "premature"), "1.812"),
        ("c", ("answer", "text"), "The cart changes direction only once."),
        ("c", ("rubric", 0, "earns"), r"Positive on \((1.1252,3)\) only."),
        ("c", ("rubric", 2, "examples", "earning", "response"), "The cart reverses twice."),
        ("d", ("calculator_path", 0, "at"), "3"),
        ("d", ("rubric", 0, "examples", "earning", "response"), r"\(-0.125\)"),
        ("d", ("rubric", 1, "units"), "meters per second"),
    ],
)
def test_rejects_mutated_calculator_and_scoring_evidence(
    letter: str, keys: tuple[str | int, ...], replacement: Any
) -> None:
    item = load_yaml(PATH)
    target: Any = part_of(item, letter)
    for key in keys[:-1]:
        target = target[key]
    target[keys[-1]] = replacement
    with pytest.raises(CheckFailure):
        check(item)


if __name__ == "__main__":
    print(yaml.safe_dump(records(), sort_keys=False), end="")
