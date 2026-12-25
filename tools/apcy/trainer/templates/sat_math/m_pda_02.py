r"""Percentages.

``t1`` asks how a percent ties a part to a whole: a percent of a number and the percent that a part
is (easy); the whole from a part, a percent change between two numbers, and a number given as more
than 100 percent of another (medium); two percents chained between letters, and the smaller number
from the larger one when the larger is more than 100 percent greater (hard). ``t2`` asks about
changes: a new value and the number a price is multiplied by (easy); the value before a change, and
an expression for two changes in a row (medium); two changes taken together, and the second of two
changes found from the overall one (hard).

``draw`` multiplies out from the factor it chose. The solvers read the printed sentences and go the
other way: they walk a count, a price or a percent up until the printed facts hold, or run a price
of 100 through each change in turn.
"""

from __future__ import annotations

import re
from fractions import Fraction
from random import Random

from apcy.trainer import distract, mathread
from apcy.trainer.template import (
    Draft,
    Printed,
    Reject,
    Template,
    math,
    paragraph,
    plain_text,
)
from apcy.trainer.templates.sat_math._measure import (
    SECONDS,
    drawn,
    exact,
    exact_options,
    typed,
    walk,
)
from apcy.trainer.templates.sat_math._measure import match as _match
from apcy.trainer.templates.sat_math._measure import number as _f
from apcy.trainer.templates.sat_math._measure import tex as _d
from apcy.trainer.templates.sat_math._measure import words as _n

SKILL = "sat-m-pda-02"
AUTHOR = "sonnet-5.6"  # of the templates; a blind solver is another line

# (the first words, what is counted, the kind that is counted out)
GROUPS = (
    ("An animal shelter has", "animals", "cats"),
    ("A school band has", "members", "drummers"),
    ("A library cart holds", "books", "mysteries"),
    ("A parking garage holds", "cars", "electric cars"),
    ("A plant nursery has", "plants", "ferns"),
    ("A bakery box order has", "muffins", "blueberry muffins"),
)


def _share(rng: Random) -> tuple[int, int, int]:
    """A whole, a percent of it and the part, all whole numbers."""
    percent = rng.choice((5, 12, 15, 24, 35, 36, 45, 55, 64, 65, 72, 85))
    total = 20 * rng.randint(2, 25) if percent % 5 == 0 else 25 * rng.randint(2, 20)
    part = Fraction(total * percent, 100)
    if part.denominator != 1:
        raise Reject("a part that can be counted")
    return total, percent, int(part)


# -- t1, easy: a percent of a number, and the percent a part is ----------------------


def _part(rng: Random) -> Draft:
    opening, things, kind = rng.choice(GROUPS)
    total, percent, part = _share(rng)
    other = total - part
    asked_not = rng.random() < 0.4
    story = f"{opening} {total} {things}, and {percent}% of them are {kind}."
    question = f"How many of the {things} are {'not ' if asked_not else ''}{kind}?"
    key, partner = (other, part) if asked_not else (part, other)
    slips = [
        (
            partner,
            f"This is the number that are {kind}. The question asks for the rest."
            if asked_not
            else f"This is the number that are not {kind}.",
            "wrong-base",
        ),
        (
            total - percent,
            f"{percent} was taken away as a number of {things}. It is {percent} out of every 100.",
            "percent-as-number",
        ),
        (
            percent,
            f"{percent} is the percent. The number of {things} is {total}, not 100.",
            "percent-as-number",
        ),
    ]
    steps = [
        paragraph(f"{percent}% means {percent} out of every 100:"),
        math(rf"{total} \cdot {_d(Fraction(percent, 100))} = {part}", display=True),
    ]
    if asked_not:
        steps.append(paragraph(f"The rest are not {kind}: {total} - {part} = {other}."))
    return Draft(
        stem=[paragraph(story), paragraph(question)],
        answer=typed(key, slips),
        explanation=steps,
        identity=f"part {total} {percent} {asked_not}",
    )


def _what_percent(rng: Random) -> Draft:
    opening, things, kind = rng.choice(GROUPS)
    total, percent, part = _share(rng)
    asked_not = rng.random() < 0.4
    story = f"{opening} {total} {things}, and {part} of them are {kind}."
    question = f"What percent of the {things} are {'not ' if asked_not else ''}{kind}?"
    key = 100 - percent if asked_not else percent
    slips = [
        (
            100 - key,
            f"This is the percent that are {kind}."
            if asked_not
            else f"This is the percent that are not {kind}.",
            "wrong-base",
        ),
        (
            Fraction(
                100 * (total - part if asked_not else part), part if asked_not else total - part
            ),
            f"This compares the two groups with each other. A percent of the {things} compares one "
            f"group with all {total}.",
            "wrong-base",
        ),
        (
            total - part if asked_not else part,
            f"This is a number of {things}, not a percent. There are {total}, not 100.",
            "percent-as-number",
        ),
    ]
    steps = [
        paragraph(f"Divide the group by all {total} {things}, then write the result out of 100:"),
        math(rf"\frac{{{part}}}{{{total}}} = {_d(Fraction(percent, 100))}", display=True),
        paragraph(
            f"That is {percent}%, and the rest is {100 - percent}%."
            if asked_not
            else f"That is {percent}%."
        ),
    ]
    return Draft(
        stem=[paragraph(story), paragraph(question)],
        answer=typed(key, slips),
        explanation=steps,
        identity=f"what {total} {part} {asked_not}",
    )


# -- t1, medium: the whole from a part, a change, more than the whole ----------------


