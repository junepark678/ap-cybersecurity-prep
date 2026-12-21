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
        [bound("path", "pi*((4*x)^2-(x^2)^2)")],
    ),
    "c": (
        "A solid has base \\(R\\). Each cross section perpendicular to the \\(x\\)-axis "
        "is a square. Find the volume of the solid. Show your integral and give the volume "
        "to three decimal places.",
        [bound("path", "(4*x-x^2)^2")],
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
        (m, n, left, right) == (Fraction(4), Fraction(2), Fraction(0), Fraction(4)),
        "bound parameters changed from checked model",
    )

    # Each part is evaluated by an exact antiderivative and independent quadrature.
    area = m * (right**2 - left**2) / 2 - (right ** (n + 1) - left ** (n + 1)) / (n + 1)
    area_num = gauss_kronrod(lambda x: 4 * x - x * x, 0, 4)
    washer = pi * (m * m * (right**3 - left**3) / 3 - (right**5 - left**5) / 5)
    washer_num = romberg(lambda x: pi * ((4 * x) ** 2 - (x * x) ** 2), 0, 4)
    square = (right**5 - left**5) / 5 - 2 * (right**4 - left**4) + 16 * (right**3 - left**3) / 3
    square_num = gauss_kronrod(lambda x: (4 * x - x * x) ** 2, 0, 4)
    exacts, nums, expected = (
        (area, washer, square),
        (area_num, washer_num, square_num),
        ("10.667", "428.932", "34.133"),
    )
    for i, (exact, numeric, wanted) in enumerate(zip(exacts, nums, expected, strict=True)):
        part = part_of(item, chr(97 + i))
        need(
            abs(float(exact) - numeric) < 1e-9,
            f"part {chr(97 + i)}: independent evaluations disagree",
        )
        rounded = rounded_text(numeric)
        truncated = f"{numeric:.12f}".split(".")[0] + "." + f"{numeric:.12f}".split(".")[1][:3]
        need(
            rounded == wanted and part["answer"]["value"] == wanted,
            f"part {chr(97 + i)}: answer or rounding incorrect",
        )
        accepted = part["rubric"][1]["rounding"]["accepted"]
        need(
            accepted == list(dict.fromkeys((rounded, truncated))),
            f"part {chr(97 + i)}: accepted values must match rounded and truncated forms",
        )
        calc = part["calculator_path"][-1]
        need(
            (calc["from"], calc["to"]) == ("0", "4") and wanted in calc["reads"],
            f"part {chr(97 + i)}: calculator bounds/readout differ",
        )
        need(len(part["rubric"]) == 3, f"part {chr(97 + i)}: expected three scoring points")
        for point in part["rubric"]:
            earn = point["examples"]["earning"]
            deny = point["examples"]["not_earning"]
            need(
                earn["verdict"].startswith("Earned:") and deny["verdict"].startswith("Not earned:"),
                f"{point['id']}: examples lack verdicts",
            )
            need(earn["response"] and deny["response"], f"{point['id']}: missing example response")
    need(
        all(
            phrase in part_of(item, "a")["rubric"][1]["earns"]
            for phrase in ("10.667 rounded", "10.666 truncated")
        ),
        "area rubric must explicitly accept rounded and truncated answers",
    )
    need(
        "428.932" in part_of(item, "b")["rubric"][1]["earns"],
        "washer longer decimal prefix must be 428.932",
    )
    need(
        "34.133" in part_of(item, "c")["rubric"][1]["earns"],
        "square longer decimal prefix must be 34.133",
    )
    area_tex = part_of(item, "a")["solution"][0]["tex"]
    need(
        r"\left[2x^{2}-\frac{x^{3}}{3}\right]_0^4" in area_tex,
        "area solution must use the correct antiderivative",
    )
    b = part_of(item, "b")
    shells = b["rubric"][0]["examples"]["earning"]["response"]
    need(
        "\\int_0^{16}" in shells and "\\sqrt{y}-y/4" in shells,
        "shell example must use y=0..16 and correct height",
    )
    need(
        "\\int_0^{16}" in b["rubric"][0]["earns"] and "\\sqrt{y}-y/4" in b["rubric"][0]["earns"],
        "shell setup rubric must use correct bounds/height",
    )
    shell_exact = 2 * pi * (2 * 16 ** (2.5) / 5 - 16**3 / 12)
    shell_num = romberg(lambda y: 2 * pi * y * (y**0.5 - y / 4), 0, 16)
    need(
        abs(shell_exact - float(washer)) < 1e-9 and abs(shell_num - float(washer)) < 1e-8,
        "shell bounds/evaluation disagree with washer result",
    )
    b1_bad = b["rubric"][0]["examples"]["not_earning"]
    need(
        "omits the outer disk" in b1_bad["verdict"].lower(),
        "washer negative example must explain the missing outer disk",
    )
    a3 = part_of(item, "a")["rubric"][2]["examples"]
    need(
        "10.667 square units" in a3["earning"]["response"]
        and "10.667 cubic units" in a3["not_earning"]["response"],
        "area unit examples must distinguish square from cubic units",
    )
    c3 = part_of(item, "c")["rubric"][2]["examples"]
    c3_good = c3["earning"]["response"].lower()
    need(
        all(
            word in c3_good
            for word in ("side", "area", "integrating", "volume", "square units", "cubic units")
        ),
        "square-section example must connect side, area, integration, volume, and units",
    )
    need(
        "circle" in c3["not_earning"]["response"].lower(),
        "square-section negative example must contrast the specified shape",
    )

    fig = load_yaml(BASE / item["figure"]["spec"])
    need(
        fig["region"] == {"upper": "line", "lower": "parabola", "from": 0, "to": 4},
        "figure region disagrees with item",
    )
    need(
        fig["curves"][0]["expr"] == "4*x" and fig["curves"][1]["expr"] == "x^2",
        "figure curves disagree with bound functions",
    )
    for part_id in ("a", "b", "c"):
        examples = part_of(item, part_id)["rubric"]
        for point in examples:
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
        (("parts", 1, "rubric", 1, "rounding", "accepted"), ["428.900"]),
        (("parts", 0, "rubric", 1, "rounding", "accepted"), ["10.667"]),
        (
            ("parts", 1, "rubric", 0, "examples", "earning", "response"),
            "2\\pi\\int_0^4 y(\\sqrt{y}-y/4)dy",
        ),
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
