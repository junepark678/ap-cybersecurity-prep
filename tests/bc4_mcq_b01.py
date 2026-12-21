"""Author-side checks for Calculus BC form 4 Part B q01–q03."""

from __future__ import annotations

import math
from copy import deepcopy
from fractions import Fraction
from typing import Any

import yaml
from apcy import bc_figures, bc_items
from bc_machine_bc1 import keyed, numeric_options, numeric_record, record
from bc_machine_bc1_n import (
    compiled,
    golden_minimum,
    key_matches,
    named_options,
    path_steps,
    premature,
)
from bc_machine_forms import CheckFailure, bound, inputs, load, need, spec_of
from bc_machine_lib import bisect, gauss_kronrod, romberg, round_half

Q01, Q02, Q03 = (f"bc-4-mcq-b-q{i:02}" for i in range(1, 4))
number = bc_items.number_text


def check_error_names(item: dict[str, Any], expected: dict[str, str]) -> None:
    distractors = item["distractors"]
    need(
        len(distractors) == len(expected)
        and {d["option"]: d["error"] for d in distractors} == expected,
        "the distractor labels match the recomputed errors",
    )


def check_q01(item: dict[str, Any] | None = None) -> dict[str, Any]:
    item = load(Q01) if item is None else item
    branch = "<<horizontal>>+(<<horizontal>>-<<vertical>>)/(x-<<vertical>>)"
    stem = (
        r"The graph shows the branches of \(f(x)=<<horizontal>>-1/(x-<<vertical>>)\), "
        "which extend beyond the viewing window. Which asymptote is suggested by the graph?"
    )
    horizontal, vertical = inputs(
        item,
        "horizontal",
        "vertical",
        task="Which asymptote is suggested by the graph?",
        bindings=[
            bound("stem", stem, "0"),
            bound("figure", branch, "curves.f-left.expr"),
            bound("figure", "Left branch of f", "curves.f-left.label"),
            bound("figure", branch, "curves.f-right.expr"),
            bound("figure", "Right branch of f", "curves.f-right.label"),
        ],
    )
    spec = spec_of(item)
    need(spec["id"] == Q01 and spec["kind"] == "function-graph", "the two-branch figure")
    expr = bc_items.render_binding(branch, {"horizontal": horizontal, "vertical": vertical})
    need([c["expr"] for c in spec["curves"]] == [expr, expr], "both branches have the same law")
    (left, top_edge), (bottom_edge, right) = [
        tuple(Fraction(str(v)) for v in curve["domain"]) for curve in spec["curves"]
    ]
    need(
        left < 0 < top_edge < vertical < bottom_edge < right,
        "the plotted branches straddle the asymptote and show the vertical axis",
    )
    need([left, right] == spec["window"]["x"], "the branches reach both side edges")

    # The displayed formula has a nonzero reciprocal term. Its two limbs head
    # to opposite vertical edges, and the tails approach the constant height.
    coefficient = horizontal - vertical
    need(coefficient < 0 and horizontal > 0, "upward left branch and downward right branch")

    def f(x: Fraction) -> Fraction:
        return horizontal + coefficient / (x - vertical)

    need(
        [f(bottom_edge), f(top_edge)] == spec["window"]["y"],
        "the curve continues through the bottom and top edges",
    )
    need(f(left) > horizontal > f(right) > 0, "the tails approach a height above the x-axis")
    x_intercept = vertical - coefficient / horizontal
    need(bottom_edge < x_intercept < right and f(x_intercept) == 0, "visible right intercept")
    expected = {
        "A": r"The line \(y=0\) is a horizontal asymptote.",
        "B": rf"The line \(x={number(x_intercept)}\) is a vertical asymptote.",
        "C": rf"The line \(y={number(f(Fraction(0)))}\) is a horizontal asymptote.",
        "D": rf"The line \(x={number(vertical)}\) is a vertical asymptote.",
    }
    need(item["options"] == expected, "choices give the pole, axis, and two intercepts")
    check_error_names(
        item,
        {
            "A": "assume-the-axis-is-an-asymptote",
            "B": "use-an-x-intercept",
            "C": "use-the-y-intercept",
        },
    )
    graph = bc_figures.normalize(spec)
    need(item["figure"]["alt"] == bc_figures.describe_alt(graph), "figure alt text")
    need(
        item["figure"]["long_description"] == bc_figures.describe_long(graph),
        "figure long description",
    )
    need(item["key"] == item["slot"]["planned_key"] == "D", "the frozen editorial key")
    need(item["slot"]["check"] == "editorial", "q01 is an editorial item")
    return record("none")