def _whole(rng: Random) -> Draft:
    opening, things, kind = rng.choice(GROUPS)
    total, percent, part = _share(rng)
    asked_not = rng.random() < 0.5
    story = f"{opening} some {things}. {part} of them are {kind}, which is {percent}% of them."
    question = (
        f"How many of the {things} are not {kind}?"
        if asked_not
        else f"How many {things} are there in all?"
    )
    key = total - part if asked_not else total
    of_part = (
        Fraction(part * (100 - percent), 100),
        f"The rest is {100 - percent}% of all the {things}, not {100 - percent}% of {part}.",
        "wrong-base",
    )
    left_out = (
        total if asked_not else total - part,
        f"This is the number of all the {things}. Take away the {part} that are {kind}."
        if asked_not
        else f"This is the number that are not {kind}. The {part} belong in the total too.",
        "wrong-base",
    )
    counted = (
        100 - percent if asked_not else part + 100 - percent,
        f"The percents were counted as {things}. Each percent is one hundredth of the total.",
        "percent-as-number",
    )
    if asked_not:
        slips = [left_out, of_part, counted]
    else:
        slips = [
            (
                Fraction(part * percent, 100),
                f"This takes {percent}% of {part}. {part} is already the part; the {percent}% is "
                "of all of them.",
                "wrong-base",
            ),
            (part + of_part[0], of_part[1], of_part[2]),
            left_out,
            counted,
        ]
    steps = [
        paragraph(f"{part} is {percent}% of all the {things}, so divide to find them all:"),
        math(rf"{part} \div {_d(Fraction(percent, 100))} = {total}", display=True),
    ]
    if asked_not:
        steps.append(paragraph(f"The ones that are not {kind}: {total} - {part} = {total - part}."))
    return Draft(
        stem=[paragraph(story), paragraph(question)],
        answer=typed(key, slips),
        explanation=steps,
        identity=f"whole {total} {percent} {asked_not}",
    )


# (the sentence, up, down): what was counted then and now
CHANGES = (
    ("The number of members of a chess club went from {} last year to {} this year.", "number"),
    ("The price of a concert ticket went from ${} last year to ${} this year.", "price"),
    ("The number of visitors to a garden went from {} in June to {} in July.", "number"),
    ("The weekly rent of a market stall went from ${} last spring to ${} this spring.", "rent"),
)


def _change(rng: Random) -> Draft:
    text, what = rng.choice(CHANGES)
    percent = rng.choice((5, 10, 15, 20, 25, 30, 40, 50, 60, 75))
    old = 20 * rng.randint(2, 15)
    up = rng.random() < 0.5
    new = old + (1 if up else -1) * Fraction(old * percent, 100)
    if new.denominator != 1:
        raise Reject("whole numbers")
    story = text.format(f"{old:,}", f"{int(new):,}")
    word = "increase" if up else "decrease"
    question = f"What was the percent {word} in the {what}?"
    gap = abs(int(new) - old)
    slips = [
        (
            Fraction(100 * gap) / new,
            f"The change was divided by the new {what}. A percent change is compared with the old "
            "one.",
            "wrong-base",
        ),
        (
            gap,
            f"{gap} is the change itself, not a percent of {old}.",
            "percent-as-number",
        ),
        (
            Fraction(100) * new / old,
            f"This is the new {what} as a percent of the old. The {word} is the difference from "
            "100%.",
            "wrong-factor",
        ),
    ]
    steps = [
        paragraph(f"Compare the change with the {what} you started from:"),
        math(
            rf"\frac{{{gap}}}{{{old}}} = {_d(Fraction(percent, 100))} = {percent}\%", display=True
        ),
    ]
    return Draft(
        stem=[paragraph(story), paragraph(question)],
        answer=typed(percent, slips),
        explanation=steps,
        identity=f"change {old} {int(new)}",
    )


# (the number compared, the one it is compared with, what both count, the question words)
PAIRS = (
    ("on Saturday", "on Friday", "visitors to a museum", "visitors"),
    ("in May", "in April", "bikes sold at a shop", "bikes"),
    ("this year", "last year", "runners in a town race", "runners"),
    ("at the evening show", "at the morning show", "people at a theater", "people"),
)
BIG = (110, 120, 125, 140, 150, 160, 175, 200, 225, 250, 300)


def _compared(rng: Random) -> tuple:
    later, earlier, what, noun = rng.choice(PAIRS)
    percent = rng.choice(BIG)
    base = 20 * rng.randint(2, 20)
    return later, earlier, what, noun, percent, base


def _capital(text: str) -> str:
    return text[0].upper() + text[1:]


def _greater(rng: Random) -> Draft:
    later, earlier, what, noun, percent, base = _compared(rng)
    of = rng.random() < 0.4
    factor = Fraction(percent + (0 if of else 100), 100)
    key = base * factor
    if key.denominator != 1:
        raise Reject("whole people")
    how = f"{percent}% {'of' if of else 'greater than'}"
    story = (
        f"The number of {what} {later} was {how} the number {earlier}. {_capital(earlier)}, "
        f"the number was {base}."
    )
    question = f"What was the number {later}?"
    slips = [
        (
            base * Fraction(percent + (100 if of else 0), 100),
            f'"{percent}% of" means {percent} hundredths of {base}. Nothing more is added.'
            if of
            else f'This is {percent}% of {base}. "{percent}% greater" adds that much to {base}.',
            "wrong-factor",
        ),
        (
            base + percent,
            f"{percent} was added as a number of {noun}. It is a percent of {base}.",
            "percent-as-number",
        ),
        (
            base * Fraction(percent - 100, 100),
            f"This takes only the part of {percent}% above 100%.",
            "wrong-factor",
        ),
    ]
    steps = [
        paragraph(
            f'"{how.capitalize()} {base}" means multiplying by {_d(factor)}:'
            if of
            else f"Greater than means {base} and {percent}% of {base} more, so multiply by "
            f"{_d(factor)}:"
        ),
        math(rf"{base} \cdot {_d(factor)} = {int(key)}", display=True),
    ]
    return Draft(
        stem=[paragraph(story), paragraph(question)],
        answer=typed(key, slips),
        explanation=steps,
        identity=f"greater {base} {percent} {of}",
    )


# -- t1, hard: a chain of percents, and going back from "greater than" ----------------


