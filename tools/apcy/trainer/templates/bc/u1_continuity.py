"""Continuity at a point and on an interval: the templates of ``bc-u1-continuity``.

The solvers work from the printed definition alone. ``t1`` takes the one-sided limits at each joint
numerically and solves the equations continuity demands, which are linear in the constants. ``t2``
compares the two one-sided limits with the value at the point, or, for a set of continuity, asks
at points inside and outside each option whether the formula can be evaluated: the formulas used
are continuous wherever they are defined.
"""

from __future__ import annotations

import re
from fractions import Fraction
from random import Random

import mpmath

from apcy.trainer import distract, mathread, mathwrite
from apcy.trainer.template import (
    Choices,
    Draft,
    Option,
    Printed,
    Reject,
    Template,
    formulas,
    math,
    paragraph,
    plain_text,
)
from apcy.trainer.templates.bc._shared import (
    bracket,
    by_cases,
    cases,
    drawn,
    frac,
    limit_of,
    match,
    nonzero,
    operand,
    read_cases,
    roots,
    tidy,
    typed,
    work,
)

SKILL = "bc-u1-continuity"
AUTHOR = "sonnet-5.6"  # of the templates; a blind solver is another line

SIDES = "match-values"
BOTTOM = "zero-of-bottom"
VALUE = "value-not-compared"
JUMPS = "jumps-can-cancel"

DEFINED_K = r"The function \(f\) is defined below, where \(k\) is a constant."
DEFINED_AB = r"The function \(f\) is defined below, where \(a\) and \(b\) are constants."
ASK_K = r"For what value of \(k\) is \(f\) continuous at \(x = {}\)?"
ASK_AB = r"The function \(f\) is continuous for all real \(x\). What is the value of \({}\)?"
SLOPES = (
    "This matches the slopes. Continuity asks the two pieces to have the same value at the "
    "joint, not the same slope."
)


def _plus(value) -> str:
    """``+ 3`` or ``- 3`` after another term; nothing for 0."""
    if not value:
        return ""
    return f" {'+' if value > 0 else '-'} {mathwrite.number(abs(value))}"


def _ask(intro: str, rows: list, question: str, key, mistakes: list, explanation: list) -> Draft:
    definition = tidy(cases(rows))
    return typed([intro, math(definition, display=True), question], key, mistakes, explanation)


# -- t1 easy ----------------------------------------------------------------


def _join_linear(rng: Random) -> Draft:
    a = rng.choice((-3, -2, 2, 3, 4))
    k, c = nonzero(rng, -6, 6), nonzero(rng, -5, 5)
    b = nonzero(rng, -9, 9)
    d = k * a + b - c * a
    if k == c or not d or abs(d) > 12:
        raise Reject("awkward")
    height = c * a + d
    first, second = f"kx{_plus(b)}", mathwrite.linear(c, d)
    mistakes = [
        (c, SLOPES, SIDES),
        (height, f"This is \\(f({a})\\), the height at the joint. The question asks for \\(k\\)."),
        (Fraction(height + b, a), "The constant moved across the equals sign with its sign kept."),
        (height - b, rf"The last step is missing: divide by the \({a}\) in front of \(k\)."),
    ]
    return _ask(
        DEFINED_K,
        [(first, f"x < {a}"), (second, rf"x \ge {a}")],
        ASK_K.format(a),
        k,
        mistakes,
        work(
            rf"Both pieces must give the same value at \(x = {a}\).",
            rf"k \cdot {operand(a)}{_plus(b)} = {height} \quad \Rightarrow \quad k = {k}",
        ),
    )


def _hole_value(rng: Random) -> Draft:
    a = nonzero(rng, -6, 6)
    p, q = rng.choice((2, 3, 4)), nonzero(rng, -7, 7)
    top = mathwrite.polynomial({2: p, 1: q - p * a, 0: -q * a})
    key = p * a + q
    if not key or not q - p * a:
        raise Reject("too bare")
    bottom = mathwrite.shift("x", a)
    mistakes = [
        (0, r"\(\frac{0}{0}\) is not a value. Cancel the shared factor, then substitute."),
        (p * a - q, "A factor of the top has the wrong sign. Multiply your factors back out."),
        (a + q, rf"The \({p}\) in front of \(x\) was lost when the top was factored."),
        (1, r"Both parts go to 0, but their quotient need not go to 1."),
    ]
    return _ask(
        DEFINED_K,
        [(frac(top, bottom), rf"x \ne {a}"), ("k", f"x = {a}")],
        ASK_K.format(a),
        key,
        mistakes,
        work(
            rf"\(k\) must equal the limit at \({a}\). Factor the top and cancel \({bottom}\).",
            rf"{frac(top, bottom)} = {mathwrite.linear(p, q)} \quad (x \ne {a})",
            rf"k = {mathwrite.linear(p, q).replace('x', bracket(str(a)))} = {key}",
        ),
    )


# -- t1 medium --------------------------------------------------------------


