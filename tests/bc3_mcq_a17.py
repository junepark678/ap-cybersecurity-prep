"""Independent machine checks for Calculus BC form 3, Section I Part A, q17–q20."""

from __future__ import annotations

import math
from fractions import Fraction
from itertools import pairwise
from pathlib import Path
from typing import Any

import pytest
import yaml
from apcy import bc_items
from bc_machine_bc1 import keyed, numeric_options, record, written
from bc_machine_bc1_e import exact
from bc_machine_bc1_s import errors_of, option_functions, rebuilt
from bc_machine_forms import CheckFailure, bound, inputs, load, need, spec_of
from bc_machine_lib import (
    agreement_text,
    derivative,
    matching,
    relative_gap,
    sample_points,
    tex_inner,
)
from bc_mutations import mutants

Q17 = "bc-3-mcq-a-q17"
Q18 = "bc-3-mcq-a-q18"
Q19 = "bc-3-mcq-a-q19"
Q20 = "bc-3-mcq-a-q20"
TASK17 = r"How many inflection points does \(f\) have on the interval \(-3 < x < 3\)?"
TASK18 = "What is its radius of convergence?"
TASK19 = r"For the function below, what is \(f'(x)\)?"
TASK20 = "What is the limit below?"

B17 = [
    bound(
        "stem",
        r"The graph shows the derivative \(f'\) of a differentiable function \(f\).",
        "0",
    ),
    bound(
        "stem",
        r"How many inflection points does \(f\) have on the interval \(<<left>> < x < <<right>>\)?",
        "0",
    ),
]
B17 += [bound("figure", f"<<x{i}>>", f"curves.derivative.data.{i}.0") for i in range(7)]
B17 += [bound("figure", f"<<y{i}>>", f"curves.derivative.data.{i}.1") for i in range(7)]
B17 += [bound("figure", "f′(x)", "curves.derivative.label")]
B18 = [
    bound(
        "stem",
        r"The power series \(\sum_{n=<<start>>}^{\infty} a_n(x-c)^n\) "
        r"has interval of convergence \((<<left>>,<<right>>]\).",
        "0",
    ),
]
B19 = [
    bound("stem", TASK19, "0"),
    bound("stem", r"\[f(x)=(x^<<power>>+<<constant>>)e^{<<rate>>x}\]", "1"),
]
TABLE20 = (
    ("left", "gprime_left", "hprime_left"),
    ("point", "gprime_at", "hprime_at"),
    ("right", "gprime_right", "hprime_right"),
)
B20 = [
    bound(
        "stem",
        r"The functions \(g\) and \(h\) are continuously differentiable near \(x=<<point>>\), "
        r"and \(g(<<point>>)=h(<<point>>)=<<zero>>\).",
        "0",
    ),
    bound("stem", "The table gives values of their derivatives.", "0"),
    bound("stem", "x", "1.columns.0"),
    bound("stem", "g′(x)", "1.columns.1"),
    bound("stem", "h′(x)", "1.columns.2"),
    *[
        bound("stem", f"<<{name}>>", f"1.rows.{row}.{column}")
        for row, names in enumerate(TABLE20)
        for column, name in enumerate(names)
    ],
    bound("stem", r"\[\lim_{x\to <<point>>}\frac{g(x)}{h(x)}\]", "2"),
]


def check_q17() -> dict[str, Any]:
    item = load(Q17)
    left, right, *coords = inputs(
        item,
        "left",
        "right",
        *(f"{axis}{i}" for i in range(7) for axis in ("x", "y")),
        task=TASK17,
        bindings=B17,
    )
    points = list(zip(coords[::2], coords[1::2], strict=True))
    segments = list(pairwise(points))
    need(left == points[0][0] < points[-1][0] == right, "graph spans the stated interval")
    need(all(a[0] < b[0] for a, b in segments), "graph vertices must increase in x")
    spec = spec_of(item)
    need(spec["kind"] == "derivative-graph" and len(spec["curves"]) == 1, "one derivative curve")
    (curve,) = spec["curves"]
    plotted = [(written(x), written(y)) for x, y in curve["data"]]
    need(points == plotted, "bound graph vertices must equal the figure")
    xmin, xmax = map(written, spec["window"]["x"])
    ymin, ymax = map(written, spec["window"]["y"])
    need(
        all(xmin <= x <= xmax and ymin <= y <= ymax for x, y in points),
        "figure must show all vertices",
    )

    changes = [y1 - y0 for (_, y0), (_, y1) in segments]
    need(all(changes), "the derivative has no horizontal segments")
    reversals = sum(a * b < 0 for a, b in pairwise(changes))

    # Integrate the linear derivative with trapezoids. The second difference of f
    # at the start, midpoint and end of each segment tells its concavity.
    curvature = []
    for (x0, y0), (x1, y1) in segments:
        width = x1 - x0
        midpoint = (y0 + y1) / 2
        first_half = width * (y0 + midpoint) / 4
        second_half = width * (midpoint + y1) / 4
        curvature.append(second_half - first_half)
    concavity_changes = sum(a * b < 0 for a, b in pairwise(curvature))

    errors = {
        "count-intercepts": Fraction(
            sum(y == 0 for _, y in points) + sum(a[1] * b[1] < 0 for a, b in segments)
        ),
        "count-interior-integer-inputs": Fraction(math.ceil(right) - math.floor(left) - 1),
        "sum-vertical-changes": sum(map(abs, changes), Fraction(0)),
    }
    return exact(
        item,
        Fraction(reversals),
        float(concavity_changes),
        ("count-derivative-turns", "second-differences-of-integrated-segments"),
        errors,
    )


