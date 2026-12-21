"""Recompute the parametric curve answers and execute the typed calculator paths."""

from __future__ import annotations

import math
from typing import Any

import pytest
import yaml
from apcy import bc_calc_expr
from bc_machine_bc1 import num, record
from bc_machine_forms import CheckFailure, _form_items, bound, load, need
from bc_machine_frq import PartConstants, decimal_part, follow, part_of, values_of
from bc_machine_lib import bisect, derivative, gauss_kronrod, newton, round_half, tex_equation

ID = "bc-4-frq-a-q02"
SHARED = [
    bound(
        "stem",
        r"A curve has coordinates \(x(t)=t+t^<<x_power>>\) and "
        r"\(y(t)=t^<<y_power>>-<<amplitude>>\sin t\) for \(<<t_start>>\le t\le <<t_end>>\). "
        "Both coordinates are measured in meters. Use radians.",
    )
]
SLOPE = "(<<y_power>>*x^2-<<amplitude>>*cos(x))/(1+<<x_power>>*x)"
SPEED = "sqrt((1+<<x_power>>*x)^2+(<<y_power>>*x^2-<<amplitude>>*cos(x))^2)"
VERTICAL_RATE = "<<y_power>>*x^2-<<amplitude>>*cos(x)"
TASK_A = r"Find \(\frac{dy}{dx}\) as a function of \(t\)"
TASK_B = "Find the length of the curve on the stated interval"
TASK_C = (
    r"Find the value of \(t\) in the interior of the stated interval where the tangent to the "
    "curve is horizontal"
)
TASK_D = r"Find \(\frac{d^2y}{dx^2}\) at \(t=0.75\)"
PARTS: PartConstants = {
    "a": (TASK_A, [bound("stem", TASK_A + ". Show your work.")]),
    "b": (
        TASK_B,
        [
            bound(
                "stem",
                TASK_B + ". Show your setup and give your answer to three decimal places.",
            ),
            bound("path", SPEED),
        ],
    ),
    "c": (
        TASK_C,
        [
            bound(
                "stem",
                TASK_C + ". Give the value to three decimal places and justify that it is unique.",
            ),
            bound("path", VERTICAL_RATE),
        ],
    ),
    "d": (
        TASK_D,
        [
            bound(
                "stem",
                r"Find \(\frac{d^<<order>>y}{dx^<<order>>}\) at \(t=<<d_time>>\)."
                " Show your setup and give your answer to three decimal places with units.",
            ),
            bound("path", SLOPE),
        ],
    ),
}


