"""Machine checks of the five Math items of the sat-1 pilot: each key recomputed by two methods.

`python tests/sat_machine_sat1.py` prints the `machine` records the ledger holds (`--ledger` the
whole ledger, `--write` as well writes `reviews/sat/sat-1/drafts.yaml`); the test in
`tests/test_sat_machine_sat1.py` compares them with `reviews/sat/sat-1/drafts.yaml`.

Each check reads the item record and decides the key from the mathematics, not from the planned
key. The numeric inputs come from the record's `params` (decision D3 of #336, as in the Calculus
BC checks): `inputs()` runs the validator's `param_problems` first, requires the exact `task` and
`bindings` this check reads, and takes every number from the params, so a coefficient changed in
the stem, the figure or the params alone fails the check itself. Two methods per item share no code:

* q02 (`structural`): an exact fit through the marked points of the graph against the expansion of
  each option, then the evaluation of each option and of the figure's curve at the marked points
  through the calculator's expression parser. The drawn SVG is read back by `sat_figures`.
* q06, q09, q16 (`exact`): exact rational arithmetic by two routes (a scan, a closed form).
* q14 (`exact`): the 20 values listed and sorted, then cumulative counts and a weighted sum.

A student-produced response also gets its accepted forms: the key is an exact rational, the
spellings that earn it are enumerated by `sat_machine_lib` (two derivations that agree), and every
named wrong value is shown not to earn the key.
"""

from __future__ import annotations

import re
import sys
from fractions import Fraction
from pathlib import Path
from typing import Any

import sat_machine_lib as lib
import yaml
from apcy import bc_calc_expr, bc_items, sat_drafts, sat_figures, sat_items
from apcy.yamlio import load_yaml

ITEMS = Path("items/sat/sat-1")
LEDGER = Path("reviews/sat/sat-1/drafts.yaml")
BLUEPRINT = Path("blueprints/sat/sat-1.yaml")
AUTHOR = {"model": "claude-sonnet-5-5", "family": "claude", "line": "claude-sonnet"}


class CheckFailure(AssertionError):
    """A recomputation disagrees with the item."""


def need(condition: bool, message: str) -> None:
    if not condition:
        raise CheckFailure(message)


def load(item: str) -> dict[str, Any]:
    return yaml.safe_load((ITEMS / f"{item}.yaml").read_text(encoding="utf-8"))


def spec_of(item: dict[str, Any]) -> dict[str, Any]:
    return yaml.safe_load((ITEMS / item["figure"]["spec"]).read_text(encoding="utf-8"))


Binding = tuple[str, str, str]


def bound(kind: str, text: str, at: str = "") -> Binding:
    return (kind, at, text)


def inputs(item: dict[str, Any], *names: str, task: str, bindings: list[Binding]) -> list[Fraction]:
    """The params `names` of the item, after the validator's own check of the params against the
    stem and the figure, and after requiring the task and bindings this check reads."""
    problems = bc_items.param_problems(item, ITEMS, sat_figures.figure_input_map)
    need(not problems, "; ".join(f"{p.where}: {p.measured}" for p in problems))
    need(item["task"] == task, f"the task is {item['task']!r}, not {task!r}")
    have = sorted((b["in"], b.get("at", ""), b["text"]) for b in item["bindings"])
    need(have == sorted(bindings), f"the bindings differ from the ones this check reads: {have}")
    values = bc_items.param_values(item)
    missing = [n for n in names if n not in values]
    need(not missing, f"{item['id']} has no param {', '.join(missing)}")
    return [values[n] for n in names]


def record(
    kind: str, reference: str, methods: list[str], key: list[Fraction] | None = None
) -> dict[str, Any]:
    """A ledger `machine` record; a passing check never writes `fail`."""
    return {
        "kind": kind,
        "methods": methods,
        "reference": reference,
        "accepted_forms": [] if key is None else sorted({f for k in key for f in lib.forms_of(k)}),
        "distractors": "reproduced",
        "result": "pass",
    }