def _join_curve(rng: Random) -> Draft:
    a = rng.choice((-3, -2, 2, 3))
    k, q = nonzero(rng, -4, 4), nonzero(rng, -6, 6)
    log = rng.random() < 0.5
    special = 0 if log else 1
    p = special + q - k * a * a
    if not p or abs(p) > 20:
        raise Reject("awkward")
    if log:
        curve = rf"\ln\left({mathwrite.shift('x', a - 1)}\right){_plus(q)}"
        value = (Fraction(1 + q - p, a * a), r"\(\ln 1\) is 0, not 1.")
    else:
        curve = rf"e^{{{mathwrite.shift('x', a)}}}{_plus(q)}"
        value = (Fraction(q - p, a * a), r"\(e^{0}\) is 1, not 0.")
    right = special + q
    mistakes = [
        value,
        (Fraction(1, 2 * a), SLOPES, SIDES),
        (Fraction(right - p, a), rf"The first piece has \(x^{{2}}\): at {a} that is {a * a}."),
        (right, f"This is \\(f({a})\\), the height at the joint. Solve for \\(k\\)."),
        (Fraction(right + p, a * a), "The constant of the first piece moved across with its sign."),
    ]
    return _ask(
        DEFINED_K,
        [(f"kx^{{2}}{_plus(p)}", rf"x \le {a}"), (curve, f"x > {a}")],
        ASK_K.format(a),
        k,
        mistakes,
        work(
            rf"At \(x = {a}\) the second piece starts at \({right}\), since "
            + (r"\(\ln 1 = 0\)." if log else r"\(e^{0} = 1\)."),
            rf"{a * a}k{_plus(p)} = {right} \quad \Rightarrow \quad k = {k}",
        ),
    )


def _join_sine(rng: Random) -> Draft:
    m, n = rng.randint(1, 8), rng.randint(1, 8)
    if m == n:
        raise Reject("the plain sine limit")
    wave = rng.choice((r"\sin", r"\tan"))
    top = rf"{wave} {mathwrite.term(m, 'x')}"
    quotient = frac(top, mathwrite.term(n, "x"))
    shape = rng.choice(("cos", "line", "square"))
    start = 1 if shape == "cos" else 0
    piece = {"cos": r"\cos x + k", "line": "x + k", "square": "k - x^{2}"}[shape]
    ratio = Fraction(m, n)
    key = ratio - start
    told = mathwrite.number(ratio)
    solved = rf"k = {mathwrite.number(key)}"
    if start:
        solved = rf"1 + k = {told} \quad \Rightarrow \quad {solved}"
    mistakes = [
        (1 - start, rf"\({quotient}\) tends to \({mathwrite.number(ratio)}\), not to 1."),
        (1 / ratio - start, "The two numbers in the quotient are the wrong way round."),
        (-start, r"\(\frac{0}{0}\) is not 0: the quotient has a limit at 0."),
        (m - start, rf"The \({n}\) in the bottom was lost."),
    ]
    if start:
        mistakes.insert(1, (ratio, r"\(\cos 0\) is 1, not 0, so the second piece starts at 1 + k."))
    return _ask(
        DEFINED_K,
        [(quotient, "x < 0"), (piece, r"x \ge 0")],
        ASK_K.format(0),
        key,
        mistakes,
        work(
            rf"From the left the quotient tends to \({mathwrite.number(ratio)}\). The second "
            rf"piece is \({mathwrite.signed_sum([(start, ''), (1, 'k')])}\) at 0.",
            solved,
        ),
    )


# -- t1 hard ----------------------------------------------------------------


def _two_constants(rng: Random) -> Draft:
    low = rng.randint(-2, 2)
    high = low + rng.randint(1, 3)
    a, b = nonzero(rng, -4, 4), nonzero(rng, -6, 6)
    c, e = nonzero(rng, -5, 5), nonzero(rng, -5, 5)
    if low * low == high * high:
        raise Reject("the two joints give one equation")
    left, right = a * low * low + b, a * high * high + b
    d, g = left - c * low, right - e * high
    if not d or not g or abs(d) > 15 or abs(g) > 15:
        raise Reject("awkward")
    wanted = rng.choice("ab")
    key, other = (a, b) if wanted == "a" else (b, a)
    squares = high * high - low * low
    mistakes = [
        (other, f"This is the other constant. The question asks for \\({wanted}\\)."),
    ]
    if wanted == "a":
        mistakes += [
            (
                Fraction(right - left, high - low),
                r"At the joints the middle piece has \(x^{2}\), not \(x\).",
            ),
            (Fraction(left - right, squares), "The two equations were subtracted in two orders."),
            (right - left, rf"The last step is missing: divide by \({squares}\)."),
        ]
    else:
        slope = Fraction(right - left, high - low)
        mistakes += [
            (
                left - slope * low,
                r"At the joints the middle piece has \(x^{2}\), not \(x\).",
            ),
            (
                left,
                rf"This is the height at the first joint, \(a x^{{2}} + b\) at {low}. Finding "
                r"\(b\) takes both joints.",
            ),
            (left + a * low * low, r"The sign of \(a x^{2}\) changes when it moves across."),
        ]
    if low:
        mistakes.append((Fraction(c, 2 * low) if wanted == "a" else b - a, SLOPES, SIDES))
    rows = [
        (mathwrite.linear(c, d), rf"x \le {low}"),
        ("ax^{2} + b", f"{low} < x < {high}"),
        (mathwrite.linear(e, g), rf"x \ge {high}"),
    ]
    return _ask(
        DEFINED_AB,
        rows,
        ASK_AB.format(wanted),
        key,
        mistakes,
        work(
            "Match the values at both joints, then subtract the two equations.",
            rf"{mathwrite.signed_sum([(low * low, 'a'), (1, 'b')])} = {left}, \qquad "
            rf"{mathwrite.signed_sum([(high * high, 'a'), (1, 'b')])} = {right}",
            rf"a = {a}, \qquad b = {b}",
        ),
    )