def _greater_back(rng: Random) -> Draft:
    later, earlier, what, noun, percent, base = _compared(rng)
    factor = Fraction(percent + 100, 100)
    total = base * factor
    if total.denominator != 1:
        raise Reject("whole people")
    total = int(total)
    story = (
        f"The number of {what} {later} was {percent}% greater than the number {earlier}. "
        f"{_capital(later)}, the number was {total}."
    )
    question = f"What was the number {earlier}?"
    slips = [
        (
            Fraction(100 * total, percent),
            f'This treats {total} as {percent}% of the smaller number. "{percent}% greater" makes '
            f"it {percent + 100}% of it.",
            "wrong-factor",
        ),
        (
            total - total * Fraction(percent - 100, 100),
            f"This takes {percent - 100}% off {total}. The increase of {percent}% is taken of the "
            "smaller number, which you do not know yet.",
            "wrong-base",
        ),
        (
            total - percent,
            f"{percent} was taken away as a number of {noun}. It is a percent.",
            "percent-as-number",
        ),
        (
            total * factor,
            f"This goes {percent}% up again. The number asked for is the smaller one.",
            "wrong-base",
        ),
    ]
    steps = [
        paragraph(
            f"The larger number is the smaller one and {percent}% of it more, which is "
            f"{_d(factor)} times the smaller one:"
        ),
        math(rf"{total} \div {_d(factor)} = {base}", display=True),
    ]
    return Draft(
        stem=[paragraph(story), paragraph(question)],
        answer=typed(base, slips),
        explanation=steps,
        identity=f"back {total} {percent}",
    )


CHAIN = (20, 25, 30, 40, 50, 60, 75, 80, 120, 125, 140, 150, 160)


def _chain(rng: Random) -> Draft:
    # The other coefficient is the difference half the time, when it is the smaller one, so
    # that the size of a number does not tell which is the product.
    smaller = rng.random() < 0.5
    p, q = rng.sample(CHAIN, 2)
    product = Fraction(p * q, 10_000)
    difference = Fraction(abs(p - q), 100)
    total = Fraction(p + q, 100)
    if smaller and difference >= product:
        raise Reject("a difference smaller than the product")
    other = difference if smaller else total
    if product == 1 or other == 1:
        raise Reject("no coefficient of one")
    # The chain runs from a down to c or from c down to a, and either end is asked for, so
    # that the letter in the options does not tell whether to multiply or to divide.
    top, bottom = rng.choice((("a", "c"), ("c", "a")))
    if top == "a":
        story = (
            rf"The number \(a\) is {p}% of the number \(b\), and \(b\) is {q}% of the number "
            r"\(c\)."
        )
    else:
        story = (
            rf"The number \(b\) is {q}% of the number \(a\), and \(c\) is {p}% of the number "
            r"\(b\)."
        )
    forward = rng.random() < 0.5  # the end of the chain is asked for in terms of its start
    asked, given = (top, bottom) if forward else (bottom, top)
    question = rf"Which expression gives \({asked}\) in terms of \({given}\)?"

    def times(x: Fraction) -> str:
        return rf"{_d(x)}{given}"

    def over(x: Fraction) -> str:
        return rf"\frac{{{given}}}{{{_d(x)}}}"

    right, turned = (times, over) if forward else (over, times)
    mixed = (
        "The two percents were added. One percent is taken of a percent, so they multiply."
        if other == total
        else "The two percents were subtracted. A percent of a percent multiplies."
    )
    wrong = [
        (right(other), mixed, "added-percents"),
        (
            turned(product),
            f"This goes the wrong way. {top} comes from {bottom} by multiplying by the two "
            f"decimals in turn, and {bottom} comes back by dividing."
            if forward
            else f"This goes the wrong way. {top} is {bottom} times both decimals, so {bottom} is "
            f"{top} divided by them.",
            "wrong-base",
        ),
        (turned(other), "The percents were combined wrongly and used the wrong way round.", None),
    ]
    key = right(product)
    steps = [
        paragraph(rf"Take one step at a time: \(b\) is \({_d(Fraction(q, 100))}{bottom}\), so"),
        math(
            rf"{top} = {_d(Fraction(p, 100))} \cdot {_d(Fraction(q, 100))}{bottom} "
            rf"= {_d(product)}{bottom}",
            True,
        ),
    ]
    if not forward:
        steps.append(paragraph(rf"To get \({bottom}\) from \({top}\), divide by {_d(product)}."))
    return Draft(
        stem=[paragraph(story), paragraph(question)],
        answer=distract.choices(
            math(key),
            [(math(value), feedback, trap) for value, feedback, trap in wrong],
            why=rf"b is {_d(Fraction(q, 100))} of {bottom}, and "
            rf"{top} is {_d(Fraction(p, 100))} of that.",
            show=lambda block: [block],
        ),
        explanation=steps,
        identity=f"chain {p} {q} {top} {asked}",
    )


T1 = {
    "easy": (_part, _what_percent),
    "medium": (_whole, _change, _greater),
    "hard": (_chain, _greater_back),
}


def draw_parts(rng: Random, level: str) -> Draft:
    return drawn(T1[level], rng)


# -- t2, easy: one change -----------------------------------------------------------

# (the first words, the unit sign, the question)
PRICED = (
    ("A bicycle costs", "$", "What is the new price, in dollars?"),
    ("A theater seat costs", "$", "What is the new price, in dollars?"),
    ("A swimming club has", "", "How many members does it have now?"),
    ("A town orchard has", "", "How many trees does it have now?"),
)