def check_q18() -> dict[str, Any]:
    item = load(Q18)
    left, right, start = inputs(item, "left", "right", "start", task=TASK18, bindings=B18)
    need(start == 0 and left < 0 < right, "zero start index and endpoints straddling zero")
    answer = (right - left) / 2
    # From the left edge the center would be left + R. From the right it would be right - R.
    options = numeric_options(item)
    by_center = [
        k for k, radius in options.items() if radius > 0 and left + radius == right - radius
    ]
    keyed(item, by_center)
    (key,) = by_center
    errors = {
        "halve-left-endpoint-distance": abs(left) / 2,
        "advance-past-open-endpoint": (right - (math.floor(left) + 1)) / 2,
        "assume-center-at-origin": right,
    }
    return exact(
        item,
        answer,
        float(options[key]),
        ("half-interval-length", "match-endpoint-centers"),
        errors,
    )


def check_q19() -> dict[str, Any]:
    item = load(Q19)
    power, constant, rate = inputs(item, "power", "constant", "rate", task=TASK19, bindings=B19)
    need(power.denominator == 1 and power > 0 and rate != 0, "polynomial and exponential factors")
    points = sample_points(-1.2, 1.3)
    options = option_functions(item, ("x",))
    p, c, r = int(power), float(constant), float(rate)

    def original(x: float) -> float:
        return (x**p + c) * math.exp(r * x)

    def answer(x: float) -> float:
        return math.exp(r * x) * (p * x ** (p - 1) + r * (x**p + c))

    def from_difference_quotient(x: float) -> float:
        return derivative(original, x)

    correct = matching(options, answer, points)
    keyed(item, correct)
    keyed(item, matching(options, from_difference_quotient, points))
    gap = max(relative_gap(answer(x), from_difference_quotient(x)) for x in points)
    need(gap <= 1e-9, f"product rule and difference quotient disagree: {gap}")
    errors = {
        "A": ("differentiate-first-factor-only", lambda x: p * x ** (p - 1) * math.exp(r * x)),
        "C": ("differentiate-second-factor-only", lambda x: r * (x**p + c) * math.exp(r * x)),
        "D": ("ignore-inner-derivative", lambda x: math.exp(r * x) * (p * x ** (p - 1) + x**p + c)),
    }
    errors_of(item, {letter: name for letter, (name, _) in errors.items()})
    rebuilt(options, errors, points)
    (key,) = correct
    return record(
        "structural",
        tex_inner(item["options"][key]),
        ["product-and-chain-rule", "richardson-difference-quotient"],
        agreement_text(gap),
    )


def check_q20() -> dict[str, Any]:
    item = load(Q20)
    point, zero, left, gl, hl, gp, hp, right, gr, hr = inputs(
        item,
        "point",
        "zero",
        "left",
        "gprime_left",
        "hprime_left",
        "gprime_at",
        "hprime_at",
        "right",
        "gprime_right",
        "hprime_right",
        task=TASK20,
        bindings=B20,
    )
    need(
        zero == 0 and hp != 0,
        "L’Hôpital requires the stated common zero and nonzero denominator derivative",
    )
    answer = gp / hp

    # The rows admit quadratic witnesses g and h that vanish at point and have linear
    # derivatives. Integrate those derivatives from left to right with a trapezoid.
    need(left < point < right and point - left == right - point, "symmetric sample points")
    need(gl + gr == 2 * gp and hl + hr == 2 * hp, "the witness derivatives fit all three rows")
    change_g = (right - left) * (gl + gr) / 2
    change_h = (right - left) * (hl + hr) / 2
    secant_ratio = change_g / change_h
    errors = {
        "substitute-numerator-only": zero,
        "report-denominator-derivative": hp,
        "add-derivatives": hp + gp,
    }
    return exact(
        item,
        answer,
        float(secant_ratio),
        ("lhopital-derivative-ratio", "quadratic-witness-secants"),
        errors,
    )


CHECKS = {Q17: check_q17, Q18: check_q18, Q19: check_q19, Q20: check_q20}


def records() -> dict[str, dict[str, Any]]:
    return {item_id: check() for item_id, check in CHECKS.items()}


@pytest.mark.parametrize("item_id", CHECKS)
def test_number_role_and_task_mutations(
    item_id: str, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    assert CHECKS[item_id]()["result"] == "pass"
    item = load(item_id)
    spec = spec_of(item) if "figure" in item else None
    monkeypatch.chdir(tmp_path)
    base = Path("items/calculus-bc/bc-3")
    base.mkdir(parents=True)
    item_path = base / f"{item_id}.yaml"
    if spec is not None:
        spec_path = base / item["figure"]["spec"]
        spec_path.parent.mkdir()

    for label, altered, altered_spec in mutants(item, spec, options=True):
        item_path.write_text(yaml.safe_dump(altered), encoding="utf-8")
        if altered_spec is not None:
            spec_path.write_text(yaml.safe_dump(altered_spec), encoding="utf-8")
        if not label.startswith("options."):
            assert bc_items.param_problems(altered, base), label
        try:
            CHECKS[item_id]()
        except CheckFailure:
            continue
        pytest.fail(f"{item_id} accepted the mutation {label}")


if __name__ == "__main__":
    print(yaml.safe_dump(records(), sort_keys=False, width=100), end="")
