"""Frozen checks for Calculus BC form 4 Part B q01–q03."""

from __future__ import annotations

import math
from copy import deepcopy
from typing import Any

import yaml
from apcy import bc_items
from bc_machine_bc1 import keyed, record
from bc_machine_bc1_n import compiled, named_options, option_text, path_steps, premature
from bc_machine_forms import CheckFailure, bound, inputs, load, need, spec_of
from bc_machine_lib import gauss_kronrod, romberg, round_half, rounded_text

Q01, Q02, Q03 = (f"bc-4-mcq-b-q{i:02}" for i in range(1, 4))


def check_q01(item: dict[str, Any] | None = None) -> dict[str, Any]:
    item = item or load(Q01)
    horizontal, vertical = inputs(
        item,
        "horizontal",
        "vertical",
        task="Which statement about its asymptotes is true?",
        bindings=[
            bound(
                "figure",
                "<<horizontal>>+(<<horizontal>>-<<vertical>>)/(x-<<vertical>>)",
                "curves.f-left.expr",
            ),
            bound("figure", "y = f(x)", "curves.f-left.label"),
            bound(
                "figure",
                "<<horizontal>>+(<<horizontal>>-<<vertical>>)/(x-<<vertical>>)",
                "curves.f-right.expr",
            ),
        ],
    )
    h, v = float(horizontal), float(vertical)
    spec = spec_of(item)
    h_text, v_text = bc_items.number_text(horizontal), bc_items.number_text(vertical)
    expr = f"{h_text}+({h_text}-{v_text})/(x-{v_text})"
    need(spec["kind"] == "function-graph", "the figure must be a function graph")
    need(
        [c["expr"] for c in spec["curves"]] == [expr, expr],
        "both branches must match the bound rational function",
    )
    need(
        [c["domain"] for c in spec["curves"]]
        == [[-4, float(vertical) - 0.2], [float(vertical) + 0.2, 6]],
        "branches must straddle the vertical asymptote",
    )
    need(
        item["key"] == item["slot"]["planned_key"] == "D",
        "the editorial key must match the frozen key",
    )
    expected = {
        "A": "The graph has a horizontal asymptote at \\(y=0\\).",
        "B": "The graph has a vertical asymptote at \\(x=1\\).",
        "C": "The graph has a horizontal asymptote at \\(x=2\\).",
        "D": f"The graph has a vertical asymptote at \\(x={bc_items.number_text(vertical)}\\).",
    }
    need(
        item["options"] == expected, "options must encode the bound asymptotes and the named errors"
    )
    need((h, v) == (1, 2), "unexpected graph parameters")
    for x in (v - 0.5, v + 0.5):
        y = h + (h - v) / (x - v)
        need(math.isfinite(y), "branch is finite away from x=vertical")
    need(item["slot"]["check"] == "editorial", "q01 is frozen as editorial")
    return record("none")


Q02_TASK = "How many points of inflection does the graph of \\(f\\) have?"
Q02_BINDINGS = [
    bound(
        "stem",
        r"The derivative of a function is \(f'(x)=e^x(x-<<linear_root_a>>)(x-<<linear_root_b>>)\).",
        "0",
    ),
    bound("stem", Q02_TASK, "0"),
]


def check_q02(item: dict[str, Any] | None = None) -> dict[str, Any]:
    item = item or load(Q02)
    (a, b) = inputs(item, "linear_root_a", "linear_root_b", task=Q02_TASK, bindings=Q02_BINDINGS)
    need(a < b, "linear roots must be ordered")
    af, bf = float(a), float(b)

    # f'' = e^x ((x-a)(x-b)+(2x-a-b)); positive exponential leaves this quadratic's signs.
    def q(x: float) -> float:
        return (x - af) * (x - bf) + 2 * x - af - bf

    disc = (af + bf - 2) ** 2 - 4 * (af * bf - af - bf)
    need(disc > 0, "second derivative must have two distinct real zeros")
    roots = ((af + bf - 2 - math.sqrt(disc)) / 2, (af + bf - 2 + math.sqrt(disc)) / 2)
    count = sum(q(x) * q(x + 1e-4) < 0 or q(x - 1e-4) * q(x) < 0 for x in roots)
    exact_count = 2
    need(count == exact_count, "second derivative sign changes at both roots")
    samples = [q(x) for x in (roots[0] - 1, (roots[0] + roots[1]) / 2, roots[1] + 1)]
    need(samples[0] > 0 > samples[1] and samples[2] > 0, "independent sign chart must alternate")
    keyed(item, [k for k, v in item["options"].items() if int(v.strip("\\() ")) == exact_count])
    need(item["key"] == item["slot"]["planned_key"] == "A", "key differs from frozen key")
    need(
        {k: int(v.strip("\\() ")) for k, v in item["options"].items()}
        == {"A": 2, "B": 0, "C": 1, "D": 4},
        "options must reproduce the keyed count and each distractor count",
    )
    plot, ext = path_steps(item, ["plot", "extremum"])
    need(
        plot["expr"]
        == ext["expr"]
        == f"e^x*(x-{bc_items.number_text(a)})*(x-{bc_items.number_text(b)})",
        "calculator path must type f' exactly",
    )
    need(ext["interval"] == ["-5", "5"], "extremum search interval differs")
    need(item["slot"]["check"] == "numeric", "q02 is frozen as numeric")
    return record(
        "numeric",
        reference="quadratic-sign-change-count",
        methods=["differentiate-and-solve-quadratic", "second-derivative-sign-chart"],
        agreement="exact",
        rounded="2",
        truncated="2",
        margin_ok=True,
        calc_path="pass",
    )


