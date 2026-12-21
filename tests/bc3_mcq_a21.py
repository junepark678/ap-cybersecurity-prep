"""Author-side support for the editorial checks of Calculus BC form 3 Part A q21–q22."""

from __future__ import annotations

import math
from typing import Any

import yaml
from apcy import bc_calc_expr, bc_items
from bc_machine_bc1 import keyed, poly_eval, record, written
from bc_machine_forms import bound, inputs, load, need, spec_of

Q21 = "bc-3-mcq-a-q21"
Q22 = "bc-3-mcq-a-q22"
Q21_TASK = r"Which graph could be the graph of \(f\)?"
Q22_TASK = (
    "Which statement explains why the alternating series test does not establish convergence?"
)
Q21_INCREMENT = (
    "x^<<cubic>>/<<cubic>>-(<<left>>+<<right>>)*x^<<quadratic>>/<<quadratic>>+<<left>>*<<right>>*x"
)
Q21_GRAPHS = {
    "A": "<<initial>>+" + Q21_INCREMENT.replace("<<right>>", "<<late_right>>"),
    "B": f"<<initial>>-({Q21_INCREMENT})",
    "C": "<<other>>+" + Q21_INCREMENT,
    "D": "<<initial>>+" + Q21_INCREMENT,
}
Q21_BINDINGS = [
    bound(
        "stem", r"A differentiable function \(f\) satisfies \(f(<<initial_x>>)=<<initial>>\).", "0"
    ),
    bound(
        "stem",
        r"For every \(x\) other than \(<<left>>\) and \(<<right>>\), the sign of "
        r"\(f'(x)\) is the same as the sign of \((x-<<left>>)(x-<<right>>)\).",
        "0",
    ),
    bound("stem", Q21_TASK, "0"),
    *[bound("figure", text, f"graphs.{letter.lower()}") for letter, text in Q21_GRAPHS.items()],
]
Q22_BINDINGS = [
    bound(
        "stem",
        r"Consider the series \(\sum_{n=<<start>>}^{\infty}(-1)^{n+<<sign_shift>>}"
        r"\frac{\ln(n)+<<numerator_shift>>}{\ln(n)}\).",
        "0",
    ),
    bound("stem", Q22_TASK, "0"),
]


def editorial_record(
    item: dict[str, Any], matches: list[str], errors: dict[str, str]
) -> dict[str, Any]:
    keyed(item, matches)
    need(item["key"] == item["slot"]["planned_key"], "the key must match the planned slot")
    actual = {d["option"]: d["error"] for d in item["distractors"]}
    need(len(item["distractors"]) == 3 and actual == errors, f"distractors should be {errors}")
    need(item["slot"]["check"] == "editorial", "the slot requires editorial review")
    return record("none")