def numeric_options(item: dict[str, Any]) -> dict[str, Fraction]:
    texts = {k: bc_items.plain_option(v) for k, v in item["options"].items()}
    need(
        all(re.fullmatch(r"-?\d+(\.\d+)?", t) for t in texts.values()),
        f"the options are not plain numbers: {texts}",
    )
    need(len({len(t.partition(".")[2]) for t in texts.values()}) == 1, f"decimals differ: {texts}")
    return {k: Fraction(t) for k, t in texts.items()}


def keyed(item: dict[str, Any], matching: list[str]) -> None:
    need(
        matching == [item["key"]], f"the keyed option is {matching}, the record says {item['key']}"
    )


def named_wrong(item: dict[str, Any]) -> dict[str, str]:
    """The named wrong value or option of each distractor: {error slug: value text or letter}."""
    return {d["error"]: d.get("value", d.get("option")) for d in item["distractors"]}


def entry_checks(item: dict[str, Any], values: list[Fraction]) -> list[Fraction]:
    """An spr item: the key is exactly the values given, two derivations of its accepted forms
    agree, the key's own spelling is accepted and every named wrong value is refused."""
    key = [lib.parse(text) for text in item["key"]]
    need(all(v is not None for v in key), f"a key is not an exact entry: {item['key']}")
    need(
        key == values,
        f"the keys {[str(k) for k in key]} are not the computed {[str(v) for v in values]}",
    )
    for k in key:
        need(
            lib.accepted_spellings(k) == lib.accepted_spellings(k, lib.values_by_places),
            f"the two derivations of the forms of {k} disagree",
        )
        need(
            all(lib.accepts(text, k, lib.values_by_digit_cut(k)) for text in item["key"]),
            f"{item['key']} is not accepted",
        )
    for error, text in named_wrong(item).items():
        wrong = lib.parse(text)
        need(wrong is not None, f"{error}: {text} is not an entry")
        need(
            all(not lib.accepts(text, k, lib.values_by_digit_cut(k)) for k in key),
            f"{error}: {text} would be accepted",
        )
    return key


# -- q02: a quadratic from its graph ---------------------------------------------------------------

Q02_TASK = r"Which of the following is an equation of \(f\)?"
Q02_BINDINGS = [
    bound("figure", "(x-<<h>>)^<<power>>-<<k>>", "curves.f.expr"),
    bound("figure", "y = f(x)", "curves.f.label"),
]
OPTION_FORM = re.compile(r"\\\(f\(x\) = (-?)\(x ([+-]) (\d+)\)\^2 ([+-]) (\d+)\\\)")


def poly_from_option(text: str) -> tuple[Fraction, Fraction, Fraction]:
    """a x^2 + b x + c of an option written `±(x ± h)^2 ± k`, expanded by hand."""
    match = OPTION_FORM.fullmatch(text)
    need(match is not None, f"the option {text!r} is not of the form this check reads")
    sign, hs, h, ks, k = match.groups()
    a = Fraction(-1 if sign else 1)
    shift = Fraction(int(h)) * (1 if hs == "+" else -1)  # (x + shift)
    rise = Fraction(int(k)) * (1 if ks == "+" else -1)
    return a, 2 * a * shift, a * shift * shift + rise


def lagrange(points: list[tuple[int, int]]) -> tuple[Fraction, Fraction, Fraction]:
    """The quadratic through three points, exactly (Newton divided differences)."""
    (x0, y0), (x1, y1), (x2, y2) = points
    d1 = Fraction(y1 - y0, x1 - x0)
    d2 = Fraction(y2 - y1, x2 - x1)
    a = (d2 - d1) / (x2 - x0)
    b = d1 - a * (x0 + x1)
    c = y0 - a * x0 * x0 - b * x0
    return a, b, c