def _both_pieces(rng: Random) -> Draft:
    a = nonzero(rng, -4, 4)
    n, m = nonzero(rng, -4, 4), nonzero(rng, -7, 7)
    if n == a or m == a or m == 2 * a or n == -a:
        raise Reject("degenerate")
    key = Fraction(a * (m - a), a - n)
    if key.denominator > 8 or abs(key) > 20:
        raise Reject("awkward")
    second = mathwrite.signed_sum([(m, "x"), (n, "k")])
    mistakes = [
        (m - 2 * a, SLOPES, SIDES),
        (m - a, r"The second piece holds \(k\) as well: put the joint into it too."),
        (Fraction(a * (m - a), a + n), r"A sign was lost when the terms in \(k\) were collected."),
        (a * a + key * a, "This is the height at the joint. The question asks for \\(k\\)."),
    ]
    return _ask(
        DEFINED_K,
        [("x^{2} + kx", f"x < {a}"), (second, rf"x \ge {a}")],
        ASK_K.format(a),
        key,
        mistakes,
        work(
            rf"Put \(x = {a}\) into both pieces, then collect the terms in \(k\).",
            rf"{a * a}{_signed_k(a)} = {a * m}{_signed_k(n)}",
            rf"k = {mathwrite.number(key)}",
        ),
    )


def _signed_k(coefficient: int) -> str:
    return f" {'+' if coefficient > 0 else '-'} {mathwrite.term(abs(coefficient), 'k')}"


_EASY = (_join_linear, _hole_value)
_MEDIUM = (_join_curve, _join_sine)
_HARD = (_two_constants, _both_pieces)


def _draw_constants(rng: Random, level: str) -> Draft:
    return drawn({"easy": _EASY, "medium": _MEDIUM, "hard": _HARD}[level], rng, level)


# -- t2: what happens at a point, and where f is continuous -------------------

KINDS = {
    "continuous": "It is continuous there.",
    "removable": "It has a removable discontinuity there.",
    "jump": "It has a jump discontinuity there.",
    "infinite": "It has an infinite discontinuity there.",
}
ASK_KIND = r"Which of these describes \(f\) at \(x = {}\)?"
ASK_BOTH = r"Which of these classifies the discontinuities of \(f\)?"
ASK_SUMS = r"Which of \(f + g\) and \(fg\) are continuous at \(x = {}\)?"
ASK_SET = r"On which set is \(f\) continuous?"


def _verdict(definition: str, a: int, key: str, feedback: dict, traps: dict, why: list) -> Draft:
    stem = [math(definition, display=True), paragraph(ASK_KIND.format(a))]
    options = tuple(
        Option(
            paragraph(text), feedback[kind], kind == key, None if kind == key else traps.get(kind)
        )
        for kind, text in KINDS.items()
    )
    return Draft(stem=stem, answer=Choices(options), explanation=why, identity=plain_text(stem))


def _zero_of_bottom(rng: Random) -> Draft:
    a, b, c = rng.sample(range(-6, 7), 3)
    definition = tidy(f"f(x) = {frac(roots(a, b), roots(a, c))}")
    asked, key = rng.choice(
        ((a, "removable"), (c, "infinite"), (a, "removable"), (c, "infinite"), (b, "continuous"))
    )
    cancelled = frac(mathwrite.shift("x", b), mathwrite.shift("x", c))
    traps = {}
    if key == "removable":
        limit = mathwrite.number(Fraction(a - b, a - c))
        feedback = {
            "removable": rf"The factor cancels and the limit is \({limit}\), but \(f({a})\) is not "
            "defined.",
            "infinite": "The factor that is 0 here cancels, so the values stay bounded.",
            "jump": rf"Both sides approach \({limit}\), so there is no jump.",
            "continuous": rf"The printed bottom is 0 at \({a}\), so \(f({a})\) does not exist.",
        }
        traps = {"infinite": BOTTOM, "continuous": VALUE}
    elif key == "infinite":
        feedback = {
            "infinite": rf"\({mathwrite.shift('x', c)}\) stays in the bottom and the top does not "
            "go to 0, so the values grow without bound.",
            "removable": rf"\({mathwrite.shift('x', c)}\) does not cancel, so no single value can "
            "fill the gap.",
            "jump": "The values do not approach two numbers. They grow without bound.",
            "continuous": rf"The bottom is 0 at \({c}\), so \(f({c})\) does not exist.",
        }
        traps = {"removable": BOTTOM, "continuous": VALUE}
    else:
        feedback = {
            "continuous": rf"Only the top is 0 at \({b}\), so \(f({b}) = 0\), which is also the "
            "limit.",
            "removable": "A zero of the top is not a break: the bottom is not 0 here.",
            "infinite": "The top is 0 here, not the bottom.",
            "jump": "Nothing switches here: both sides approach 0.",
        }
        traps = {"removable": BOTTOM, "infinite": BOTTOM}
    why = work(
        "Factor both parts and see which zero of the bottom cancels.",
        rf"f(x) = {cancelled} \quad (x \ne {a})",
    )
    return _verdict(definition, asked, key, feedback, traps, why)