def check_q21() -> dict[str, Any]:
    item = load(Q21)
    at, initial, other, left, right, late, quadratic, cubic = inputs(
        item,
        "initial_x",
        "initial",
        "other",
        "left",
        "right",
        "late_right",
        "quadratic",
        "cubic",
        task=Q21_TASK,
        bindings=Q21_BINDINGS,
    )
    need((at, quadratic, cubic) == (0, 2, 3), "the initial point and cubic powers")
    need(initial != other, "the two parallel translates must have different intercepts")
    spec = spec_of(item)
    lo, hi = map(written, spec["window"]["x"])
    bottom, top = map(written, spec["window"]["y"])
    need(
        lo < at < left < right < late < hi
        and all(bottom < value < top for value in (initial, other)),
        "all intercepts and turns must be distinguishable in the drawing",
    )
    need(
        written(spec["grid"]["step"]) == 1 and spec.get("label_every", 1) == 1,
        "unit ticks identify the initial point and turning locations",
    )
    need(item["options"] == {letter: f"Graph {letter}" for letter in Q21_GRAPHS}, "panel labels")
    values = bc_items.param_values(item)
    graphs = spec["graphs"]
    need(
        graphs
        == {letter: bc_items.render_binding(expr, values) for letter, expr in Q21_GRAPHS.items()},
        "the drawn graph expressions",
    )

    # Differentiate each bound cubic. Its signed derivative is (x-left)(x-end) or its negative.
    candidates = {
        "A": (initial, late, 1),
        "B": (initial, right, -1),
        "C": (other, right, 1),
        "D": (initial, right, 1),
    }
    edges = (lo, left, right, late, hi)
    probes = [(a + b) / 2 for a, b in zip(edges, edges[1:])]
    required_signs = [(x - left) * (x - right) > 0 for x in probes]
    charts = {}
    for letter, (intercept, end, direction) in candidates.items():
        coefficients = [
            intercept,
            direction * left * end,
            -direction * (left + end) / quadratic,
            direction / cubic,
        ]
        derivative = [i * coefficient for i, coefficient in enumerate(coefficients) if i]
        charts[letter] = [poly_eval(derivative, x) > 0 for x in probes]
    by_sign = [
        letter
        for letter, (intercept, _, _) in candidates.items()
        if charts[letter] == required_signs and intercept == initial
    ]

    # Read the turns and intercept directly from the plotted functions using nearby secants.
    by_turns = []
    observed = {}
    for letter, expression in graphs.items():
        graph = bc_calc_expr.compile_expr(expression)
        turns = {}
        for i, node in enumerate(edges[1:-1], 1):
            value = graph(float(node))
            previous = graph(float(node - (node - edges[i - 1]) / 16))
            following = graph(float(node + (edges[i + 1] - node) / 16))
            if previous < value > following:
                turns[node] = "max"
            elif previous > value < following:
                turns[node] = "min"
        intercept = graph(float(at))
        need(
            math.isclose(intercept, float(candidates[letter][0]), abs_tol=1e-12),
            f"intercept of graph {letter}",
        )
        observed[letter] = turns
        if turns == {left: "max", right: "min"} and intercept == float(initial):
            by_turns.append(letter)
    need(by_sign == by_turns, "derivative sign charts and observed graph turns disagree")
    need(
        observed
        == {
            "A": {left: "max", late: "min"},
            "B": {left: "min", right: "max"},
            "C": {left: "max", right: "min"},
            "D": {left: "max", right: "min"},
        },
        "the delayed minimum, reversed turns, and matching turns must be visible",
    )
    need(
        charts["A"] != required_signs
        and charts["B"] == [not sign for sign in required_signs]
        and charts["C"] == required_signs,
        "each wrong panel has the stated sign or intercept error",
    )
    return editorial_record(
        item,
        by_sign,
        {
            "A": "misplace-second-sign-change",
            "B": "reverse-derivative-sign-meaning",
            "C": "disregard-initial-value",
        },
    )


def check_q22() -> dict[str, Any]:
    item = load(Q22)
    start, shift, extra = inputs(
        item, "start", "sign_shift", "numerator_shift", task=Q22_TASK, bindings=Q22_BINDINGS
    )
    need(
        start.denominator == shift.denominator == 1 and start > 1 and extra > 0,
        "integer alternating indices, defined positive magnitudes, positive reciprocal term",
    )

    # Since log grows unboundedly, 1/log tends to zero. The difference between consecutive
    # magnitudes has the sign of log(n)-log(n+1), since both denominators and extra are positive.
    n = int(start)
    log_first, log_next = math.log(n), math.log(n + 1)
    first, second = 1 + float(extra) / log_first, 1 + float(extra) / log_next
    magnitude_limit = 1
    first_sign = (-1) ** (n + int(shift))
    next_sign = (-1) ** (n + 1 + int(shift))
    truth = {
        "A": second > first,
        "B": magnitude_limit != 0,
        "C": first_sign == next_sign,
        "D": log_first == 0,
    }

    # For every admissible n, log(n)+extra exceeds the positive denominator log(n),
    # so each signed term stays at least one unit from zero. The two parities lie on
    # opposite sides of zero and cannot have a common limit.
    separation = abs(first_sign - next_sign) if log_first > 0 and extra > 0 else 0
    by_limit = ["B"] if separation > 0 else []
    by_conditions = [letter for letter, holds in truth.items() if holds]
    need(by_conditions == by_limit, "the alternating-series conditions and parity limits disagree")

    statements = {
        "A": "The magnitudes of the terms eventually increase.",
        "B": "The magnitudes of the terms approach a nonzero limit.",
        "C": "The terms eventually all have the same sign.",
        "D": "The denominator of the first term is zero.",
    }
    need(
        {k: " ".join(text.split()) for k, text in item["options"].items()} == statements,
        "all four statements must agree with the claims tested",
    )
    need(log_next > log_first and first > second, "log growth reverses under reciprocation")
    need(
        first > 0 and second > 0 and first_sign * next_sign == -1,
        "dropping the sign factor would remove alternation",
    )
    need(math.log(1) == 0 and log_first > 0, "the excluded index n=1 is the denominator's zero")
    return editorial_record(
        item,
        by_conditions,
        {
            "A": "transfer-logarithm-growth-to-reciprocal",
            "C": "drop-alternating-factor",
            "D": "use-index-before-series-start",
        },
    )


CHECKS = {Q21: check_q21, Q22: check_q22}


def records() -> dict[str, dict[str, Any]]:
    return {item_id: check() for item_id, check in CHECKS.items()}


if __name__ == "__main__":
    print(yaml.safe_dump(records(), sort_keys=False), end="")
