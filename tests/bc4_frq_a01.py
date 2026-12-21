"""Independent area and volume checks for BC-4 FRQ A01."""

from __future__ import annotations

from fractions import Fraction
from math import pi
from pathlib import Path
from typing import Any

import pytest
from apcy.bc_frq import check_frq
from apcy.yamlio import load_yaml
from bc_machine_bc1 import numeric_record
from bc_machine_forms import CheckFailure, _form_items, bound, need
from bc_machine_frq import part_of, values_of
from bc_machine_lib import gauss_kronrod, romberg, rounded_text

ID = "bc-4-frq-a-q01"
BASE = _form_items(ID)
SHARED = [
    bound(
        "stem",
        r"The shaded region \(R\) is bounded in the first quadrant by "
        r"\(f(x)=x\) and \(g(x)=x^<<power>>\) for "
        r"\(<<left>>\le x\le<<right>>\), as shown. The curves also intersect at "
        r"\(x=-1\), outside the region.",
    ),
    bound("figure", "x", "curves.line.expr"),
    bound("figure", "x^<<power>>", "curves.quintic.expr"),
    bound("figure", "y = x", "curves.line.label"),
    bound("figure", "y = x^5", "curves.quintic.label"),
    bound("figure", "<<left>>", "region.from"),
    bound("figure", "<<right>>", "region.to"),
]
PARTS = {
    "a": (
        "Find the area of \\(R\\), in square units. Show the definite integral you evaluate and "
        "give the area to three decimal places.",
        [bound("path", "x-x^<<power>>")],
    ),
    "b": (
        "The region \\(R\\) is revolved about the \\(x\\)-axis. Find the volume of the resulting "
        "solid, in cubic units. Show your integral and give the volume to three decimal places.",
        [bound("path", "pi*(x^2-x^10)")],
    ),
    "c": (
        "A solid has base \\(R\\). Cross sections perpendicular to the \\(x\\)-axis are "
        "isosceles right triangles with hypotenuse equal to the vertical distance "
        "between the curves. "
        "Explain how the hypotenuse determines each area, then find the volume. Show the integral "
        "and give the answer to three decimals.",
        [bound("path", "(x-x^5)^2/4")],
    ),
}


