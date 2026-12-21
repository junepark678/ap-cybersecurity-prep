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
    r"\frac{(n!)^2 x^{n}}{(2n)!}\) converge?"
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
        r"\frac{(n!)^2 x^{n}}{(<<center>>n)!}\) converge?",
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

    # For the upper branch, y=sqrt(r²−x²), so y'(0)=0 and y''(0)=−1/y(0).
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
            "A": "wrong-second-derivative-sign",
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
    need((center, index_start) == (2, 1), "the bound factorial coefficient and starting index")
    options = {
        "A": r"\((-4,4]\)",
        "B": r"\([-4,4]\)",
        "C": r"\([-4,4)\)",
        "D": r"\((-4,4)\)",
    }
    need(item["options"] == options, "all interval choices must match the tested boundaries")

    # b_(n+1)/b_n=|x|(n+1)/(2(2n+1)) -> |x|/4.
    need(3 / 4 < 1 and 5 / 4 > 1, "ratio test gives convergence exactly inside |x|=4")
    def boundary_ratio(n: int) -> float:
        return 2 * (n + 1) / (2 * n + 1)

    need(all(boundary_ratio(n) > 1 for n in range(1, 20)), "boundary terms increase")
    from math import comb

    need(
        all(4**n / (2 * n + 1) <= comb(2 * n, n) <= 4**n for n in range(1, 20)),
        "central binomial coefficient bounds hold",
    )
    need(
        all(4**n / comb(2 * n, n) >= 1 for n in range(1, 20)),
        "boundary terms do not vanish",
    )
    need(
        all((2 * n + 3) * (3 / 4) ** (n + 1) < (2 * n + 1) * (3 / 4) ** n
            for n in range(3, 20)),
        "central-binomial upper bound decays for an interior value",
    )
    candidates = ["D"] if 3 / 4 < 1 and boundary_ratio(1) > 1 else []
    keyed(item, candidates)
    need(candidates == ["D"], "ratio and boundary tests determine exactly option D")
    need(item["key"] == item["slot"]["planned_key"] == "D", "key must match the frozen plan")
    methods = item["methods"]
    expected_methods = {
        "ratio-test-and-boundary-terms": (
            "Compute the successive absolute-term ratio, then at x=4 and x=-4 observe that "
            "the magnitude ratio is 2(n+1)/(2n+1)>1, so terms fail to approach zero."
        ),
        "central-binomial-coefficient-bounds": (
            "Write each magnitude as |x|^n/binom(2n,n) and use "
            "4^n/(2n+1) <= binom(2n,n) <= 4^n; this proves convergence inside |x|<4 and "
            "terms bounded below by 1 at either boundary."
        ),
    }
    need(
        len(methods) == 2
        and {m["name"]: m["summary"] for m in methods} == expected_methods,
        "both independent methods must retain their verified derivations",
    )
    expected_errors = {
        "A": "assume-right-boundary-converges",
        "B": "include-both-boundaries",
        "C": "assume-left-boundary-converges",
    }
    need(
        {d["option"]: d["error"] for d in item["distractors"]} == expected_errors,
        "each wrong interval must reflect its boundary error",
    )
    need(
        {d["option"]: d["note"] for d in item["distractors"]}
        == {
            "A": (
                "Includes x=4 by assuming boundary equality is enough, although its terms do "
                "not approach zero."
            ),
            "B": (
                "Includes x=-4 and x=4 despite the terms failing to approach zero at both "
                "boundaries."
            ),
            "C": (
                "Includes x=-4 by assuming boundary equality is enough, although its terms do "
                "not approach zero."
            ),
        },
        "all three distractor explanations must match their interval errors",
    )
    need(item["slot"]["check"] == "exact", "q17 requires exact review")
    return record(
        "exact", methods=list(expected_methods), reference="ratio-and-binomial-bounds"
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

    original = load(Q17)
    for section, mutation in (
        ("options", lambda value: value.__setitem__("A", r"[-4,4]")),
        ("methods", lambda value: value[0].__setitem__("summary", "ratio test")),
        ("distractors", lambda value: value[0].__setitem__("error", "other-error")),
    ):
        changed = deepcopy(original)
        mutation(changed[section])
        try:
            check_q17(changed)
        except CheckFailure:
            pass
        else:
            raise AssertionError(f"q17 accepted a mutated {section}")


def records() -> dict[str, dict[str, Any]]:
    mutation_checks()
    return {item_id: check() for item_id, check in CHECKS.items()}


if __name__ == "__main__":
    print(yaml.safe_dump(records(), sort_keys=False), end="")
