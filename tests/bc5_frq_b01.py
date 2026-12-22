"""Author checks for BC-5 FRQ B01 from the rendered, bound prompts."""

from __future__ import annotations

from collections.abc import Callable
from copy import deepcopy
from fractions import Fraction
from pathlib import Path
from typing import Any

import pytest
from apcy import bc_frq, bc_items
from apcy.yamlio import load_yaml
from bc_machine_bc1 import record
from bc_machine_forms import CheckFailure, _form_items, bound, load, need
from bc_machine_frq import PartConstants, exact_part, part_of, values_of
from bc_mutations import mutants

ID = "bc-5-frq-b-q01"
BASE = _form_items(ID)
BLUEPRINT = Path("blueprints/calculus-bc/bc-5.yaml")
SHARED = [bound("stem", "This question has <<points>> points.")]
ASKS = {
    "a": r"Find the value of \(k\) that makes \(f\) continuous at \(x=<<a_join>>\), "
    r"and state the corresponding value of \(f(<<a_join>>)\).",
    "b": r"Determine whether \(g\) is differentiable at \(x=<<b_join>>\).",
    "c": r"For \(h(x)=<<c_quad>>x^<<c_power>>-<<c_linear>>x\) on "
    r"\([<<c_lower>>,<<c_upper>>]\), show the setup for finding the average value of \(h\), "
    r"and state the exact average value.",
    "d": r"For \(<<d_cube>>x^<<d_power>>+<<d_constant>>\) on "
    r"\([<<d_lower>>,<<d_upper>>]\), identify an antiderivative and evaluate "
    r"the signed endpoint difference exactly.",
}
DEFINITIONS = {
    "a": r"For a real constant \(k\), define \(f\) on the real numbers by "
    r"\(f(x)=x^<<a_power>>+<<a_offset>>\) when \(x<<<a_join>>\) "
    r"and \(f(x)=kx-<<a_subtract>>\) when \(x\geq <<a_join>>\).",
    "b": r"Define \(g\) on the real numbers by \(g(x)=x^<<b_power>>\) when "
    r"\(x\leq <<b_join>>\) and \(g(x)=<<b_slope>>x-<<b_subtract>>\) when "
    r"\(x><<b_join>>\).",
}
B_JUSTIFY = " Justify your conclusion using continuity and the one-sided derivatives."
DEPENDENCIES = {"b3": "b2", "c2": "c1", "d2": "d1"}


def _inputs(item: dict[str, Any]) -> dict[str, Fraction]:
    parts: PartConstants = {}
    for part in item["parts"]:
        letter = part["part"]
        template = ASKS[letter]
        params = bc_frq.visible_params(item, part)
        task = bc_items.render_binding(template, params)
        templates = [template]
        if letter in DEFINITIONS:
            templates.insert(0, DEFINITIONS[letter])
        parts[letter] = (
            task + (B_JUSTIFY if letter == "b" else ""),
            [bound("stem", text) for text in templates],
        )
        expected = [bc_items.render_binding(text, params) for text in templates]
        if letter == "b":
            expected[-1] += B_JUSTIFY
        need(
            part["stem"] == [{"type": "paragraph", "text": line} for line in expected],
            f"{letter}: the rendered prompt differs from the bound prompt",
        )
    return values_of(item, SHARED, parts, base=BASE)


def _math(text: str) -> tuple[str, ...]:
    return tuple(match[0][2:-2] for match in bc_items.FORMULA_SPAN.finditer(text))


def _work(part: dict[str, Any], formulas: tuple[str, ...], phrases: tuple[str, ...]) -> None:
    text = " ".join(block["text"] for block in part["solution"])
    need(
        _math(text) == formulas and all(phrase in text for phrase in phrases),
        f"{part['part']}: the worked solution lost its computations or justification",
    )