def check(item: dict[str, Any]) -> dict[str, dict[str, Any]]:
    need(item["id"] == ID, "item ID")
    v = values_of(item, SHARED, PARTS, base=_form_items(ID))
    x_power, y_power, order = (v[key] for key in ("x_power", "y_power", "order"))
    need((x_power, y_power, order) == (2, 3, 2), "the curve and derivative orders")
    lo, hi, at = (float(v[key]) for key in ("t_start", "t_end", "d_time"))
    amplitude = float(v["amplitude"])
    need(0 <= lo < at < hi < math.pi and amplitude > 0, "interval and positive sine coefficient")

    def x(t: float) -> float:
        return t + t ** int(x_power)

    def y(t: float) -> float:
        return t ** int(y_power) - amplitude * math.sin(t)

    def horizontal(t: float) -> float:
        return 1 + int(x_power) * t

    def vertical(t: float) -> float:
        return int(y_power) * t ** (int(y_power) - 1) - amplitude * math.cos(t)

    def slope(t: float) -> float:
        return vertical(t) / horizontal(t)

    def cartesian(u: float) -> float:
        # Invert x=t+t² on the specified branch, then evaluate the original y.
        return y(2 * u / (1 + math.sqrt(1 + 4 * u)))

    a, b, c, d = (part_of(item, letter) for letter in "abcd")
    left, right = tex_equation(a["answer"]["text"])
    numerator = rf"{y_power}t^2-{v['amplitude']}\cos t"
    denominator = f"1+{x_power}t"
    fraction = rf"\frac{{{numerator}}}{{{denominator}}}"
    need(
        left == r"\frac{dy}{dx}"
        and right == fraction
        and a["solution"][1]["tex"].endswith(fraction),
        "a: reference slope equation and worked quotient",
    )
    for cell in range(1, 16):
        t = lo + (hi - lo) * cell / 16
        alternative = derivative(cartesian, x(t), h=0.002)
        need(math.isclose(slope(t), alternative, abs_tol=1e-9), "a: Cartesian slope agreement")

    # Use a polyline of the actual positions independently of the speed integral.
    def chords(cells: int) -> float:
        ticks = (lo + (hi - lo) * i / cells for i in range(cells + 1))
        points = [(x(t), y(t)) for t in ticks]
        return math.fsum(math.dist(p, q) for p, q in zip(points, points[1:], strict=False))

    length = gauss_kronrod(lambda t: math.hypot(horizontal(t), vertical(t)), lo, hi)
    b_record = decimal_part(
        b,
        length,
        (4 * chords(4096) - chords(2048)) / 3,
        ["quadrature-of-parametric-speed", "extrapolated-chords-of-positions"],
        None,
    )

    # On (lo, hi), y''=6t+A sin(t)>0 and x'=1+2t>0. A sign change at the
    # ends therefore gives exactly one interior horizontal tangent.
    need(vertical(lo) < 0 < vertical(hi), "c: unique crossing in the open interval")
    root = bisect(vertical, lo, hi)

    def vertical_difference(t: float) -> float:
        return derivative(y, t)

    root_alt = newton(vertical_difference, lambda t: derivative(vertical_difference, t), at)
    need(lo < root_alt < hi, "c: second method found an interior root")
    c_record = decimal_part(
        c, root, root_alt, ["bisect-vertical-derivative", "newton-on-position-differences"], None
    )

    # Analytic quotient and chain rules versus a Cartesian second difference.
    vertical_second = int(y_power * (y_power - 1)) * at + amplitude * math.sin(at)
    numerator_rate = (vertical_second * horizontal(at) - vertical(at) * int(x_power)) / horizontal(
        at
    ) ** 2
    second = numerator_rate / horizontal(at)
    u = x(at)

    def centered_second(h: float) -> float:
        return (cartesian(u + h) - 2 * cartesian(u) + cartesian(u - h)) / h**2

    def extrapolate(h: float) -> float:
        return (4 * centered_second(h / 2) - centered_second(h)) / 3

    second_alt = (16 * extrapolate(0.02) - extrapolate(0.04)) / 15
    premature = round_half(round_half(numerator_rate) / horizontal(at))
    d_record = decimal_part(
        d,
        second,
        second_alt,
        ["parametric-chain-rule", "cartesian-position-second-difference"],
        premature,
    )

    def path(template: str) -> str:
        for name in ("x_power", "y_power", "amplitude"):
            template = template.replace(f"<<{name}>>", num(v[name]))
        return template

    b_step = follow(b, "integral", path(SPEED))
    c_step = follow(c, "root", path(VERTICAL_RATE))
    d_step = follow(d, "derivative", path(SLOPE))
    limits = [num(v["t_start"]), num(v["t_end"])]
    need([b_step["from"], b_step["to"]] == limits, "b: calculator integration limits")
    need(c_step["interval"] == limits, "c: calculator root interval")
    need(d_step["at"] == num(v["d_time"]), "d: calculator derivative parameter")

    path_length = gauss_kronrod(bc_calc_expr.compile_expr(b_step["expr"]), lo, hi)
    path_root = bisect(bc_calc_expr.compile_expr(c_step["expr"]), lo, hi)
    path_rate = derivative(bc_calc_expr.compile_expr(d_step["expr"]), at)
    for actual, expected in ((path_length, length), (path_root, root), (path_rate, numerator_rate)):
        need(math.isclose(actual, expected, rel_tol=1e-10), "calculator expression agrees")
    b_text, c_text, d_text = (row["rounded"] for row in (b_record, c_record, d_record))
    need(
        b_step["reads"] == f"Arc length: {b_text} meters to three decimal places.",
        "b: calculator readout",
    )
    need(
        c_step["reads"] == f"The zero is at t = {c_text} to three decimal places.",
        "c: calculator readout",
    )
    need(
        d_step["reads"]
        == f"The slope derivative with respect to t is approximately {path_rate:.9f}. "
        f"Divide the unrounded result by {horizontal(at):g} to obtain {d_text} inverse meters "
        "to three decimal places.",
        "d: calculator readout and chain-rule conversion",
    )

    for part, answer in (
        (b, rf"The length is \({b_text}\) meters."),
        (c, rf"The only interior horizontal tangent occurs at \(t={c_text}\)."),
        (d, rf"The second derivative is \({d_text}\) inverse meters."),
    ):
        need(part["answer"]["text"] == answer, f"{part['part']}: answer text")
    need(
        rf"\int_{num(v['t_start'])}^{num(v['t_end'])}\sqrt{{({denominator})^2+({numerator})^2}}"
        in b["solution"][0]["tex"]
        and rf"L\approx {b_text}" in b["solution"][1]["text"],
        "b: worked length integral and value",
    )
    need(
        rf"{numerator}=0" in c["solution"][0]["text"]
        and rf"{denominator}>0" in c["solution"][2]["text"],
        "c: worked zero equation and nonzero horizontal rate",
    )
    need(
        rf"\frac{{1}}{{{denominator}}}\frac{{d}}{{dt}}\left({fraction}\right)"
        in d["solution"][0]["tex"]
        and d_text in d["solution"][1]["text"],
        "d: worked derivative conversion and value",
    )
    for part, point_id, setup_id, prefix in (
        (b, "b2", "b1", "10.497"),
        (c, "c3", "c1", "0.710"),
        (d, "d2", "d1", "0.909"),
    ):
        point = next(point for point in part["rubric"] if point["id"] == point_id)
        need(
            point["depends"] == {"point": setup_id, "rule": "requires"},
            f"{point_id}: setup dependency",
        )
        need(
            part["answer"]["value"] in point["examples"]["earning"]["response"],
            f"{point_id}: rounding example",
        )
        need(
            "longer decimal answer earns credit" in point["earns"].lower()
            and "first three digits after the decimal point agree with the unrounded reference"
            in point["earns"].lower()
            and "regardless of later digits" in point["earns"].lower()
            and f"accepted longer answers begin {prefix}" in point["earns"].lower(),
            f"{point_id}: exact longer precision rule and permitted prefix",
        )
        earns = point["earns"].lower()
        need(
            "equivalent exact evaluated value" in earns
            and "without the requested decimal" in earns
            and ("unevaluated" in earns or "setup alone does not earn" in earns)
            and ("setup" in earns or "equation" in earns or "integral" in earns),
            f"{point_id}: equivalent exact evaluation retains its setup or equation requirement",
        )
    d2 = d["rubric"][1]
    need(
        d2["units"] == "inverse meters"
        and "same correct setup" in d2["earns"].lower()
        and "inverse-meter units" in d2["earns"].lower()
        and "inverse meters" in d2["examples"]["earning"]["response"]
        and f"{premature:.3f}" in d2["examples"]["not_earning"]["response"],
        "d2: units and premature rounding examples",
    )
    for part, letter in ((a, "a"), (c, "c")):
        point = part["rubric"][1]
        need(
            point["depends"] == {"point": f"{letter}1", "rule": "follows"},
            f"{letter}2: scoring follows the student's earlier work",
        )

    return {
        f"{ID}/a": record(
            "structural",
            f"{left}={right}",
            ["parametric-derivative-quotient", "differentiate-inverted-curve"],
        ),
        f"{ID}/b": b_record,
        f"{ID}/c": c_record,
        f"{ID}/d": d_record,
    }


