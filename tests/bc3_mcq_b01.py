"""Author-side machine records for Calculus BC form 3, Section I Part B, q01–q04."""

from __future__ import annotations

import math
from fractions import Fraction
from typing import Any

import yaml
from apcy.bc_items import param_values, render_binding
from bc_machine_bc1 import keyed, num, numeric_record
from bc_machine_bc1_e import exact
from bc_machine_bc1_n import compiled, guarded, named_options, option_text, path_steps, premature
from bc_machine_forms import bound, inputs, load, need
from bc_machine_lib import close, gauss_kronrod, romberg, round_half, rounded_text


def read(number: int, *names: str) -> tuple[dict[str, Any], list[Fraction]]:
    item = load(f"bc-3-mcq-b-q{number:02}")
    task_template, bindings = STEM[number]
    task = render_binding(task_template, param_values(item))
    need(item["key"] == item["slot"]["planned_key"], "the key differs from the slot")
    return item, inputs(item, *names, task=task, bindings=bindings)


def error_options[T](item: dict[str, Any], errors: dict[str, T]) -> dict[str, T]:
    entries = item["distractors"]
    by_letter = {row["option"]: errors[row["error"]] for row in entries}
    need(
        len(entries) == len(errors)
        and by_letter.keys() == item["options"].keys() - {item["key"]}
        and {row["error"] for row in entries} == errors.keys(),
        "each wrong option needs a different computed error",
    )
    return by_letter


def numeric(
    item: dict[str, Any],
    value: float,
    second: float,
    methods: list[str],
    errors: dict[str, float],
    typed: float,
    early: float,
) -> dict[str, Any]:
    machine = numeric_record(value, second, methods)
    keyed(item, [k for k in item["options"] if option_text(item, k) == machine["rounded"]])
    named_options(item, error_options(item, errors))
    need(rounded_text(typed) == machine["rounded"], "calculator result rounds to another option")
    premature(early, item)
    return machine


def typed_integral(
    item: dict[str, Any], expr: str, lower: Fraction, upper: Fraction, reading: str
) -> float:
    (step,) = path_steps(item, ["integral"])
    need(
        (step["expr"], step["from"], step["to"]) == (expr, num(lower), num(upper)),
        "calculator integrand or bounds differ from the setup",
    )
    start, stop = (compiled(step[key])(0) for key in ("from", "to"))
    typed = gauss_kronrod(compiled(step["expr"]), start, stop)
    need(step["reads"] == reading.format(value=typed), "the reported integral reading differs")
    return typed


@guarded
def check_q01() -> dict[str, Any]:
    item, (factor, divisor, point) = read(1, "factor", "denominator_factor", "point")
    need(point == 0 and factor > 0 and divisor > 0, "expected a sine quotient at zero")
    k, d = float(factor), float(divisor)
    exact_limit = float(factor / divisor)

    # Symmetric pairs give a two-sided estimate. Cancel the leading quadratic
    # error to compare the numerical limit to the exact limit at full precision.
    def symmetric_value(h: float) -> float:
        return (math.sin(k * h) / (d * h) + math.sin(-k * h) / (-d * h)) / 2

    h = Fraction(1, 1000)
    near, far = symmetric_value(float(h)), symmetric_value(float(3 * h))
    extrapolated = (9 * near - far) / 8

    (step,) = path_steps(item, ["table"])
    start, spacing = point - 3 * h, 2 * h
    need(step["expr"] == f"sin({num(factor)}*x)/({num(divisor)}*x)", "table expression differs")
    expression = compiled(step["expr"])
    # A calculator table page has 21 rows. This grid straddles the limit point
    # and avoids evaluating at the hole on every row of the first page.
    xs = [start + i * spacing for i in range(21)]
    need(point not in xs and xs[1] < point < xs[2], "invalid two-sided table grid")
    ys = [expression(float(x)) for x in xs]
    need(all(math.isfinite(y) for y in ys), "a calculator table row is undefined")
    need(
        all(rounded_text(y) == rounded_text(exact_limit) for y in ys[:4]),
        "the nearby rows do not round to the limit estimate",
    )
    need(
        step["reads"] == f"In radian mode, set Start x to {num(start)} and Step to {num(spacing)}. "
        f"At x = {num(xs[1])} and {num(xs[2])} the values are about {ys[1]:.6f}.",
        "the table instructions or reading differ from the checked rows",
    )
    return numeric(
        item,
        exact_limit,
        extrapolated,
        ["standard-sine-limit", "two-sided-richardson-table"],
        {
            "use-degree-mode": k * math.pi / (180 * d),
            "omit-sine-input-multiplier": 1 / d,
            "reverse-the-quotient": d / k,
        },
        (ys[1] + ys[2]) / 2,
        (round_half(ys[1]) + round_half(ys[2])) / 2,
    )