def _examples(
    part: dict[str, Any],
    examples: dict[str, tuple[tuple[str, ...], tuple[str, ...]]],
) -> None:
    for criterion in part["rubric"]:
        ident = criterion["id"]
        earlier = DEPENDENCIES.get(ident)
        dep = {"rule": "follows", "point": earlier} if earlier else None
        need(criterion.get("depends") == dep, f"{ident}: the follow-through rule changed")
        for outcome, expected in zip(("earning", "not_earning"), examples[ident], strict=True):
            text = criterion["examples"][outcome]["response"]
            need(_math(text) == expected, f"{ident}: {outcome} example changed mathematically")


def _trace_from_samples(samples: tuple[Fraction, Fraction, Fraction]) -> Fraction:
    # The third forward difference vanishes for a quadratic, including any linear branch.
    first, second, third = samples
    return 3 * first - 3 * second + third


def _continuity(part: dict[str, Any], v: dict[str, Fraction]) -> dict[str, Any]:
    a, power, offset, subtract = (v[k] for k in ("a_join", "a_power", "a_offset", "a_subtract"))
    need(power == 2 and a != 0, "a: the join must determine a unique k for the quadratic model")

    # Direct branch limits, using continuity of each polynomial extension.
    common = a**2 + offset
    k = (common + subtract) / a

    # Across the join, the right-minus-left gap is quadratic in the positive offset.
    # Recover its constant term by exact extrapolation, then find its zero in k
    # from the intercept and slope of that affine dependence.
    def jump(slope: Fraction) -> Fraction:
        return _trace_from_samples(
            tuple(slope * (a + step) - subtract - ((a - step) ** 2 + offset) for step in (1, 2, 3))
        )

    gap_at_zero = jump(Fraction(0))
    gap_at_one = jump(Fraction(1))
    need(gap_at_one != gap_at_zero, "a: the extrapolated jump has a unique zero")
    second_k = -gap_at_zero / (gap_at_one - gap_at_zero)
    second_value = _trace_from_samples(
        tuple(second_k * (a + step) - subtract for step in (1, 2, 3))
    )
    need(
        (k, common) == (second_k, second_value), "a: branch limits and jump extrapolation disagree"
    )

    line = f"{a}k-{subtract}"
    left = f"{a}^{power}+{offset}={common}"
    match = f"{line}={common}"
    parameter, value = f"k={k}", f"f({a})={common}"
    limit_left = rf"\lim_{{x\to {a}^{{-}}}}f(x)={left}"
    limit_right = rf"\lim_{{x\to {a}^{{+}}}}f(x)={line}"
    need(
        part["answer"] == {"text": rf"\({parameter}\) and \({value}\).", "value": str(common)},
        "a: the reference must give both the parameter and the common value",
    )
    _work(
        part,
        (limit_left, limit_right, f"f({a})={line}", match, parameter, f"f({a})", str(common)),
        ("polynomial", "linear branch", "both one-sided limits"),
    )
    wrong_k = (a + subtract) / a
    need(a != common and wrong_k != k, "a1: confusing the join with the left limit must change k")
    _examples(
        part,
        {
            "a1": ((f"{line}={left}", parameter), (f"{line}={a}", f"k={wrong_k}")),
            "a2": ((f"f({a})", left, value), (parameter, value, "f")),
        },
    )
    return exact_part(
        f"k = {k}; f({a}) = {common}", ["branch-limits", "quadratic-jump-extrapolation"]
    )


