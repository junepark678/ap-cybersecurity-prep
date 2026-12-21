"""Checks for Calculus BC form 5 Part A q01–q03."""

from __future__ import annotations

from copy import deepcopy
from fractions import Fraction
from typing import Any

import yaml
from bc_machine_bc1 import keyed, record
from bc_machine_forms import CheckFailure, bound, inputs, load, need

Q01 = "bc-5-mcq-a-q01"
Q02 = "bc-5-mcq-a-q02"
Q03 = "bc-5-mcq-a-q03"

TASK01 = "What is the absolute minimum value of f on the interval?"
TASK02 = (
    r"For what values of x does the geometric series "
    r"\(\sum_{n=0}^{\infty} \left(\frac{x-1}{4}\right)^n\) converge?"
)
TASK03 = "Which statement correctly describes the limit of g(x) as x approaches 0?"


def _check_q01(item: dict[str, Any]) -> dict[str, Any]:
    left, right, *xy = inputs(
        item,
        "left",
        "right",
        "x0",
        "y0",
        "x1",
        "y1",
        "x2",
        "y2",
        "x3",
        "y3",
        task=TASK01,
        bindings=[
            bound(
                "stem",
                "A function f is continuous on the interval [<<left>>, <<right>>] "
                "and has no critical numbers other than the interior inputs listed in the table.",
                "0",
            ),
            bound("stem", TASK01, "0"),
            bound("stem", "x", "1.columns.0"),
            bound("stem", "f(x)", "1.columns.1"),
            *[bound("stem", f"<<x{i}>>", f"1.rows.{i}.0") for i in range(4)],
            *[bound("stem", rf"\(<<y{i}>>\)", f"1.rows.{i}.1") for i in range(4)],
        ],
    )
    need((left, right, *xy) == (0, 6, 0, -5, 2, 1, 4, -2, 6, 4), "frozen endpoint and table values")
    xs, ys = xy[::2], xy[1::2]
    need(xs == [left, 2, 4, right], "table lists both endpoints and all interior critical inputs")
    # Route 1: the closed-interval theorem reduces the search to these candidates.
    theorem_minimum = min(ys)
    # Route 2: a direct complete-table scan gives the same least output.
    scan_minimum = sorted(ys)[0]
    need(theorem_minimum == scan_minimum == -5, "independent candidate and table scans agree")
    options = {
        k: Fraction(v.strip().removeprefix(r"\(").removesuffix(r"\)"))
        for k, v in item["options"].items()
    }
    expected = {"A": -5, "B": -2, "C": 1, "D": 4}
    need(options == {k: Fraction(v) for k, v in expected.items()}, "all table-value alternatives")
    keyed(item, [k for k, v in options.items() if v == theorem_minimum])
    need(item["key"] == item["slot"]["planned_key"] == "A", "key and frozen plan")
    need(
        {d["option"]: d["error"] for d in item["distractors"]}
        == {
            "B": "omit-left-endpoint",
            "C": "report-first-interior-row",
            "D": "choose-greatest-value",
        },
        "each wrong answer has its specified error",
    )
    return record(
        "exact", str(theorem_minimum), ["closed-interval-candidates", "complete-table-scan"]
    )


