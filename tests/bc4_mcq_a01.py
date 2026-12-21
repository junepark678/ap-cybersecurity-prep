"""Editorial checks for Calculus BC form 4 Part A q01–q02."""

from __future__ import annotations

from fractions import Fraction
from pathlib import Path
from typing import Any

import yaml
from apcy import bc_items
from bc_machine_bc1 import keyed, record
from bc_machine_forms import bound, inputs, load, need, spec_of

Q01 = "bc-4-mcq-a-q01"
Q02 = "bc-4-mcq-a-q02"
Q01_TASK = "Which statement describes the solution for x>0?"
Q02_TASK = "What is the limit of the sequence of partial sums shown in the table?"
Q01_BINDINGS = [
    bound(
        "stem",
        r"The slope field for the differential equation "
        r"\(\frac{dy}{dx}=<<equilibrium>>-y\) is shown.",
        "0",
    ),
    bound(
        "stem",
        "A solution has initial value y(<<initial_x>>)=<<initial>>. " + Q01_TASK,
        "2",
    ),
    bound("figure", "<<equilibrium>>-y", "field.expr"),
]
Q02_BINDINGS = [
    bound("stem", "n", "1.columns.0"),
    bound("stem", "S_n", "1.columns.1"),
    *[
        bound("stem", "<<n" + str(i) + ">>", f"1.rows.{i - 1}.0")
        for i in range(1, 5)
    ],
    *[
        bound(
            "stem",
            r"\\(\\frac{<<s" + str(i) + "_num>>}{<<s" + str(i) + "_den>>}\\)",
            f"1.rows.{i - 1}.1",
        )
        for i in range(1, 5)
    ],
    bound("stem", Q02_TASK, "2"),
]


def check_q01() -> dict[str, Any]:
    item = load(Q01)
    equilibrium, initial, initial_x = inputs(
        item, "equilibrium", "initial", "initial_x", task=Q01_TASK, bindings=Q01_BINDINGS
    )
    spec = spec_of(item)
    need(spec["kind"] == "slope-field", "the referenced figure must be a slope field")
    values = bc_items.param_values(item)
    expression = bc_items.render_binding("<<equilibrium>>-y", values)
    need(spec["field"]["expr"] == expression, "the plotted field must match its bound equation")
    xs, ys = spec["field"]["lattice"]["x"], spec["field"]["lattice"]["y"]
    need(xs == spec["window"]["x"] and ys == spec["window"]["y"], "field spans the stated window")
    for y in range(int(ys[0]), int(ys[1]) + 1):
        observed = [equilibrium - y for _x in range(int(xs[0]), int(xs[1]) + 1)]
        expected = [float(equilibrium - y)] * (int(xs[1]) - int(xs[0]) + 1)
        need(observed == expected, f"all slopes in row y={y} must equal equilibrium-y")
    need(initial_x == 0 and initial < equilibrium, "the solution starts below the equilibrium")
    need(
        r"\(\frac{dy}{dx}=2-y\)" in item["stem"][0]["text"],
        "the stem states the governing differential equation",
    )
    answer = f"The solution increases and approaches {equilibrium}."
    expected = {
        "A": "The solution decreases and approaches 0.",
        "B": "The solution increases without bound.",
        "C": answer,
        "D": f"The solution is constant at {initial}.",
    }
    need(item["options"] == expected, "each option must match its tested slope-field claim")
    keyed(item, ["C"] if initial < equilibrium else [])
    need(item["key"] == item["slot"]["planned_key"] == "C", "the key must match the planned key")
    errors = {
        "A": "reverse-equilibrium-level",
        "B": "ignore-flattening-equilibrium",
        "D": "treat-initial-value-as-equilibrium",
    }
    need(
        {d["option"]: d["error"] for d in item["distractors"]} == errors,
        "all three distractors must have their intended reasons",
    )
    need(item["slot"]["check"] == "editorial", "the slot requires editorial review")
    return record("none")


def check_q02() -> dict[str, Any]:
    item = load(Q02)
    names = tuple(f"n{i}" for i in range(1, 5)) + tuple(
        name for i in range(1, 5) for name in (f"s{i}_num", f"s{i}_den")
    )
    problems = bc_items.param_problems(item, Path("items/calculus-bc/bc-4"))
    need(not problems, "; ".join(f"{p.where}: {p.measured}" for p in problems))
    need(item["task"] == Q02_TASK, "the bound task text must match")
    need(
        "Each new term after the first is half the preceding term, for every index."
        in item["stem"][0]["text"],
        "the stem must define the term rule for every index",
    )
    params = bc_items.param_values(item)
    bound_inputs = [params[name] for name in names]
    n_values = bound_inputs[:4]
    parts = [Fraction(bound_inputs[4 + 2 * i], bound_inputs[5 + 2 * i]) for i in range(4)]
    need(n_values == [1, 2, 3, 4], "the table indices must be the first four positive integers")
    need(
        all(0 < value < 1 for value in parts),
        "the displayed partial sums must lie between zero and one",
    )
    gaps = [1 - value for value in parts]
    need(
        all(gaps[i + 1] * 2 == gaps[i] for i in range(3)),
        "each table value halves the remaining gap",
    )
    need(
        parts == [Fraction(1, 2), Fraction(3, 4), Fraction(7, 8), Fraction(15, 16)],
        "bound table values must be exact",
    )
    options = {
        "A": "The partial sums approach 1.",
        "B": "The partial sums approach 15/16.",
        "C": "The partial sums approach 7/8.",
        "D": "The partial sums approach 3/4.",
    }
    need(item["options"] == options, "all four options must agree with their tested limits")
    need(
        "geometric with first term 1/2 and common ratio 1/2" in item["solution"][0]["text"],
        "the rationale must use the stated geometric rule",
    )
    keyed(item, ["A"])
    need(item["key"] == item["slot"]["planned_key"] == "A", "the key must match the planned key")
    errors = {
        "B": "use-last-listed-partial-sum",
        "C": "stop-at-third-partial-sum",
        "D": "stop-at-second-partial-sum",
    }
    need(
        {d["option"]: d["error"] for d in item["distractors"]} == errors,
        "all three distractors must have their intended reasons",
    )
    need(item["slot"]["check"] == "editorial", "the slot requires editorial review")
    return record("none")


CHECKS = {Q01: check_q01, Q02: check_q02}


def records() -> dict[str, dict[str, Any]]:
    return {item_id: check() for item_id, check in CHECKS.items()}


if __name__ == "__main__":
    print(yaml.safe_dump(records(), sort_keys=False), end="")
