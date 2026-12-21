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
        r"The shaded region \(R\) is bounded by the graphs of "
        r"\(f(x)=<<line_slope>>x\) and \(g(x)=x^<<power>>\), as shown. "
        r"The curves intersect at \(x=<<left>>\) and \(x=<<right>>\).",
    ),
    bound("figure", "<<line_slope>>*x", "curves.line.expr"),
    bound("figure", "y = <<line_slope>>x", "curves.line.label"),
    bound("figure", "x^<<power>>", "curves.parabola.expr"),
    bound("figure", "y = x^2", "curves.parabola.label"),
    bound("figure", "<<left>>", "region.from"),
    bound("figure", "<<right>>", "region.to"),
]
PARTS = {
    "a": (
        "Find the area of \\(R\\). Show the definite integral you evaluate and "
        "give the area to three decimal places.",
        [bound("path", "<<line_slope>>*x-x^<<power>>")],
    ),
    "b": (
        "The region \\(R\\) is revolved about the \\(x\\)-axis. Find the volume "
        "of the resulting solid. Show your integral and give the volume to three decimal places.",
        [bound("path", "pi*((2*x)^2-(x^2)^2)")],
    ),
    "c": (
        "A solid has base \\(R\\). Each cross section perpendicular to the \\(x\\)-axis "
        "is a square. Find the volume of the solid. Show your integral and give the volume "
        "to three decimal places.",
        [bound("path", "(2*x-x^2)^2")],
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
    m, n, left, right = (values[k] for k in ("line_slope", "power", "left", "right"))
    need(
        (m, n, left, right) == (Fraction(2), Fraction(2), Fraction(0), Fraction(2)),
        "bound parameters changed from the checked model",
    )
    # Exact antiderivatives and independent quadrature provide two routes per answer.
    area = m * (right**2 - left**2) / 2 - (right ** (n + 1) - left ** (n + 1)) / (n + 1)
    area_num = gauss_kronrod(lambda x: 2 * x - x * x, 0, 2)
    washer = pi * (4 * (right**3 - left**3) / 3 - (right**5 - left**5) / 5)
    washer_num = romberg(lambda x: pi * ((2 * x) ** 2 - (x**2) ** 2), 0, 2)
    square = (right**5 - left**5) / 5 - (right**4 - left**4) + 4 * (right**3 - left**3) / 3
    square_num = gauss_kronrod(lambda x: (2 * x - x * x) ** 2, 0, 2)
    answers = (area, washer, square)
    numeric = (area_num, washer_num, square_num)
    for i, (exact, second) in enumerate(zip(answers, numeric, strict=True)):
        need(
            abs(float(exact) - second) < 1e-10,
            f"part {chr(97 + i)}: independent evaluations disagree",
        )
        p = part_of(item, chr(97 + i))
        rounded = rounded_text(second)
        need(
            p["answer"]["value"] == rounded and rounded == ("1.333", "13.404", "1.067")[i],
            f"part {chr(97 + i)}: answer or rounding is incorrect",
        )
        step = p["calculator_path"][-1]
        need(
            (step["from"], step["to"]) == ("0", "2") and rounded in step["reads"],
            f"part {chr(97 + i)}: calculator bounds or readout differ",
        )
        need(len(p["rubric"]) == 3, f"part {chr(97 + i)}: expected three scoring points")
        for point in p["rubric"]:
            need(
                point["examples"]["earning"]["verdict"].startswith("Earned:")
                and point["examples"]["not_earning"]["verdict"].startswith("Not earned:"),
                f"{point['id']}: scoring examples lack verdicts",
            )
    figure = item["figure"]
    spec = load_yaml(BASE / figure["spec"])
    need(
        spec["region"] == {"upper": "line", "lower": "parabola", "from": 0, "to": 2},
        "figure bounds or upper/lower curves disagree with the stem",
    )
    need(
        spec["curves"][0]["expr"] == "2*x"
        and spec["curves"][1]["expr"] == "x^2"
        and spec["curves"][1]["label"]["text"] == "y = x^2",
        "figure curve or displayed label disagrees with bound functions",
    )
    need(
        float(spec["window"]["x"][1]) > 2.5,
        "figure x window must leave room for the right intersection label",
    )
    b1 = part_of(item, "b")["rubric"][0]["examples"]["not_earning"]
    need(
        "omits the outer disk" in b1["verdict"].lower(),
        "b1 non-earning example must identify the omitted outer disk",
    )
    for part_id, prefix in (("a", "1.333"), ("b", "13.404"), ("c", "1.066")):
        point = part_of(item, part_id)["rubric"][1]
        earns = point["earns"].lower()
        need(
            "longer decimal answer earns credit" in earns
            and "first three digits after the decimal point agree with the unrounded reference"
            in earns
            and "regardless of later digits" in earns
            and f"accepted longer answers begin {prefix}" in earns,
            f"{part_id}2 must specify the exact longer-decimal rule and permitted prefix",
        )
        need(
            "equivalent exact evaluated value" in earns
            and "without the requested decimal" in earns
            and "correct" in earns
            and "setup is shown" in earns
            and "setup alone does not earn" in earns,
            f"{part_id}2 must award exact values only with setup and evaluation",
        )
    need(
        "a correct equivalent integral setup is shown" in part_of(item, "b")["rubric"][1]["earns"],
        "b2 must allow every equivalent integral setup",
    )
    c2 = part_of(item, "c")["rubric"][1]
    need(
        {"1.066", "1.067"}.issubset(set(c2["rounding"]["accepted"]))
        and "1.067 rounded or 1.066 truncated" in c2["earns"]
        and "truncated" in c2["examples"]["earning"]["verdict"].lower(),
        "c2 must explicitly accept three-place truncation and rounding",
    )
    c3 = part_of(item, "c")["rubric"][2]["examples"]["earning"]["response"].lower()
    need(
        all(
            word in c3
            for word in ("area", "integrating", "volume", "square units", "cubic units")
        ),
        "c3 example must connect square side, area, integration, volume, and units",
    )
    need(
        len(item["parts"]) == 3 and sum(len(p["rubric"]) for p in item["parts"]) == 9,
        "all nine scoring points must be present",
    )
    return {
        f"{ID}/a": numeric_record(float(area), area_num, ["area-antiderivative", "gauss-kronrod"]),
        f"{ID}/b": numeric_record(float(washer), washer_num, ["washer-antiderivative", "romberg"]),
        f"{ID}/c": numeric_record(
            float(square), square_num, ["square-antiderivative", "gauss-kronrod"]
        ),
    }


def records() -> dict[str, dict[str, Any]]:
    return check(load_yaml(BASE / f"{ID}.yaml"))


@pytest.mark.parametrize(
    "path,replacement",
    [
        (("params", "right"), 3),
        (("figure", "alt"), "wrong"),
        (("parts", 0, "calculator_path", 0, "to"), "1"),
        (("parts", 1, "rubric", 1, "rounding", "accepted"), ["13.400"]),
        (("parts", 2, "rubric", 0, "examples", "earning", "response"), "wrong"),
        (("parts", 2, "rubric", 1, "rounding", "accepted"), ["1.067"]),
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
