"""Author checks for Calculus BC form 4 Part A q07–q09."""

from __future__ import annotations

import math
from copy import deepcopy
from fractions import Fraction
from typing import Any

import yaml
from bc_machine_bc1 import keyed, record
from bc_machine_forms import CheckFailure, bound, inputs, load, need, spec_of

Q07 = "bc-4-mcq-a-q07"
Q08 = "bc-4-mcq-a-q08"
Q09 = "bc-4-mcq-a-q09"


def option_values(item: dict[str, Any]) -> dict[str, Fraction]:
    values = {
        letter: Fraction(text.strip().removeprefix(r"\(").removesuffix(r"\)"))
        for letter, text in item["options"].items()
    }
    need(len(values) == 4, "four numeric answer choices")
    return values


def check_q07(item: dict[str, Any] | None = None) -> dict[str, Any]:
    item = item or load(Q07)
    left, c1, m1, c2, p1, c3, right, y_end, y_corner, y_mid, y_peak = inputs(
        item,
        "x_left",
        "x_c1",
        "x_m1",
        "x_c2",
        "x_p1",
        "x_c3",
        "x_right",
        "y_end",
        "y_corner",
        "y_mid",
        "y_peak",
        task=(
            r"How many values of \(x\) in the interval \(-3 < x < 3\) are points "
            r"where \(f\) is not differentiable?"
        ),
        bindings=[
            bound("stem", r"The graph of \(f\) is shown.", "0"),
            bound(
                "stem",
                (
                    "How many values of \\(x\\) in the interval "
                    "\\(-<<x_left>> < x < <<x_right>>\\) are points where "
                    "\\(f\\) is not differentiable?"
                ),
                "2",
            ),
            *[
                bound("figure", text, path)
                for text, path in [
                    ("-<<x_left>>", "curves.f.data.0.0"),
                    ("<<y_end>>", "curves.f.data.0.1"),
                    ("<<x_c1>>", "curves.f.data.1.0"),
                    ("<<y_corner>>", "curves.f.data.1.1"),
                    ("<<x_m1>>", "curves.f.data.2.0"),
                    ("<<y_mid>>", "curves.f.data.2.1"),
                    ("<<x_c2>>", "curves.f.data.3.0"),
                    ("<<y_peak>>", "curves.f.data.3.1"),
                    ("<<x_p1>>", "curves.f.data.4.0"),
                    ("<<y_mid>>", "curves.f.data.4.1"),
                    ("<<x_c3>>", "curves.f.data.5.0"),
                    ("<<y_corner>>", "curves.f.data.5.1"),
                    ("<<x_right>>", "curves.f.data.6.0"),
                    ("<<y_end>>", "curves.f.data.6.1"),
                    ("y = f(x)", "curves.f.label"),
                ]
            ],
        ],
    )
    need((left, c1, m1, c2, p1, c3, right) == (3, -2, -1, 0, 1, 2, 3), "frozen graph x coordinates")
    need((y_end, y_corner, y_mid, y_peak) == (1, 2, 1, 3), "frozen graph y coordinates")
    spec = spec_of(item)
    points = [(Fraction(p[0]), Fraction(p[1])) for p in spec["curves"][0]["data"]]
    need(
        points
        == list(
            zip(
                (-left, c1, m1, c2, p1, c3, right),
                (y_end, y_corner, y_mid, y_peak, y_mid, y_corner, y_end),
            )
        ),
        "every plotted vertex matches bindings",
    )
    slopes = [(b[1] - a[1]) / (b[0] - a[0]) for a, b in zip(points, points[1:])]
    corners = [points[i][0] for i in range(1, len(points) - 1) if slopes[i - 1] != slopes[i]]
    # Every join is a peak or a valley on this zigzag, so neither side can
    # approach it with the same slope. The segments between joins are smooth.
    peaks = sum(a[1] < b[1] > c[1] for a, b, c in zip(points, points[1:], points[2:]))
    valleys = sum(a[1] > b[1] < c[1] for a, b, c in zip(points, points[1:], points[2:]))
    answer = len(corners)
    need(answer == peaks + valleys == len(points) - 2, "all interior turns are corners")
    segments = list(zip(points, points[1:]))
    gaps = sum(end != start for (_, end), (start, _) in zip(segments, segments[1:]))
    options = option_values(item)
    need(
        options == {"A": gaps, "B": peaks, "C": sum(x != 0 for x in corners), "D": answer},
        "all four graph-count options",
    )
    keyed(item, [k for k, v in options.items() if v == answer])
    need(item["key"] == item["slot"]["planned_key"] == "D", "key must match frozen plan")
    need(
        {d["option"]: d["error"] for d in item["distractors"]}
        == {
            "A": "count-no-corners",
            "B": "count-only-peaks",
            "C": "omit-corner-on-axis",
        },
        "all distractor errors",
    )
    return record(
        "exact", str(answer), ["compare-adjacent-segment-slopes", "count-peaks-and-valleys"]
    )


