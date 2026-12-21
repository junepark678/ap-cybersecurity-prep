"""Independent machine checks for Calculus BC-2 MCQ-B q05–q09."""

# Long binding strings mirror the source text exactly for mutation detection.
# ruff: noqa: E501

from __future__ import annotations

import math
from fractions import Fraction
from typing import Any

from apcy import bc_items
from bc_machine_bc1 import keyed, need, record
from bc_machine_forms import bound, inputs, load
from bc_machine_lib import gauss_kronrod, newton, round_half


def check_q05(item: dict[str, Any]) -> dict[str, Any]:
    (denominator, lo, hi) = inputs(
        item,
        "velocity_denominator",
        "time_lower",
        "time_upper",
        task=item["task"],
        bindings=[
            bound(
                "stem",
                r"A particle moves on a line with position \(s(t)=\sin t+\frac{t}{<<velocity_denominator>>}\) for \(<<time_lower>>\le t\le <<time_upper>>\). At what time, to the nearest thousandth, does the particle first change direction?",
            )
        ],
    )
    def f(t: float) -> float:
        return math.cos(t) + 1 / float(denominator)

    root = newton(f, lambda t: -math.sin(t), 1.7)
    exact_root = math.acos(-1 / float(denominator))
    need(abs(root - exact_root) < 1e-10, "velocity root methods disagree")
    need(f(root - 1e-5) > 0 > f(root + 1e-5), "first root must change direction")
    values = {k: Fraction(bc_items.plain_option(v)) for k, v in item["options"].items()}
    display = f"{round_half(root, 3):.3f}"
    keyed(item, [k for k, v in values.items() if v == Fraction(display)])
    return record(
        "numeric",
        display,
        ["velocity-sign-change", "inverse-cosine"],
        "0",
        rounded=display,
        truncated=display,
        margin_ok=True,
    )


def check_q06(item: dict[str, Any]) -> dict[str, Any]:
    a, b, start, divisor = inputs(
        item,
        "x_amplitude",
        "y_amplitude",
        "start",
        "end_denominator",
        task=item["task"],
        bindings=[
            bound(
                "stem",
                r"A particle has parametric position \(x(t)=<<x_amplitude>>\cos t\), \(y(t)=<<y_amplitude>>\sin t\) for \(<<start>>\le t\le \frac{\pi}{<<end_denominator>>}\). What is the length of the path traveled, to the nearest thousandth?",
            )
        ],
    )
    lo, hi = float(start), math.pi / float(divisor)
    def speed(t: float) -> float:
        return math.hypot(float(a) * math.sin(t), float(b) * math.cos(t))

    length = gauss_kronrod(speed, lo, hi)
    independent = gauss_kronrod(
        lambda t: math.sqrt(float(a * a) * math.sin(t) ** 2 + float(b * b) * math.cos(t) ** 2),
        lo,
        hi,
    )
    need(abs(length - independent) < 1e-10, "parametric speed integrals disagree")
    target = round_half(length, 3)
    keyed(
        item,
        [
            k
            for k, v in item["options"].items()
            if Fraction(bc_items.plain_option(v)) == Fraction(str(target))
        ],
    )
    return record(
        "numeric",
        f"{target:.3f}",
        ["speed-integral-hypot", "speed-integral-components"],
        "0",
        rounded=f"{target:.3f}",
        truncated=f"{target:.3f}",
        margin_ok=True,
    )


