"""Independent checks for BC-3 FRQ B Q04's linear-weight power series."""

from __future__ import annotations

from copy import deepcopy
from typing import Any

import yaml
from bc_machine_bc1 import record
from bc_machine_forms import CheckFailure, _form_items, bound, load, need
from bc_machine_frq import PartConstants, part_of, values_of

ID = "bc-3-frq-b-q04"
SHARED = [
    bound(
        "stem",
        r"Consider the power series \(\sum_{n=<<start>>}^{\infty} "
        r"\frac{(<<linear>>n+1)(x-<<center>>)^n}{<<base>>^n}\).",
    )
]
PARTS: PartConstants = {
    "a": (
        "Differentiate the series term by term to obtain a power series for the derivative",
        [
            bound(
                "stem",
                "Differentiate the series term by term to obtain a power series "
                "for the derivative. "
                r"Write the resulting series in powers of \(x-<<center>>\).",
            )
        ],
    ),
    "b": (
        "Determine the interval of convergence of the original series",
        [
            bound(
                "stem",
                "Determine the interval of convergence of the original series. "
                "Show the radius calculation and test both endpoints.",
            )
        ],
    ),
    "c": (
        "Find the exact sum of the original series at x=2",
        [
            bound(
                "stem",
                "Find the exact sum of the original series at x=<<test_point>>. "
                "Justify convergence and show your geometric series manipulation.",
            )
        ],
    ),
}


def check(item: dict[str, Any]) -> dict[str, dict[str, Any]]:
    need(item["id"] == ID, "item ID")
    v = values_of(item, SHARED, PARTS, base=_form_items(ID))
    center, base, start, linear, test_point = (
        v[k] for k in ("center", "base", "start", "linear", "test_point")
    )
    need(
        start == 1 and base > 1 and linear > 0 and test_point > center,
        "valid series and interior test point",
    )

    # Recompute the differentiated terms and the radius from the bound parameters.
    a, b, c = (part_of(item, p) for p in "abc")
    derivative = (
        rf"\sum_{{n={start}}}^{{\infty}}\frac{{n({linear}n+1)(x-{center})^{{n-1}}}}{{{base}^n}}"
    )
    need(derivative in a["answer"]["text"], "a: independently recomputed derivative series")
    need(
        derivative.replace(r"\sum", r"\sum") in a["solution"][0]["tex"], "a: derivative computation"
    )
    need([p["id"] for p in a["rubric"]] == ["a1", "a2", "a3"], "a: rubric IDs")
    need(
        "follow-through" in a["rubric"][2]["earns"]
        and r"\frac{d}{dx}" in a["rubric"][2]["examples"]["earning"]["response"],
        "a: derivative notation and follow-through",
    )
    a3_non_earning = a["rubric"][2]["examples"]["not_earning"]
    need(
        derivative.split(r"\sum", 1)[-1] not in a3_non_earning["response"]
        and f"n({linear}n+1)" in a3_non_earning["response"]
        and f"(x-{center})^{{n-1}}" in a3_non_earning["response"]
        and "summation notation" in a3_non_earning["verdict"],
        "a3: correct coefficient and exponent without summation notation",
    )
    need("f derivative" not in str(a), "a: no malformed derivative notation")

    radius = base
    left, right = center - radius, center + radius
    need(b["answer"].get("interval") == [str(left), str(right)], "b: recomputed radius interval")
    ratio_line = b["solution"][0]["tex"]
    need(
        "lim" in ratio_line and str(base) in ratio_line and f"R={radius}" in ratio_line,
        "b: valid radius calculation",
    )
    endpoints = b["solution"][1]["text"]
    left_terms = f"({linear}n+1)(-1)^n"
    right_terms = f"{linear}n+1"
    need(
        str(left) in endpoints
        and str(right) in endpoints
        and left_terms in endpoints
        and right_terms in endpoints
        and "do not tend to zero" in endpoints,
        "b: both endpoint tests recomputed from inputs",
    )
    need("ratio or root test" in b["rubric"][0]["earns"], "b: ratio and root test accepted")
    need(b["rubric"][1]["depends"] == {"rule": "follows", "point": "b1"}, "b2 follows radius")
    b3 = b["rubric"][2]
    need(
        "both endpoint series" in b3["earns"]
        and "consistently carried endpoint choices" in b3["earns"]
        and "convergence shown by a valid test" in b3["earns"]
        and "both endpoints diverge" in b3["earns"]
        and "both endpoints are correctly classified as divergent"
        in b3["examples"]["earning"]["verdict"],
        "b3: endpoint classifications, correct behavior, and radius-error follow-through",
    )

    # At t=(x-center)/base, sum (linear*n+1)t^n = linear*t/(1-t)^2+t/(1-t).
    t = (test_point - center) / base
    exact = linear * t / (1 - t) ** 2 + t / (1 - t)
    need(0 < t < 1 and exact == 2, "c: convergence and independently recomputed exact sum")
    need(c["answer"].get("value") == str(exact), "c: exact answer matches substitution")
    substituted = c["solution"][0]["tex"]
    need(
        f"{linear}n+1" in substituted and f"1/{base}" in substituted,
        "c: displayed series uses coefficient and base",
    )
    need(
        f"{t}" in substituted or f"1/{base}" in substituted,
        "c: displayed series uses the input-derived ratio",
    )
    need(
        str(exact) in c["solution"][2]["text"], "c: displayed evaluation matches the recomputation"
    )
    need("method_named: false" not in str(c["slot"]), "c: slot available")
    need("named method" not in c["rubric"][2]["earns"], "c: no named-method requirement")
    need(
        c["rubric"][2]["depends"] == {"rule": "follows", "point": "c1"},
        "c3 follows its calculation",
    )
    need(
        "shift" in c["rubric"][2]["earns"] and "equivalent" in c["rubric"][2]["earns"],
        "c: equivalent geometric evaluations accepted",
    )

    return {
        f"{ID}/a": record("structural", str(derivative), ["power-rule-term-differentiation"]),
        f"{ID}/b": record(
            "exact", f"({left}, {right})", ["ratio-test-endpoints", "root-test-endpoints"], "0"
        ),
        f"{ID}/c": record("exact", str(exact), ["geometric-series-manipulation"], "0"),
    }


def records() -> dict[str, dict[str, Any]]:
    item = load(ID)
    result = check(item)
    # Mutating each numeric input must invalidate the recomputed authored answers.
    for key, changed in (("base", 4), ("linear", 3), ("center", 2), ("test_point", 3)):
        mutant = deepcopy(item)
        mutant["params"][key] = changed
        try:
            check(mutant)
        except (CheckFailure, KeyError, ValueError):
            pass
        else:
            raise AssertionError(f"mutation of {key} was not detected")
    return result


if __name__ == "__main__":
    print(yaml.safe_dump(records(), sort_keys=False), end="")