def check_q08(item: dict[str, Any] | None = None) -> dict[str, Any]:
    item = item or load(Q08)
    join, scale = inputs(
        item,
        "join",
        "scale",
        task=(
            r"For what value of the constant \(a\) is \(f(x) = 3e^{x-1}\) for \(x<1\) "
            r"and \(f(x)=ax\) for \(x\ge 1\), if \(f\) is continuous at \(x=1\)?"
        ),
        bindings=[
            bound(
                "stem",
                (
                    r"For what value of the constant \(a\) is \(f(x) = <<scale>>e^{x-<<join>>}\) "
                    r"for \(x<<<join>>\) and \(f(x)=ax\) for \(x\ge <<join>>\), "
                    r"if \(f\) is continuous at \(x=<<join>>\)?"
                ),
                "0",
            )
        ],
    )
    need((join, scale) == (1, 3), "frozen continuity parameters")
    left_limit = scale * math.exp(float(join - join))
    right_value_coefficient = join
    answer = left_limit / float(right_value_coefficient)
    # Independent route: continuity says the branch values coincide; directly substitute x=join.
    joined_value = float(scale) * math.exp(float(join - join))
    by_join_value = joined_value / float(join)
    need(answer == by_join_value == 3, "one-sided limit and continuity definition disagree")
    options = option_values(item)
    need(
        options == {"A": Fraction(0), "B": Fraction(1, 3), "C": Fraction(2), "D": Fraction(3)},
        "all four continuity options",
    )
    keyed(item, [k for k, v in options.items() if v == 3])
    need(item["key"] == item["slot"]["planned_key"] == "D", "key must match frozen plan")
    need(
        {d["option"]: d["error"] for d in item["distractors"]}
        == {
            "A": "use-exponent-as-parameter",
            "B": "invert-scale",
            "C": "subtract-join-from-scale",
        },
        "all distractor errors",
    )
    return record("exact", "3", ["equate-one-sided-values", "apply-continuity-definition-at-join"])


def check_q09(item: dict[str, Any] | None = None) -> dict[str, Any]:
    item = item or load(Q09)
    numerator, denominator = inputs(
        item,
        "numerator",
        "denominator",
        task=r"what is the derivative of \(f\) at \(x=\frac{3}{5}\)?",
        bindings=[
            bound(
                "stem",
                (
                    r"If \(f(x)=\arcsin x\), what is the derivative of \(f\) "
                    r"at \(x=\frac{<<numerator>>}{<<denominator>>}\)?"
                ),
                "0",
            )
        ],
    )
    need((numerator, denominator) == (3, 5), "frozen arcsine input")
    x = numerator / denominator
    radicand = 1 - x**2
    need(radicand > 0, "the arcsine derivative is defined at the input")
    answer = Fraction(1, 1) / math.sqrt(float(radicand))
    # Implicit route: sin(y)=x, so dy/dx=1/cos(y), and the principal branch has cos(y)>0.
    cosine = math.sqrt(float(1 - x**2))
    by_implicit_differentiation = 1 / cosine
    need(
        math.isclose(answer, by_implicit_differentiation) and answer == 1.25,
        "formula and implicit derivative disagree",
    )
    options = option_values(item)
    need(
        options
        == {"A": Fraction(4, 5), "B": Fraction(5, 4), "C": Fraction(25, 16), "D": Fraction(5, 3)},
        "all four derivative options",
    )
    keyed(item, [k for k, v in options.items() if math.isclose(float(v), answer)])
    need(item["key"] == item["slot"]["planned_key"] == "B", "key must match frozen plan")
    need(
        {d["option"]: d["error"] for d in item["distractors"]}
        == {"A": "invert-derivative-ratio", "C": "omit-square-root", "D": "use-input-reciprocal"},
        "all distractor errors",
    )
    return record(
        "exact", str(float(answer)),
        ["inverse-sine-derivative-formula", "implicit-differentiation"],
    )


def mutation_checks() -> None:
    original = load(Q07)
    original["options"]["C"] = r"\(3\)"
    try:
        check_q07(original)
    except CheckFailure:
        pass
    else:
        raise AssertionError(f"{Q07} accepted an incorrect off-axis corner count")

    for item_id, check, field, value in (
        (Q07, check_q07, "x_c1", -1),
        (Q08, check_q08, "scale", 4),
        (Q09, check_q09, "numerator", 2),
    ):
        original = load(item_id)
        bad_key = deepcopy(original)
        bad_key["key"] = "A" if original["key"] != "A" else "B"
        try:
            check(bad_key)
        except CheckFailure:
            pass
        else:
            raise AssertionError(f"{item_id} accepted a mutated key")
        bad_param = deepcopy(original)
        bad_param["params"][field] = value
        try:
            check(bad_param)
        except CheckFailure:
            pass
        else:
            raise AssertionError(f"{item_id} accepted an unpropagated {field} mutation")


CHECKS = {Q07: check_q07, Q08: check_q08, Q09: check_q09}


def records() -> dict[str, dict[str, Any]]:
    mutation_checks()
    return {item_id: check() for item_id, check in CHECKS.items()}


if __name__ == "__main__":
    print(yaml.safe_dump(records(), sort_keys=False), end="")