def _joint_kind(rng: Random) -> Draft:
    a = nonzero(rng, -4, 4)
    key = rng.choice(("continuous", "removable", "jump"))
    left = rng.randint(-7, 7)
    right = left if key != "jump" else left + nonzero(rng, -6, 6)
    if key == "continuous":
        value = left
    elif key == "removable":
        value = left + nonzero(rng, -5, 5)
    else:
        value = rng.choice((left, right, left + right + 1))
    m, k = nonzero(rng, -4, 4), nonzero(rng, -4, 4)
    first = mathwrite.linear(m, left - m * a)
    second = mathwrite.linear(k, right - k * a)
    definition = tidy(cases([(first, f"x < {a}"), (str(value), f"x = {a}"), (second, f"x > {a}")]))
    sides = rf"the left side approaches \({left}\) and the right side \({right}\)"
    feedback = {
        "continuous": rf"Here {sides}, and \(f({a}) = {value}\).",
        "removable": rf"Here {sides}, and \(f({a}) = {value}\).",
        "jump": rf"Here {sides}.",
        "infinite": "Both pieces stay bounded near the point, so nothing grows without bound.",
    }
    traps = {"continuous": VALUE}
    if key == "continuous":
        feedback["continuous"] = rf"Both sides approach \({left}\), and \(f({a})\) is that number."
        feedback["removable"] += " The value matches, so nothing needs removing."
        feedback["jump"] += " They agree, so there is no jump."
    elif key == "removable":
        feedback["removable"] = (
            rf"Both sides approach \({left}\) but \(f({a}) = {value}\). Changing one value "
            "repairs it."
        )
        feedback["continuous"] += " The limit exists, but it is not the value."
        feedback["jump"] = rf"Both sides approach \({left}\), so there is no jump."
    else:
        feedback["jump"] = rf"The two sides approach different numbers, \({left}\) and \({right}\)."
        feedback["continuous"] += " The sides differ, whatever the value is."
        feedback["removable"] = "Changing one value cannot join two different one-sided limits."
    why = [
        paragraph(
            rf"From the left the values approach \({left}\), from the right \({right}\), and "
            rf"\(f({a}) = {value}\). Continuity needs all three to agree."
        )
    ]
    return _verdict(definition, a, key, feedback, traps, why)


def _classify_both(rng: Random) -> Draft:
    p, q, s, t = rng.sample(range(-5, 6), 4)
    p, q = sorted((p, q))
    scale = rng.choice((1, 2, 3, -1, -2))
    kinds = rng.choice(
        (
            ("removable", "infinite"),
            ("infinite", "removable"),
            ("infinite", "infinite"),
            ("removable", "removable"),
        )
    )
    if kinds == ("removable", "removable"):
        if abs(scale) == 1:
            raise Reject("the two parts would be the same")
        zeros = (p, q)
    elif kinds[0] == "removable":
        zeros = (p, s)
    elif kinds[1] == "removable":
        zeros = (q, s)
    else:
        zeros = (s, t)
    top = mathwrite.polynomial({2: scale, 1: -scale * sum(zeros), 0: scale * zeros[0] * zeros[1]})
    definition = tidy(f"f(x) = {frac(top, roots(p, q))}")
    said = {
        point: (
            rf"\({mathwrite.shift('x', point)}\) cancels"
            if kind == "removable"
            else rf"\({mathwrite.shift('x', point)}\) stays in the bottom"
        )
        for point, kind in zip((p, q), kinds)
    }
    reason = f"Here {said[p]} and {said[q]}."
    truth = {
        point: f"At {point} the factor cancels, so it is removable."
        if kind == "removable"
        else f"At {point} the factor stays in the bottom, so it is infinite."
        for point, kind in zip((p, q), kinds)
    }
    options = []
    for first in ("removable", "infinite"):
        for second in ("removable", "infinite"):
            right = (first, second) == kinds
            text = rf"{first.title()} at \(x = {p}\), {second} at \(x = {q}\)."
            wrong = [
                truth[point]
                for point, said_, kind in zip((p, q), (first, second), kinds)
                if said_ != kind
            ]
            fb = reason if right else " ".join(wrong)
            options.append(Option(paragraph(text), fb, right, None if right else BOTTOM))
    stem = [math(definition, display=True), paragraph(ASK_BOTH)]
    why = [
        paragraph(
            "A zero of the bottom is removable when its factor cancels, and infinite when it "
            "stays. " + reason
        )
    ]
    return Draft(
        stem=stem, answer=Choices(tuple(options)), explanation=why, identity=plain_text(stem)
    )