Q02_TASK = r"At how many points of inflection of \(f\) on this interval is \(f'(x)<-0.08\)?"
Q02_EXPR = "exp(-(x-<<center>>)^<<square>>)*x^<<square>>*(x^<<square>>-<<offset>>)^<<cube>>"
Q02_BINDINGS = [
    bound(
        "stem",
        r"On the interval \([<<lower>>,<<upper>>]\), a function \(f\) has derivative "
        r"\(f'(x)=e^{-(x-<<center>>)^<<square>>}x^<<square>>(x^<<square>>-<<offset>>)^<<cube>>\).",
        "0",
    ),
    bound(
        "stem",
        r"At how many points of inflection of \(f\) on this interval is \(f'(x)<<<cutoff>>\)?",
        "0",
    ),
    bound("path", Q02_EXPR),
]


def check_q02(item: dict[str, Any] | None = None) -> dict[str, Any]:
    item = load(Q02) if item is None else item
    lo, hi, center, square, offset, cube, cutoff = inputs(
        item,
        "lower",
        "upper",
        "center",
        "square",
        "offset",
        "cube",
        "cutoff",
        task=Q02_TASK,
        bindings=Q02_BINDINGS,
    )
    need(square == 2 and cube == 3 and offset > 0 and cutoff < 0, "the factored derivative")
    left, right, shift, level = map(float, (lo, hi, center, cutoff))
    a, m = float(offset), int(cube)
    r = math.sqrt(a)
    need(left < -r < 0 < r < right, "all three intercepts are inside the domain")

    def first_derivative(x: float) -> float:
        return math.exp(-((x - shift) ** 2)) * x**2 * (x * x - a) ** m

    # The second derivative factors into 2 exp(-(x-c)^2) x (x^2-a)^2
    # times a quartic. Four disjoint sign brackets account for every quartic root.
    def quartic(x: float) -> float:
        return (1 - x * (x - shift)) * (x * x - a) + m * x * x

    marks = [left, -r, 0.0, r, right]
    brackets = list(zip(marks[:-1], marks[1:], strict=True))
    need(
        all(quartic(lower) * quartic(upper) < 0 for lower, upper in brackets),
        "four simple quartic roots",
    )
    roots = [bisect(quartic, lower, upper) for lower, upper in brackets]
    turning_points = [*roots, 0.0]
    count = sum(first_derivative(x) < level for x in turning_points)

    # Independently sample the given first derivative and refine its plotted
    # extrema using function values alone. No second-derivative roots enter this check.
    plot, extremum = path_steps(item, ["plot", "extremum"])
    expression = bc_items.render_binding(Q02_EXPR, bc_items.param_values(item))
    need(plot["expr"] == extremum["expr"] == expression, "plot and minimise the first derivative")
    typed = compiled(plot["expr"])
    xs = [left + (right - left) * i / 1200 for i in range(1201)]
    ys = [typed(x) for x in xs]
    plot_minima = [
        golden_minimum(typed, xs[i - 1], xs[i + 1])
        for i in range(1, len(xs) - 1)
        if ys[i - 1] > ys[i] < ys[i + 1]
    ]
    from_plot = sum(typed(x) < level for x in plot_minima)
    need(count == from_plot, "factored derivative and numerical extrema give the same count")
    options = numeric_options(item)
    keyed(item, [k for k, v in options.items() if v == count])
    need(
        all(abs(first_derivative(x) - level) > 0.001 for x in turning_points),
        "the height cutoff is clear at the precision of the graph readout",
    )
    interval = list(map(float, extremum["interval"]))
    need(interval == [0, r], "bracket the right trough")
    left_min = typed(golden_minimum(typed, -r, 0))
    right_min = typed(golden_minimum(typed, *interval))
    left_display, right_display = (f"{v:.6f}".replace("-", "−") for v in (left_min, right_min))
    need(left_min > level > right_min, "only the right trough qualifies")
    need(
        extremum["reads"]
        == (
            f"The right trough reaches approximately {right_display}. The left trough reaches "
            f"approximately {left_display} using the same minimum operation "
            "on the reflected interval."
        ),
        "minimum calculator readouts",
    )
    need(
        {k: options[k] for k in "BCD"}
        == {"B": len(marks[1:-1]), "C": len(turning_points), "D": len(roots) + len(marks[1:-1])},
        "distractors count the intercepts, all turns, and all stationary points respectively",
    )
    check_error_names(
        item,
        {
            "B": "count-first-derivative-zeros",
            "C": "omit-the-height-condition",
            "D": "count-all-second-derivative-zeros",
        },
    )
    need(item["key"] == item["slot"]["planned_key"] == "A", "the frozen key")
    need(item["slot"]["check"] == "numeric", "q02 is a numeric check")
    return record(
        "numeric",
        str(count),
        ["factored-second-derivative-root-count", "first-derivative-grid-and-golden-minima"],
        "0",
        active=True,
    )