def _apply(rng: Random) -> Draft:
    opening, sign, question = rng.choice(PRICED)
    percent = rng.choice((5, 10, 15, 20, 25, 30, 35, 40))
    start = 20 * rng.randint(3, 30)
    up = rng.random() < 0.5
    change = Fraction(start * percent, 100)
    new = start + change if up else start - change
    if new.denominator != 1:
        raise Reject("whole numbers")
    noun = {"": ("members" if "members" in question else "trees"), "$": "price"}[sign]
    subject = "The price" if sign else "The number"
    verb = "goes up" if up else "goes down"
    story = f"{opening} {sign}{start}{'' if sign else ' ' + noun}. {subject} {verb} by {percent}%."
    slips = [
        (
            change,
            f"This is {percent}% of {start}, the amount of the change. Apply it to {start}.",
            "wrong-base",
        ),
        (
            start + percent if up else start - percent,
            f"{percent} was {'added' if up else 'taken away'} as a number. It is {percent}% of "
            f"{start}.",
            "percent-as-number",
        ),
        (
            start - change if up else start + change,
            f"The change went the wrong way. It {verb}.",
            "wrong-factor",
        ),
    ]
    steps = [
        paragraph(f"{percent}% of {start} is {_n(change)}:"),
        math(rf"{start} {'+' if up else '-'} {_d(change)} = {_d(new)}", display=True),
    ]
    return Draft(
        stem=[paragraph(story), paragraph(question)],
        answer=typed(new, slips),
        explanation=steps,
        identity=f"apply {start} {percent} {up}",
    )


THINGS = ("a lamp", "a ticket", "a jacket", "a phone plan", "a bus pass", "a tent")


def _factor(rng: Random) -> Draft:
    thing = rng.choice(THINGS)
    percent = rng.choice((3, 4, 6, 7, 8, 12, 15, 18, 24, 30, 35, 40, 45, 60))
    up = rng.random() < 0.5
    key = Fraction(100 + percent if up else 100 - percent, 100)
    story = f"The price of {thing} is {'raised' if up else 'lowered'} by {percent}%."
    question = "The new price is the old price multiplied by what number?"
    slips = [
        (
            Fraction(percent, 100),
            f"This gives only the change, {percent}% of the old price.",
            "wrong-base",
        ),
        (
            Fraction(100 - percent if up else 100 + percent, 100),
            f"This {'lowers' if up else 'raises'} the price. The question says "
            f"{'raised' if up else 'lowered'}.",
            "wrong-factor",
        ),
        (
            100 * key,
            "This is the new price as a percent of the old. As a multiplier, write it as a "
            "decimal.",
            "percent-as-number",
        ),
    ]
    steps = [
        paragraph(
            f"The old price is 100%. {'Add' if up else 'Take away'} {percent}% to get "
            f"{_d(100 * key)}%, which is the multiplier {_d(key)}."
        )
    ]
    return Draft(
        stem=[paragraph(story), paragraph(question)],
        answer=typed(key, slips),
        explanation=steps,
        identity=f"factor {percent} {up}",
    )


# -- t2, medium: the value before, and an expression for two changes -----------------


def _original(rng: Random) -> Draft:
    thing = rng.choice(THINGS)
    percent = rng.choice((5, 10, 15, 20, 25, 30, 40, 50, 60))
    before = 5 * rng.randint(4, 60)
    kind = rng.choice(("off", "rise", "tax"))
    factor = Fraction(100 - percent if kind == "off" else 100 + percent, 100)
    if kind == "tax":
        percent = rng.choice((4, 5, 6, 8))
        factor = Fraction(100 + percent, 100)
    after = before * factor
    if (after * 100).denominator != 1:
        raise Reject("a price in cents")
    money = f"{float(after):,.2f}" if after.denominator != 1 else f"{int(after):,}"
    story = {
        "off": f"After {percent}% off, {thing} costs ${money}.",
        "rise": f"The price of {thing} has risen by {percent}% and is now ${money}.",
        "tax": f"With sales tax of {percent}% added, {thing} costs ${money}.",
    }[kind]
    question = {
        "off": "What was its price before the discount, in dollars?",
        "rise": "What was its price before the rise, in dollars?",
        "tax": "What is its price before the tax, in dollars?",
    }[kind]
    opposite = Fraction(100 + percent if kind == "off" else 100 - percent, 100)
    slips = [
        (
            after * opposite,
            f"{percent}% of the new price was {'added back' if kind == 'off' else 'taken off'}. "
            f"The {percent}% is of the price before.",
            "wrong-base",
        ),
        (
            after + percent if kind == "off" else after - percent,
            f"{percent} was used as dollars. It is a percent of the price before.",
            "percent-as-number",
        ),
        (
            after * factor,
            "The change was applied once more. Undo it by dividing.",
            "wrong-base",
        ),
    ]
    steps = [
        paragraph(f"The price before, times {_d(factor)}, is the price now. Divide to go back:"),
        math(rf"{_d(after)} \div {_d(factor)} = {before}", display=True),
    ]
    return Draft(
        stem=[paragraph(story), paragraph(question)],
        answer=typed(before, slips),
        explanation=steps,
        identity=f"original {before} {percent} {kind}",
    )


# (first direction, second direction) -> the story; x is the price before either change
TWO = {
    (-1, 1): (
        r"A jacket has a price of \(x\) dollars. A discount of {a}% is taken off, and then "
        "sales tax of {b}% is added to the discounted price."
    ),
    (1, -1): (
        r"A shop pays \(x\) dollars for a lamp. It raises that amount by {a}% to set a price, and "
        "later takes {b}% off the price."
    ),
    (-1, -1): (
        r"A desk is priced at \(x\) dollars. Its price is cut by {a}%, and later the new price is "
        "cut by {b}%."
    ),
    (1, 1): (
        r"A monthly rent is \(x\) dollars. It goes up by {a}% one year and by {b}% the next year."
    ),
}