def check_q02() -> dict[str, Any]:
    item = load("sat-1-m1-q02")
    h, power, k = inputs(item, "h", "power", "k", task=Q02_TASK, bindings=Q02_BINDINGS)
    spec = spec_of(item)
    need(
        spec["curves"][0]["expr"] == f"(x-{h})^{power}-{k}",
        "the figure's curve is not the one the params give",
    )
    need(power == 2, "this check reads a quadratic")
    svg = (ITEMS / item["figure"]["svg"]).read_text(encoding="utf-8")
    need(sat_figures.check_svg(spec, svg) == [], "the drawn SVG disagrees with its spec")
    marked = [(int(p["x"]), int(p["y"])) for p in spec["points"]]
    # Method 1: the exact quadratic through three marked points, the other two on it, against the
    # expansion of each option.
    fit = lagrange(marked[:3])
    need(
        all(fit[0] * x * x + fit[1] * x + fit[2] == y for x, y in marked),
        "the marked points are not on one quadratic",
    )
    by_fit = [letter for letter, text in item["options"].items() if poly_from_option(text) == fit]
    keyed(item, by_fit)
    # Method 2: each option and the curve of the figure evaluated at every marked point by the
    # calculator's parser.
    curve = bc_calc_expr.compile_expr(spec["curves"][0]["expr"])
    need(all(curve(x) == y for x, y in marked), "the figure's curve misses a marked point")
    by_eval = []
    for letter, text in item["options"].items():
        body = text.removeprefix(r"\(f(x) = ").removesuffix(r"\)")
        function = bc_calc_expr.compile_expr(body)
        if all(function(x) == y for x, y in marked):
            by_eval.append(letter)
    keyed(item, by_eval)
    # The distractors are the key with one sign changed: horizontal shift, vertical shift, opening.
    wrong = named_wrong(item)
    a, b, c = fit
    key = poly_from_option(item["options"][item["key"]])
    built = {
        "horizontal-shift-sign": (
            a,
            -b,
            c,
        ),  # x + 1 for x - 1: the same vertex height, mirrored in x
        "vertical-shift-sign": (a, b, c + 8),  # the constant 4 for -4
        "opening-direction": (-a, -b, -c - 2 * k),  # -(x - h)^2 - k: the leading sign
    }
    for error, expected in built.items():
        letter = wrong[error]
        need(
            poly_from_option(item["options"][letter]) == expected,
            f"{error}: option {letter} is not the {error} of the key",
        )
    need(key == fit, "the key is not the fit")
    return record(
        "structural",
        f"vertex ({int(h)}, -{int(k)}), opens upward",
        ["exact fit through the marked points", "options evaluated at the marked points"],
    )


# -- q06: the width of a rectangle -----------------------------------------------------------------

Q06_TASK = "What is the width, in inches, of the panel?"
Q06_BINDINGS = [
    bound("stem", "is <<extra>> inches more than its width"),
    bound("stem", "the area of the panel is <<area>> square inches"),
]


def check_q06() -> dict[str, Any]:
    item = load("sat-1-m1-q06")
    extra, area = inputs(item, "extra", "area", task=Q06_TASK, bindings=Q06_BINDINGS)
    # Method 1: scan every whole width up to the area.
    scan = [Fraction(w) for w in range(1, int(area) + 1) if w * (w + extra) == area]
    need(len(scan) == 1, f"the scan finds {scan}")
    # Method 2: the quadratic formula with an exact square root of the discriminant.
    discriminant = extra * extra + 4 * area
    root = _exact_sqrt(discriminant)
    positive = (-extra + root) / 2
    negative = (-extra - root) / 2
    need(scan == [positive], f"the scan {scan} and the formula {positive} disagree")
    key = entry_checks(item, [positive])
    wrong = named_wrong(item)
    need(
        lib.parse(wrong["reports-length"]) == positive + extra,
        "reports-length is not the width plus the extra",
    )
    need(
        lib.parse(wrong["keeps-negative-root"]) == negative,
        "keeps-negative-root is not the other root",
    )
    need(
        lib.parse(wrong["subtracts-offset-from-area"]) == area - extra,
        "subtracts-offset-from-area is not the area less the extra",
    )
    return record(
        "exact",
        f"w({int(extra)} more than w) = {int(area)}, w = {key[0]}",
        ["scan of whole widths", "quadratic formula, exact root"],
        key,
    )


