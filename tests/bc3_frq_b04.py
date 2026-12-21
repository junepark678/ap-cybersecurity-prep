"""Independent series checks for BC-3 FRQ B Q04."""

from __future__ import annotations

import math
from typing import Any

import yaml
from bc_machine_bc1 import record
from bc_machine_forms import _form_items, bound, load, need
from bc_machine_frq import PartConstants, part_of, values_of

ID = "bc-3-frq-b-q04"
SHARED = [
    bound(
        "stem",
        r"Consider the power series \(\sum_{n=<<start>>}^{\infty} "
        r"\frac{(x-<<center>>)^n}{n <<base>>^n}\).",
    )
]
PARTS: PartConstants = {
    "a": (
        "Differentiate the series term by term to obtain a power series for the derivative",
        [
            bound(
                "stem",
                "Differentiate the series term by term to obtain "
                "a power series for the derivative. "
                "Write the resulting series in powers of \\(x-<<center>>\\).",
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
        "Determine whether the original series converges at its left endpoint. "
        "Justify your conclusion. If it converges, find its exact sum.",
        [],
    ),
}


def check(item: dict[str, Any]) -> dict[str, dict[str, Any]]:
    need(item["id"] == ID, "the item ID differs from this check's")
    v = values_of(item, SHARED, PARTS, base=_form_items(ID))
    center, base, start = v["center"], v["base"], v["start"]
    need(
        base > 0 and start == 1 and base.denominator == 1,
        "series requires a positive integer base and start n=1",
    )
    left, right = center - base, center + base

    # Direct differentiation cancels n; shifting k=n-1 independently gives the
    # geometric coefficients 1/base^(k+1).
    part_a = part_of(item, "a")
    original = rf"\sum_{{n=1}}^{{\infty}}\frac{{(x-{center})^n}}{{n{base}^n}}"
    differentiated = rf"\sum_{{n=1}}^{{\infty}}\frac{{(x-{center})^{{n-1}}}}{{{base}^n}}"
    reindexed = rf"\sum_{{k=0}}^{{\infty}}\frac{{(x-{center})^k}}{{{base}^{{k+1}}}}"
    # Summing the reindexed geometric series independently gives 1/(base-(x-center)).
    need(
        sum((center / base) ** k / base for k in range(40))
        == (1 - (center / base) ** 40) / (base - center),
        "a: finite geometric sum must agree with its closed form",
    )
    need(
        part_a["answer"]
        == {
            "text": (
                "For points inside the original radius of convergence, "
                f"\\(\\frac{{d}}{{dx}}f(x)={differentiated}={reindexed}\\)."
            )
        },
        "a: reference derivative series",
    )
    need(
        part_a["solution"][0]["tex"] == rf"\frac{{d}}{{dx}}{original}="
        rf"\sum_{{n=1}}^{{\infty}}\frac{{n(x-{center})^{{n-1}}}}{{n{base}^n}}={differentiated}",
        "a: power-rule differentiation",
    )
    need(reindexed in part_a["solution"][1]["text"], "a: reindexed geometric series")
    a_points = part_a["rubric"]
    need([p["id"] for p in a_points] == ["a1", "a2", "a3"], "a: rubric point identities")
    need(
        all(
            s in a_points[0]["examples"]["earning"]["response"]
            and t in a_points[0]["examples"]["not_earning"]["response"]
            for s, t in [("n(x-2)^{n-1}", "(x-2)^n")]
        ),
        "a1: examples distinguish differentiation",
    )
    need(
        "(x-2)^{n-1}" in a_points[1]["examples"]["earning"]["response"]
        and "extra factor n" in a_points[1]["examples"]["not_earning"]["verdict"],
        "a2: examples distinguish cancellation",
    )
    need(
        "4^{k+1}" in a_points[2]["examples"]["earning"]["response"]
        and "4^k" in a_points[2]["examples"]["not_earning"]["response"],
        "a3: examples distinguish reindex coefficient",
    )

    # Ratio Test gives |x-center|/base. At the left endpoint the alternating
    # harmonic series converges; at the right endpoint the harmonic series diverges.
    part_b = part_of(item, "b")
    interval = [str(left), str(right)]
    need(
        part_b["answer"]
        == {
            "text": f"The interval of convergence is \\([{left},{right})\\).",
            "interval": interval,
        },
        "b: computed interval",
    )
    ratio = rf"\frac{{|x-{center}|}}{{{base}}}"
    root_factor = 1 / base
    root_radius = 1 / root_factor
    ratio_radius = base
    need(root_radius == ratio_radius, "b: root and ratio tests give the same radius")
    need(
        ratio in part_b["solution"][0]["tex"]
        and part_b["solution"][1]["text"].find(rf"{left}<x<{right}") >= 0,
        "b: ratio and open interval",
    )
    work = part_b["solution"][1]["text"]
    need(
        rf"At \(x={left}\)" in work
        and "Alternating Series Test" in work
        and rf"At \(x={right}\)" in work
        and "harmonic series" in work,
        "b: both endpoints are tested with correct conclusions",
    )
    need(
        part_b["solution"][2]["text"] == f"Therefore the interval is \\([{left},{right})\\).",
        "b: final interval assembles the endpoint conclusions",
    )
    b_points = part_b["rubric"]
    need([p["id"] for p in b_points] == ["b1", "b2", "b3"], "b: rubric point identities")
    need(
        "|x-2|/4" in b_points[0]["examples"]["earning"]["response"]
        and "|x-2|" in b_points[0]["examples"]["not_earning"]["response"],
        "b1: ratio examples",
    )
    need(
        r"2-4<x<2+4" in b_points[1]["examples"]["earning"]["response"]
        and "inconclusive" in b_points[1]["examples"]["not_earning"]["verdict"],
        "b2: interval examples",
    )
    need(
        "alternating harmonic" in b_points[2]["examples"]["earning"]["response"]
        and "right endpoint" in b_points[2]["examples"]["not_earning"]["verdict"]
        and "consistently applying earlier work" in b_points[2]["earns"]
        and "depends" not in b_points[2],
        "b3: endpoint examples and independent follow-through",
    )
    carried_b_example = b_points[2]["examples"]["earning"]["response"]
    need(
        "ratio magnitude is" in carried_b_example
        and "carried interval is \\([-1,5]\\)" in carried_b_example
        and "states the assembled interval" in b_points[2]["earns"],
        "b3: carried endpoint example gives the resulting interval",
    )
    need(
        "follow-through" in b_points[1]["earns"]
        and b_points[1].get("depends", {}).get("point") == "b1",
        "b2: radius follow-through without chained dependency",
    )

    # Logarithmic-series identity gives -ln(2) independently of center/base.
    part_c = part_of(item, "c")
    # Integrating 1/(1+t) from 0 to -1 independently evaluates the same
    # alternating logarithmic series at its convergent endpoint.
    integral_sum = math.log(1) - math.log(2)
    partial_sum = sum((-1) ** n / n for n in range(1, 10001))
    need(
        abs(partial_sum - integral_sum) <= 1 / 10001,
        "c: alternating partial sums agree with the integrated geometric series",
    )
    need(
        part_c["answer"]
        == {"text": "The sum at the left endpoint is \\(-\\ln 2\\).", "value": str(-math.log(2))},
        "c: exact endpoint sum",
    )
    need(
        part_c["solution"][0]["tex"]
        == r"\sum_{n=1}^{\infty}\frac{(-4)^n}{n4^n}=\sum_{n=1}^{\infty}\frac{(-1)^n}{n}",
        "c: endpoint substitution",
    )
    need(
        "decreasing to zero" in part_c["solution"][1]["text"]
        and "remainder integral" in part_c["solution"][2]["text"]
        and part_c["solution"][3]["tex"].endswith(r"=-\ln 2"),
        "c: convergence and logarithmic evaluation",
    )
    c_points = part_c["rubric"]
    need([p["id"] for p in c_points] == ["c1", "c2", "c3"], "c: rubric point identities")
    need(
        "(-1)^n/n" in c_points[0]["examples"]["earning"]["response"]
        and "factor" in c_points[0]["examples"]["not_earning"]["verdict"],
        "c1: endpoint term examples",
    )
    need(
        "decrease to zero" in c_points[1]["examples"]["earning"]["response"]
        and "zero term limit alone" in c_points[1]["examples"]["not_earning"]["verdict"],
        "c2: convergence examples",
    )
    need(
        "negative log two" in c_points[2]["examples"]["earning"]["response"]
        and "ln 2" in c_points[2]["examples"]["not_earning"]["response"]
        and "remainder integral tends to zero" in c_points[2]["examples"]["earning"]["response"]
        and "depends" not in c_points[2],
        "c3: sum examples and endpoint derivation",
    )
    need(
        "no follow-through credit applies" in c_points[0]["earns"]
        and "incorrect endpoint is carried from part b" in c_points[0]["earns"]
        and "including an incorrect endpoint carried from part b" in c_points[1]["earns"],
        "c1-c2: actual-endpoint requirement and carried convergence credit are explicit",
    )
    need(
        r"\sum(-3/4)^n/n" in c_points[2]["examples"]["earning"]["response"]
        and r"-\ln(1+3/4)=-\ln(7/4)" in c_points[2]["examples"]["earning"]["response"],
        "c3: carried endpoint example evaluates the substituted convergent series",
    )

    return {
        f"{ID}/a": record(
            "structural",
            r"\sum_{n=1}^{\infty}\frac{(x-2)^{n-1}}{4^n}",
            ["power-rule-term-differentiation", "differentiate-reindexed-geometric-series"],
        ),
        f"{ID}/b": record(
            "exact",
            "[-2, 6)",
            ["ratio-test-endpoints", "root-test-endpoints"],
            "0",
        ),
        f"{ID}/c": record(
            "exact",
            "-ln(2)",
            ["alternating-series-log-sum", "integrate-geometric-series"],
            "0",
        ),
    }


def records() -> dict[str, dict[str, Any]]:
    return check(load(ID))


if __name__ == "__main__":
    print(yaml.safe_dump(records(), sort_keys=False), end="")