def _differentiability(part: dict[str, Any], v: dict[str, Fraction]) -> None:
    b, power, slope, subtract = (v[k] for k in ("b_join", "b_power", "b_slope", "b_subtract"))
    need(power == 2, "b: the left branch must be quadratic")
    value = b**2
    right_value = slope * b - subtract
    need(value == right_value, "b: both polynomial limits must equal the value at the join")
    # The anchored quotients extend as x+b and slope. Their limits therefore
    # agree exactly when 2b=slope. The equality of branch values justifies
    # using the right polynomial extension in the quotient anchored at g(b).
    left_derivative = 2 * b
    need(left_derivative == slope, "b: the finite one-sided derivatives must agree")
    left_value = f"{b}^{power}={value}"
    right_limit = f"{slope}({b})-{subtract}={right_value}"
    at = f"g({b})={value}"
    left_quotient = rf"\frac{{x^{power}-{value}}}{{x-{b}}}=x+{b}"
    right_quotient = rf"\frac{{{slope}x-{subtract}-{value}}}{{x-{b}}}={slope}"
    need(
        part["answer"]
        == {
            "text": rf"\(g\) is differentiable at \(x={b}\). It is continuous there and "
            rf"both one-sided derivatives equal \({slope}\)."
        },
        "b: the editorial statement must report continuity and both derivative limits",
    )
    _work(
        part,
        (
            at,
            left_value,
            right_limit,
            "g",
            str(b),
            f"x<{b}",
            left_quotient,
            str(left_derivative),
            f"x>{b}",
            right_quotient,
            str(slope),
            "g",
            str(b),
        ),
        ("continuous at", "difference quotient", "derivatives agree", "is differentiable"),
    )
    _examples(
        part,
        {
            "b1": ((at, left_value, right_limit, "g"), (at, "g")),
            "b2": ((rf"{left_quotient}\to {left_derivative}", right_quotient), (str(slope), "g")),
            "b3": ((str(slope), "g", str(b)), ("g", str(b))),
        },
    )


def _simpson(polynomial: Callable[[Fraction], Fraction], low: Fraction, high: Fraction) -> Fraction:
    # On [0,1] the weights 1,4,1 over 6 give the exact moments of 1, t, t², t³.
    # Affine rescaling therefore integrates every polynomial here exactly.
    return (
        (high - low) * (polynomial(low) + 4 * polynomial((low + high) / 2) + polynomial(high)) / 6
    )


def _average(part: dict[str, Any], v: dict[str, Fraction]) -> dict[str, Any]:
    quad, power, linear, low, high = (
        v[k] for k in ("c_quad", "c_power", "c_linear", "c_lower", "c_upper")
    )
    need(power == 2 and low < high, "c: a quadratic must be given on a positive-length interval")
    width = high - low
    p, q = quad / 3, linear / 2
    # FTC endpoint evaluation against exact polynomial quadrature of h itself.
    upper_terms, lower_terms = (p * high**3, q * high**2), (p * low**3, q * low**2)
    upper, lower = (first - second for first, second in (upper_terms, lower_terms))
    area = upper - lower
    average = area / width
    sampled_area = _simpson(lambda x: quad * x**2 - linear * x, low, high)
    need(average == sampled_area / width, "c: FTC and Simpson quadrature disagree")
    need(
        part["answer"]
        == {"text": rf"The exact average value of \(h\) is \({average}\).", "value": str(average)},
        "c: the reference must give the exact average",
    )
    need(p == q == 1, "c: the worked antiderivative is the monic cubic minus the monic quadratic")
    c1, c2 = part["rubric"]
    need(
        "Shows the setup" in c1["earns"]
        and "divided by its length" in c1["earns"]
        and "Omits the normalization" in c1["not_earned"],
        "c1: earning and not-earned clauses must distinguish the correct setup",
    )
    need(
        "exactly to \\(32\\)" in c2["earns"]
        and "incorrect nonzero divisor" in c2["earns"]
        and "incorrect exact average" in c2["not_earned"],
        "c2: earning and not-earned clauses must distinguish the exact evaluation",
    )
    integral = rf"\int_{low}^{high}({quad}x^{power}-{linear}x)\,dx"
    normalization = rf"\frac{{1}}{{{width}}}"
    delta = f"[({upper_terms[0]}-{upper_terms[1]})-({lower_terms[0]}-{lower_terms[1]})]"
    _work(
        part,
        (
            f"[{low},{high}]",
            normalization + integral,
            "x^3-x^2",
            f"{normalization}{delta}=\\frac{{100-4}}{{3}}={average}",
        ),
        ("polynomial is continuous", "average value", "antiderivative"),
    )

    # Follow-through for a student who divides by the square of the length.
    wrong_divisor = width**2
    need(wrong_divisor != width and area != 0, "c2: the examples must distinguish both evaluations")
    wrong_norm = rf"\frac{{1}}{{{wrong_divisor}}}"
    endpoint_slip = (upper_terms[0] - upper_terms[1] - lower_terms[0]) / width
    _examples(
        part,
        {
            "c1": ((normalization + integral,), (integral,)),
            "c2": (
                (
                    f"{wrong_norm}{integral}={wrong_norm}{delta}="
                    rf"\frac{{{(area / wrong_divisor).numerator}}}"
                    rf"{{{(area / wrong_divisor).denominator}}}",
                ),
                (
                    f"{normalization}[({upper_terms[0]}-{upper_terms[1]})-"
                    f"{lower_terms[0]}]="
                    rf"\frac{{{endpoint_slip.numerator}}}{{{endpoint_slip.denominator}}}",
                ),
            ),
        },
    )
    return exact_part(str(average), ["ftc-and-interval-normalization", "exact-simpson-average"])