def _exact_sqrt(value: Fraction) -> Fraction:
    """The square root of a perfect square, or a CheckFailure."""
    n = int(value)
    need(n == value and n >= 0, f"{value} is not a whole number")
    root = 0
    while root * root < n:
        root += 1
    need(root * root == n, f"{value} is not a perfect square: the key would be irrational")
    return Fraction(root)


# -- q09: undo two percent changes -----------------------------------------------------------------

Q09_TASK = "What was the price of the camera, in dollars, before the increase?"
Q09_BINDINGS = [
    bound("stem", "raises the price of a mirrorless camera by <<raise>>%"),
    bound("stem", "lowers the new price by <<cut>>%"),
    bound("stem", "the sale price is <<sale>> dollars"),
    bound("path", "<<sale>>/0.75/1.2"),
]


def check_q09() -> dict[str, Any]:
    item = load("sat-1-m1-q09")
    raised, cut, sale = inputs(item, "raise", "cut", "sale", task=Q09_TASK, bindings=Q09_BINDINGS)
    up = 1 + raised / 100
    down = 1 - cut / 100
    # Method 1: divide the sale price by each factor in turn, last change first.
    by_division = sale / down / up
    # Method 2: apply both changes to the answer and see the sale price come back, and be the only
    # price on the half-dollar grid that does.
    need(by_division * up * down == sale, "the price does not return the sale price")
    grid = [Fraction(n, 2) for n in range(1, 2001) if Fraction(n, 2) * up * down == sale]
    need(grid == [by_division], f"the grid finds {grid}")
    key = entry_checks(item, [by_division])
    wrong = named_wrong(item)
    undone_cut = sale / down
    need(
        lib.parse(wrong["undoes-only-the-sale-cut"]) == undone_cut,
        "undoes-only-the-sale-cut is not the sale price over 0.75",
    )
    need(
        lib.parse(wrong["undoes-increase-by-taking-off-percent"])
        == undone_cut * (1 - raised / 100),
        "undoes-increase-by-taking-off-percent is not 0.8 of that",
    )
    need(
        lib.parse(wrong["divides-by-decrease-factor"]) == undone_cut / (1 - raised / 100),
        "divides-by-decrease-factor is not that over 0.8",
    )
    # The calculator path: the expression the item gives, evaluated by the calculator's parser.
    step = item["calculator_path"][0]
    need(step["op"] == "evaluate", "the calculator step is not an evaluation")
    result = bc_calc_expr.compile_expr(step["expr"])(0.0)
    need(
        abs(result - float(by_division)) < 1e-9 and Fraction(str(step["reads"])) == by_division,
        "the calculator path does not read the key",
    )
    return record(
        "exact",
        f"{float(sale):g} / 0.75 / 1.2 = {float(key[0]):g}",
        ["division by each factor, last change first", "forward check on the half-dollar grid"],
        key,
    )


# -- q14: mean and median from a bar graph ---------------------------------------------------------

Q14_TASK = (
    "What is the positive difference between the mean and the median number of books read "
    "by these students?"
)
Q14_BINDINGS = [
    bound("stem", "each of <<students>> students read in a school reading challenge"),
    bound("figure", "Number of students by books read", "title"),
    bound("figure", "Books read", "x_label"),
    bound("figure", "Number of students", "y_label"),
    bound("figure", "<<cat0>>, <<cat1>>, <<cat2>>, <<cat3>>, <<cat4>>, <<cat5>>", "categories"),
    bound("figure", "Students", "series.students.label"),
    bound(
        "figure",
        "<<count0>>, <<count1>>, <<count2>>, <<count3>>, <<count4>>, <<count5>>",
        "series.students.values",
    ),
    bound(
        "path",
        "(<<cat0>>*<<count0>>+<<cat1>>*<<count1>>+<<cat2>>*<<count2>>+<<cat3>>*<<count3>>+<<cat4>>*<<count4>>+<<cat5>>*<<count5>>)/<<students>>",
    ),
]