Q03_TASK = (
    r"What distance does the cart travel from \(t=0\) to \(t=1\), "
    "to the nearest thousandth of a meter?"
)
Q03_BINDINGS = [
    bound(
        "stem",
        r"After \(t\) minutes, it has moved \(<<horizontal_rate>>t\) meters horizontally and is "
        r"\(e^t\) meters above the corridor floor.",
        "0",
    ),
    bound(
        "stem",
        r"What distance does the cart travel from \(t=<<time_start>>\) to \(t=<<time_end>>\), "
        "to the nearest thousandth of a meter?",
        "0",
    ),
]


def check_q03(item: dict[str, Any] | None = None) -> dict[str, Any]:
    item = load(Q03) if item is None else item
    rate, start, end = inputs(
        item, "horizontal_rate", "time_start", "time_end", task=Q03_TASK, bindings=Q03_BINDINGS
    )
    need(rate > 0 and start < end, "positive horizontal speed and ordered times")
    a, lo, hi = map(float, (rate, start, end))

    def speed(t: float) -> float:
        return math.hypot(a, math.exp(t))

    value = gauss_kronrod(speed, lo, hi)
    # Reparameterise the same track by horizontal position x, so y = exp(x/a).
    second = romberg(lambda x: math.sqrt(1 + (math.exp(x / a) / a) ** 2), a * lo, a * hi)
    result = numeric_record(value, second, ["parametric-speed", "arc-length-in-x"])
    key_matches(item, value)
    (step,) = path_steps(item, ["integral"])
    need(
        step["expr"] == f"sqrt({number(rate**2)}+exp(2*x))"
        and step["from"] == number(start)
        and step["to"] == number(end),
        "calculator integrates the speed over the stated times",
    )
    typed = gauss_kronrod(compiled(step["expr"]), float(step["from"]), float(step["to"]))
    key_matches(item, typed)
    need(step["reads"] == f"The integral of speed is approximately {typed:.6f} meters.", "readout")
    named_options(
        item,
        {
            "B": (speed(lo) + speed(hi)) / 2 * (hi - lo),
            "C": speed(hi) * (hi - lo),
            "D": a * (hi - lo) + math.exp(hi) - math.exp(lo),
        },
    )
    check_error_names(
        item,
        {
            "B": "treat-speed-as-linear",
            "C": "final-speed-rectangle",
            "D": "add-component-displacements",
        },
    )
    # A midpoint sum handles the discontinuities introduced by rounding a rate.
    width = (hi - lo) / 4096
    rounded_speeds = [
        round_half(math.hypot(round_half(a), round_half(math.exp(lo + (i + 0.5) * width))))
        for i in range(4096)
    ]
    premature(width * math.fsum(rounded_speeds), item)
    need(item["key"] == item["slot"]["planned_key"] == "A", "the frozen key")
    need(item["slot"]["check"] == "numeric", "q03 is a numeric check")
    return result


CHECKS = {Q01: check_q01, Q02: check_q02, Q03: check_q03}


def mutation_checks() -> None:
    for item_id, parameter in ((Q01, "vertical"), (Q02, "center"), (Q03, "horizontal_rate")):
        original = load(item_id)
        wrong_key = original["distractors"][0]["option"]
        variants = [
            {**original, "key": wrong_key},
            {**original, "params": {**original["params"], parameter: 9}},
            *[
                {**original, "options": {**original["options"], letter: r"\(99\)"}}
                for letter in original["options"]
            ],
        ]
        changed = deepcopy(original)
        changed["distractors"][0]["error"] = "unrelated-error"
        variants.append(changed)
        if "calculator_path" in original:
            changed = deepcopy(original)
            changed["calculator_path"][-1]["reads"] = "Incorrect calculator readout."
            variants.append(changed)
            changed = deepcopy(original)
            step = changed["calculator_path"][-1]
            if step["op"] == "extremum":
                step["interval"] = ["-1", "0"]
            else:
                step["to"] = "2"
            variants.append(changed)
        for changed in variants:
            try:
                CHECKS[item_id](changed)
            except CheckFailure:
                continue
            raise AssertionError(
                f"{item_id} accepted a changed key, choice, input or calculator step"
            )

    # The changed formula and path still fit their bindings. The recomputed
    # inflection count is what rejects the stale choices.
    changed = load(Q02)
    changed["params"]["center"] = 0
    changed["stem"][0]["text"] = changed["stem"][0]["text"].replace("x-0.25", "x-0")
    for step in changed["calculator_path"]:
        step["expr"] = step["expr"].replace("x-0.25", "x-0")
    try:
        check_q02(changed)
    except CheckFailure as error:
        need("the keyed option" in str(error), "the changed derivative reaches the calculation")
    else:
        raise AssertionError(f"{Q02} accepted the stale options after a bound formula change")


def records() -> dict[str, dict[str, Any]]:
    mutation_checks()
    return {item_id: checker() for item_id, checker in CHECKS.items()}


if __name__ == "__main__":
    print(yaml.safe_dump(records(), sort_keys=False), end="")