def _expression(rng: Random) -> Draft:
    signs = rng.choice(tuple(TWO))
    a = rng.choice((10, 15, 20, 25, 30, 40))
    b = rng.choice((4, 5, 6, 7, 8) if signs == (-1, 1) else (5, 10, 15, 20, 30))
    if a == b:
        raise Reject("two different percents")
    story = TWO[signs].format(a=a, b=b)
    question = "Which expression gives the final amount, in dollars?"

    def product(first: int, second: int) -> str:
        return rf"{_d(Fraction(100 + first * a, 100))} \cdot {_d(Fraction(100 + second * b, 100))}x"

    def added(first: int, second: int) -> str:
        one, two = ("+" if first > 0 else "-"), ("+" if second > 0 else "-")
        return rf"(1 {one} {_d(Fraction(a, 100))} {two} {_d(Fraction(b, 100))})x"

    first, second = signs
    key = product(first, second)
    sum_note = (
        "The percents were added or subtracted first. The second change is a percent of the new "
        "amount, not of x."
    )
    turned = "One change goes the wrong way. A rise multiplies by more than 1, a cut by less."
    if rng.random() < 0.5:
        wrong = [
            (product(-first, second), turned, "wrong-factor"),
            (product(first, -second), turned, "wrong-factor"),
            (product(-first, -second), "Both changes go the wrong way.", "wrong-factor"),
        ]
    else:
        flip = (-first, second) if rng.random() < 0.5 else (first, -second)
        wrong = [
            (added(first, second), sum_note, "added-percents"),
            (product(*flip), turned, "wrong-factor"),
            (added(*flip), "The percents were added first, and one goes the wrong way.", None),
        ]
    steps = [
        paragraph(
            f"The first change multiplies x by {_d(Fraction(100 + first * a, 100))}. The second "
            f"multiplies that result by {_d(Fraction(100 + second * b, 100))}:"
        ),
        math(key, display=True),
    ]
    return Draft(
        stem=[paragraph(story), paragraph(question)],
        answer=distract.choices(
            math(key),
            [(math(value), feedback, trap) for value, feedback, trap in wrong],
            why="Each change multiplies the amount that is there when it happens.",
            show=lambda block: [block],
        ),
        explanation=steps,
        identity=f"expression {signs} {a} {b}",
    )


# -- t2, hard: two changes taken together, and one of them found ---------------------

MOVED = ("a share of a fund", "a concert ticket", "a crate of apples", "a season pass")


def _overall(rng: Random) -> Draft:
    thing = rng.choice(MOVED)
    first, second = rng.choice((1, -1)), rng.choice((1, -1))
    a, b = rng.sample((5, 10, 15, 20, 25, 30, 40, 50, 60), 2)
    factor = Fraction(100 + first * a, 100) * Fraction(100 + second * b, 100)
    net = 100 * (factor - 1)
    if not net or (net * 100).denominator != 1:
        raise Reject("a change")
    verb = {1: "raised", -1: "lowered"}
    story = (
        f"The price of {thing} was {verb[first]} by {a}%, and then the new price was "
        f"{verb[second]} by {b}%."
    )
    way = "greater than" if net > 0 else "less than"
    question = f"The final price is what percent {way} the original price?"
    key = abs(net)
    slips = [
        (
            abs(first * a + second * b),
            "The two percents were combined as they stand. The second is a percent of the new "
            "price, not of the original.",
            "added-percents",
        ),
        (
            100 * factor,
            "This is the final price as a percent of the original. The question asks how far that "
            "is from 100%.",
            "wrong-factor",
        ),
        (
            Fraction(a * b, 100),
            f"This is {b}% of {a}%. Multiply the two price factors, not the two percents.",
            "added-percents",
        ),
    ]
    one, two = Fraction(100 + first * a, 100), Fraction(100 + second * b, 100)
    steps = [
        paragraph("Multiply the two factors to see what one change would do:"),
        math(rf"{_d(one)} \cdot {_d(two)} = {_d(factor)}", display=True),
        paragraph(f"That is {_d(100 * factor)}% of the original, so {_d(key)}% {way} it."),
    ]
    return Draft(
        stem=[paragraph(story), paragraph(question)],
        answer=typed(key, slips),
        explanation=steps,
        identity=f"overall {first * a} {second * b}",
    )


# (first change, second change): both percents, chosen so that the overall one is short
STEPS = (
    (25, -20),
    (25, -12),
    (50, -20),
    (50, -40),
    (60, -25),
    (20, -25),
    (40, -25),
    (30, -40),
    (-20, 50),
    (-20, 40),
    (-25, 60),
    (-40, 50),
    (-10, 30),
    (-50, 60),
    (20, -10),
    (40, -30),
    (-30, 20),
    (60, -50),
    (-25, 20),
    (-15, 40),
)


def _missing(rng: Random) -> Draft:
    thing = rng.choice(MOVED)
    a, b = rng.choice(STEPS)
    net = Fraction(a + b) + Fraction(a * b, 100)
    if not net:
        raise Reject("a change overall")
    first = "raised" if a > 0 else "lowered"
    again = "lowered" if b < 0 else "raised"
    way = "greater than" if net > 0 else "less than"
    story = (
        f"The price of {thing} was {first} by {abs(a)}%, and then the new price was {again} by "
        f"a second percent. The final price is {_n(abs(net))}% {way} the original price."
    )
    question = f"By what percent was the price {again} the second time?"
    key = abs(b)
    slips = [
        (
            abs(net - a),
            "This subtracts the first percent from the overall one. The second change is a percent "
            "of the price after the first.",
            "added-percents",
        ),
        (
            100 + b,
            "This is the second factor written as a percent. The question asks for the change.",
            "wrong-factor",
        ),
        (
            abs(net),
            "This is the change from start to end, not the second change.",
            "wrong-base",
        ),
    ]
    one, end = Fraction(100 + a, 100), (100 + net) / 100
    steps = [
        paragraph(
            f"The first change multiplies by {_d(one)}, and the two together by {_d(end)}. "
            "Divide to find the second factor:"
        ),
        math(rf"{_d(end)} \div {_d(one)} = {_d(end / one)}", display=True),
        paragraph(f"That is a change of {key}%."),
    ]
    return Draft(
        stem=[paragraph(story), paragraph(question)],
        answer=typed(key, slips),
        explanation=steps,
        identity=f"missing {a} {b}",
    )