def check_q07(item: dict[str, Any]) -> dict[str, Any]:
    x, fv, fp, gv, gp = inputs(
        item,
        "x_value",
        "f_value",
        "f_prime",
        "g_value",
        "g_prime",
        task=item["task"],
        bindings=[
            bound(
                "stem",
                r"The table gives values of differentiable functions \(f\) and \(g\) and their derivatives at \(x=<<x_value>>\). What is the value of the derivative of \(f(x)/g(x)\) at \(x=<<x_value>>\)?",
            ),
            bound("stem", "function", "1.columns.0"),
            bound("stem", "value at 2", "1.columns.1"),
            bound("stem", "derivative at 2", "1.columns.2"),
            bound("stem", "f", "1.rows.0.0"),
            bound("stem", "<<f_value>>", "1.rows.0.1"),
            bound("stem", "<<f_prime>>", "1.rows.0.2"),
            bound("stem", "g", "1.rows.1.0"),
            bound("stem", "<<g_value>>", "1.rows.1.1"),
            bound("stem", "<<g_prime>>", "1.rows.1.2"),
        ],
    )
    need(gv != 0, "quotient denominator must be nonzero")
    answer = (fp * gv - fv * gp) / (gv * gv)
    product_form = fp / gv - fv * gp / (gv * gv)
    need(answer == product_form, "quotient and reciprocal-product derivations disagree")
    keyed(
        item,
        [k for k, v in item["options"].items() if Fraction(bc_items.plain_option(v)) == answer],
    )
    return record("exact", str(answer), ["quotient-rule", "product-and-chain-rule"], "0")


def check_q08(item: dict[str, Any]) -> dict[str, Any]:
    initial, retention, threshold = inputs(
        item,
        "initial_amount",
        "retention",
        "threshold",
        task=item["task"],
        bindings=[
            bound("stem", "A vial contains <<initial_amount>> milligrams of medication."),
            bound(
                "stem",
                "The amount remaining after t hours is modeled by A(t)=<<initial_amount>>(<<retention>>)^t.",
            ),
            bound(
                "stem",
                "According to this model, how many hours after the measurement will the amount first fall to <<threshold>> milligrams? Give your answer to the nearest thousandth.",
            ),
        ],
    )
    ratio = float(threshold / initial)
    t = math.log(ratio) / math.log(float(retention))
    need(
        0 < float(retention) < 1 and float(threshold) < float(initial),
        "decay threshold must be reached after start",
    )
    need(
        abs(float(initial) * float(retention) ** t - float(threshold)) < 1e-10,
        "exponential model does not reach threshold",
    )
    keyed(
        item,
        [
            k
            for k, v in item["options"].items()
            if float(Fraction(bc_items.plain_option(v))) == round_half(t, 3)
        ],
    )
    return record(
        "numeric",
        f"{round_half(t, 3):.3f}",
        ["logarithmic-solution", "substitution-in-decay-model"],
        "0",
        rounded=f"{round_half(t, 3):.3f}",
        truncated=f"{round_half(t, 3):.3f}",
        margin_ok=True,
    )


def check_q09(item: dict[str, Any]) -> dict[str, Any]:
    first, scale, shift, error = inputs(
        item,
        "first_index",
        "denominator_scale",
        "denominator_shift",
        "error_bound",
        task=item["task"],
        bindings=[
            bound(
                "stem",
                r"For the alternating series \(\sum_{n=<<first_index>>}^{\infty}\frac{(-1)^{n+1}}{(<<denominator_scale>>n-<<denominator_shift>>)^2}\), how many terms are sufficient to guarantee that the absolute error in the partial sum is less than \(<<error_bound>>\)?",
            )
        ],
    )
    need(first == 1, "series starts at n=1")
    def bound_after(n: int) -> Fraction:
        return Fraction(1, 1) / (scale * (n + 1) - shift) ** 2
    candidates = [n for n in range(1, 1000) if bound_after(n) < error]
    answer = candidates[0]
    need(
        bound_after(answer) < error <= bound_after(answer - 1),
        "strict first-omitted-term threshold",
    )
    keyed(
        item,
        [k for k, v in item["options"].items() if Fraction(bc_items.plain_option(v)) == answer],
    )
    return record(
        "exact", str(answer), ["strict-remainder-inequality", "first-satisfying-integer-scan"], "0"
    )


def records() -> dict[str, dict[str, Any]]:
    checks = (check_q05, check_q06, check_q07, check_q08, check_q09)
    out = {}
    for number, check in zip(range(5, 10), checks, strict=True):
        item_id = f"bc-2-mcq-b-q{number:02}"
        out[item_id] = check(load(item_id))
    return out


if __name__ == "__main__":
    import yaml

    print(yaml.safe_dump(records(), sort_keys=False), end="")
