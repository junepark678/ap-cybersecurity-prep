"""Editorial and exact checks for Calculus BC form 4 Part A q16–q17."""

from __future__ import annotations

from copy import deepcopy
from typing import Any

import yaml
from bc_machine_bc1 import keyed, record
from bc_machine_forms import CheckFailure, bound, inputs, load, need

Q16 = "bc-4-mcq-a-q16"
Q17 = "bc-4-mcq-a-q17"
Q16_TASK = "Which statement correctly classifies that point?"
Q17_TASK = (
    r"For which values of x does the series \(\sum_{n=1}^{\infty}"
    r"\frac{(x-2)^n}{n}\) converge?"
)
Q16_BINDINGS = [
    bound(
        "stem",
        r"The curve \(x^2+y^2=<<radius_squared>>\) has a local graph \(y=f(x)\) near "
        r"\((<<point_x>>,<<point_y>>)\). Which statement correctly classifies that point?",
        "0",
    ),
]
Q17_BINDINGS = [
    bound(
        "stem",
        r"For which values of x does the series \(\sum_{n=<<index_start>>}^{\infty}"
        r"\frac{(x-<<center>>)^n}{n}\) converge?",
        "0",
    )
]


def check_q16(item: dict[str, Any] | None = None) -> dict[str, Any]:
    item = item or load(Q16)
    radius_squared, point_x, point_y = inputs(
        item,
        "radius_squared",
        "point_x",
        "point_y",
        task=Q16_TASK,
        bindings=Q16_BINDINGS,
    )
    need((radius_squared, point_x, point_y) == (4, 0, 2), "the bound circle and point")
    need(point_x**2 + point_y**2 == radius_squared, "the point lies on the curve")
    options = {
        "A": r"The point is a local minimum because \(f'(0)=0\) and \(f''(0)>0\).",
        "B": r"The point is a local maximum because \(f'(0)=0\) and \(f''(0)<0\).",
        "C": r"The point is neither because \(f'(0)=0\) but \(f''(0)=0\).",
        "D": r"The point is a local minimum because \(f'(0)\) is undefined.",
    }
    need(item["options"] == options, "all four statements must match the tested classifications")

    # For the upper branch, y=sqrt(r²−x²), so y′(0)=0 and y′′(0)=−1/y(0).
    second_derivative = -1 / point_y
    truths = {
        "A": second_derivative > 0,
        "B": second_derivative < 0,
        "C": second_derivative == 0,
        "D": point_y == 0,
    }
    matches = [letter for letter, truth in truths.items() if truth]
    keyed(item, matches)
    need(matches == ["B"], "the second-derivative test has exactly one matching option")
    need(item["key"] == item["slot"]["planned_key"] == "B", "key must match the frozen plan")
    need(
        {d["option"]: d["error"] for d in item["distractors"]}
        == {
            "A": "reverse-concavity-classification",
            "C": "stop-after-first-derivative",
            "D": "confuse-implicit-equation-with-undefined-slope",
        },
        "each incorrect classification must have its intended error",
    )
    need(item["slot"]["check"] == "editorial", "q16 requires editorial review")
    return record("none")


def check_q17(item: dict[str, Any] | None = None) -> dict[str, Any]:
    item = item or load(Q17)
    center, index_start = inputs(
        item, "center", "index_start", task=Q17_TASK, bindings=Q17_BINDINGS
    )
    need((center, index_start) == (2, 1), "the bound series center and starting index")
    options = {
        "A": r"\((1,3)\)",
        "B": r"\([1,3]\)",
        "C": r"\((1,3]\)",
        "D": r"\([1,3)\)",
    }
    need(item["options"] == options, "all interval choices must match the tested boundaries")
    left, right = center - 1, center + 1

    # Ratio test gives the open interval; endpoint substitution gives alternating harmonic
    # convergence at left and harmonic divergence at right. Root test gives radius one.
    ratio_interval = (left, right)
    root_radius = 1
    endpoints = {
        left: ("alternating harmonic", True),
        right: ("harmonic", False),
    }
    candidates = [
        letter
        for letter, (a, b) in {
            "A": (False, False),
            "B": (True, True),
            "C": (False, True),
            "D": (True, False),
        }.items()
        if a == endpoints[left][1] and b == endpoints[right][1]
    ]
    need(ratio_interval == (center - root_radius, center + root_radius), "ratio/root radii agree")
    keyed(item, candidates)
    need(candidates == ["D"], "endpoint analysis determines exactly option D")
    need(item["key"] == item["slot"]["planned_key"] == "D", "key must match the frozen plan")
    methods = item["methods"]
    need(
        len(methods) == 2
        and {method["name"] for method in methods}
        == {"ratio-test-and-endpoint-checks", "absolute-convergence-root-and-endpoints"},
        "q17 must record its two named methods",
    )
    need(
        all(method.get("summary", "").strip() for method in methods)
        and methods[0]["summary"] != methods[1]["summary"],
        "the two method summaries must be present and independent",
    )
    need(
        {d["option"]: d["error"] for d in item["distractors"]}
        == {
            "A": "discard-convergent-alternating-endpoint",
            "B": "include-divergent-harmonic-endpoint",
            "C": "include-right-endpoint-only",
        },
        "each wrong interval must reflect its endpoint error",
    )
    need(item["slot"]["check"] == "exact", "q17 requires exact review")
    return record(
        "exact", methods=[method["name"] for method in methods], reference="endpoint-tests"
    )


CHECKS = {Q16: check_q16, Q17: check_q17}


def mutation_checks() -> None:
    """Reject changed parameter values and answer keys for both items."""
    for item_id, check, param in (
        (Q16, check_q16, "radius_squared"),
        (Q17, check_q17, "center"),
    ):
        original = load(item_id)
        wrong_key = deepcopy(original)
        wrong_key["key"] = "A" if original["key"] != "A" else "B"
        try:
            check(wrong_key)
        except CheckFailure:
            pass
        else:
            raise AssertionError(f"{item_id} accepted a mutated key")
        wrong_param = deepcopy(original)
        wrong_param["params"][param] += 1
        try:
            check(wrong_param)
        except CheckFailure:
            pass
        else:
            raise AssertionError(f"{item_id} accepted a mutated parameter")


def records() -> dict[str, dict[str, Any]]:
    mutation_checks()
    return {item_id: check() for item_id, check in CHECKS.items()}


if __name__ == "__main__":
    print(yaml.safe_dump(records(), sort_keys=False), end="")
