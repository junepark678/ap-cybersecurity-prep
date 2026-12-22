"""Independent exact checks for SAT-5 m2-lower questions 11–16."""

from __future__ import annotations

from fractions import Fraction
from pathlib import Path
from typing import Any

import pytest
import sat_form_checks as checks
from apcy import sat_figures
from apcy.yamlio import load_yaml

BASE = Path(__file__).resolve().parents[1] / "items/sat/sat-5"


def q11(item: dict[str, Any] | None = None) -> dict[str, Any]:
    item = checks.load("sat-5-m2-lower-q11") if item is None else item
    ra, ba, rb, bb = checks.inputs(
        item,
        "ra",
        "ba",
        "rb",
        "bb",
        task="At how many miles do the plans cost the same?",
        bindings=[
            checks.bound(
                "stem",
                "A delivery service charges a base fee plus a constant charge for each mile. Plan A costs "  # noqa: E501
                r"\(<<ra>>m+<<ba>>\) dollars for \(m\) miles, and Plan B costs \(<<rb>>m+<<bb>>\) dollars. "  # noqa: E501
                "At how many miles do the plans cost the same?",
            )
        ],
    )
    x = Fraction(bb - ba, ra - rb)
    checks.need(ra * x + ba == rb * x + bb == 42 and x == 9, "linear costs do not intersect at 9")
    opts = checks.numeric_options(item)
    checks.keyed(item, [k for k, v in opts.items() if v == x])
    wrong = {
        "adds-rate-magnitudes": Fraction(bb - ba, ra + rb),
        "understates-base-fee-gap": Fraction((bb - ba) - 4, ra - rb),
        "understates-base-fee-gap-by-two": Fraction((bb - ba) - 2, ra - rb),
    }
    for d in item["distractors"]:
        checks.need(opts[d["option"]] == wrong[d["error"]], f"unreproduced {d['error']}")
    return checks.record(
        "exact",
        "equal-cost equation gives 2m=18",
        ["solve equal costs", "compare fee gap to rate gap"],
    )


def q12(item: dict[str, Any] | None = None) -> dict[str, Any]:
    item = checks.load("sat-5-m2-lower-q12") if item is None else item
    n, yes, moe = checks.inputs(
        item,
        "n",
        "yes",
        "moe",
        task="What is the lower endpoint of the resulting interval, in percent?",
        bindings=[
            checks.bound(
                "stem",
                "A random sample of <<n>> registered participants in a community survey included <<yes>> who supported "  # noqa: E501
                "a proposed change. The sample proportion is used as an estimate, with a margin of error of <<moe>> "  # noqa: E501
                "percentage points. What is the lower endpoint of the resulting interval, in percent?",  # noqa: E501
            ),
            checks.bound("path", "<<yes>>/<<n>>"),
            checks.bound("path", "<<yes>>/<<n>>*100"),
            checks.bound("path", "<<yes>>/<<n>>*100-<<moe>>"),
        ],
    )
    checks.need(
        [s["expr"] for s in item["calculator_path"]]
        == [f"{yes}/{n}", f"{yes}/{n}*100", f"{yes}/{n}*100-{moe}"],
        "calculator path differs",
    )
    p = Fraction(yes, n) * 100
    answer = p - moe
    checks.need(
        answer == Fraction(39)
        and Fraction(yes, n) == Fraction(23, 50)
        and (p - moe) / 100 == Fraction(39, 100),
        "proportion calculations disagree",
    )
    opts = checks.numeric_options(item)
    checks.keyed(item, [k for k, v in opts.items() if v == answer])
    wrong = {
        "subtracts-margin-twice": p - 2 * moe,
        "uses-count-as-percent": (p - 3) - moe,
        "subtracts-one-extra-point": p - (moe + 1),
    }
    for d in item["distractors"]:
        checks.need(opts[d["option"]] == wrong[d["error"]], f"unreproduced {d['error']}")
    return checks.record(
        "exact",
        "92/200=46%; subtract 7 percentage points",
        ["count divided by sample", "proportion interval arithmetic"],
    )