@guarded
def check_q02() -> dict[str, Any]:
    item, (lower, upper, scale, decay, base, slope) = read(
        2, "start", "end", "removal_scale", "decay_rate", "entering_base", "entering_slope"
    )
    need(0 <= lower < upper and min(scale, decay, base, slope) > 0, "invalid rate inputs")
    a, b = float(lower), float(upper)
    r, k, s, m = map(float, (scale, decay, base, slope))

    def net(t: float) -> float:
        return r * math.exp(-k * t) - (s + m * t)

    need(net(b) > 0, "the decreasing net removal rate must stay positive")
    numerical = gauss_kronrod(net, a, b)
    removed = (r / k) * math.exp(-k * a) * -math.expm1(-k * (b - a))
    entered = float(base * (upper - lower) + slope * (upper**2 - lower**2) / 2)
    typed = typed_integral(
        item,
        f"{num(scale)}*exp(-{num(decay)}*x)-({num(base)}+{num(slope)}*x)",
        lower,
        upper,
        "The net amount removed is approximately {value:.6f} kilojoules.",
    )
    need(close(typed, numerical, rel=1e-9), "calculator path gives a different net amount")

    early_exponentials = [round_half(math.exp(round_half(-k * endpoint))) for endpoint in (a, b)]
    early_removed = round_half(
        round_half(r / k) * round_half(early_exponentials[0] - early_exponentials[1])
    )
    return numeric(
        item,
        numerical,
        removed - entered,
        ["net-rate-gauss-kronrod", "separate-antiderivative-changes"],
        {
            "use-final-net-rate-for-entire-interval": (b - a) * net(b),
            "integrate-removal-only": removed,
            "add-the-entering-rate": removed + entered,
        },
        typed,
        early_removed - round_half(entered),
    )


@guarded
def check_q03() -> dict[str, Any]:
    item, (center, sample, target, left, middle, right) = read(
        3, "center", "sample", "target", "second_at_center", "second_at_sample", "second_at_target"
    )
    need(center < sample < target and left < middle < right, "the table must be increasing")
    need("calculator_path" not in item, "the neutral slot requires no calculator steps")
    distance = target - center
    magnitude = max(abs(left), abs(right))
    answer = magnitude * distance**2 / math.factorial(2)

    # Integrate lower and upper bounds on f'(x) - f'(center) separately.
    a, b = float(center), float(target)
    lower_error = gauss_kronrod(lambda x: float(left) * (x - a), a, b)
    upper_error = gauss_kronrod(lambda x: float(right) * (x - a), a, b)
    independent = max(abs(lower_error), abs(upper_error))
    need(close(float(answer), independent, rel=1e-9), "the integral bounds disagree")
    errors = {
        "use-quadratic-remainder-order": magnitude * distance**3 / math.factorial(3),
        "use-range-of-second-derivative": (right - left) * distance**2 / math.factorial(2),
        "measure-distance-from-zero": magnitude * target**2 / math.factorial(2),
    }
    error_options(item, errors)
    return exact(
        item, answer, independent, ("lagrange-remainder", "integrated-slope-envelopes"), errors
    )


@guarded
def check_q04() -> dict[str, Any]:
    item, (lower, upper, shift, offset, power) = read(
        4, "lower", "upper", "log_shift", "denominator_shift", "power"
    )
    need(0 <= lower < upper and shift > 0 and offset > 0 and power == 2, "invalid log integral")
    a, b, s, d = map(float, (lower, upper, shift, offset))

    def f(x: float) -> float:
        return math.log(s + x) / (d + x**2)

    value = gauss_kronrod(f, a, b)
    # Substituting x = sqrt(d) tan(u) cancels the quadratic denominator.
    root = math.sqrt(d)
    second = romberg(
        lambda u: math.log(s + root * math.tan(u)) / root,
        math.atan(a / root),
        math.atan(b / root),
    )
    typed = typed_integral(
        item,
        f"ln({num(shift)}+x)/({num(offset)}+x^{num(power)})",
        lower,
        upper,
        "The definite integral is approximately {value:.6f}.",
    )
    need(close(typed, value, rel=1e-9), "calculator path gives a different integral")

    # A fine midpoint sum simulates three-place rounding before integration.
    def rounded_integrand(x: float) -> float:
        log = round_half(math.log(round_half(s + x)))
        denominator = round_half(d + round_half(x**2))
        return round_half(log / denominator)

    width = (b - a) / 4096
    early = width * math.fsum(rounded_integrand(a + (i + 0.5) * width) for i in range(4096))
    return numeric(
        item,
        value,
        second,
        ["direct-gauss-kronrod", "tangent-substitution-romberg"],
        {
            "use-common-logarithm": gauss_kronrod(lambda x: math.log10(s + x) / (d + x**2), a, b),
            "stop-at-midpoint": gauss_kronrod(f, a, (a + b) / 2),
            "use-one-right-endpoint-rectangle": (b - a) * f(b),
        },
        typed,
        early,
    )