def _abs_kind(rng: Random) -> Draft:
    a, b = rng.sample(range(-6, 7), 2)
    shape = rng.choice(("jump", "removable", "continuous"))
    bars = rf"\left|{mathwrite.shift('x', a)}\right|"
    factor = bracket(mathwrite.shift("x", a))
    if shape == "jump":
        other = bracket(mathwrite.shift("x", b))
        body = frac(other + bars, mathwrite.shift("x", a))
        jump = a - b
        reason = (
            rf"\(\frac{{{bars}}}{{{mathwrite.shift('x', a)}}}\) is \(-1\) on the left and 1 on the "
            rf"right, and \({mathwrite.shift('x', b)}\) approaches \({jump}\)"
        )
    elif shape == "removable":
        body = rng.choice(
            (frac(factor + "^{2}", bars), frac(factor + bars, mathwrite.shift("x", a)))
        )
        reason = rf"Cancelling leaves \({bars}\) or its like, which approaches 0 from both sides"
    else:
        body = frac(factor + "^{2}", rf"\left|{mathwrite.shift('x', b)}\right|")
        reason = rf"The bottom is not 0 at \({a}\), and the value there is 0, as is the limit"
    definition = tidy(f"f(x) = {body}")
    feedback = {
        "jump": {
            "jump": reason + ".",
            "removable": reason + ". The two sides disagree, so no value fills the gap.",
            "continuous": reason + rf". Also \(f({a})\) is not defined.",
            "infinite": reason + ". Both sides stay bounded.",
        },
        "removable": {
            "removable": reason + rf", but \(f({a})\) is not defined.",
            "jump": reason + ". The sides agree, so there is no jump.",
            "continuous": reason + rf". But \(f({a})\) is \(\frac{{0}}{{0}}\): it does not exist.",
            "infinite": reason + ". Nothing grows without bound.",
        },
        "continuous": {
            "continuous": reason + ".",
            "removable": reason + ". Nothing is missing.",
            "jump": reason + ". Bars away from their zero change nothing.",
            "infinite": reason + ". Nothing grows without bound.",
        },
    }[shape]
    traps = {
        "jump": {"continuous": VALUE},
        "removable": {"continuous": VALUE, "infinite": BOTTOM},
        "continuous": {"removable": BOTTOM},
    }[shape]
    why = [paragraph(reason + ".")]
    return _verdict(definition, a, shape, feedback, traps, why)


SUMS = (
    ((True, True), r"Both \(f + g\) and \(fg\)."),
    ((True, False), r"\(f + g\) only."),
    ((False, True), r"\(fg\) only."),
    ((False, False), "Neither of them."),
)


def _sum_product(rng: Random) -> Draft:
    a = nonzero(rng, -3, 4)
    key = rng.choice(tuple(case for case, _ in SUMS))
    values = range(-5, 7)
    pool = [
        (l1, r1, l2, r2)
        for l1 in values
        for r1 in values
        for l2 in values
        for r2 in values
        if l1 != r1 and l2 != r2 and (l1 + l2 == r1 + r2, l1 * l2 == r1 * r2) == key
    ]
    l1, r1, l2, r2 = rng.choice(pool)
    slopes = [rng.choice((-2, -1, 0, 1, 2)) for _ in range(4)]
    f_rows = [
        (mathwrite.linear(slopes[0], l1 - slopes[0] * a), f"x < {a}"),
        (mathwrite.linear(slopes[1], r1 - slopes[1] * a), rf"x \ge {a}"),
    ]
    g_rows = [
        (mathwrite.linear(slopes[2], l2 - slopes[2] * a), f"x < {a}"),
        (mathwrite.linear(slopes[3], r2 - slopes[3] * a), rf"x \ge {a}"),
    ]
    stem = [
        math(tidy(cases(f_rows)), display=True),
        math(tidy(cases(g_rows, "g")), display=True),
        paragraph(ASK_SUMS.format(a)),
    ]
    facts = (
        rf"The sum approaches \({l1 + l2}\) from the left and is \({r1 + r2}\) on the right. The "
        rf"product approaches \({l1 * l2}\) and is \({r1 * r2}\)."
    )
    truth = (
        rf"\(f + g\) approaches \({l1 + l2}\) from the left and is \({r1 + r2}\) on the right, so "
        f"it {'is' if key[0] else 'is not'} continuous.",
        rf"\(fg\) approaches \({l1 * l2}\) from the left and is \({r1 * r2}\) on the right, so it "
        f"{'is' if key[1] else 'is not'} continuous.",
    )
    options = []
    for case, text in SUMS:
        right = case == key
        fb = facts if right else " ".join(t_ for t_, a_, b_ in zip(truth, case, key) if a_ != b_)
        options.append(Option(paragraph(text), fb, right, None if right else JUMPS))
    why = [
        paragraph(
            "Both functions jump, so test the sum and the product themselves at the point. " + facts
        )
    ]
    return Draft(
        stem=stem, answer=Choices(tuple(options)), explanation=why, identity=plain_text(stem)
    )


INF, NEG = r"\infty", r"-\infty"


def _span(left: str, right: str) -> str:
    return rf"\left{left[0]}{left[1:]}, {right[:-1]}\right{right[-1]}"


