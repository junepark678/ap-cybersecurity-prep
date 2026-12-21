"""Independent numerical checks for BC-4 FRQ A01."""

from __future__ import annotations

import math
from pathlib import Path
from typing import Any

import pytest
from apcy.bc_frq import check_frq
from apcy.yamlio import load_yaml
from bc_machine_bc1 import numeric_record
from bc_machine_forms import CheckFailure, _form_items, bound, need
from bc_machine_frq import part_of, values_of
from bc_machine_lib import bisect, gauss_kronrod, newton, rounded_text, truncated_text

ID = "bc-4-frq-a-q01"
BASE = _form_items(ID)
SHARED = [
    bound(
        "stem",
        r"The shaded region \(R\) is bounded by the y-axis and \(f(x)=x+<<offset>>\), "
        r"\(g(x)=x^<<power>>+<<scale>>\sin(x)\) (radians). Let \(b\) be the x-coordinate "
        r"of their positive intersection, as shown.",
    ),
    bound("figure", "x+<<offset>>", "curves.line.expr"),
    bound("figure", "x^<<power>>+<<scale>>*sin(x)", "curves.quintic.expr"),
    bound("figure", "y = x + <<offset>>", "curves.line.label"),
    bound("figure", "y = x^<<power>> + <<scale>> sin(x)", "curves.quintic.label"),
    bound("figure", "<<left>>", "region.from"),
    bound("figure", "intersection", "region.to"),
]
PARTS = {
    "a": (
        r"Use a calculator to find \(b\) in \((1, 1.25)\), then find the area of \(R\) in "
        r"square units by showing and evaluating the definite integral from \(0\) to \(b\). "
        r"Use the unrounded intersection value and report the area to three decimal places.",
        [
            bound(
                "stem",
                r"Use a calculator to find \(b\) in \((<<lower>>, <<upper>>)\), then find the "
                r"area of \(R\) in square units by showing and evaluating the definite integral "
                r"from \(0\) to \(b\). Use the unrounded intersection value and report the area "
                r"to three decimal places.",
                "0",
            ),
            bound("path", "(x+1.5)-(x^5+0.35*sin(x))"),
        ],
    ),
    "b": (
        r"The region \(R\) is revolved about the \(x\)-axis. Find the volume of the resulting "
        r"solid, in cubic units. Show your integral and give the volume to three decimal places.",
        [bound("path", "pi*((x+1.5)^2-(x^5+0.35*sin(x))^2)")],
    ),
    "c": (
        r"A solid has base \(R\). Cross sections perpendicular to the \(x\)-axis are isosceles "
        r"right triangles with hypotenuse equal to the vertical distance between the curves. "
        r"Explain how the hypotenuse determines each area, then find the volume. Show the "
        r"integral and give the answer to three decimals.",
        [bound("path", "((x+1.5)-(x^5+0.35*sin(x)))^2/4")],
    ),
}


def _simpson(f: Any, a: float, b: float, n: int = 4096) -> float:
    """Composite Simpson quadrature with an even, fixed panel count."""
    h = (b - a) / n
    return (
        h
        / 3
        * (
            f(a)
            + f(b)
            + 4 * sum(f(a + i * h) for i in range(1, n, 2))
            + 2 * sum(f(a + i * h) for i in range(2, n, 2))
        )
    )