def check_q14() -> dict[str, Any]:
    item = load("sat-1-m1-q14")
    names = ["students", *[f"cat{i}" for i in range(6)], *[f"count{i}" for i in range(6)]]
    values = inputs(item, *names, task=Q14_TASK, bindings=Q14_BINDINGS)
    students, cats, counts = values[0], values[1:7], values[7:13]
    spec = spec_of(item)
    svg = (ITEMS / item["figure"]["svg"]).read_text(encoding="utf-8")
    need(sat_figures.check_svg(spec, svg) == [], "the drawn SVG disagrees with its spec")
    need(
        [Fraction(c) for c in spec["categories"]] == cats,
        "the figure's categories are not the params",
    )
    need(
        [Fraction(v) for v in spec["series"][0]["values"]] == counts,
        "the figure's bars are not the params",
    )
    need(sum(counts) == students, "the bars do not add to the number of students")
    # Method 1: list every student's value, sort, take the mean and the middle pair.
    everyone = sorted(
        cat for cat, count in zip(cats, counts, strict=True) for _ in range(int(count))
    )
    mean_listed = sum(everyone) / len(everyone)
    median_listed = (everyone[len(everyone) // 2 - 1] + everyone[len(everyone) // 2]) / 2
    # Method 2: weighted sum for the mean; cumulative counts for the two middle positions.
    mean_weighted = sum(cat * count for cat, count in zip(cats, counts, strict=True)) / students

    def at_position(position: int) -> Fraction:
        running = Fraction(0)
        for cat, count in zip(cats, counts, strict=True):
            running += count
            if running >= position:
                return cat
        raise CheckFailure("position beyond the data")

    median_cumulative = (at_position(int(students) // 2) + at_position(int(students) // 2 + 1)) / 2
    need(
        mean_listed == mean_weighted and median_listed == median_cumulative,
        "the two methods disagree",
    )
    difference = abs(mean_weighted - median_cumulative)
    options = numeric_options(item)
    keyed(item, [letter for letter, value in options.items() if value == difference])
    wrong = named_wrong(item)
    median_values = {at_position(int(students) // 2), at_position(int(students) // 2 + 1)}
    need(
        options[wrong["median-from-11th-value"]]
        == abs(mean_weighted - at_position(int(students) // 2 + 1)),
        "median-from-11th-value does not use the 11th value",
    )
    need(
        options[wrong["median-from-10th-value"]]
        == abs(mean_weighted - at_position(int(students) // 2)),
        "median-from-10th-value does not use the 10th value",
    )
    need(
        len(median_values) == 2,
        "the 10th and 11th values must differ for these two errors to be distinct",
    )
    need(
        options[wrong["tallest-bar-as-median"]] == max(counts) - mean_weighted,
        "tallest-bar-as-median does not use the tallest bar",
    )
    step = item["calculator_path"][0]
    result = bc_calc_expr.compile_expr(step["expr"])(0.0)
    need(
        abs(result - float(mean_weighted)) < 1e-9 and Fraction(str(step["reads"])) == mean_weighted,
        "the calculator path does not read the mean",
    )
    return record(
        "exact",
        f"mean {float(mean_weighted):g}, median {float(median_cumulative):g}, difference "
        f"{float(difference):g}",
        ["sorted list of 20 values", "weighted sum and cumulative counts"],
    )


# -- q16: a composite of linear functions ----------------------------------------------------------

Q16_TASK = r"What is the value of \(g(4)\)?"
Q16_BINDINGS = [
    bound("stem", r"\(f(x) = <<f_slope>>x - <<f_const>>\)"),
    bound("stem", r"\(g(f(x)) = <<h_slope>>x + <<h_const>>\)"),
    bound("stem", r"\(g(<<input>>)\)"),
]


def check_q16() -> dict[str, Any]:
    item = load("sat-1-m1-q16")
    f_slope, f_const, h_slope, h_const, target = inputs(
        item,
        "f_slope",
        "f_const",
        "h_slope",
        "h_const",
        "input",
        task=Q16_TASK,
        bindings=Q16_BINDINGS,
    )
    # Method 1: find the input x that f sends to the target, then evaluate the composite there.
    x = (target + f_const) / f_slope
    by_inverse = h_slope * x + h_const
    # Method 2: write g(u) = a u + b from g(f(x)) = h_slope x + h_const, then evaluate g(target).
    a = h_slope / f_slope
    b = h_const + a * f_const
    by_formula = a * target + b
    need(by_inverse == by_formula, f"{by_inverse} and {by_formula} disagree")
    # g is linear, so g(f(x)) = a(f_slope x - f_const) + b must equal the composite for every x.
    need(
        all(a * (f_slope * t - f_const) + b == h_slope * t + h_const for t in range(-5, 6)),
        "g is not consistent with the composite",
    )
    options = numeric_options(item)
    keyed(item, [letter for letter, value in options.items() if value == by_inverse])
    wrong = named_wrong(item)
    sign_slip = (target - f_const) / f_slope  # 3x = -1 for 3x - 5 = 4 read as 3x = 4 - 5
    need(
        options[wrong["sign-slip-solving-inner"]] == h_slope * sign_slip + h_const,
        "sign-slip-solving-inner is not the slipped inverse",
    )
    need(
        options[wrong["evaluates-f-not-g"]] == f_slope * target - f_const,
        "evaluates-f-not-g is not f at the input",
    )
    need(
        options[wrong["plugs-into-composite"]] == h_slope * target + h_const,
        "plugs-into-composite is not the composite at the input",
    )
    return record(
        "exact",
        f"f(x) = {int(target)} at x = {x}, g({int(target)}) = {by_inverse}",
        ["invert f then evaluate the composite", "write g(u) = au + b and evaluate"],
    )


CHECKS = {
    "sat-1-m1-q02": check_q02,
    "sat-1-m1-q06": check_q06,
    "sat-1-m1-q09": check_q09,
    "sat-1-m1-q14": check_q14,
    "sat-1-m1-q16": check_q16,
}


def records() -> dict[str, dict[str, Any]]:
    """Run every check; the result is the `machine` record of each Math pilot item."""
    return {item: check() for item, check in CHECKS.items()}


def ledger() -> dict[str, Any]:
    """The author-side ledger of the pilot, recomputed: derived fields from the records, the machine
    record of each Math item from the checks above, no solves (sealed solves belong to #370) and no
    editorial events of its own: those, the findings and the solves of an unchanged item are kept
    from the committed file (`sat_drafts.refresh_ledger`), so a refresh never erases them."""
    record = load_yaml(BLUEPRINT)
    items, problems = sat_items.load_form_items(ITEMS.parent, "sat-1")
    need(not problems, f"the records do not load: {problems}")
    duplicates = sat_drafts.duplicate_pairs(ITEMS.parent, sat_items.REGISTRY_PATH)
    rows = sat_drafts.ledger_rows(record, items, ITEMS, records(), AUTHOR, duplicates)
    old = load_yaml(LEDGER) if LEDGER.is_file() else None
    return sat_drafts.refresh_ledger(record, rows, old)


def main(argv: list[str]) -> int:
    try:
        found = records()
        text = yaml.safe_dump(ledger() if "--ledger" in argv else found, sort_keys=False, width=100)
    except CheckFailure as error:
        print(f"machine check failed: {error}", file=sys.stderr)
        return 1
    if "--write" in argv:
        LEDGER.parent.mkdir(parents=True, exist_ok=True)
        LEDGER.write_text(text, encoding="utf-8", newline="\n")
        print(f"wrote {LEDGER}")
    else:
        print(text, end="")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