T2 = {
    "easy": (_apply, _factor),
    "medium": (_original, _expression),
    "hard": (_overall, _missing),
}


def draw_changes(rng: Random, level: str) -> Draft:
    return drawn(T2[level], rng)


# -- solvers ------------------------------------------------------------------------

_OPENINGS = "|".join(re.escape(opening) for opening, _, _ in GROUPS)
_THINGS = "|".join(things for _, things, _ in GROUPS)


def _found(value) -> Fraction:
    return exact(float(value))


def _group(things: str, kind: str, opening: str) -> None:
    if (opening, things, kind) not in GROUPS:
        raise ValueError(f"no such group: {opening} {things} {kind}")


def _solve_part(story: str, question: str) -> Fraction:
    opening, total, things, percent, kind = _match(
        rf"({_OPENINGS}) N ({_THINGS}), and N% of them are ([a-z ]+)\.", story
    ).groups()
    total, percent = _f(total), _f(percent)
    _group(things, kind, opening)
    rest = _match(rf"How many of the {things} are (not )?{kind}\?", question)[1]
    part = _found(walk(lambda x: 100 * x - float(total * percent), 0.0, float(total)))
    if part.denominator != 1 or not 0 < percent < 100:
        raise ValueError("no whole part")
    return total - part if rest else part


def _solve_what_percent(story: str, question: str) -> Fraction:
    opening, total, things, part, kind = _match(
        rf"({_OPENINGS}) N ({_THINGS}), and N of them are ([a-z ]+)\.", story
    ).groups()
    total, part = _f(total), _f(part)
    _group(things, kind, opening)
    if not 0 < part < total:
        raise ValueError("a part is smaller than the whole")
    rest = _match(rf"What percent of the {things} are (not )?{kind}\?", question)[1]
    counted = total - part if rest else part
    return _found(walk(lambda p: p * float(total) - 100 * float(counted), 0.0, 100.0))


def _solve_whole(story: str, question: str) -> Fraction:
    opening, things, part, kind, percent = _match(
        rf"({_OPENINGS}) some ({_THINGS})\. N of them are ([a-z ]+), which is N% of them\.", story
    ).groups()
    part, percent = _f(part), _f(percent)
    _group(things, kind, opening)
    if not 0 < percent < 100:
        raise ValueError("a part is under all of them")
    total = _found(walk(lambda x: x * float(percent) - 100 * float(part), 0.0, 100_000.0))
    if question == f"How many {things} are there in all?":
        return total
    if question == f"How many of the {things} are not {kind}?":
        return total - part
    raise ValueError(f"unknown question: {question!r}")


def _solve_change(story: str, question: str) -> Fraction:
    for text, what in CHANGES:
        pattern = re.escape(text).replace(re.escape("{}"), r"([\d,]+)")
        if found := re.fullmatch(pattern, story):
            break
    else:
        raise ValueError(f"unknown sentence: {story!r}")
    old, new = _f(found[1]), _f(found[2])
    word = _match(rf"What was the percent (increase|decrease) in the {what}\?", question)[1]
    if (new > old) != (word == "increase") or new == old:
        raise ValueError("the question names the wrong direction")
    way = 1 if word == "increase" else -1
    return _found(walk(lambda p: float(old) * (1 + way * p / 100) - float(new), 0.0, 100.0))


def _sides(later: str, earlier: str, what: str) -> None:
    if (later, earlier, what) not in [row[:3] for row in PAIRS]:
        raise ValueError(f"no such comparison: {later} {earlier} {what}")


_WHAT = "|".join(row[2] for row in PAIRS)
_LATER = "|".join(row[0] for row in PAIRS)
_EARLIER = "|".join(row[1] for row in PAIRS)


def _solve_greater(story: str, question: str) -> Fraction:
    what, later, percent, how, earlier, again, count = _match(
        rf"The number of ({_WHAT}) ({_LATER}) was N% (of|greater than) the number ({_EARLIER})\. "
        r"([A-Za-z ]+), the number was N\.",
        story,
    ).groups()
    percent, count = _f(percent), _f(count)
    _sides(later, earlier, what)
    factor = float(percent) / 100 + (0 if how == "of" else 1)
    if again == _capital(earlier) and question == f"What was the number {later}?":
        return _found(walk(lambda y: y - factor * float(count), 0.0, 100_000.0))
    if again == _capital(later) and question == f"What was the number {earlier}?":
        return _found(walk(lambda x: factor * x - float(count), 0.0, 100_000.0))
    raise ValueError(f"unknown question: {question!r}")


def _solve_chain(q: Printed, story: str, question: str) -> list[str]:
    found = re.fullmatch(
        r"The number \\\(([abc])\\\) is (\d+)% of the number \\\(([abc])\\\), and "
        r"\\\(([abc])\\\) is (\d+)% of the number \\\(([abc])\\\)\.",
        story,
    )
    if not found:
        raise ValueError(f"unknown sentence: {story!r}")
    one, first, of_one, two, second, of_two = found.groups()
    # Each sentence says one number in terms of another. The end that no sentence gives is where
    # the chain starts.
    said = {one: (Fraction(int(first), 100), of_one), two: (Fraction(int(second), 100), of_two)}
    bottom = set("abc") - set(said)
    if len(said) != 2 or len(bottom) != 1:
        raise ValueError("not a chain")
    bottom = bottom.pop()
    asked, given = _match(
        r"Which expression gives \\\(([ac])\\\) in terms of \\\(([ac])\\\)\?", question
    ).groups()
    if asked == given or bottom not in (asked, given):
        raise ValueError("not the two ends of the chain")

    def value(name: str, start: int) -> Fraction:
        if name == bottom:
            return Fraction(start)
        share, other = said[name]
        return share * value(other, start)

    points = [{name: value(name, start) for name in "abc"} for start in (100, 340)]

    def holds(tex: str) -> bool:
        expr = mathread.read_expr(tex)
        return set(expr.variables) == {given} and all(
            expr.exact(**{given: point[given]}) == point[asked] for point in points
        )

    return exact_options(q, holds)