def _union(*spans: str) -> str:
    return r" \cup ".join(spans)


def _domain(rng: Random) -> Draft:
    a, c = sorted(rng.sample(range(-5, 8), 2))
    if c - a < 2:
        raise Reject("too narrow")
    shape = rng.choice(("root", "log", "root-over"))
    if shape == "root":
        # sqrt(c - x) / (x - a)
        body = frac(
            rf"\sqrt{{{mathwrite.signed_sum([(c, ''), (-1, 'x')])}}}", mathwrite.shift("x", a)
        )
        key = _union(_span(f"({NEG}", f"{a})"), _span(f"({a}", f"{c}]"))
        rows = [
            (
                _span(f"({NEG}", f"{c}]"),
                rf"The bottom is 0 at \({a}\), so that point is out.",
                BOTTOM,
            ),
            (
                _union(_span(f"({NEG}", f"{a})"), _span(f"({a}", f"{c})")),
                rf"At \({c}\) the root is 0 and \(f\) is 0 there, so {c} belongs.",
                VALUE,
            ),
            (_span(f"({a}", f"{c}]"), rf"Values left of \({a}\) work too.", None),
            (
                _span(f"[{c}", f"{INF})"),
                rf"The root needs \(x \le {c}\), not the other way round.",
                None,
            ),
        ]
        why = rf"The root needs \(x \le {c}\) and the bottom needs \(x \ne {a}\)."
    elif shape == "log":
        body = frac(rf"\ln\left({mathwrite.shift('x', a)}\right)", mathwrite.shift("x", c))
        key = _union(_span(f"({a}", f"{c})"), _span(f"({c}", f"{INF})"))
        rows = [
            (
                _span(f"({a}", f"{INF})"),
                rf"The bottom is 0 at \({c}\), so that point is out.",
                BOTTOM,
            ),
            (
                _union(_span(f"[{a}", f"{c})"), _span(f"({c}", f"{INF})")),
                rf"\(\ln 0\) does not exist, so \({a}\) is out.",
                VALUE,
            ),
            (
                _union(_span(f"({NEG}", f"{c})"), _span(f"({c}", f"{INF})")),
                rf"The logarithm needs \(x > {a}\).",
                None,
            ),
            (_span(f"({a}", f"{c})"), rf"Values right of \({c}\) work too.", None),
        ]
        why = rf"The logarithm needs \(x > {a}\) and the bottom needs \(x \ne {c}\)."
    else:
        # sqrt(x - a) / (x - c)
        body = frac(rf"\sqrt{{{mathwrite.shift('x', a)}}}", mathwrite.shift("x", c))
        key = _union(_span(f"[{a}", f"{c})"), _span(f"({c}", f"{INF})"))
        rows = [
            (
                _span(f"[{a}", f"{INF})"),
                rf"The bottom is 0 at \({c}\), so that point is out.",
                BOTTOM,
            ),
            (
                _union(_span(f"({a}", f"{c})"), _span(f"({c}", f"{INF})")),
                rf"At \({a}\) the root is 0 and \(f\) is 0 there, so {a} belongs.",
                VALUE,
            ),
            (
                _union(_span(f"({NEG}", f"{c})"), _span(f"({c}", f"{INF})")),
                rf"The root needs \(x \ge {a}\).",
                None,
            ),
            (_span(f"[{a}", f"{c})"), rf"Values right of \({c}\) work too.", None),
        ]
        why = rf"The root needs \(x \ge {a}\) and the bottom needs \(x \ne {c}\)."
    definition = tidy(f"f(x) = {body}")
    stem = [math(definition, display=True), paragraph(ASK_SET)]
    low, high = _span(f"({NEG}", f"{a})"), _span(f"({c}", f"{INF})")
    every_but_a = _union(low, _span(f"({a}", f"{INF})"))
    needs = {
        "root": rf"the root needs \(x \le {c}\)",
        "log": rf"the logarithm needs \(x > {a}\)",
        "root-over": rf"the root needs \(x \ge {a}\)",
    }[shape]
    removed = a if shape == "root" else c
    rows += [
        (every_but_a, f"This forgets that {needs}.", None),
        (_union(low, high), f"Check which values are allowed: {needs}.", None),
        (
            _union(_span(f"({NEG}", f"{c})"), high),
            f"This looks at {c} alone, but {needs} too.",
            None,
        ),
        (
            _union(_span(f"({a}", f"{c})"), high),
            rf"The bottom is 0 at \({removed}\), and {needs}.",
            None,
        ),
    ]
    explanation = [
        paragraph(why + " These functions are continuous wherever they are defined."),
        math(key, display=True),
    ]
    answer = distract.choices(key, rows, why=why, show=math, rng=rng)
    return Draft(stem=stem, answer=answer, explanation=explanation, identity=plain_text(stem))


_EASY_T2 = (_zero_of_bottom, _joint_kind)
_MEDIUM_T2 = (_classify_both, _abs_kind)
_HARD_T2 = (_sum_product, _domain)


def _draw_kinds(rng: Random, level: str) -> Draft:
    return drawn({"easy": _EASY_T2, "medium": _MEDIUM_T2, "hard": _HARD_T2}[level], rng, level)