CHECKS = {
    f"bc-3-mcq-b-q{number:02}": check
    for number, check in enumerate((check_q01, check_q02, check_q03, check_q04), 1)
}


def records() -> dict[str, dict[str, Any]]:
    return {item: check() for item, check in CHECKS.items()}


Q01_TASK = (
    r"Using a calculator table in radian mode, what is the estimated value of "
    r"\(\lim_{x\to <<point>>}\frac{\sin(<<factor>>x)}{<<denominator_factor>>x}\), "
    r"to the nearest thousandth?"
)
Q02_TASK = (
    r"What is the net amount of heat removed from the vat over the interval "
    r"\(<<start>>\le t\le <<end>>\), to the nearest thousandth of a kilojoule?"
)
Q03_TASK = r"What Lagrange error bound does the largest value of \(|f''(x)|\) on the interval give?"
Q04_TASK = (
    r"Using a calculator, what is the value of \(\int_<<lower>>^{<<upper>>}"
    r"\frac{\ln(<<log_shift>>+x)}{<<denominator_shift>>+x^<<power>>}\,dx\) "
    r"to the nearest thousandth?"
)

STEM = {
    1: (
        Q01_TASK,
        [
            bound("stem", Q01_TASK, "0"),
            bound("path", "sin(<<factor>>*x)/(<<denominator_factor>>*x)"),
        ],
    ),
    2: (
        Q02_TASK,
        [
            bound(
                "stem",
                r"At a brewery, a heat-removal coil removes heat from a cooling vat at a rate of "
                r"\(R(t)=<<removal_scale>>e^{-<<decay_rate>>t}\) kilojoules per hour.",
                "0",
            ),
            bound(
                "stem",
                r"Heat enters the vat at a rate of \(S(t)=<<entering_base>>+<<entering_slope>>t\) "
                r"kilojoules per hour.",
                "0",
            ),
            bound("stem", r"Time \(t\) is measured in hours.", "0"),
            bound("stem", Q02_TASK, "1"),
            bound(
                "path",
                "<<removal_scale>>*exp(-<<decay_rate>>*x)-(<<entering_base>>+<<entering_slope>>*x)",
            ),
        ],
    ),
    3: (
        Q03_TASK,
        [
            bound(
                "stem",
                r"The function \(f\) has a continuous second derivative that is increasing on "
                r"\([<<center>>,<<target>>]\). Selected values of \(f''(x)\) "
                r"are given in the table.",
                "0",
            ),
            bound("stem", r"\(x\)", "1.columns.0"),
            bound("stem", r"\(f''(x)\)", "1.columns.1"),
            bound("stem", "<<center>>", "1.rows.0.0"),
            bound("stem", "<<second_at_center>>", "1.rows.0.1"),
            bound("stem", "<<sample>>", "1.rows.1.0"),
            bound("stem", "<<second_at_sample>>", "1.rows.1.1"),
            bound("stem", "<<target>>", "1.rows.2.0"),
            bound("stem", "<<second_at_target>>", "1.rows.2.1"),
            bound(
                "stem",
                r"The linear Taylor polynomial for \(f\) centered at \(x=<<center>>\) is used to "
                r"approximate \(f(<<target>>)\).",
                "2",
            ),
            bound("stem", Q03_TASK, "2"),
        ],
    ),
    4: (
        Q04_TASK,
        [
            bound("stem", Q04_TASK, "0"),
            bound("path", "ln(<<log_shift>>+x)/(<<denominator_shift>>+x^<<power>>)"),
        ],
    ),
}


if __name__ == "__main__":
    print(yaml.safe_dump(records(), sort_keys=False, width=100), end="")