_PRICED = "|".join(re.escape(opening) for opening, _, _ in PRICED)


def _solve_apply(story: str, question: str) -> Fraction:
    opening, sign, start, noun, subject, way, percent = _match(
        rf"({_PRICED}) (\$?)N( members| trees|)\. The (price|number) goes (up|down) by N%\.",
        story,
    ).groups()
    start, percent = _f(start), _f(percent)
    row = next(row for row in PRICED if row[0] == opening)
    if (
        (sign, question) != row[1:]
        or (subject == "price") != bool(sign)
        or bool(noun) == bool(sign)
    ):
        raise ValueError("the sentence and the question do not fit")
    step = float(start) / 100 * (1 if way == "up" else -1)
    price = float(start)
    for _ in range(int(percent)):
        price += step
    return _found(price)


def _solve_factor(story: str, question: str) -> Fraction:
    _, way, percent = _match(
        rf"The price of ({'|'.join(THINGS)}) is (raised|lowered) by N%\.", story
    ).groups()
    if question != "The new price is the old price multiplied by what number?":
        raise ValueError(f"unknown question: {question!r}")
    new = 100 + (1 if way == "raised" else -1) * _f(percent)
    return _found(walk(lambda m: 100 * m - float(new), 0.0, 3.0))


def _solve_original(story: str, question: str) -> Fraction:
    things = "|".join(THINGS)
    shapes = (
        (rf"After N% off, (?:{things}) costs \$N\.", -1, "discount", "was"),
        (rf"The price of (?:{things}) has risen by N% and is now \$N\.", 1, "rise", "was"),
        (rf"With sales tax of N% added, (?:{things}) costs \$N\.", 1, "tax", "is"),
    )
    for pattern, way, name, verb in shapes:
        if found := re.fullmatch(pattern.replace("N", r"([\d,]+(?:\.\d\d)?)"), story):
            percent, after = _f(found[1]), _f(found[2])
            break
    else:
        raise ValueError(f"unknown sentence: {story!r}")
    if question != f"What {verb} its price before the {name}, in dollars?":
        raise ValueError(f"unknown question: {question!r}")
    factor = 1 + way * float(percent) / 100
    return _found(walk(lambda x: factor * x - float(after), 0.0, 100_000.0))


def _solve_expression(q: Printed, story: str, question: str) -> list[str]:
    if question != "Which expression gives the final amount, in dollars?":
        raise ValueError(f"unknown question: {question!r}")
    for signs, text in TWO.items():
        pattern = re.escape(text).replace(re.escape("{a}"), r"(\d+)")
        pattern = pattern.replace(re.escape("{b}"), r"(\d+)")
        if found := re.fullmatch(pattern, story):
            break
    else:
        raise ValueError(f"unknown sentence: {story!r}")
    points = []
    for start in (100, 260):
        amount = Fraction(start)
        for sign, percent in zip(signs, found.groups(), strict=True):
            amount += sign * amount * int(percent) / 100
        points.append((Fraction(start), amount))

    def holds(tex: str) -> bool:
        expr = mathread.read_expr(tex)
        return all(expr.exact(x=start) == amount for start, amount in points)

    return exact_options(q, holds)


def _solve_overall(story: str, question: str) -> Fraction:
    _, first, a, second, b = _match(
        rf"The price of ({'|'.join(MOVED)}) was (raised|lowered) by N%, and then the new price "
        r"was (raised|lowered) by N%\.",
        story,
    ).groups()
    way = _match(r"The final price is what percent (greater|less) than the original price\?",
                 question)[1]  # fmt: skip
    price = Fraction(100)
    for verb, percent in ((first, a), (second, b)):
        price += price * _f(percent) / 100 * (1 if verb == "raised" else -1)
    if price == 100 or (price > 100) != (way == "greater"):
        raise ValueError("the question names the wrong direction")
    return abs(price - 100)


def _solve_missing(story: str, question: str) -> Fraction:
    _, first, a, second, net, way = _match(
        rf"The price of ({'|'.join(MOVED)}) was (raised|lowered) by N%, and then the new price "
        r"was (raised|lowered) by a second percent\. The final price is N% (greater|less) than "
        r"the original price\.",
        story,
    ).groups()
    if question != f"By what percent was the price {second} the second time?":
        raise ValueError(f"unknown question: {question!r}")
    middle = 100 + float(_f(a)) * (1 if first == "raised" else -1)
    end = 100 + float(_f(net)) * (1 if way == "greater" else -1)
    turn = 1 if second == "raised" else -1
    return _found(walk(lambda p: middle * (1 + turn * p / 100) - end, 0.0, 100.0))


def solve_parts(q: Printed):
    story, question = q.stem[0]["text"], plain_text(q.stem[-1:])
    if " of the number \\(b\\)" in story:
        return _solve_chain(q, story, question)
    if " the number was " in story:
        key = _solve_greater(story, question)
    elif " went from " in story:
        key = _solve_change(story, question)
    elif ", which is " in story:
        key = _solve_whole(story, question)
    elif question.startswith("What percent"):
        key = _solve_what_percent(story, question)
    else:
        key = _solve_part(story, question)
    return key


def solve_changes(q: Printed):
    story, question = q.stem[0]["text"], plain_text(q.stem[-1:])
    if question.startswith("Which expression"):
        return _solve_expression(q, story, question)
    if " by a second percent." in story:
        key = _solve_missing(story, question)
    elif " and then the new price was " in story:
        key = _solve_overall(story, question)
    elif " multiplied by what number?" in question:
        key = _solve_factor(story, question)
    elif " goes " in story and " by " in story and "one year" not in story:
        key = _solve_apply(story, question)
    else:
        key = _solve_original(story, question)
    return key


# -- checks of the hand-written questions ------------------------------------------