def records() -> dict[str, dict[str, Any]]:
    return check(load(ID))


def test_records_cover_all_parts() -> None:
    rows = records()
    assert {key: row["kind"] for key, row in rows.items()} == {
        f"{ID}/a": "structural",
        f"{ID}/b": "numeric",
        f"{ID}/c": "numeric",
        f"{ID}/d": "numeric",
    }
    assert [rows[f"{ID}/{letter}"]["rounded"] for letter in "bcd"] == ["10.497", "0.711", "0.909"]
    assert rows[f"{ID}/c"]["truncated"] == "0.710"
    assert all(rows[f"{ID}/{letter}"]["calc_path"] == "pending" for letter in "bcd")


@pytest.mark.parametrize(
    ("letter", "path_keys", "replacement", "message"),
    [
        ("a", ("answer", "text"), r"\(\frac{dy}{dx}=3t^2-2\cos t\)", "reference slope"),
        ("b", ("calculator_path", 0, "to"), "1", "integration limits"),
        ("c", ("calculator_path", 0, "interval"), ["0", "0.5"], "root interval"),
        ("c", ("rubric", 2, "rounding", "accepted"), ["0.711"], "accepted values"),
        ("d", ("calculator_path", 0, "expr"), "6*x+2*sin(x)", "binding"),
        (
            "d",
            ("calculator_path", 0, "reads"),
            "The second derivative is 2.274.",
            "calculator readout",
        ),
        ("d", ("rubric", 1, "rounding", "premature"), None, "premature"),
        ("d", ("rubric", 1, "units"), "meters", "inverse|units"),
    ],
)
def test_rejects_wrong_answers_paths_and_scoring(letter, path_keys, replacement, message) -> None:
    item = load(ID)
    target = part_of(item, letter)
    for key in path_keys[:-1]:
        target = target[key]
    target[path_keys[-1]] = replacement
    with pytest.raises(CheckFailure, match=message):
        check(item)


def test_rejects_coordinated_amplitude_change_with_old_key() -> None:
    item = load(ID)
    item["params"]["amplitude"] = 4
    item["stem"][0]["text"] = item["stem"][0]["text"].replace(r"-2\sin", r"-4\sin")
    for letter in "bcd":
        step = part_of(item, letter)["calculator_path"][0]
        step["expr"] = step["expr"].replace("-2*cos", "-4*cos")
    with pytest.raises(CheckFailure, match="reference slope"):
        check(item)


if __name__ == "__main__":
    print(yaml.safe_dump(records(), sort_keys=False), end="")
