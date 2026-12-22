"""Author checks for Calculus BC form 5 Part B q07–q09."""

from __future__ import annotations

import math
from copy import deepcopy
from fractions import Fraction
from typing import Any

import yaml
from apcy import bc_items
from bc_machine_bc1 import decimal_options, keyed, numeric_record, record
from bc_machine_bc1_n import compiled, named_options, premature
from bc_machine_forms import CheckFailure, bound, inputs, load, need
from bc_machine_lib import gauss_kronrod, rounded_text

Q07, Q08, Q09 = (f"bc-5-mcq-b-q{n:02}" for n in (7, 8, 9))


def check_q07(item: dict[str, Any] | None = None) -> dict[str, Any]:
    item = item or load(Q07)
    start, mid1, mid2, end, r0, r1, r2, r3, initial = inputs(
        item,
        "start",
        "mid1",
        "mid2",
        "end",
        "r0",
        "r1",
        "r2",
        "r3",
        "initial",
        task=item["task"],
        bindings=[
            bound(
                "stem",
                (
                    "A basin starts with 20 liters. Its signed net flow rate R(t), in "
                    "liters per minute, is listed at unequal intervals. Estimate the basin "
                    "amount at t=<<end>> minutes using the trapezoidal rule."
                ),
                "0",
            ),
            bound("stem", "A basin starts with <<initial>> liters.", "0"),
            bound("stem", "Time t (minutes)", "1.columns.0"),
            bound("stem", "Signed net flow rate R(t) (liters per minute)", "1.columns.1"),
            *[
                bound("stem", f"<<{name}>>", f"1.rows.{row}.{col}")
                for row, pair in enumerate(
                    (("start", "r0"), ("mid1", "r1"), ("mid2", "r2"), ("end", "r3"))
                )
                for col, name in enumerate(pair)
            ],
        ],
    )
    need(
        (start, mid1, mid2, end, r0, r1, r2, r3) == (0, 1, 3, 6, 4, -2, 3, 1),
        "frozen bound inputs",
    )
    need(initial == 20, "starting amount")
    table = item["stem"][1]
    need(
        table["type"] == "table" and table["alt"] == bc_items.table_alt(table),
        "actual table has matching accessible text",
    )
    widths = (mid1 - start, mid2 - mid1, end - mid2)
    need(widths == (1, 2, 3), "table intervals are unequal")
    values = list(map(float, (r0, r1, r2, r3)))
    changes = [float(w) * (a + b) / 2 for w, a, b in zip(widths, values, values[1:])]
    trapezoids = sum(changes)
    final_amount = initial + trapezoids
    need(
        changes == [1, 1, 6] and trapezoids == 8 and final_amount == 28,
        "signed interval changes and final amount",
    )
    options = {k: float(bc_items.plain_option(v)) for k, v in item["options"].items()}
    need(options == {"A": 22, "B": 27, "C": 28, "D": 29}, "all choices")
    keyed(item, [letter for letter, value in options.items() if value == final_amount])
    need(item["key"] == item["slot"]["planned_key"] == "C", "key agrees with frozen plan")
    common_width = initial + 2 * sum((a + b) / 2 for a, b in zip(values, values[1:]))
    distractor_values = {
        "A": initial + changes[0] + changes[1],
        "B": common_width,
        "D": initial + sum(float(w) * v for w, v in zip(widths, values[:-1])),
    }
    need(common_width == 27, "common-width calculation is a distinct wrong answer")
    need(
        all(options[k] == v for k, v in distractor_values.items()),
        "each distractor reproduces its named error",
    )
    errors = {d["option"]: d["error"] for d in item["distractors"]}
    need(
        errors
        == {
            "A": "omit-final-interval",
            "B": "use-common-interval-width",
            "D": "left-endpoint-sum",
        },
        "distractor labels identify the computed errors",
    )
    need(item["slot"]["check"] == "exact", "frozen check type")
    return record(
        "exact",
        "28",
        ["sum-of-unequal-interval-trapezoids", "add-signed-change-to-initial-amount"],
    )


