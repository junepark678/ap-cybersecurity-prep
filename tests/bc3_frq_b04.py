"""Independent checks for BC-3 FRQ B Q04's linear-weight power series."""

from __future__ import annotations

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
        r"\frac{(2n+1)(x-<<center>>)^n}{<<base>>^n}\).",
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
    center, base, start = v["center"], v["base"], v["start"]
    need((center, base, start) == (1, 3, 1), "independently chosen series parameters")
    a, b, c = (part_of(item, p) for p in "abc")
    derivative = r"\sum_{n=1}^{\infty}\frac{n(2n+1)(x-1)^{n-1}}{3^n}"
    need(
        derivative in a["answer"]["text"] and derivative in a["solution"][0]["tex"],
        "a: power rule, coefficient, exponent, and series",
    )
    need([p["id"] for p in a["rubric"]] == ["a1", "a2", "a3"], "a: rubric point identities")
    for point in a["rubric"]:
        for example in ("earning", "not_earning"):
            need(
                bool(point["examples"][example]["response"])
                and bool(point["examples"][example]["verdict"]),
                f"a: complete {example} example",
            )
    need(
        "power rule" in a["rubric"][0]["earns"]
        and "coefficient" in a["rubric"][1]["earns"]
        and "x-1" in a["rubric"][2]["earns"],
        "a: rubric rewards required differentiation evidence",
    )

    ratio = r"\frac{|x-1|}{3}"
    need(
        ratio in b["solution"][0]["tex"]
        and b["answer"]
        == {"text": r"The interval of convergence is \((-2,4)\).", "interval": ["-2", "4"]},
        "b: ratio radius and interval",
    )
    endpoint = b["solution"][1]["text"]
    need(
        "(2n+1)(-1)^n" in endpoint and "2n+1" in endpoint and "do not tend to zero" in endpoint,
        "b: both distinct endpoint series fail the term test",
    )
    need([p["id"] for p in b["rubric"]] == ["b1", "b2", "b3"], "b: rubric point identities")
    for point in b["rubric"]:
        for example in ("earning", "not_earning"):
            need(
                bool(point["examples"][example]["response"])
                and bool(point["examples"][example]["verdict"]),
                f"b: complete {example} example",
            )
    need(
        "radius" in b["rubric"][0]["earns"]
        and "open interval" in b["rubric"][1]["earns"]
        and "both endpoint" in b["rubric"][2]["earns"],
        "b: rubric rewards radius, open interval, and endpoint justifications",
    )

    need(c["answer"] == {"text": "The sum at x=2 is 2.", "value": "2"}, "c: exact interior sum")
    need(
        "2\\sum_{n=1}" in c["solution"][0]["tex"]
        and "differentiation gives" in c["solution"][2]["text"]
        and "2(3/4)+1/2=2" in c["solution"][2]["text"],
        "c: geometric manipulation and evaluation",
    )
    need([p["id"] for p in c["rubric"]] == ["c1", "c2", "c3"], "c: rubric point identities")
    for point in c["rubric"]:
        for example in ("earning", "not_earning"):
            need(
                bool(point["examples"][example]["response"])
                and bool(point["examples"][example]["verdict"]),
                f"c: complete {example} example",
            )
    need(
        "Substitutes" in c["rubric"][0]["earns"]
        and "Justifies convergence" in c["rubric"][1]["earns"]
        and "geometric sum and its derivative" in c["rubric"][2]["earns"],
        "c: rubric rewards substitution, convergence, and actual sum manipulation",
    )

    return {
        f"{ID}/a": record(
            "structural",
            derivative,
            ["power-rule-term-differentiation", "differentiate-reindexed-geometric-series"],
        ),
        f"{ID}/b": record("exact", "(-2, 4)", ["ratio-test-endpoints", "root-test-endpoints"], "0"),
        f"{ID}/c": record(
            "exact", "2", ["alternating-series-log-sum", "integrate-geometric-series"], "0"
        ),
    }


def records() -> dict[str, dict[str, Any]]:
    return check(load(ID))


if __name__ == "__main__":
    print(yaml.safe_dump(records(), sort_keys=False), end="")