def _definite_integral(part: dict[str, Any], v: dict[str, Fraction]) -> dict[str, Any]:
    cube, power, constant, low, high = (
        v[k] for k in ("d_cube", "d_power", "d_constant", "d_lower", "d_upper")
    )
    need(power == 3 and low < high, "d: a cubic must be given with ordered finite bounds")
    need((cube, constant, low, high) == (4, 2, -2, 1), "d: frozen signed-evaluation slot changed")
    leading = cube / (power + 1)
    upper_terms, lower_terms = (
        (leading * high**4, constant * high),
        (leading * low**4, constant * low),
    )
    upper, lower = (sum(terms) for terms in (upper_terms, lower_terms))
    integral = upper - lower
    sampled = _simpson(lambda x: cube * x**3 + constant, low, high)
    need(integral == sampled, "d: FTC and Simpson quadrature disagree")
    need(leading == 1 and low < 0 < high, "d: check the monic antiderivative across zero")

    antiderivative = f"F(x)=x^4+{constant}x"
    delta = f"F({high})-F({low})"
    endpoint_work = f"({upper_terms[0]}+{upper_terms[1]})-({lower_terms[0]}-{-lower_terms[1]})"
    need(
        part["answer"]
        == {
            "text": rf"An antiderivative is \({antiderivative}\). "
            rf"The signed endpoint difference is \({delta}={upper}-{lower}={integral}\).",
            "value": str(integral),
        },
        "d: the reference must use upper minus lower and give the exact integral",
    )
    _work(
        part,
        (f"[{low},{high}]", antiderivative, f"{delta}={endpoint_work}={upper}-{lower}={integral}"),
        ("integrand is continuous", "Fundamental Theorem of Calculus"),
    )

    # Omitting division by the new exponent is the d1 error. Its endpoint
    # difference is valid follow-through for d2 and differs from the real integral.
    wrong_function = f"F(x)={cube}x^4+{constant}x"
    wrong_upper, wrong_lower = (cube * t**4 + constant * t for t in (high, low))
    need(
        cube * (power + 1) != cube and wrong_upper - wrong_lower != integral,
        "d1/d2: the erroneous antiderivative and its definite difference must be distinct",
    )
    _examples(
        part,
        {
            "d1": ((antiderivative,), (wrong_function,)),
            "d2": (
                (
                    wrong_function,
                    f"{delta}={wrong_upper}-{wrong_lower}={wrong_upper - wrong_lower}",
                ),
                (f"F({low})-F({high})={lower}-{upper}={-integral}",),
            ),
        },
    )
    return exact_part(str(integral), ["ftc-endpoint-difference", "exact-simpson-integral"])