def _printed(q, story: str, question: str) -> list[str]:
    """The groups of the first block and of the question line, both of which must be known."""
    first = q.stem[0]["long_description" if q.stem[0]["type"] == "figure" else "text"]
    return [*_match(story, first).groups(), *_match(question, plain_text(q.stem[-1:])).groups()]


def _how_many_more(q) -> Fraction:
    """s01: the two groups are counted one commuter at a time."""
    people, first, second = map(
        _f,
        _printed(
            q,
            r"A survey asked N commuters how they travel to work\. Of them, N% named a bicycle "
            r"and N% named a bus\.",
            r"How many more of the commuters named a bicycle than a bus\?",
        ),
    )
    counted = {name: sum(1 for k in range(int(people)) if k % 100 < share)
               for name, share in (("bicycle", first), ("bus", second))}  # fmt: skip
    return Fraction(counted["bicycle"] - counted["bus"])


def _members(q) -> str:
    """s02: each statement is tried with a membership of 2,000 and of 6,000 last year."""
    (factor,) = _printed(
        q,
        r"The equation \\\(n = (1\.15)m\\\) gives the number of members \\\(n\\\) that a gym has "
        r"this year in terms of the number \\\(m\\\) that it had last year\.",
        r"Which statement is true\?",
    )
    shapes = {
        r"The gym has N% more members this year than it had last year\.": lambda m, n, p: (
            n == m + m * p
        ),
        r"The gym has N% as many members this year as it had last year\.": lambda m, n, p: (
            n == m * p
        ),
        r"The gym had N% fewer members last year than it has this year\.": lambda m, n, p: (
            m == n - n * p
        ),
    }

    def true(content) -> bool:
        text = plain_text(content)
        for pattern, holds in shapes.items():
            if found := re.fullmatch(pattern.replace("N", r"(\d+)"), text):
                share = Fraction(int(found[1]), 100)
                return all(holds(m, m * Fraction(factor), share) for m in (2000, 6000))
        raise ValueError(f"unknown statement: {text!r}")

    (found,) = [ident for ident, content in q.options.items() if true(content)]
    return found


def _office(q) -> Fraction:
    """s03: the office share is walked up until the two departments give the whole."""
    warehouse, cycling, overall = map(
        _f,
        _printed(
            q,
            r"At a company, N% of the employees work in the warehouse and the rest work in the "
            r"office\. Of the warehouse employees, N% cycle to work\. Of all the employees, N% "
            r"cycle to work\.",
            r"What percent of the office employees cycle to work\?",
        ),
    )
    return _found(
        walk(
            lambda p: (
                float(warehouse) * float(cycling)
                + (100 - float(warehouse)) * p
                - 100 * float(overall)
            ),
            0.0,
            100.0,
        )
    )


def _fastest(q) -> str:
    """s04: each town's later population as a multiple of the earlier one."""
    _printed(
        q,
        r"The table shows the populations of four towns in two years\.",
        r"Which town had the greatest percent increase in population\?",
    )
    (table,) = [block for block in q.stem if block["type"] == "table"]
    if table["columns"] != ["Town", "2015", "2025"]:
        raise ValueError("another table")
    growth = {town: _f(late) / _f(early) for town, early, late in table["rows"]}
    best = max(growth, key=growth.get)
    (found,) = [i for i, content in q.options.items() if plain_text(content) == best]
    return found


def _lent_more(q) -> Fraction:
    """s05: January's bar is stretched until it is April's."""
    values = dict(
        zip(
            ("January", "February", "March", "April"),
            map(
                _f,
                _printed(
                    q,
                    r"The vertical axis is books lent, from 0 to 180 in steps of 30\. "
                    r"The bars show January N, February N, March N and April N\.",
                    r"The number of books lent in April was what percent greater than the number "
                    r"lent in January\?",
                ),
            ),
            strict=True,
        )
    )
    return _found(
        walk(
            lambda p: float(values["January"]) * (1 + p / 100) - float(values["April"]), 0.0, 200.0
        )
    )


def _sale(q) -> str:
    """s06: each statement is tried with a regular price of 50 and of 120."""
    (left,) = _printed(
        q,
        r"After a sale begins, a shirt costs N% of its regular price\.",
        r"Which statement is true\?",
    )
    shapes = {
        r"The shirt is N% off\.": lambda full, now, p: now == full - full * p,
        r"The shirt now costs N% of its regular price\.": lambda full, now, p: now == full * p,
        r"The regular price is N% more than the sale price\.": lambda full, now, p: (
            full == now + now * p
        ),
    }

    def true(content) -> bool:
        text = plain_text(content)
        for pattern, holds in shapes.items():
            if found := re.fullmatch(pattern.replace("N", r"(\d+)"), text):
                share = Fraction(int(found[1]), 100)
                return all(holds(full, full * _f(left) / 100, share) for full in (50, 120))
        raise ValueError(f"unknown statement: {text!r}")

    (found,) = [ident for ident, content in q.options.items() if true(content)]
    return found


def _restore(q) -> Fraction:
    """s07: the rise is walked up until a price of 100 is back."""
    (cut,) = _printed(
        q,
        r"A store lowered the price of a chair by N%\. Later it wants to sell the chair at the "
        r"earlier price again\.",
        r"By what percent must it raise the lowered price\?",
    )
    low = 100 - float(_f(cut))
    return _found(walk(lambda p: low * (1 + p / 100) - 100, 0.0, 200.0))


CHECKS = {
    "s01": _how_many_more,
    "s02": _members,
    "s03": _office,
    "s04": _fastest,
    "s05": _lent_more,
    "s06": _sale,
    "s07": _restore,
}

TEMPLATES = [
    Template(
        "t1",
        1,
        ("easy", "medium", "hard"),
        draw_parts,
        solve_parts,
        est_seconds=SECONDS,
        author=AUTHOR,
    ),
    Template(
        "t2",
        1,
        ("easy", "medium", "hard"),
        draw_changes,
        solve_changes,
        est_seconds=SECONDS,
        author=AUTHOR,
    ),
]