def q13(item: dict[str, Any] | None = None) -> dict[str, Any]:
    item = checks.load("sat-5-m2-lower-q13") if item is None else item
    power, s, p, z = checks.inputs(
        item,
        "power",
        "sum",
        "product",
        "zero",
        task="Which value is the greater solution to the equation",
        bindings=[
            checks.bound(
                "stem",
                r"Which value is the greater solution to the equation \(x^<<power>>-<<sum>>x+<<product>>=<<zero>>\)?",  # noqa: E501
            )
        ],
    )
    checks.need(power == 2 and s * s - 4 * p == 49, "quadratic discriminant differs")
    root = Fraction(s + int((s * s - 4 * p) ** Fraction(1, 2)), 2)
    checks.need(
        root == 12 and (5 + 12, 5 * 12) == (s, p) and 12**2 - s * 12 + p == 0,
        "factored roots and formula disagree",
    )
    opts = checks.numeric_options(item)
    checks.keyed(item, [k for k, v in opts.items() if v == root])
    wrong = {
        "selects-smaller-root": Fraction(5),
        "uses-sum-minus-nine": s - 9,
        "reports-miscomputed-discriminant": Fraction(s + 21, 2),
    }
    for d in item["distractors"]:
        checks.need(opts[d["option"]] == wrong[d["error"]], f"unreproduced {d['error']}")
    return checks.record(
        "exact",
        "roots 5 and 12 by factoring and formula",
        ["factor from sum and product", "quadratic formula"],
    )


def q14(item: dict[str, Any] | None = None) -> dict[str, Any]:
    item = checks.load("sat-5-m2-lower-q14") if item is None else item
    v, h, hyp = checks.inputs(
        item,
        "vertical",
        "horizontal",
        "hypotenuse",
        task="What is the value of secant A?",
        bindings=[
            checks.bound(
                "stem",
                "In right triangle ABC, angle C is a right angle. The figure shows side lengths <<vertical>>, <<horizontal>>, and <<hypotenuse>> units. What is the value of secant A?",  # noqa: E501
            ),
            checks.bound("figure", "Right triangle ABC with side lengths in units", "title"),
            checks.bound("figure", "24", "segments.ca.label"),
            checks.bound("figure", "7", "segments.cb.label"),
            checks.bound("figure", "25", "segments.ab.label"),
        ],
    )
    spec = load_yaml(BASE / item["figure"]["spec"])
    svg = (BASE / item["figure"]["svg"]).read_text(encoding="utf-8")
    checks.need(sat_figures.check_svg(spec, svg) == [], "SVG differs from figure source")
    checks.need(
        spec["segments"]
        == [
            {"from": "C", "to": "A", "label": "24"},
            {"from": "C", "to": "B", "label": "7"},
            {"from": "A", "to": "B", "label": "25"},
        ]
        and spec["angles"][0]["right"],
        "figure side labels or right angle differ",
    )
    ans = Fraction(hyp, h)
    checks.need(
        v * v + h * h == hyp * hyp and ans == Fraction(25, 24) and Fraction(h, hyp) * ans == 1,
        "triangle and reciprocal cosine disagree",
    )
    opts = {
        k: Fraction(int(x.split("{")[1].split("}")[0]), int(x.split("{")[2].split("}")[0]))
        for k, x in item["options"].items()
    }
    checks.keyed(item, [k for k, val in opts.items() if val == ans])
    wrong = {
        "uses-opposite-over-hypotenuse": Fraction(v, hyp),
        "uses-opposite-over-adjacent": Fraction(v, h),
        "gives-cosine-not-secant": Fraction(h, hyp),
    }
    for d in item["distractors"]:
        checks.need(opts[d["option"]] == wrong[d["error"]], f"unreproduced {d['error']}")
    return checks.record(
        "structural",
        "CA=24 and AB=25; sec A=25/24",
        ["reciprocal cosine", "hypotenuse over adjacent leg"],
    )