# -- solvers ----------------------------------------------------------------


def _joints(rows: list) -> list[int]:
    return sorted({int(term) for _, condition in rows for term in re.findall(r"-?\d+", condition)})


def _residuals(rows: list, joints: list[int], constants: dict) -> list:
    """At each joint, how far each side's limit is from the value there."""
    function = by_cases(rows, **constants)
    found = []
    for joint in joints:
        sides = [limit_of(function, mpmath.mpf(joint), side) for side in (-1, 1)]
        if any(kind != "value" for kind, *_ in sides):
            raise ValueError("a side without a finite limit")
        value = function(mpmath.mpf(joint))
        found += [sides[0][1] - value, sides[1][1] - value]
    return found


def _solve_constants(q: Printed) -> mpmath.mpf:
    intro = plain_text([q.stem[0]])
    (tex,) = formulas([q.stem[1]])
    question = plain_text([q.stem[-1]])
    name, rows = read_cases(tex)
    if name != "f":
        raise ValueError("another function")
    joints = _joints(rows)
    if intro == DEFINED_K:
        found = match(
            r"For what value of \\\(k\\\) is \\\(f\\\) continuous at \\\(x = (-?\d+)\\\)\?",
            question,
        )
        if joints != [int(found[1])]:
            raise ValueError("asked at another point than the joint")
        unknowns, wanted = ["k"], "k"
    elif intro == DEFINED_AB:
        found = match(
            r"The function \\\(f\\\) is continuous for all real \\\(x\\\)\. What is the value of "
            r"\\\(([ab])\\\)\?",
            question,
        )
        unknowns, wanted = ["a", "b"], found[1]
    else:
        raise ValueError("an introduction this does not know")
    whole = by_cases(rows, **{u: mpmath.mpf(1) for u in unknowns})
    if any(holes := _undefined(whole, [Fraction(n, 4) for n in range(-60, 61)])) and any(
        x not in joints for x in holes
    ):
        raise ValueError("the rows do not cover the line once")
    with mpmath.workdps(mathread.DPS):
        zero = _residuals(rows, joints, {u: mpmath.mpf(0) for u in unknowns})
        columns = []
        for u in unknowns:
            at_one = _residuals(rows, joints, {v: mpmath.mpf(int(v == u)) for v in unknowns})
            columns.append([one - none for one, none in zip(at_one, zero)])
        # Least squares on the linear system, then every equation must hold.
        matrix = mpmath.matrix([[column[i] for column in columns] for i in range(len(zero))])
        target = mpmath.matrix([-value for value in zero])
        solution = mpmath.lu_solve(matrix.T * matrix, matrix.T * target)
        values = {u: solution[i] for i, u in enumerate(unknowns)}
        if any(abs(r) > mpmath.mpf("1e-12") for r in _residuals(rows, joints, values)):
            raise ValueError("no constants make it continuous")
    return values[wanted]


def _kind_at(function, point: int) -> str:
    """Which of the four things the function does at the point."""
    target = mpmath.mpf(point)
    with mpmath.workdps(mathread.DPS):
        left, right = (limit_of(function, target, side) for side in (-1, 1))
        if "inf" in (left[0], right[0]):
            return "infinite"
        if not mathread.close(left[1], right[1]):
            return "jump"
        try:
            value = function(target)
        except (ValueError, ZeroDivisionError):
            return "removable"
        return "continuous" if mathread.close(value, left[1]) else "removable"


def _read_definition(tex: str):
    if r"\begin{cases}" in tex:
        return by_cases(read_cases(tex)[1])
    _, _, expr = mathread.read_function(tex)
    return lambda x: expr(x=x)


def _undefined(function, points) -> list[int]:
    found = []
    for x in points:
        try:
            function(mpmath.mpf(x))
        except (ValueError, ZeroDivisionError):
            found.append(x)
    return found


def _interval_holds(tex: str, x) -> bool:
    spans = tex.split(r" \cup ")
    held = False
    for span in spans:
        found = match(r"\\left([\[(])(-\\infty|-?\d+), (\\infty|-?\d+)\\right([\])])", span)
        opening, low, high, closing = found.groups()
        low = -mpmath.inf if low == NEG else mpmath.mpf(low)
        high = mpmath.inf if high == INF else mpmath.mpf(high)
        above = x > low or (opening == "[" and x == low)
        below = x < high or (closing == "]" and x == high)
        held = held or (above and below)
    return held