def check(item: dict[str, Any]) -> dict[str, dict[str, Any]]:
    need(item["id"] == ID, "wrong item id")
    values = values_of(item, SHARED, PARTS, base=BASE)
    plan = next(
        s for s in load_yaml(Path("blueprints/calculus-bc/bc-4.yaml"))["frq"] if s["id"] == ID
    )
    problems = check_frq(item, plan, BASE)
    need(not problems, "; ".join(f"{p.where}: {p.measured}" for p in problems))
    offset, power, scale, left = (float(values[k]) for k in ("offset", "power", "scale", "left"))
    need((offset, power, scale, left) == (1.5, 5.0, 0.35, 0.0), "bound parameters changed")

    def f(x: float) -> float:
        return x + offset

    def g(x: float) -> float:
        return x**power + scale * math.sin(x)

    def diff(x: float) -> float:
        return f(x) - g(x)

    def diff_prime(x: float) -> float:
        return 1 - power * x ** (power - 1) - scale * math.cos(x)

    lo, hi = float(values["lower"]), float(values["upper"])
    need((lo, hi) == (1, 1.25), "intersection interval changed")
    bisection = bisect(diff, lo, hi)
    root = newton(diff, diff_prime, 1.2)
    need(
        1 < bisection < 1.25 and abs(bisection - root) < 1e-13,
        "positive intersection root methods disagree",
    )
    need(
        abs(diff(1)) > 0 and abs(diff(1.25)) > 0 and diff(1) * diff(1.25) < 0,
        "intersection interval must bracket one crossing",
    )
    need(1 - power + scale < 0, "intersection is not unique on [1, 1.25]")
    # g(x) <= x + scale < f(x) for 0 <= x <= 1. For x >= 1 the gap decreases.
    need(offset > scale and power >= 1, "another crossing possible before the bracket")
    b = bisection
    steps = part_of(item, "a")["calculator_path"]
    cross = steps[0]
    need(
        len(steps) == 2
        and cross["op"] == "intersect"
        and cross["exprs"] == ["x+1.5", "x^5+0.35*sin(x)"]
        and cross["interval"] == ["1", "1.25"]
        and f"b = {steps[-1]['to']};" in cross["reads"],
        "calculator crossing or reported bound changed",
    )

    def area_integrand(x: float) -> float:
        return f(x) - g(x)

    def washer_integrand(x: float) -> float:
        return math.pi * (f(x) ** 2 - g(x) ** 2)

    def triangle_integrand(x: float) -> float:
        return (f(x) - g(x)) ** 2 / 4

    integrands = (area_integrand, washer_integrand, triangle_integrand)
    nums_gk = tuple(gauss_kronrod(q, left, b) for q in integrands)
    nums_simpson = tuple(_simpson(q, left, root) for q in integrands)
    graph_bound = 1.19
    graph_area = gauss_kronrod(area_integrand, left, graph_bound)
    unscaled_washers = gauss_kronrod(lambda x: f(x) ** 2 - g(x) ** 2, left, b)
    prematurely_rounded_volume = round(unscaled_washers, 3) * math.pi
    need(abs(graph_area - 1.79983747941102) < 1e-12, "graph-bound probe changed")
    need(abs(unscaled_washers - 4.41629738172148) < 1e-12, "unscaled washer value changed")
    need(
        rounded_text(prematurely_rounded_volume) == "13.873",
        "premature washer rounding probe changed",
    )
    expected = ("1.800", "13.874", "0.731")
    for i, (value, independent, wanted) in enumerate(
        zip(nums_gk, nums_simpson, expected, strict=True)
    ):
        pid = chr(97 + i)
        part = part_of(item, pid)
        need(abs(value - independent) < 1e-10, f"part {pid}: Simpson and Gauss-Kronrod disagree")
        need(
            rounded_text(value) == wanted == part["answer"]["value"],
            f"part {pid}: answer or rounding incorrect",
        )
        trunc = truncated_text(value)
        need(
            part["rubric"][1]["rounding"]["accepted"] == list(dict.fromkeys((wanted, trunc))),
            f"part {pid}: accepted rounded/truncated values differ",
        )
        calc = part["calculator_path"]
        need(
            len(calc) == (2 if pid == "a" else 1)
            and calc[-1]["op"] == "integral"
            and calc[-1]["from"] == "0"
            and calc[-1]["to"] == steps[-1]["to"]
            and abs(float(calc[-1]["to"]) - b) < 1e-14,
            f"part {pid}: calculator bound differs from computed intersection",
        )
        need(
            wanted in calc[-1]["reads"] and len(part["rubric"]) == 3,
            f"part {pid}: calculator readout or three-point rubric missing",
        )
        point = part["rubric"][1]
        need(
            wanted in point["earns"]
            and trunc in point["earns"]
            and f"must begin with {trunc}" in point["earns"],
            f"part {pid}: rubric omits rounding/truncation/prefix",
        )
        for criterion in part["rubric"]:
            earning, denying = (
                criterion["examples"]["earning"],
                criterion["examples"]["not_earning"],
            )
            need(
                earning["verdict"].startswith("Earned:")
                and denying["verdict"].startswith("Not earned:")
                and earning["response"] != denying["response"],
                f"{criterion['id']}: examples invalid",
            )
        last = part["rubric"][2]
        response = last["examples"]["earning"]["response"]
        if pid == "c":
            need(
                all(t in response for t in ("hypotenuse", "h^2/4", "integrating", "cubic units")),
                "triangle justification is incomplete",
            )
        else:
            unit = "square units" if pid == "a" else "cubic units"
            need(last["units"] == unit and unit in response, f"part {pid}: units differ")
        if pid == "a":
            a2 = part["rubric"][1]
            earning_response = a2["examples"]["earning"]["response"]
            denying_response = a2["examples"]["not_earning"]["response"]
            need(
                "1.18766582198087863655" in a2["earns"]
                and "graph estimate of 1.19 alone is insufficient" in a2["earns"]
                and "full-precision" in a2["earns"]
                and "b=1.18766582198087863655" in earning_response.replace(" ", "")
                and "1.799862283061969" in earning_response
                and "1.19" in denying_response
                and "graph estimate" in a2["examples"]["not_earning"]["verdict"],
                "area evaluation does not require and demonstrate calculator crossing evidence",
            )
        if pid == "b":
            b2 = part["rubric"][1]
            response = b2["examples"]["not_earning"]["response"]
            need(
                b2["rounding"]["premature"] == "13.873"
                and "4.41629738172148" in response
                and "4.416" in response
                and "premature-rounding error" in b2["examples"]["not_earning"]["verdict"],
                "washer premature-rounding example is missing or changed",
            )
        setup = part["rubric"][0]["examples"]
        need(
            setup["earning"]["response"][:-2] in point["examples"]["earning"]["response"],
            f"part {pid}: evaluation uses a different setup",
        )
        if pid == "b":
            need(
                "omits the outer disk" in setup["not_earning"]["verdict"]
                and "equivalent setup" in part["rubric"][0]["earns"],
                "rotation credit or missing disk verdict changed",
            )

    need(
        len(item["parts"]) == 3 and sum(len(p["rubric"]) for p in item["parts"]) == 9,
        "all nine scoring points must be present",
    )
    fig = load_yaml(BASE / item["figure"]["spec"])
    need(
        fig["region"] == {"upper": "line", "lower": "quintic", "from": 0, "to": "intersection"},
        "figure region disagrees with item",
    )
    need(
        fig["curves"][0]["expr"] == "x+1.5" and fig["curves"][1]["expr"] == "x^5+0.35*sin(x)",
        "figure curves disagree with bound functions",
    )
    return {
        f"{ID}/a": numeric_record(
            nums_gk[0], nums_simpson[0], ["area-gauss-kronrod", "area-composite-simpson"]
        ),
        f"{ID}/b": numeric_record(
            nums_gk[1], nums_simpson[1], ["washer-gauss-kronrod", "washer-composite-simpson"]
        ),
        f"{ID}/c": numeric_record(
            nums_gk[2], nums_simpson[2], ["triangle-gauss-kronrod", "triangle-composite-simpson"]
        ),
    }