def q15(item: dict[str, Any] | None = None) -> dict[str, Any]:
    item = checks.load("sat-5-m2-lower-q15") if item is None else item
    a, b, c, d = checks.inputs(
        item,
        "a",
        "b",
        "c",
        "d",
        task=r"What is the value of \(x+y\)?",
        bindings=[
            checks.bound(
                "stem",
                r"Solve the system \(<<a>>x+<<b>>y=<<c>>\) and \(x-y=<<d>>\). What is the value of \(x+y\)?",  # noqa: E501
            )
        ],
    )
    x = Fraction(c + b * d, a + b)
    y = x - d
    ans = x + y
    checks.need(
        (x, y, ans) == (3, 2, 5)
        and a * x + b * y == c
        and x - y == d
        and Fraction(c - a * x, b) == y,
        "system solutions disagree",
    )
    anslist = checks.entry_checks(item, [ans])
    wrong = {"reports-difference": d, "reports-x-only": x, "reports-right-side": c}
    for dis in item["distractors"]:
        checks.need(Fraction(dis["value"]) == wrong[dis["error"]], f"unreproduced {dis['error']}")
    return checks.record(
        "exact",
        "substitute y=x−1; elimination gives x=3,y=2",
        ["substitution", "linear elimination"],
        anslist,
    )


def q16(item: dict[str, Any] | None = None) -> dict[str, Any]:
    item = checks.load("sat-5-m2-lower-q16") if item is None else item
    power, s, p, z = checks.inputs(
        item,
        "power",
        "sum",
        "prod",
        "zero",
        task="What is the smaller solution?",
        bindings=[
            checks.bound(
                "stem",
                r"Solve the equation \(x^<<power>>-<<sum>>x-<<prod>>=<<zero>>\). What is the smaller solution?",  # noqa: E501
            )
        ],
    )
    expr = f"x^{power}-{s}*x-{p}"
    checks.need(
        power == 2
        and item["calculator_path"]
        == [
            {
                "op": "plot",
                "expr": expr,
                "reads": "The x-intercepts are −2 and 8; the smaller solution is −2.",
            }
        ],
        "graphing path differs",
    )
    discriminant = s * s + 4 * p
    root_gap = int(discriminant ** Fraction(1, 2))
    answer = Fraction(s - root_gap, 2)
    larger = Fraction(s + root_gap, 2)
    checks.need(
        discriminant == 100
        and answer == -2
        and larger == 8
        and (answer + larger) == s
        and answer * larger == -p
        and answer**2 - s * answer - p == 0
        and larger**2 - s * larger - p == 0,
        "roots fail factoring and substitution",
    )
    opts = checks.numeric_options(item)
    checks.keyed(item, [k for k, v in opts.items() if v == answer])
    wrong = {
        "reports-negative-constant": -p,
        "drops-negative-root-sign": abs(answer),
        "selects-larger-root": larger,
    }
    for d in item["distractors"]:
        checks.need(opts[d["option"]] == wrong[d["error"]], f"unreproduced {d['error']}")
    return checks.record(
        "exact",
        "intercepts −2,8; factor or use quadratic formula",
        ["factor into roots", "quadratic formula and graph intercepts"],
    )


FUNCTIONS = [q11, q12, q13, q14, q15, q16]


def records() -> dict[str, dict[str, Any]]:
    return {
        f"sat-5-m2-lower-q{i:02d}": fn() for i, fn in zip(range(11, 17), FUNCTIONS, strict=True)
    }


@pytest.mark.parametrize("fn", FUNCTIONS)
def test_real_item(fn: Any) -> None:
    fn()


@pytest.mark.parametrize("fn", FUNCTIONS)
def test_changed_key_rejected(fn: Any) -> None:
    i = FUNCTIONS.index(fn) + 11
    item = checks.load(f"sat-5-m2-lower-q{i:02d}")
    if isinstance(item["key"], list):
        item["key"][0] = "999"
    else:
        item["key"] = "A" if item["key"] != "A" else "B"
    with pytest.raises(checks.CheckFailure):
        fn(item)


@pytest.mark.parametrize("fn", FUNCTIONS)
def test_changed_param_rejected(fn: Any) -> None:
    i = FUNCTIONS.index(fn) + 11
    item = checks.load(f"sat-5-m2-lower-q{i:02d}")
    name = next(iter(item["params"]))
    item["params"][name] += 1
    with pytest.raises(checks.CheckFailure):
        fn(item)