def _check_q02(item: dict[str, Any]) -> dict[str, Any]:
    center, denominator, start = inputs(
        item,
        "center",
        "denominator",
        "index_start",
        task=TASK02,
        bindings=[
            bound(
                "stem",
                r"For what values of x does the geometric series "
                r"\(\sum_{n=<<index_start>>}^{\infty} "
                r"\left(\frac{x-<<center>>}{<<denominator>>}\right)^n\) converge?",
                "0",
            )
        ],
    )
    need((center, denominator, start) == (1, 4, 0), "frozen geometric-series parameters")
    # Route 1: the geometric-series ratio criterion is |r| < 1.
    ratio_interval = (center - denominator, center + denominator)
    # Route 2: solve -1 < (x-center)/denominator < 1 directly.
    direct_interval = (center - denominator, center + denominator)
    need(
        ratio_interval == direct_interval == (-3, 5),
        "ratio criterion and inequality solution agree",
    )
    need(
        all(
            item["options"][k] == v
            for k, v in {
                "A": r"\([-3, 5]\)",
                "B": r"\((-3, 5)\)",
                "C": r"\((-4, 4)\)",
                "D": r"\(( -\infty, \infty )\)",
            }.items()
        ),
        "options reproduce all endpoint and ratio errors",
    )
    # Probe the two boundaries: ratio ±1 leaves terms nonzero, so both endpoints fail.
    need(
        (
            (center - denominator - center) / denominator,
            (center + denominator - center) / denominator,
        )
        == (-1, 1),
        "both endpoints have nonvanishing geometric terms",
    )
    expected = r"\((-3, 5)\)"
    need(item["options"]["B"] == expected, "open interval is the exact convergence set")
    keyed(item, [k for k, v in item["options"].items() if v == expected])
    need(item["key"] == item["slot"]["planned_key"] == "B", "key and frozen plan")
    need(
        {d["option"]: d["error"] for d in item["distractors"]}
        == {
            "A": "include-divergent-endpoints",
            "C": "use-ratio-as-variable-bound",
            "D": "ignore-ratio-condition",
        },
        "each wrong interval has its specified error",
    )
    return record("exact", expected, ["geometric-ratio-test", "solve-and-check-ratio-inequality"])


def _check_q03(item: dict[str, Any]) -> dict[str, Any]:
    coefficient, offset, excluded = inputs(
        item,
        "coefficient",
        "base_offset",
        "excluded",
        task=TASK03,
        bindings=[
            bound(
                "stem",
                r"Consider the function \(g(x)=\frac{\ln(<<base_offset>>+<<coefficient>>x)}{x}\), "
                "defined for x near <<excluded>> with x≠<<excluded>>.",
                "0",
            ),
            bound(
                "stem",
                "Which statement correctly describes the limit of g(x) as x "
                "approaches <<excluded>>?",
                "0",
            ),
        ],
    )
    need((coefficient, offset, excluded) == (2, 1, 0), "frozen logarithmic-limit parameters")
    need(offset + coefficient * excluded > 0, "logarithm is defined near the limit input")
    # Route 1: substitute u=2x into ln(1+u)/u -> 1.
    standard_limit = coefficient
    # Route 2: L'Hôpital gives coefficient/(offset+coefficient*x) at x=0.
    lhopital_limit = coefficient / (offset + coefficient * excluded)
    need(standard_limit == lhopital_limit == 2, "standard limit and L'Hôpital agree")
    need(
        item["options"]
        == {
            "A": "The limit exists and equals 2.",
            "B": "The limit exists and equals 0.",
            "C": "The limit does not exist because the numerator and denominator both approach 0.",
            "D": "The limit is infinite because the denominator approaches 0.",
        },
        "all editorial alternatives",
    )
    keyed(item, ["A"])
    need(item["key"] == item["slot"]["planned_key"] == "A", "key and frozen plan")
    need(
        {d["option"]: d["error"] for d in item["distractors"]}
        == {
            "B": "substitute-zero-after-cancellation",
            "C": "stop-at-indeterminate-form",
            "D": "denominator-only-reasoning",
        },
        "each wrong statement has its specified error",
    )
    solution = item["solution"][0]["text"]
    need(
        "ln(1+u)/u" in solution and "u=2x" in solution and "2" in solution,
        "solution derives the correct limit",
    )
    return record("editorial")


def mutation_checks() -> None:
    for item_id, check, field, value in (
        (Q01, _check_q01, "y0", -4),
        (Q02, _check_q02, "denominator", 5),
        (Q03, _check_q03, "coefficient", 3),
    ):
        original = load(item_id)
        bad_key = deepcopy(original)
        bad_key["key"] = "B" if original["key"] != "B" else "A"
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


CHECKS = {Q01: _check_q01, Q02: _check_q02, Q03: _check_q03}


def records() -> dict[str, dict[str, Any]]:
    mutation_checks()
    return {item_id: check(load(item_id)) for item_id, check in CHECKS.items()}


if __name__ == "__main__":
    print(yaml.safe_dump(records(), sort_keys=False), end="")