def check(item: dict[str, Any]) -> dict[str, dict[str, Any]]:
    need(item["id"] == ID, "the ID does not match the item")
    plan = next(slot for slot in load_yaml(BLUEPRINT)["frq"] if slot["id"] == ID)
    problems = bc_frq.check_frq(item, plan, BASE)
    need(not problems, "; ".join(f"{p.where}: {p.measured}" for p in problems))
    values = _inputs(item)
    rubric_points = sum(len(part["rubric"]) for part in item["parts"])
    need(values["points"] == rubric_points == 9, "the shared prompt must state the rubric total")
    need(sum(part["slot"]["seconds"] for part in item["parts"]) == 810, "the time budget changed")

    a = _continuity(part_of(item, "a"), values)
    _differentiability(part_of(item, "b"), values)
    c = _average(part_of(item, "c"), values)
    d = _definite_integral(part_of(item, "d"), values)
    return {f"{ID}/a": a, f"{ID}/b": record("none"), f"{ID}/c": c, f"{ID}/d": d}


def records() -> dict[str, dict[str, Any]]:
    return check(load(ID))


def test_current_item_recomputes() -> None:
    found = records()
    assert [found[f"{ID}/{letter}"]["kind"] for letter in ASKS] == [
        "exact",
        "none",
        "exact",
        "exact",
    ]
    assert found[f"{ID}/b"]["result"] == "n/a"
    assert all(
        len(set(entry["methods"])) == 2 for entry in found.values() if entry["kind"] == "exact"
    )


@pytest.mark.parametrize("letter", [None, *ASKS])
def test_prompt_mutations_fail(letter: str | None) -> None:
    item = load(ID)
    target = item if letter is None else part_of(item, letter)
    scope = bc_frq.shared_scope(item) if letter is None else bc_frq.part_scope(item, target)
    scope["params"] = {**item["params"], **target["params"]}
    scope.setdefault("task", "\x00")
    count = 0
    for label, changed, _ in mutants(scope, None, options=False):
        subject = deepcopy(item)
        updated = subject if letter is None else part_of(subject, letter)
        updated["stem"] = changed["stem"]
        for params in (subject["params"], updated["params"]):
            params.update({name: changed["params"][name] for name in params})
        try:
            check(subject)
        except CheckFailure:
            count += 1
            continue
        pytest.fail(f"{letter or 'shared stem'}: accepted mutation {label}")
    assert count


def test_coordinated_domain_change_fails() -> None:
    item = load(ID)
    a = part_of(item, "a")
    a["stem"][0]["text"] = a["stem"][0]["text"].replace(r"x\geq", r"x>")
    a["bindings"][0]["text"] = a["bindings"][0]["text"].replace(r"x\geq", r"x>")
    with pytest.raises(CheckFailure, match="rendered prompt"):
        check(item)


@pytest.mark.parametrize(
    ("letter", "path", "before", "after", "diagnostic"),
    [
        ("a", ("answer", "text"), "k=3", "k=4", "a: the reference"),
        ("b", ("answer", "text"), "is differentiable", "is discontinuous", "b: the editorial"),
        ("c", ("answer", "value"), "32", "4", "c: the reference"),
        ("c", ("rubric", 0, "earns"), "divided by its length", "divided by 2", "c1: earning"),
        ("c", ("solution", 1, "text"), "100-4", "100-8", "c: the worked solution"),
        ("d", ("answer", "value"), "-9", "19", "d: the reference"),
        ("b", ("solution", 1, "text"), "x+1", "x-1", "b: the worked solution"),
        ("d", ("solution", 0, "text"), "(1+2)", "(2+1)", "d: the worked solution"),
        ("c", ("rubric", 1, "depends", "rule"), "follows", "requires", "c2: the follow-through"),
        (
            "a",
            ("rubric", 0, "examples", "not_earning", "response"),
            "k=3/2",
            "k=3",
            "a1: not_earning",
        ),
        (
            "d",
            ("rubric", 1, "examples", "earning", "response"),
            "6-60=-54",
            "6-60=-50",
            "d2: earning",
        ),
    ],
)
def test_inconsistent_key_or_scoring_fails(
    letter: str, path: tuple, before: str, after: str, diagnostic: str
) -> None:
    item = load(ID)
    target = part_of(item, letter)
    for address in path[:-1]:
        target = target[address]
    key = path[-1]
    assert before in target[key]
    target[key] = target[key].replace(before, after)
    with pytest.raises(CheckFailure, match=diagnostic):
        check(item)
