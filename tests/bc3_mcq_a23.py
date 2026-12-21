"""Author-side machine records for Calculus BC form 3 Part A q23–q25."""

from __future__ import annotations

import math
from fractions import Fraction
from typing import Any

import yaml
from apcy import bc_items
from bc_machine_bc1 import keyed, num, numeric_options, record
from bc_machine_forms import bound, inputs, load, need

PREFIX = "bc-3-mcq-a-q"
Q23_TASK = r"What is the value of \(\int_{<<lower>>}^{<<upper>>} |x-<<breakpoint>>|\,dx\)?"
Q24_TASK = r"At what x-coordinate does the curve have a horizontal tangent with \(t><<cutoff>>\)?"
Q25_TASK = r"What is the value of \(\int_{<<lower>>}^{<<upper>>} x f''(x)\,dx\)?"
Q24_BINDINGS = [
    bound(
        "stem",
        r"A curve is given parametrically by \(x=t^<<x_cubic>>+<<x_coefficient>>t+<<x_shift>>\) "
        r"and \(y=t^<<y_quartic>>-<<y_coefficient>>t^<<y_quadratic>>\).",
        "0",
    ),
    bound("stem", Q24_TASK, "0"),
]
Q25_BINDINGS = [
    bound(
        "stem",
        r"The function \(f\) has a continuous second derivative. The table gives values of "
        r"\(f\) and \(f'\).",
        "0",
    ),
    bound("stem", Q25_TASK, "0"),
    bound("stem", r"\(x\)", "1.columns.0"),
    bound("stem", r"\(<<lower>>\)", "1.columns.1"),
    bound("stem", r"\(<<upper>>\)", "1.columns.2"),
    bound("stem", r"\(f(x)\)", "1.rows.0.0"),
    bound("stem", r"\(<<f_lower>>\)", "1.rows.0.1"),
    bound("stem", r"\(<<f_upper>>\)", "1.rows.0.2"),
    bound("stem", r"\(f'(x)\)", "1.rows.1.0"),
    bound("stem", r"\(<<derivative_lower>>\)", "1.rows.1.1"),
    bound("stem", r"\(<<derivative_upper>>\)", "1.rows.1.2"),
]


def checked_record(
    item: dict[str, Any],
    answer: Fraction,
    independent: Fraction,
    errors: dict[str, Fraction],
    methods: tuple[str, str],
) -> dict[str, Any]:
    need(answer == independent, f"{methods} disagree: {answer} and {independent}")
    options = numeric_options(item)
    ordered = [options[letter] for letter in "ABCD"]
    need(ordered == sorted(set(options.values())), "four distinct options in increasing order")
    keyed(item, [letter for letter, value in options.items() if value == answer])
    need(item["key"] == item["slot"]["planned_key"], "the key must match the planned slot")
    distractors = item["distractors"]
    actual = {d["error"]: options[d["option"]] for d in distractors}
    need(len(distractors) == 3 and actual == errors, f"distractors should be {errors}")
    need(item["slot"]["check"] == "exact", "the slot requires an exact check")
    return record("exact", num(answer), list(methods), "0")


def check_q23() -> dict[str, Any]:
    item = load(f"{PREFIX}23")
    lo, zero, hi = inputs(
        item,
        "lower",
        "breakpoint",
        "upper",
        task=bc_items.render_binding(Q23_TASK, bc_items.param_values(item)),
        bindings=[bound("stem", Q23_TASK, "0")],
    )
    need(lo < zero < hi, "the absolute-value zero must be inside the interval")

    def primitive(x: Fraction) -> Fraction:
        return x**2 / 2 - zero * x

    # On the left the integrand is -(x-zero); on the right it is x-zero.
    left = primitive(lo) - primitive(zero)
    right = primitive(hi) - primitive(zero)

    left_height, right_height = abs(lo - zero), abs(hi - zero)
    left_base, right_base = zero - lo, hi - zero
    triangles = (left_base * left_height + right_base * right_height) / 2
    return checked_record(
        item,
        left + right,
        triangles,
        {
            "omit-left-triangle": right,
            "take-absolute-value-after-integrating": abs(primitive(hi) - primitive(lo)),
            "reuse-left-triangle-height": (left_base + right_base) * left_height / 2,
        },
        ("split-at-sign-change", "geometric-areas"),
    )