def _solve_kinds(q: Printed) -> list[str]:
    question = plain_text([q.stem[-1]])
    texts = [formulas([block])[0] for block in q.stem[:-1]]
    options = [(identifier, content[0]) for identifier, content in q.options]
    if question == ASK_SET:
        function = _read_definition(texts[0])
        ends = sorted({int(n) for _, block in options for n in re.findall(r"-?\d+", block["tex"])})
        points = [*ends, *(n + 0.5 for n in ends), ends[0] - 10, ends[-1] + 10]
        points += [n - 0.5 for n in ends]
        missing = set(_undefined(function, points))
        return [
            identifier
            for identifier, block in options
            if all(
                _interval_holds(block["tex"], mpmath.mpf(x)) == (x not in missing) for x in points
            )
        ]
    if question == ASK_BOTH:
        function = _read_definition(texts[0])
        holes = _undefined(function, range(-30, 31))
        if len(holes) != 2:
            raise ValueError("not two discontinuities")
        kinds = [_kind_at(function, x) for x in holes]
        said = rf"{kinds[0].title()} at \(x = {holes[0]}\), {kinds[1]} at \(x = {holes[1]}\)."
        return [i for i, block in options if block["text"] == said]
    found = re.fullmatch(
        r"Which of \\\(f \+ g\\\) and \\\(fg\\\) are continuous at \\\(x = (-?\d+)"
        r"\\\)\?",
        question,
    )
    if found:
        f, g = (by_cases(read_cases(tex)[1]) for tex in texts)
        point = int(found[1])
        case = (
            _kind_at(lambda x: f(x) + g(x), point) == "continuous",
            _kind_at(lambda x: f(x) * g(x), point) == "continuous",
        )
        said = dict(SUMS)[case]
        return [i for i, block in options if block["text"] == said]
    point = int(match(r"Which of these describes \\\(f\\\) at \\\(x = (-?\d+)\\\)\?", question)[1])
    said = KINDS[_kind_at(_read_definition(texts[0]), point)]
    return [i for i, block in options if block["text"] == said]


FAMILIES = {
    "t1": {"easy": _EASY, "medium": _MEDIUM, "hard": _HARD},
    "t2": {"easy": _EASY_T2, "medium": _MEDIUM_T2, "hard": _HARD_T2},
}

TEMPLATES = [
    Template(
        "t1",
        1,
        ("easy", "medium", "hard"),
        _draw_constants,
        _solve_constants,
        est_seconds={"easy": 45, "medium": 70, "hard": 110},
        author=AUTHOR,
    ),
    Template(
        "t2",
        1,
        ("easy", "medium", "hard"),
        _draw_kinds,
        _solve_kinds,
        est_seconds={"easy": 40, "medium": 60, "hard": 90},
        author=AUTHOR,
    ),
]


# -- machine checks of the hand-written questions ----------------------------


def _s01(q) -> str:
    found = match(
        r"The function \\\(f\\\) is continuous at \\\(x = (-?\d+)\\\), and "
        r"\\\(\\lim_\{x \\to (-?\d+)\} "
        r"\((\d+)f\(x\) \+ x\) = (-?\d+)\\\)\.",
        plain_text([q.stem[0]]),
    )
    if found[1] != found[2] or plain_text([q.stem[1]]) != rf"What is \(f({found[1]})\)?":
        raise ValueError("another question")
    return str(Fraction(int(found[4]) - int(found[1]), int(found[3])))


def _s02(q) -> str:
    if plain_text([q.stem[1]]) != r"At how many real numbers \(x\) is \(f\) discontinuous?":
        raise ValueError("another question")
    function = _read_definition(q.stem[0]["tex"])
    return str(len(_undefined(function, [Fraction(n, 4) for n in range(-200, 201)])))


def _segments(description: str) -> list:
    """The segments a figure's long description states: ends and whether each end is drawn."""
    found = re.findall(
        r"from \((\S+), (\S+)\) to \((\S+), (\S+)\), (closed|open) at its left end and "
        r"(closed|open) at its right end",
        description.replace("\u2212", "-"),
    )
    if not found:
        raise ValueError("a description this does not know")
    return [
        (*(Fraction(v) for v in row[:4]), row[4] == "closed", row[5] == "closed") for row in found
    ]


def _s03(q) -> str:
    segments = _segments(q.stem[0]["long_description"])
    found = match(
        r"Let \\\(g\(x\) = \(x - (\d+)\)f\(x\)\\\)\. "
        r"At which of the points \\\(x = (-?\d+)\\\) and "
        r"\\\(x = (-?\d+)\\\) is \\\(g\\\) continuous\?",
        plain_text([q.stem[1]]),
    )
    zero, points = int(found[1]), (int(found[2]), int(found[3]))

    def sides(x):
        left = [s for s in segments if s[0] < x <= s[2]]
        right = [s for s in segments if s[0] <= x < s[2]]
        value = [
            y
            for x1, y1, x2, y2, closed_l, closed_r in segments
            for at_, y, closed in ((x1, y1, closed_l), (x2, y2, closed_r))
            if at_ == x and closed
        ]
        (first,), (second,), (here,) = left, right, value
        return (
            first[1] + (first[3] - first[1]) * (x - first[0]) / (first[2] - first[0]),
            second[1] + (second[3] - second[1]) * (x - second[0]) / (second[2] - second[0]),
            here,
        )

    smooth = [x for x in points if len({(x - zero) * y for y in sides(x)}) == 1]
    said = {
        (points[1],): rf"At \(x = {points[1]}\) only.",
        (points[0],): rf"At \(x = {points[0]}\) only.",
        points: "At both points.",
        (): "At neither point.",
    }[tuple(smooth)]
    (right,) = [i for i, blocks in q.options.items() if plain_text(blocks) == said]
    return right


CHECKS = {"s01": _s01, "s02": _s02, "s03": _s03}