def check(item: dict[str, Any]) -> dict[str, dict[str, Any]]:
    need(item["id"] == ID, "wrong item id")
    values = values_of(item, SHARED, PARTS, base=BASE)
    plan = next(
        s for s in load_yaml(Path("blueprints/calculus-bc/bc-4.yaml"))["frq"] if s["id"] == ID
    )
    problems = check_frq(item, plan, BASE)
    need(not problems, "; ".join(f"{p.where}: {p.measured}" for p in problems))
    power, left, right = (values[k] for k in ("power", "left", "right"))
    need(
        (power, left, right) == (Fraction(5), Fraction(0), Fraction(1)), "bound parameters changed"
    )

    area = (right**2 - left**2) / 2 - (right ** (power + 1) - left ** (power + 1)) / (power + 1)
    area_num = gauss_kronrod(lambda x: x - x**5, 0, 1)
    washer = pi * (
        (right**3 - left**3) / 3
        - (right ** (2 * power + 1) - left ** (2 * power + 1)) / (2 * power + 1)
    )
    washer_num = romberg(lambda x: pi * (x**2 - x**10), 0, 1)
    triangle = (
        (right**3 - left**3) / 3
        - 2 * (right ** (power + 2) - left ** (power + 2)) / (power + 2)
        + (right ** (2 * power + 1) - left ** (2 * power + 1)) / (2 * power + 1)
    ) / 4
    triangle_num = gauss_kronrod(lambda x: (x - x**5) ** 2 / 4, 0, 1)
    exacts, nums, expected = (
        (area, washer, triangle),
        (area_num, washer_num, triangle_num),
        ("0.333", "0.762", "0.035"),
    )
    truncations = ("0.333", "0.761", "0.034")
    prefixes = ("0.333", "0.761", "0.034")
    for i, (exact, numeric, wanted, truncated, prefix) in enumerate(
        zip(exacts, nums, expected, truncations, prefixes, strict=True)
    ):
        pid = chr(97 + i)
        part = part_of(item, pid)
        need(abs(float(exact) - numeric) < 1e-9, f"part {pid}: independent evaluations disagree")
        rounded = rounded_text(numeric)
        need(
            rounded == wanted and part["answer"]["value"] == wanted,
            f"part {pid}: answer or rounding incorrect",
        )
        accepted = part["rubric"][1]["rounding"]["accepted"]
        need(
            accepted == list(dict.fromkeys((rounded, truncated))),
            f"part {pid}: accepted rounded/truncated values differ",
        )
        calc = part["calculator_path"][-1]
        need(
            (calc["from"], calc["to"]) == ("0", "1") and wanted in calc["reads"],
            f"part {pid}: calculator bounds/readout differ",
        )
        need(len(part["rubric"]) == 3, f"part {pid}: expected three scoring points")
        for point in part["rubric"]:
            earn, deny = point["examples"]["earning"], point["examples"]["not_earning"]
            need(
                earn["verdict"].startswith("Earned:") and deny["verdict"].startswith("Not earned:"),
                f"{point['id']}: examples lack verdicts",
            )
            need(earn["response"] and deny["response"], f"{point['id']}: missing example response")
        answer_point = part["rubric"][1]
        need(
            wanted in answer_point["earns"] and truncated in answer_point["earns"],
            f"part {pid}: earning text omits rounded/truncated values",
        )
        need(
            prefix in answer_point["earns"], f"part {pid}: earning text omits longer decimal prefix"
        )

    need(area == Fraction(1, 3), "area exact value must be 1/3")
    need(abs(float(washer) - 8 * pi / 33) < 1e-14, "washer exact value must be 8pi/33")
    need(triangle == Fraction(8, 231), "triangle exact value must be 8/231")
    c = part_of(item, "c")
    need(
        "explain how the hypotenuse determines each area" in c["task"].lower()
        and c["task"] in c["stem"][0]["text"],
        "part c stem and task must both request the hypotenuse-to-area explanation",
    )
    c2_earning = c["rubric"][1]["examples"]["earning"]
    need(
        "0.035 rounded or 0.034 truncated" in c2_earning["response"]
        and "0.035 is correctly rounded" in c2_earning["verdict"]
        and "0.034 is correctly truncated" in c2_earning["verdict"],
        "c2 earning example must distinguish rounding 0.035 from truncation 0.034",
    )
    area_tex = part_of(item, "a")["solution"][0]["tex"]
    need(
        r"\left[\frac{x^2}{2}-\frac{x^6}{6}\right]_0^1" in area_tex,
        "area solution antiderivative is incorrect",
    )
    b = part_of(item, "b")
    shell_text = b["rubric"][0]["examples"]["earning"]["response"]
    need(
        "\\int_0^1" in shell_text and "y^{1/5}-y" in shell_text,
        "shell example must use y=0..1 and correct height",
    )
    shell_num = romberg(lambda y: 2 * pi * y * (y ** (1 / 5) - y), 0, 1)
    need(abs(shell_num - float(washer)) < 1e-8, "shell and washer evaluations disagree")
    need(
        "omits the outer disk" in b["rubric"][0]["examples"]["not_earning"]["verdict"].lower(),
        "washer negative example must explain missing outer disk",
    )

    a3 = part_of(item, "a")["rubric"][2]["examples"]
    need(
        "0.333 square units" in a3["earning"]["response"]
        and "0.333 cubic units" in a3["not_earning"]["response"],
        "area units examples must distinguish square from cubic",
    )
    c3 = part_of(item, "c")["rubric"][2]["examples"]
    need(
        all(
            word in c3["earning"]["response"].lower()
            for word in (
                "hypotenuse",
                "area",
                "integrating",
                "volume",
                "square units",
                "cubic units",
            )
        ),
        "triangle example must connect hypotenuse, area, integration, volume, and units",
    )
    need(
        "square" in c3["not_earning"]["response"].lower()
        and "isosceles right triangles, not squares" in c3["not_earning"]["verdict"].lower(),
        "triangle negative example and verdict must match the specified shape",
    )

    fig = load_yaml(BASE / item["figure"]["spec"])
    need(
        fig["region"] == {"upper": "line", "lower": "quintic", "from": 0, "to": 1},
        "figure region disagrees with item",
    )
    need(
        fig["curves"][0]["expr"] == "x" and fig["curves"][1]["expr"] == "x^5",
        "figure curves disagree with bound functions",
    )
    for pid in ("a", "b", "c"):
        for point in part_of(item, pid)["rubric"]:
            need(
                point["examples"]["earning"]["response"]
                != point["examples"]["not_earning"]["response"],
                f"{point['id']}: examples must differ",
            )
    need(
        len(item["parts"]) == 3 and sum(len(p["rubric"]) for p in item["parts"]) == 9,
        "all nine scoring points must be present",
    )
    return {
        f"{ID}/a": numeric_record(float(area), area_num, ["area-antiderivative", "gauss-kronrod"]),
        f"{ID}/b": numeric_record(float(washer), washer_num, ["washer-antiderivative", "romberg"]),
        f"{ID}/c": numeric_record(
            float(triangle), triangle_num, ["triangle-antiderivative", "gauss-kronrod"]
        ),
    }


def records() -> dict[str, dict[str, Any]]:
    return check(load_yaml(BASE / f"{ID}.yaml"))


@pytest.mark.parametrize(
    "path,replacement",
    [
        (("params", "right"), 2),
        (("figure", "alt"), "wrong"),
        (("parts", 0, "calculator_path", 1, "to"), "0.5"),
        (("parts", 1, "rubric", 1, "rounding", "accepted"), ["0.700"]),
        (("parts", 0, "rubric", 1, "rounding", "accepted"), ["0.300"]),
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