def check_q24() -> dict[str, Any]:
    item = load(f"{PREFIX}24")
    cubic, linear, shift, quartic, coefficient, quadratic, cutoff = inputs(
        item,
        "x_cubic",
        "x_coefficient",
        "x_shift",
        "y_quartic",
        "y_coefficient",
        "y_quadratic",
        "cutoff",
        task=bc_items.render_binding(Q24_TASK, bc_items.param_values(item)),
        bindings=Q24_BINDINGS,
    )
    need((cubic, quartic, quadratic) == (3, 4, 2), "powers used in the divided differences")
    need(linear > 0 and coefficient > 0 and cutoff == 0, "positive x slope and parameter cutoff")

    # The zero at t=0 is excluded. The remaining roots satisfy t^2=2*coefficient/4.
    squared = quadratic * coefficient / quartic
    t = Fraction(math.isqrt(squared.numerator), math.isqrt(squared.denominator))
    need(t**2 == squared and t > cutoff, "a positive rational solution to the slope equation")
    need(quartic * t**3 - coefficient * quadratic * t == 0, "the vertical derivative vanishes")
    need(cubic * t**2 + linear > 0, "the horizontal derivative is nonzero")

    # Cancel the parameter difference in the secant slope:
    # (s+t)(s²+t²-coefficient)/(s²+st+t²+linear).
    # At s=t>0 the second factor in the numerator must vanish.
    secant_zero_squared = coefficient / 2
    secant_t = Fraction(
        math.isqrt(secant_zero_squared.numerator), math.isqrt(secant_zero_squared.denominator)
    )
    need(
        secant_t**2 == secant_zero_squared and secant_t > cutoff,
        "the limiting secant slope must have a positive zero",
    )

    def x(parameter: Fraction) -> Fraction:
        return parameter ** int(cubic) + linear * parameter + shift

    y = t ** int(quartic) - coefficient * t ** int(quadratic)
    return checked_record(
        item,
        x(t),
        x(secant_t),
        {
            "report-vertical-coordinate": y,
            "report-parameter": t,
            "omit-linear-coordinate-term": t ** int(cubic) + shift,
        },
        ("parametric-slope-condition", "parametric-secant-limit"),
    )


def check_q25() -> dict[str, Any]:
    item = load(f"{PREFIX}25")
    lo, hi, f_lo, f_hi, slope_lo, slope_hi = inputs(
        item,
        "lower",
        "upper",
        "f_lower",
        "f_upper",
        "derivative_lower",
        "derivative_upper",
        task=bc_items.render_binding(Q25_TASK, bc_items.param_values(item)),
        bindings=Q25_BINDINGS,
    )
    width = hi - lo
    need(width > 0, "ordered table endpoints")
    boundary = hi * slope_hi - lo * slope_lo
    remainder = f_hi - f_lo

    # Integrate a cubic with the same four table entries, in the coordinate s=x-lo.
    # The product rule gives an antiderivative x(f'-p')-(f-p) of x(f''-p''),
    # so matching f and f' at both endpoints makes that difference integrate to zero.
    slope_change = slope_hi - slope_lo
    change_above_linear = remainder - slope_lo * width
    cubic = (slope_change * width - 2 * change_above_linear) / width**3
    quadratic = (slope_change / width - 3 * cubic * width) / 2
    need(
        f_lo + slope_lo * width + quadratic * width**2 + cubic * width**3 == f_hi
        and slope_lo + 2 * quadratic * width + 3 * cubic * width**2 == slope_hi,
        "the representative cubic matches both table values and both slopes",
    )
    # Multiply x=s+lo by p''=2*quadratic+6*cubic*s and integrate its three terms.
    direct = (
        2 * lo * quadratic * width + (quadratic + 3 * lo * cubic) * width**2 + 2 * cubic * width**3
    )
    return checked_record(
        item,
        boundary - remainder,
        direct,
        {
            "omit-lower-antiderivative-value": hi * slope_hi - f_hi,
            "omit-integral-remainder": boundary,
            "add-integral-remainder": boundary + remainder,
        },
        ("integration-by-parts", "integrate-endpoint-equivalent-cubic"),
    )


CHECKS = {
    f"{PREFIX}{number}": check
    for number, check in ((23, check_q23), (24, check_q24), (25, check_q25))
}


def records() -> dict[str, dict[str, Any]]:
    return {item_id: check() for item_id, check in CHECKS.items()}


if __name__ == "__main__":
    print(yaml.safe_dump(records(), sort_keys=False), end="")