def records() -> dict[str, dict[str, Any]]:
    return check(load_yaml(BASE / f"{ID}.yaml"))


def test_numerical_region() -> None:
    need(set(records()) == {f"{ID}/{pid}" for pid in PARTS}, "missing part")


@pytest.mark.parametrize(
    "path,replacement",
    [
        (("params", "left"), 1),
        (("figure", "alt"), "wrong"),
        (("parts", 0, "calculator_path", 1, "to"), "1.1"),
        (("parts", 1, "rubric", 1, "rounding", "accepted"), ["0.700"]),
        (("parts", 1, "rubric", 1, "rounding", "premature"), None),
        (("parts", 0, "rubric", 1, "rounding", "accepted"), ["0.300"]),
        (("parts", 0, "rubric", 1, "earns"), "Evaluates the correct integral as 1.800."),
        (("parts", 1, "rubric", 0, "examples", "earning", "response"), "wrong"),
        (("parts", 2, "rubric", 0, "examples", "earning", "response"), "wrong"),
        (("parts", 2, "rubric", 2, "examples", "earning", "response"), "The side is known."),
        (("parts", 1, "rubric", 0, "examples", "not_earning", "verdict"), "Not earned: incorrect."),
    ],
)
def test_rejects_deliberate_mutations(path: tuple[str | int, ...], replacement: Any) -> None:
    item = load_yaml(BASE / f"{ID}.yaml")
    target: Any = item
    for key in path[:-1]:
        target = target[key]
    target[path[-1]] = replacement
    with pytest.raises(CheckFailure):
        check(item)