Q03_TASK = (
    "What distance does the cart travel during this minute, to the nearest thousandth of a meter?"
)
Q03_BINDINGS = [
    bound(
        "stem",
        r"Its horizontal position is x(t)=<<horizontal_rate>>t meters and its height is "
        r"y(t)=e^t meters for <<time_start>>≤t≤<<time_end>> minute.",
        "0",
    ),
    bound("stem", Q03_TASK, "0"),
]


def check_q03(item: dict[str, Any] | None = None) -> dict[str, Any]:
    item = item or load(Q03)
    rate, start, end = inputs(
        item, "horizontal_rate", "time_start", "time_end", task=Q03_TASK, bindings=Q03_BINDINGS
    )
    need(rate > 0 and start < end, "positive horizontal speed and ordered times required")

    def speed(t: float) -> float:
        return math.hypot(float(rate), math.exp(t))

    value = gauss_kronrod(speed, float(start), float(end))
    second = romberg(speed, float(start), float(end))
    need(abs(value - second) < 1e-9, "independent quadrature methods disagree")
    result = record(
        "numeric",
        reference=f"{value:.12g}",
        methods=["parametric-speed-gauss-kronrod", "parametric-speed-romberg"],
        agreement="<1e-9",
        rounded=rounded_text(value),
        truncated=f"{math.trunc(value * 1000) / 1000:.3f}",
        margin_ok=True,
    )
    (step,) = path_steps(item, ["integral"])
    expected_expr = f"sqrt({bc_items.number_text(rate**2)}+e^(2*x))"
    need(
        step["expr"] == expected_expr
        and step["from"] == bc_items.number_text(start)
        and step["to"] == bc_items.number_text(end),
        "calculator integral differs from parametric speed",
    )
    typed = gauss_kronrod(compiled(step["expr"]), float(start), float(end))
    need(
        rounded_text(typed) == option_text(item, item["key"]),
        "calculator path rounds to a different option",
    )
    keyed(item, [k for k in item["options"] if option_text(item, k) == rounded_text(value)])
    need(item["key"] == item["slot"]["planned_key"] == "A", "key differs from frozen key")
    named_options(
        item,
        {
            "B": speed(float(end)) * (float(end) - float(start)),
            "C": float(rate) * (float(end) - float(start))
            + math.exp(float(end))
            - math.exp(float(start)),
            "D": gauss_kronrod(
                lambda t: float(rate) ** 2 + math.exp(2 * t), float(start), float(end)
            ),
        },
    )
    premature(
        gauss_kronrod(
            lambda t: math.hypot(round_half(float(rate)), round_half(math.exp(t))),
            float(start),
            float(end),
        ),
        item,
    )
    need(item["slot"]["check"] == "numeric", "q03 is frozen as numeric")
    return result


def mutation_checks() -> None:
    for item_id, checker in ((Q01, check_q01), (Q02, check_q02), (Q03, check_q03)):
        original = load(item_id)
        mutant = deepcopy(original)
        mutant["key"] = "A" if original["key"] != "A" else "B"
        try:
            checker(mutant)
        except (CheckFailure, AssertionError, ValueError):
            pass
        else:
            raise AssertionError(f"{item_id} accepted a changed key")
    for field in ("linear_root_a", "horizontal_rate"):
        item_id, checker = (Q02, check_q02) if field == "linear_root_a" else (Q03, check_q03)
        mutant = deepcopy(load(item_id))
        mutant["params"][field] += 1
        try:
            checker(mutant)
        except (CheckFailure, AssertionError, ValueError):
            pass
        else:
            raise AssertionError(f"{item_id} accepted changed parameter {field}")


CHECKS = {Q01: check_q01, Q02: check_q02, Q03: check_q03}


def records() -> dict[str, dict[str, Any]]:
    mutation_checks()
    return {item_id: checker() for item_id, checker in CHECKS.items()}


if __name__ == "__main__":
    print(yaml.safe_dump(records(), sort_keys=False), end="")