def check_q08(item: dict[str, Any] | None = None) -> dict[str, Any]:
    item = item or load(Q08)
    speed, start = inputs(
        item,
        "constant_velocity",
        "start",
        task=item["task"],
        bindings=[
            bound(
                "stem",
                (
                    "A camera drone flies straight along its flight path at "
                    "v(t)=<<constant_velocity>>+sin t meters per second. "
                    "Time is in seconds; sine uses radians. From t=<<start>>, how far does it "
                    "travel before its speed first reaches <<target_speed>> "
                    "meters per second? Give "
                    "the distance to the nearest thousandth."
                ),
                "0",
            ),
            bound("path", "<<constant_velocity>>+sin(x)-<<target_speed>>"),
            bound("path", "<<constant_velocity>>+sin(x)"),
        ],
    )
    target = Fraction(str(item["params"]["target_speed"]))
    need((speed, target, start) == (2, Fraction(14, 5), 0), "frozen motion parameters")
    root = math.asin(float(target - speed))
    distance = speed * root + 1 - math.cos(root)
    analytic = speed * root + 1 - math.sqrt(1 - float(target - speed) ** 2)
    need(abs(distance - analytic) < 1e-14, "antiderivative and endpoint identity agree")
    need(
        0 <= root < math.pi / 2 and speed + math.sin(root) == float(target), "first threshold time"
    )
    (root_step, integral_step) = item["calculator_path"]
    need(
        root_step["op"] == "root"
        and root_step["expr"] == "2+sin(x)-2.8"
        and root_step["interval"] == ["0", "pi/2"],
        "root path matches inputs",
    )
    need(
        integral_step["op"] == "integral"
        and integral_step["expr"] == "2+sin(x)"
        and integral_step["from"] == "0",
        "integral path matches velocity",
    )
    typed_root = 0.9272952180
    typed = gauss_kronrod(compiled(integral_step["expr"]), 0, typed_root)
    need(
        abs(root - typed_root) < 5e-11 and abs(distance - typed) < 1e-9,
        "calculator path readout agrees",
    )
    need(
        integral_step["to"] == "0.9272952180"
        and integral_step["reads"]
        == "The distance is approximately 2.2545904360 meters, rounding to 2.255."
        and rounded_text(typed) == "2.255",
        "typed integral readout",
    )
    options = decimal_options(item)
    need(options == {"A": 0.400, "B": 0.927, "C": 1.903, "D": 2.255}, "all choices")
    keyed(item, [k for k, v in options.items() if rounded_text(distance) == f"{v:.3f}"])
    named_options(item, {"A": 1 - math.cos(root), "B": root, "C": speed * 0.8 + 1 - math.cos(0.8)})
    need(
        next(d["error"] for d in item["distractors"] if d["option"] == "C")
        == "use-sine-value-as-time",
        "C treats the sine value as the time",
    )
    premature(distance, item)
    need(item["key"] == item["slot"]["planned_key"] == "D", "key agrees with frozen plan")
    need(item["slot"]["check"] == "numeric", "frozen check type")
    result = numeric_record(
        distance,
        analytic,
        ["solve-first-threshold-then-integrate", "evaluate-antiderivative-at-threshold"],
    )
    need(result["margin_ok"], "rounded answer has stable margin")
    return result


def check_q09(item: dict[str, Any] | None = None) -> dict[str, Any]:
    item = item or load(Q09)
    (power,) = inputs(
        item,
        "power",
        task=item["task"],
        bindings=[
            bound(
                "stem",
                (
                    r"Evaluate \(\int_{-\pi}^{\pi}"
                    r"\left(x^<<power>>+\cos x\right)\,dx\) "
                    r"to the nearest thousandth. The calculator is in radian mode."
                ),
                "0",
            ),
            bound("path", "x^<<power>>+cos(x)"),
        ],
    )
    need(power == 2, "frozen even-power input")
    value = 2 * math.pi**3 / 3
    quadrature = gauss_kronrod(lambda x: x * x + math.cos(x), -math.pi, math.pi)
    symmetry = 2 * (math.pi**3 / 3 + math.sin(math.pi) - math.sin(0))
    need(
        abs(value - quadrature) < 1e-10 and abs(value - symmetry) < 1e-14,
        "antiderivative, symmetry, and numerical integral agree",
    )
    (step,) = item["calculator_path"]
    need(
        step
        == {
            "op": "integral",
            "expr": "x^2+cos(x)",
            "from": "-pi",
            "to": "pi",
            "reads": "In radian mode, the definite integral is approximately 20.670851.",
        },
        "calculator path matches bound integral",
    )
    typed = gauss_kronrod(compiled(step["expr"]), -math.pi, math.pi)
    need(abs(typed - value) < 1e-10, "typed calculator integrand agrees")
    options = decimal_options(item)
    need(options == {"A": 2.000, "B": 18.000, "C": 19.861, "D": 20.671}, "all choices")
    keyed(item, [k for k, v in options.items() if rounded_text(value) == f"{v:.3f}"])
    named_options(item, {"A": 2.0, "B": 2 * 3.0**3 / 3, "C": 2 * 3.1**3 / 3})
    premature(value, item)
    need(item["key"] == item["slot"]["planned_key"] == "D", "key agrees with frozen plan")
    need(item["slot"]["check"] == "numeric", "frozen check type")
    result = numeric_record(
        value, quadrature, ["even-symmetry-and-antiderivative", "adaptive-numerical-integration"]
    )
    need(result["margin_ok"], "rounded answer has stable margin")
    return result


CHECKS = {Q07: check_q07, Q08: check_q08, Q09: check_q09}


def records() -> dict[str, dict[str, Any]]:
    result = {item_id: check() for item_id, check in CHECKS.items()}
    for item_id, check in CHECKS.items():
        original = load(item_id)
        changed = deepcopy(original)
        changed["key"] = "A" if original["key"] != "A" else "B"
        try:
            check(changed)
        except CheckFailure:
            pass
        else:
            raise AssertionError(f"{item_id} accepted a mutated key")
        changed = deepcopy(original)
        field = next(iter(original["params"]))
        changed["params"][field] = Fraction(str(original["params"][field])) + 1
        try:
            check(changed)
        except (CheckFailure, ArithmeticError, ValueError, KeyError, TypeError):
            pass
        else:
            raise AssertionError(f"{item_id} accepted a mutated {field}")
    return result


if __name__ == "__main__":
    print(yaml.safe_dump(records(), sort_keys=False), end="")
