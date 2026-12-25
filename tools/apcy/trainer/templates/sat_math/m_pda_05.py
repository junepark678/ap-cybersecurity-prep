r"""Probability and conditional probability.

``t1`` reads a two-way table: the chance of one property or of two together (easy); a chance within
a group, within those who lack a property, or of either of two properties (medium); which statement
a fraction answers, and a table with entries left blank (hard). ``t2`` works from chances: a count
from a probability and the chance that something is not drawn (easy); the chance after some items
are taken out, and a chance within a group turned into a chance within the whole (medium); how many
to add to reach a chance, and two chances within groups put together (hard).

``draw`` chooses the counts and divides. The solvers rebuild the group member by member, count the
members that satisfy the words of the question, and, for a number to add, try each number in turn.
"""

from __future__ import annotations

import re
from fractions import Fraction
from random import Random

from apcy.trainer import distract
from apcy.trainer.template import (
    Draft,
    Printed,
    Reject,
    Template,
    math,
    paragraph,
    plain_text,
    table,
)
from apcy.trainer.templates.sat_math._measure import SECONDS, drawn, typed
from apcy.trainer.templates.sat_math._measure import match as _match
from apcy.trainer.templates.sat_math._measure import number as _f
from apcy.trainer.templates.sat_math._measure import tex as _d

SKILL = "sat-m-pda-05"
AUTHOR = "sonnet-5.6"  # of the templates; a blind solver is another line

# The words of one survey: the people, one of them, the two groups (plural, one with its article),
# the three things (column head, "takes the bus", "take the bus"), and what the table shows.
SURVEYS = (
    {
        "story": "The table shows how the juniors and seniors at a school get there.",
        "head": "Grade",
        "people": "students",
        "person": "student",
        "groups": (("Juniors", "juniors", "a junior"), ("Seniors", "seniors", "a senior")),
        "things": (
            ("Walk", "walks", "walk"),
            ("Bus", "takes the bus", "take the bus"),
            ("Car", "comes by car", "come by car"),
        ),
    },
    {
        "story": "The table shows the kind of book each member of a library club borrowed.",
        "head": "Member",
        "people": "members",
        "person": "member",
        "groups": (("Adults", "adults", "an adult"), ("Children", "children", "a child")),
        "things": (
            ("Fiction", "borrowed fiction", "borrowed fiction"),
            ("History", "borrowed history", "borrowed history"),
            ("Science", "borrowed science", "borrowed science"),
        ),
    },
    {
        "story": "The table shows when the members of a gym usually train.",
        "head": "Membership",
        "people": "members",
        "person": "member",
        "groups": (
            ("Monthly", "monthly members", "a monthly member"),
            ("Yearly", "yearly members", "a yearly member"),
        ),
        "things": (
            ("Morning", "trains in the morning", "train in the morning"),
            ("Afternoon", "trains in the afternoon", "train in the afternoon"),
            ("Evening", "trains in the evening", "train in the evening"),
        ),
    },
)


def _fits(value: Fraction) -> Fraction:
    """A fraction the entry box holds: five characters."""
    if len(str(value)) > 5 or not 0 < value < 1:
        raise Reject("a fraction that can be typed")
    return value


def _counts(rng: Random) -> tuple[dict, list[list[int]]]:
    survey = rng.choice(SURVEYS)
    cells = [[rng.randint(4, 24) for _ in range(3)] for _ in range(2)]
    if sum(map(sum, cells)) > 99:
        raise Reject("a small group")
    return survey, cells


def _rows(survey: dict, cells, hidden=()) -> list[list[str]]:
    names = [g[0] for g in survey["groups"]] + ["Total"]
    full = [[*row, sum(row)] for row in cells]
    full.append([sum(col) for col in zip(*full, strict=True)])
    return [
        [name, *("?" if (i, j) in hidden else str(v) for j, v in enumerate(row))]
        for i, (name, row) in enumerate(zip(names, full, strict=True))
    ]


def _shown(survey: dict, cells, hidden=()) -> dict:
    columns = [survey["head"], *(t[0] for t in survey["things"]), "Total"]
    return table(columns, _rows(survey, cells, hidden))


def _one_of(survey: dict) -> str:
    return f"One of the {survey['people']} is chosen at random."


def _ask(survey: dict, what: str) -> str:
    return f"What is the probability that the {survey['person']} {what}?"


def _totals(cells):
    rows = [sum(row) for row in cells]
    cols = [sum(col) for col in zip(*cells, strict=True)]
    return rows, cols, sum(rows)


def _frac(a: int, b: int) -> str:
    return rf"\frac{{{a}}}{{{b}}}"


# -- t1, easy: one property, or two together -----------------------------------------


def _marginal(rng: Random) -> Draft:
    survey, cells = _counts(rng)
    rows, cols, total = _totals(cells)
    j, i = rng.randrange(3), rng.randrange(2)
    if rng.random() < 0.6:
        what = survey["things"][j][1]
        count, partner = cols[j], cols[(j + 1) % 3]
        slip_row = (Fraction(cells[i][j], rows[i]), "This looks at one row only.", "wrong-base")
        label = f"column {survey['things'][j][0]}"
    else:
        what = f"is {survey['groups'][i][2]}"
        count, partner = rows[i], rows[1 - i]
        slip_row = (
            Fraction(cells[i][j], cols[j]),
            "This looks at one column only.",
            "wrong-base",
        )
        label = f"row {survey['groups'][i][0]}"
    key = _fits(Fraction(count, total))
    slips = [
        (
            Fraction(count, total - count),
            f"This compares the group with all the others. Divide by all {total}.",
            "wrong-base",
        ),
        (Fraction(partner, total), "This is the total of another group.", "wrong-part"),
        slip_row,
        (
            count,
            "This is the number in the group, not a probability. Divide by the number of "
            f"{survey['people']}.",
            "wrong-base",
        ),
    ]
    return Draft(
        stem=[
            paragraph(survey["story"]),
            _shown(survey, cells),
            paragraph(_one_of(survey)),
            paragraph(_ask(survey, what)),
        ],
        answer=typed(key, slips),
        explanation=[
            paragraph(f"The total of the {label} is {count}, out of {total}:"),
            math(_frac(count, total), display=True),
        ],
        identity=f"marginal {cells} {what}",
    )


def _joint(rng: Random) -> Draft:
    survey, cells = _counts(rng)
    rows, cols, total = _totals(cells)
    i, j = rng.randrange(2), rng.randrange(3)
    key = _fits(Fraction(cells[i][j], total))
    what = f"is {survey['groups'][i][2]} who {survey['things'][j][1]}"
    slips = [
        (
            Fraction(cells[i][j], rows[i]),
            f"This looks only at the {survey['groups'][i][1]}. The {survey['person']} was "
            "chosen from everyone.",
            "wrong-base",
        ),
        (
            Fraction(cells[i][j], cols[j]),
            f"This looks only at those who {survey['things'][j][2]}. The {survey['person']} was "
            "chosen from everyone.",
            "wrong-base",
        ),
        (
            Fraction(rows[i] + cols[j] - cells[i][j], total),
            'This counts either property. "Who" asks for both at once.',
            "wrong-part",
        ),
    ]
    return Draft(
        stem=[
            paragraph(survey["story"]),
            _shown(survey, cells),
            paragraph(_one_of(survey)),
            paragraph(_ask(survey, what)),
        ],
        answer=typed(key, slips),
        explanation=[
            paragraph(f"Only the cell with both counts, {cells[i][j]} out of {total}:"),
            math(_frac(cells[i][j], total), display=True),
        ],
        identity=f"joint {cells} {i} {j}",
    )


# -- t1, medium: within a group, within the others, either of two --------------------


def _given(rng: Random) -> Draft:
    survey, cells = _counts(rng)
    rows, cols, total = _totals(cells)
    i, j = rng.randrange(2), rng.randrange(3)
    group, thing = survey["groups"][i], survey["things"][j]
    by_group = rng.random() < 0.5
    base, other = (rows[i], cols[j]) if by_group else (cols[j], rows[i])
    key = _fits(Fraction(cells[i][j], base))
    who = group[1] if by_group else f"{survey['people']} who {thing[2]}"
    person = survey["person"]
    question = [
        f"One of the {who} is chosen at random.",
        f"What is the probability that this {person} "
        + (f"{thing[1]}?" if by_group else f"is {group[2]}?"),
    ]
    slips = [
        (
            Fraction(cells[i][j], total),
            f"This divides by everyone. The {person} is chosen from the {who} only.",
            "wrong-base",
        ),
        (
            Fraction(cells[i][j], other),
            "This takes the condition the other way round.",
            "reversed",
        ),
        (
            Fraction(base, total),
            f"This is the chance of choosing one of the {who} from everyone.",
            "wrong-part",
        ),
    ]
    return Draft(
        stem=[
            paragraph(survey["story"]),
            _shown(survey, cells),
            paragraph(question[0]),
            paragraph(question[1]),
        ],
        answer=typed(key, slips),
        explanation=[
            paragraph(f"There are {base} {who}, and {cells[i][j]} of them count:"),
            math(_frac(cells[i][j], base), display=True),
        ],
        identity=f"given {cells} {i} {j} {by_group}",
    )


def _without(rng: Random) -> Draft:
    survey, cells = _counts(rng)
    rows, cols, total = _totals(cells)
    i, j = rng.randrange(2), rng.randrange(3)
    group, thing = survey["groups"][i], survey["things"][j]
    base = total - cols[j]
    part = rows[i] - cells[i][j]
    key = _fits(Fraction(part, base))
    person = survey["person"]
    lack = {"walks": "walk", "takes the bus": "take the bus", "comes by car": "come by car"}
    negated = (
        f"do not {lack[thing[1]]}"
        if thing[1] in lack
        else f"did not borrow {thing[0].lower()}"
        if thing[1].startswith("borrowed")
        else f"do not {thing[2]}"
    )
    slips = [
        (
            Fraction(part, total),
            f"This divides by everyone. The {person} is chosen from those who {negated}.",
            "wrong-base",
        ),
        (
            Fraction(cells[i][j], cols[j]),
            f"This looks at those who {thing[2]}, not at those who {negated}.",
            "wrong-part",
        ),
        (
            Fraction(part, rows[i]),
            "This takes the condition the other way round.",
            "reversed",
        ),
        (
            Fraction(rows[i], base),
            f"Every one of the {group[1]} was counted, including those who {thing[2]}.",
            "wrong-part",
        ),
    ]
    return Draft(
        stem=[
            paragraph(survey["story"]),
            _shown(survey, cells),
            paragraph(f"One of the {survey['people']} who {negated} is chosen at random."),
            paragraph(f"What is the probability that this {person} is {group[2]}?"),
        ],
        answer=typed(key, slips),
        explanation=[
            paragraph(
                f"Those who {negated} number {total} - {cols[j]} = {base}, and {part} of them are "
                f"{group[1]}:"
            ),
            math(_frac(part, base), display=True),
        ],
        identity=f"without {cells} {i} {j}",
    )


def _either(rng: Random) -> Draft:
    survey, cells = _counts(rng)
    rows, cols, total = _totals(cells)
    i, j = rng.randrange(2), rng.randrange(3)
    group, thing = survey["groups"][i], survey["things"][j]
    both = cells[i][j]
    count = rows[i] + cols[j] - both
    key = _fits(Fraction(count, total))
    what = f"is {group[2]} or {thing[1]}, or both"
    slips = [
        (
            Fraction(rows[i] + cols[j], total),
            f"The {both} with both properties were counted twice.",
            "wrong-part",
        ),
        (
            Fraction(both, total),
            '"Or" takes in everyone with at least one of the two, not only those with both.',
            "wrong-part",
        ),
        (
            Fraction(count - both, total),
            '"Or both" keeps those who have both. They count once.',
            "wrong-part",
        ),
    ]
    return Draft(
        stem=[
            paragraph(survey["story"]),
            _shown(survey, cells),
            paragraph(_one_of(survey)),
            paragraph(_ask(survey, what)),
        ],
        answer=typed(key, slips),
        explanation=[
            paragraph(f"Add the two totals and take away the {both} counted in both:"),
            math(
                rf"\frac{{{rows[i]} + {cols[j]} - {both}}}{{{total}}} = {_frac(count, total)}",
                display=True,
            ),  # fmt: skip
        ],
        identity=f"either {cells} {i} {j}",
    )


# -- t1, hard: which statement a fraction answers, and a table with blanks -----------


def _statements(survey: dict, i: int, j: int) -> tuple[str, str, str, str]:
    group, thing, person = survey["groups"][i], survey["things"][j], survey["person"]
    return (
        f"One of the {group[1]} is chosen; the {person} {thing[1]}.",
        f"One of the {survey['people']} who {thing[2]} is chosen; the {person} is {group[2]}.",
        f"One of all the {survey['people']} is chosen; the {person} is {group[2]} who {thing[1]}.",
        f"One of all the {survey['people']} is chosen; the {person} {thing[1]}.",
    )


def _describe(rng: Random) -> Draft:
    survey, cells = _counts(rng)
    rows, cols, total = _totals(cells)
    i, j = rng.randrange(2), rng.randrange(3)
    values = (
        Fraction(cells[i][j], rows[i]),
        Fraction(cells[i][j], cols[j]),
        Fraction(cells[i][j], total),
        Fraction(cols[j], total),
    )
    if len(set(values)) != 4:
        raise Reject("four different chances")
    printed = (
        (cells[i][j], rows[i]),
        (cells[i][j], cols[j]),
        (cells[i][j], total),
        (cols[j], total),
    )
    right = rng.randrange(4)
    statements = _statements(survey, i, j)
    notes = [f"That probability is {a} out of {b}." for a, b in printed]
    wrong = [
        (statements[k], notes[k], "reversed" if {k, right} == {0, 1} else "wrong-base")
        for k in range(4)
        if k != right
    ]
    a, b = printed[right]
    return Draft(
        stem=[
            paragraph(survey["story"]),
            _shown(survey, cells),
            paragraph(f"For which choice below is the probability {a} out of {b}?"),
        ],
        answer=distract.choices(
            statements[right],
            wrong,
            why=f"The group chosen from has {b}, and {a} of them fit.",
        ),
        explanation=[
            paragraph(
                f"The bottom number, {b}, says whom the {survey['person']} is chosen from, and "
                f"the top number, {a}, how many of them fit."
            )
        ],
        identity=f"describe {cells} {i} {j} {right}",
    )


def _blanks(rng: Random) -> Draft:
    survey, cells = _counts(rng)
    rows, cols, total = _totals(cells)
    i, j = rng.randrange(2), rng.randrange(3)
    group, thing = survey["groups"][i], survey["things"][j]
    by_group = rng.random() < 0.5
    base, other = (rows[i], cols[j]) if by_group else (cols[j], rows[i])
    key = _fits(Fraction(cells[i][j], base))
    # the cell asked about and the total it is divided by are both left blank
    hidden = [(i, j), (i, 3) if by_group else (2, j)]
    who = group[1] if by_group else f"{survey['people']} who {thing[2]}"
    person = survey["person"]
    last = f"{thing[1]}?" if by_group else f"is {group[2]}?"
    slips = [
        (
            Fraction(cells[i][j], total),
            f"This divides by everyone. The {person} is chosen from the {who} only.",
            "wrong-base",
        ),
        (
            Fraction(cells[i][j], other),
            "This takes the condition the other way round.",
            "reversed",
        ),
        (
            Fraction(cells[1 - i][j], base),
            "The number in the other row was used. The blank has to be worked out from its own "
            "row or column.",
            "wrong-part",
        ),
    ]
    other_row = survey["groups"][1 - i][0]
    if by_group:
        work = (
            f"In column {thing[0]} the blank is {cols[j]} - {cells[1 - i][j]} = {cells[i][j]}. "
            f"The {group[0]} total is {total} - {rows[1 - i]} = {rows[i]}."
        )
    else:
        work = (
            f"In row {group[0]} the blank is {rows[i]} minus the other two, {cells[i][j]}. The "
            f"column total is {cells[i][j]} + {cells[1 - i][j]} = {cols[j]}, using row "
            f"{other_row}."
        )
    return Draft(
        stem=[
            paragraph(f"{survey['story']} Two entries are left blank."),
            _shown(survey, cells, hidden),
            paragraph(f"One of the {who} is chosen at random."),
            paragraph(f"What is the probability that this {person} {last}"),
        ],
        answer=typed(key, slips),
        explanation=[paragraph(work), math(_frac(cells[i][j], base), display=True)],
        identity=f"blanks {cells} {i} {j} {by_group}",
    )


T1 = {
    "easy": (_marginal, _joint),
    "medium": (_given, _without, _either),
    "hard": (_describe, _blanks),
}


def draw_table(rng: Random, level: str) -> Draft:
    return drawn(T1[level], rng)


# -- t2, easy: a count from a chance, and the chance of not --------------------------

# (the container, the items, three kinds)
BAGS = (
    ("A jar holds", "marbles", ("green", "red", "white")),
    ("A box holds", "pens", ("blue", "black", "red")),
    ("A basket holds", "apples", ("green", "red", "yellow")),
    ("A drawer holds", "socks", ("gray", "white", "black")),
)


def _count_from(rng: Random) -> Draft:
    opening, items, kinds = rng.choice(BAGS)
    kind = rng.choice(kinds)
    total = 20 * rng.randint(2, 9)
    percent = rng.choice((5, 15, 20, 30, 35, 45, 55, 65, 70, 85))
    count = total * percent // 100
    negated = rng.random() < 0.4
    story = (
        f"{opening} {total} {items}. The probability that one chosen at random is {kind} is "
        f"{_d(Fraction(percent, 100))}."
    )
    question = f"How many of the {items} are {'not ' if negated else ''}{kind}?"
    key = total - count if negated else count
    slips = [
        (
            count if negated else total - count,
            f"This is the number that are {'' if negated else 'not '}{kind}.",
            "wrong-part",
        ),
        (percent, f"{percent} is out of 100, but there are {total} {items}.", "wrong-base"),
        (
            total - percent,
            f"{percent} was taken away as a number of {items}.",
            "wrong-base",
        ),
    ]
    return Draft(
        stem=[paragraph(story), paragraph(question)],
        answer=typed(key, slips),
        explanation=[
            paragraph(f"The number that are {kind} is the probability times {total}:"),
            math(rf"{_d(Fraction(percent, 100))} \cdot {total} = {count}", display=True),
            *([paragraph(f"The rest, {total - count}, are not {kind}.")] if negated else []),
        ],
        identity=f"count {total} {percent} {negated}",
    )


def _not_kind(rng: Random) -> Draft:
    opening, items, kinds = rng.choice(BAGS)
    numbers = [rng.randint(3, 24) for _ in range(3)]
    total = sum(numbers)
    k = rng.randrange(3)
    either = rng.random() < 0.5
    other = (k + 1) % 3
    listing = f"{numbers[0]} {kinds[0]}, {numbers[1]} {kinds[1]}, and {numbers[2]} {kinds[2]}"
    story = f"{opening} {listing} {items}."
    if either:
        question = (
            f"One is chosen at random. What is the probability that it is {kinds[k]} or "
            f"{kinds[other]}?"
        )
        good = numbers[k] + numbers[other]
        wrong_one = Fraction(numbers[k] * numbers[other], total * total)
    else:
        question = f"One is chosen at random. What is the probability that it is not {kinds[k]}?"
        good = total - numbers[k]
        wrong_one = Fraction(numbers[k], total)
    key = _fits(Fraction(good, total))
    slips = [
        (
            wrong_one,
            "These two chances were multiplied. One item cannot be two colors at once."
            if either
            else f"This is the chance of {kinds[k]}. The question asks for the rest.",
            "wrong-part",
        ),
        (
            Fraction(good, total - good),
            "This compares the items that fit with those that do not. Divide by all of them.",
            "wrong-base",
        ),
        (
            Fraction(numbers[k], total) if either else Fraction(numbers[other], total),
            "Only one color was counted.",
            "wrong-part",
        ),
    ]
    return Draft(
        stem=[paragraph(story), paragraph(question)],
        answer=typed(key, slips),
        explanation=[
            paragraph(f"{good} of the {total} {items} fit:"),
            math(_frac(good, total), display=True),
        ],
        identity=f"not {numbers} {k} {either}",
    )


# -- t2, medium: after some are removed, and from a group to the whole ---------------


def _after(rng: Random) -> Draft:
    opening, items, kinds = rng.choice(BAGS)
    first, second = kinds[0], kinds[1]
    a, b = rng.randint(5, 24), rng.randint(5, 24)
    taken = rng.randint(2, min(a, b) - 2)
    from_first = rng.random() < 0.5
    asked_first = rng.random() < 0.5
    left_a, left_b = a - taken if from_first else a, b if from_first else b - taken
    story = (
        f"{opening} {a} {first} and {b} {second} {items}. Then {taken} "
        f"{first if from_first else second} ones are taken out and not put back."
    )
    asked = first if asked_first else second
    question = f"One of the rest is chosen at random. What is the probability that it is {asked}?"
    good = left_a if asked_first else left_b
    before = a if asked_first else b
    other = left_b if asked_first else left_a
    key = _fits(Fraction(good, left_a + left_b))
    slips = [
        (
            Fraction(before, a + b),
            "This is the chance before any were taken out.",
            "wrong-part",
        ),
        (
            Fraction(good, a + b),
            f"The total also changes: {taken} fewer {items} are left.",
            "wrong-base",
        ),
        (
            Fraction(good, other),
            "This compares the two kinds. Divide by all that are left.",
            "wrong-base",
        ),
        (
            Fraction(before, left_a + left_b),
            f"The number of {asked} ones was not updated.",
            "wrong-part",
        ),
    ]
    return Draft(
        stem=[paragraph(story), paragraph(question)],
        answer=typed(key, slips),
        explanation=[
            paragraph(
                f"Left: {left_a} {first} and {left_b} {second}, which is {left_a + left_b} in all."
            ),
            math(_frac(good, left_a + left_b), display=True),
        ],
        identity=f"after {a} {b} {taken} {from_first} {asked_first}",
    )


# (the story, the small group, what some of them do)
CLUBS = (
    ("A club has {n} members, and {a} of them are adults.", "adult", "plays chess"),
    ("A school has {n} students, and {a} of them are seniors.", "senior", "has a job"),
    ("A firm has {n} workers, and {a} of them are drivers.", "driver", "works nights"),
    ("A choir has {n} singers, and {a} of them are sopranos.", "soprano", "reads music"),
)


def _to_whole(rng: Random) -> Draft:
    text, one, does = rng.choice(CLUBS)
    n = rng.choice((40, 50, 60, 80, 100, 120, 150))
    a = rng.randrange(10, n - 9, 5)
    p = Fraction(rng.choice((2, 3, 4, 5, 6, 7, 8)), 10)
    both = a * p
    if both.denominator != 1:
        raise Reject("whole people")
    key = _fits(both / n)
    article = "an" if one[0] in "aeiou" else "a"
    story = (
        f"{text.format(n=n, a=a)} When one of the {one}s is chosen at random, the probability "
        f"that the {one} {does} is {_d(p)}."
    )
    question = (
        f"One person is chosen at random from the whole group. What is the probability that the "
        f"person is {article} {one} who {does}?"
    )
    slips = [
        (
            p,
            f"This is the chance among the {one}s only. The person is now chosen from all {n}.",
            "wrong-base",
        ),
        (
            p * Fraction(a, n) * a / n,
            f"The share of {one}s was used twice.",
            "wrong-part",
        ),
        (
            Fraction(a, n),
            f"This is the chance of choosing {article} {one}, whatever the {one} does.",
            "wrong-part",
        ),
        (both, f"This is the number of {one}s who fit. Divide by all {n}.", "wrong-base"),
    ]
    return Draft(
        stem=[paragraph(story), paragraph(question)],
        answer=typed(key, slips),
        explanation=[
            paragraph(f"{_d(p)} of the {a} {one}s is {both} people, out of {n} in all:"),
            math(_frac(int(both), n), display=True),
        ],
        identity=f"whole {n} {a} {p}",
    )


# -- t2, hard: how many to add, and two groups put together --------------------------


def _add(rng: Random) -> Draft:
    opening, items, kinds = rng.choice(BAGS)
    first, second = kinds[0], kinds[1]
    a, b = rng.randint(3, 18), rng.randint(6, 30)
    target = Fraction(rng.choice((2, 3, 4, 5, 6, 7, 8)), 10)
    needed = (target * (a + b) - a) / (1 - target)
    if needed.denominator != 1 or not 2 <= needed <= 60 or target <= Fraction(a, a + b):
        raise Reject("a whole number to add")
    key = int(needed)
    story = f"{opening} {a} {first} and {b} {second} {items}."
    question = (
        f"How many more {first} {items} must be added so that the probability of choosing "
        f"{'a ' + first} one at random is {_d(target)}?"
    )
    slips = [
        (
            target * (a + b) - a,
            "This adds to the kind asked for but keeps the old total. Each one added also "
            "raises the total.",
            "wrong-base",
        ),
        (
            key + a,
            f"This is the number of {first} ones afterwards, not the number added.",
            "wrong-part",
        ),
        (
            target * b - a,
            f"This makes the {first} ones {_d(target)} of the {second} ones, not of all.",
            "wrong-base",
        ),
    ]
    return Draft(
        stem=[paragraph(story), paragraph(question)],
        answer=typed(key, slips),
        explanation=[
            paragraph(f"Adding x {first} ones raises both numbers:"),
            math(rf"\frac{{{a} + x}}{{{a + b} + x}} = {_d(target)}", display=True),
            paragraph(f"Solving gives x = {key}."),
        ],
        identity=f"add {a} {b} {target}",
    )


# (the story, the two groups, what some of them do, what one does)
TWO_GROUPS = (
    (
        "A museum had {n} visitors, and {p} of them were students.",
        "students",
        "other visitors",
        "took the tour",
        "took the tour",
    ),  # fmt: skip
    (
        "A theater sold {n} tickets, and {p} of them went to members.",
        "members",
        "other buyers",
        "chose a balcony seat",
        "chose a balcony seat",
    ),  # fmt: skip
    (
        "A race had {n} runners, and {p} of them belonged to a club.",
        "club runners",
        "other runners",
        "finished in an hour",
        "finished in an hour",
    ),  # fmt: skip
)


def _two_groups(rng: Random) -> Draft:
    text, first, second, does, _ = rng.choice(TWO_GROUPS)
    n = rng.choice((100, 200, 300, 400))
    share = Fraction(rng.choice((2, 3, 4, 6, 7)), 10)
    q, r = Fraction(rng.choice((3, 4, 5, 6, 8, 9)), 10), Fraction(rng.choice((1, 2, 3)), 10)
    one, two = n * share * q, n * (1 - share) * r
    if one.denominator != 1 or two.denominator != 1 or q == r:
        raise Reject("whole people")
    percent = f"{_d(100 * share)}%"
    story = (
        f"{text.format(n=n, p=percent)} Of the {first}, {_d(100 * q)}% {does}, and of the "
        f"{second}, {_d(100 * r)}% did."
    )
    reverse = rng.random() < 0.5
    if reverse:
        question = (
            f"One of those who {does} is chosen at random. What is the probability that it is one "
            f"of the {first}?"
        )
        key = _fits(Fraction(one, one + two))
        slips = [
            (
                q,
                f"This is the chance that one of the {first} {does}, the other way round.",
                "reversed",
            ),
            (share * q, "This divides by everyone, not only by those who did.", "wrong-base"),
            (share, f"This is the share of {first} among everyone.", "wrong-part"),
        ]
        steps = [
            paragraph(
                f"Of the {first}, {one} did; of the {second}, {two} did. That is {one + two}:"
            ),
            math(_frac(int(one), int(one + two)), display=True),
        ]
    else:
        question = f"How many of all of them {does}?"
        key = int(one + two)
        slips = [
            (
                n * (q + r) / 2,
                "The two percents were averaged. The groups are not the same size.",
                "wrong-part",
            ),
            (n * (q + r), "The two percents belong to different groups.", "wrong-base"),
            (one, f"This counts only the {first}.", "wrong-part"),
        ]
        steps = [
            paragraph("Find each group's count and add:"),
            math(
                rf"{_d(n * share)} \cdot {_d(q)} + {_d(n * (1 - share))} \cdot {_d(r)} = {key}",
                display=True,
            ),
        ]
    return Draft(
        stem=[paragraph(story), paragraph(question)],
        answer=typed(key, slips),
        explanation=steps,
        identity=f"two {n} {share} {q} {r} {reverse}",
    )


T2 = {
    "easy": (_count_from, _not_kind),
    "medium": (_after, _to_whole),
    "hard": (_add, _two_groups),
}


def draw_chances(rng: Random, level: str) -> Draft:
    return drawn(T2[level], rng)


# -- solvers ------------------------------------------------------------------------


def _members(q: Printed) -> tuple[dict, list[tuple[int, int]]]:
    """Each person as (group, thing), rebuilt from whatever cells the table prints."""
    (block,) = [b for b in q.stem if b["type"] == "table"]
    survey = next(s for s in SURVEYS if [s["head"], *(t[0] for t in s["things"]), "Total"]
                  == block["columns"])  # fmt: skip
    if [r[0] for r in block["rows"]] != [g[0] for g in survey["groups"]] + ["Total"]:
        raise ValueError("other rows")
    grid = [[None if c == "?" else int(c) for c in row[1:]] for row in block["rows"]]
    # every row and every column is some parts and their total; fill any with one hole
    lines = [([(i, 0), (i, 1), (i, 2)], (i, 3)) for i in range(3)]
    lines += [([(0, j), (1, j)], (2, j)) for j in range(4)]
    for _ in range(3):
        for parts, whole in lines:
            cells = [*parts, whole]
            holes = [(i, j) for i, j in cells if grid[i][j] is None]
            if len(holes) != 1:
                continue
            known = [grid[i][j] for i, j in parts if grid[i][j] is not None]
            i, j = holes[0]
            grid[i][j] = sum(known) if holes[0] == whole else grid[whole[0]][whole[1]] - sum(known)
    if any(v is None for row in grid for v in row):
        raise ValueError("the table cannot be filled")
    for i in range(3):
        if sum(grid[i][:3]) != grid[i][3]:
            raise ValueError("a row does not add up")
    for j in range(4):
        if grid[0][j] + grid[1][j] != grid[2][j]:
            raise ValueError("a column does not add up")
    people = [(i, j) for i in range(2) for j in range(3) for _ in range(grid[i][j])]
    return survey, people


def _count(people, fits, among=lambda p: True) -> Fraction:
    pool = [p for p in people if among(p)]
    return Fraction(sum(1 for p in pool if fits(p)), len(pool))


def _condition(survey: dict, words: str):
    """The test a piece of the printed words stands for."""
    lack = {"walks": "walk", "takes the bus": "take the bus", "comes by car": "come by car"}
    for i, (_, plural, one) in enumerate(survey["groups"]):
        if words in (plural, f"is {one}"):
            return lambda p, i=i: p[0] == i
    for j, (head, does, plural) in enumerate(survey["things"]):
        not_words = (
            f"do not {lack[does]}"
            if does in lack
            else f"did not borrow {head.lower()}"
            if does.startswith("borrowed")
            else f"do not {plural}"
        )
        if words in (does, f"{survey['people']} who {plural}"):
            return lambda p, j=j: p[1] == j
        if words == f"{survey['people']} who {not_words}":
            return lambda p, j=j: p[1] != j
    raise ValueError(f"unknown words: {words!r}")


def _solve_table(q: Printed):
    survey, people = _members(q)
    first = q.stem[0]["text"]
    if first not in (survey["story"], f"{survey['story']} Two entries are left blank."):
        raise ValueError("another story")
    lines = [plain_text([b]) for b in q.stem[2:]]
    person = survey["person"]
    if lines[0].startswith("For which choice below"):
        asked = r"For which choice below is the probability (\d+) out of (\d+)\?"
        wanted = re.fullmatch(asked, lines[0])
        if not wanted:
            raise ValueError("another question")
        target = Fraction(int(wanted[1]), int(wanted[2]))

        def chance(text: str) -> Fraction:
            everyone = rf"One of all the {survey['people']} is chosen; the {person} (.+)\."
            if found := re.fullmatch(everyone, text):
                words = found[1]
                if joint := re.fullmatch(r"(is .+?) who (.+)", words):
                    one, two = _condition(survey, joint[1]), _condition(survey, joint[2])
                    return _count(people, lambda p: one(p) and two(p))
                return _count(people, _condition(survey, words))
            found = re.fullmatch(rf"One of the (.+) is chosen; the {person} (.+)\.", text)
            if not found:
                raise ValueError(f"unknown choice: {text!r}")
            return _count(people, _condition(survey, found[2]), _condition(survey, found[1]))

        return [ident for ident, content in q.options if chance(plain_text(content)) == target]
    if lines[0] == _one_of(survey):
        found = re.fullmatch(rf"What is the probability that the {person} (.+)\?", lines[1])
        words = found[1]
        if joint := re.fullmatch(r"(is .+?) who (.+)", words):
            one, two = _condition(survey, joint[1]), _condition(survey, joint[2])
            return _count(people, lambda p: one(p) and two(p))
        if joint := re.fullmatch(r"(is .+?) or (.+), or both", words):
            one, two = _condition(survey, joint[1]), _condition(survey, joint[2])
            return _count(people, lambda p: one(p) or two(p))
        return _count(people, _condition(survey, words))
    pool = _match(r"One of the (.+) is chosen at random\.", lines[0])[1]
    words = _match(rf"What is the probability that this {person} (.+)\?", lines[1])[1]
    return _count(people, _condition(survey, words), _condition(survey, pool))


_OPENINGS = "|".join(row[0] for row in BAGS)


def _bag(opening: str, items: str, kind: str) -> tuple[str, ...]:
    for row in BAGS:
        if row[:2] == (opening, items) and kind in row[2]:
            return row[2]
    raise ValueError(f"no such collection: {opening} {kind} {items}")


def _solve_count(story: str, question: str) -> Fraction:
    opening, total, items, kind, chance = _match(
        rf"({_OPENINGS}) N (\w+)\. The probability that one chosen at random is (\w+) is N\.",
        story,
    ).groups()
    _bag(opening, items, kind)
    negated = _match(rf"How many of the {items} are (not )?{kind}\?", question)[1]
    total, chance = int(total), _f(chance)
    (count,) = [k for k in range(total + 1) if Fraction(k, total) == chance]
    return Fraction(total - count if negated else count)


def _solve_not(story: str, question: str) -> Fraction:
    opening, x, one, y, two, z, three, items = _match(
        rf"({_OPENINGS}) N (\w+), N (\w+), and N (\w+) (\w+)\.", story
    ).groups()
    if _bag(opening, items, one) != (one, two, three):
        raise ValueError("other kinds")
    bag = [one] * int(x) + [two] * int(y) + [three] * int(z)
    found = _match(
        r"One is chosen at random\. What is the probability that it is "
        r"(not )?(\w+)(?: or (\w+))?\?",
        question,
    )
    negated, first, second = found.groups()
    if first not in (one, two, three) or (negated and second):
        raise ValueError("another question")
    good = [c for c in bag if (c != first) == bool(negated) or c == second]
    return Fraction(len(good), len(bag))


def _solve_after(story: str, question: str) -> Fraction:
    opening, a, first, b, second, items, taken, which = _match(
        rf"({_OPENINGS}) N (\w+) and N (\w+) (\w+)\. Then N (\w+) ones are taken out and not put "
        r"back\.",
        story,
    ).groups()
    _bag(opening, items, first)
    asked = _match(
        r"One of the rest is chosen at random\. What is the probability that it is (\w+)\?",
        question,
    )[1]
    bag = [first] * int(a) + [second] * int(b)
    for _ in range(int(taken)):
        bag.remove(which)
    if asked not in (first, second):
        raise ValueError("another kind")
    return Fraction(bag.count(asked), len(bag))


def _solve_whole(story: str, question: str) -> Fraction:
    for text, one, does in CLUBS:
        pattern = re.escape(text).replace(re.escape("{n}"), r"(\d+)")
        pattern = pattern.replace(re.escape("{a}"), r"(\d+)")
        rest = (
            rf" When one of the {one}s is chosen at random, the probability that the {one} "
            rf"{does} is ([\d.]+)\."
        )
        if found := re.fullmatch(pattern + rest, story):
            break
    else:
        raise ValueError(f"unknown sentence: {story!r}")
    n, a, p = int(found[1]), int(found[2]), _f(found[3])
    article = "an" if one[0] in "aeiou" else "a"
    if question != (
        "One person is chosen at random from the whole group. What is the probability that the "
        f"person is {article} {one} who {does}?"
    ):
        raise ValueError("another question")
    people = [(k < a, k < a * p) for k in range(n)]
    return Fraction(sum(1 for small, yes in people if small and yes), n)


def _solve_add(story: str, question: str) -> Fraction:
    opening, a, first, b, second, items = _match(
        rf"({_OPENINGS}) N (\w+) and N (\w+) (\w+)\.", story
    ).groups()
    _bag(opening, items, first)
    added = _match(
        rf"How many more {first} {items} must be added so that the probability of choosing a "
        rf"{first} one at random is N\?",
        question,
    )[1]
    a, b, target = int(a), int(b), _f(added)
    (count,) = [k for k in range(0, 500) if Fraction(a + k, a + b + k) == target]
    return Fraction(count)


def _solve_two(story: str, question: str) -> Fraction:
    for text, first, second, does, _ in TWO_GROUPS:
        pattern = re.escape(text).replace(re.escape("{n}"), r"(\d+)")
        pattern = pattern.replace(re.escape("{p}"), r"(\d+)%")
        rest = rf" Of the {first}, (\d+)% {does}, and of the {second}, (\d+)% did\."
        if found := re.fullmatch(pattern + rest, story):
            break
    else:
        raise ValueError(f"unknown sentence: {story!r}")
    n, share, q, r = map(int, found.groups())
    people = []
    for k in range(n):
        inside = k < n * share // 100
        index = k if inside else k - n * share // 100
        size = n * share // 100 if inside else n - n * share // 100
        people.append((inside, index < size * (q if inside else r) // 100))
    did = [inside for inside, yes in people if yes]
    if question == f"How many of all of them {does}?":
        return Fraction(len(did))
    if question == (
        f"One of those who {does} is chosen at random. What is the probability that it is one of "
        f"the {first}?"
    ):
        return Fraction(sum(did), len(did))
    raise ValueError("another question")


def solve_table(q: Printed):
    return _solve_table(q)


def solve_chances(q: Printed):
    story, question = q.stem[0]["text"], plain_text(q.stem[-1:])
    if " When one of the " in story:
        return _solve_whole(story, question)
    if " Of the " in story:
        return _solve_two(story, question)
    if " are taken out " in story or " ones are taken out " in story:
        return _solve_after(story, question)
    if question.startswith("How many more "):
        return _solve_add(story, question)
    if " The probability that one " in story:
        return _solve_count(story, question)
    return _solve_not(story, question)


# -- checks of the hand-written questions ------------------------------------------


def _words_of(q) -> str:
    return " ".join(plain_text([b]) for b in q.stem if b["type"] == "paragraph")


def _summer(q) -> Fraction:
    """s01: one card for each student, by the bars."""
    spring, summer, autumn, winter = map(
        int,
        _match(
            r"The vertical axis is the number of students, from 0 to 14\. The bars show Spring N, "
            r"Summer N, Autumn N and Winter N\.",
            q.stem[0]["long_description"],
        ).groups(),
    )
    _match(
        r"One of these students is chosen at random\. What is the probability that the student’s "
        r"favorite season is summer\?",
        _words_of(q),
    )
    cards = ["spring"] * spring + ["summer"] * summer + ["autumn"] * autumn + ["winter"] * winter
    return Fraction(cards.count("summer"), len(cards))


def _multiples(q) -> Fraction:
    """s02: the numbers are gone through one by one."""
    low, high, yes, no = map(
        int,
        _match(
            r"A whole number from N to N is chosen at random\. What is the probability that it is "
            r"a multiple of N but not a multiple of N\?",
            _words_of(q),
        ).groups(),
    )
    numbers = range(low, high + 1)
    return Fraction(sum(1 for k in numbers if k % yes == 0 and k % no), len(numbers))


def _passed(q) -> str:
    """s03: the two shares from the table; the option must name the group with the larger one."""
    _match(
        r"Students prepared for a test in one of two ways\. The table shows how many passed\. A "
        r"student is chosen at random from each group\. Which group gives the greater probability "
        r"of choosing a student who passed\?",
        _words_of(q),
    )
    (table,) = [b for b in q.stem if b["type"] == "table"]
    shares = {row[0]: Fraction(int(row[1]), int(row[1]) + int(row[2])) for row in table["rows"]}
    best = max(shares, key=shares.get)
    if len(set(shares.values())) != 2:
        raise ValueError("equal shares")
    (found,) = [
        ident
        for ident, content in q.options.items()
        if plain_text(content).startswith(f"The {best.lower()}, because ")
        and "a greater share than" in plain_text(content)
    ]
    return found


def _neither(q) -> Fraction:
    """s04: eighty people are laid out and marked."""
    total, one, two, both = map(
        int,
        _match(
            r"Of N people at a community center, N play an instrument, N play a sport, and N do "
            r"both\. One of the \d+ is chosen at random\. What is the probability that the person "
            r"does neither\?",
            _words_of(q),
        ).groups(),
    )
    music = set(range(one))
    sport = set(range(one - both, one - both + two))
    if len(music & sport) != both or max(music | sport) >= total:
        raise ValueError("the counts cannot be")
    return Fraction(total - len(music | sport), total)


def _walkers(q) -> Fraction:
    """s05: three hundred students, sorted."""
    bus, seniors = map(
        int,
        _match(
            r"At a school, N% of the students ride a bus, and one third of those who ride a bus "
            r"are seniors\. Seniors are N% of all the students\. What fraction of the students who "
            r"do not ride a bus are seniors\?",
            _words_of(q),
        ).groups(),
    )
    riders = 300 * bus // 100
    all_seniors = 300 * seniors // 100
    return Fraction(all_seniors - riders // 3, 300 - riders)


def _positive(q) -> Fraction:
    """s06: the people are listed with what they have and how they tested."""
    total, have, true_positive, false_positive = map(
        _f,
        _match(
            r"Of N people tested for a condition, N have it\. The test comes out positive for N of "
            r"the people who have it and for N of the people who do not\. One of the people whose "
            r"test came out positive is chosen at random\. What is the probability that this "
            r"person has the condition\?",
            _words_of(q),
        ).groups(),
    )
    people = [(k < have, k < true_positive) for k in range(int(have))]
    people += [(False, k < false_positive) for k in range(int(total - have))]
    positive = [has for has, tested in people if tested]
    return Fraction(sum(positive), len(positive))


def _whole_chips(q) -> str:
    """s07: a total works when some whole number of red chips makes the probability."""
    top, bottom = map(
        int,
        _match(
            r"A bag holds only red and blue chips\. The probability that a chip chosen at random "
            r"is red is \\\(\\frac\{N\}\{N\}\\\)\. Which of these could be the total number of "
            r"chips in the bag\?",
            _words_of(q),
        ).groups(),
    )
    target = Fraction(top, bottom)

    def possible(total: int) -> bool:
        return any(Fraction(red, total) == target for red in range(total + 1))

    (found,) = [i for i, content in q.options.items() if possible(int(plain_text(content)))]
    return found


CHECKS = {
    "s01": _summer,
    "s02": _multiples,
    "s03": _passed,
    "s04": _neither,
    "s05": _walkers,
    "s06": _positive,
    "s07": _whole_chips,
}

TEMPLATES = [
    Template(
        "t1",
        1,
        ("easy", "medium", "hard"),
        draw_table,
        solve_table,
        est_seconds=SECONDS,
        author=AUTHOR,
    ),
    Template(
        "t2",
        1,
        ("easy", "medium", "hard"),
        draw_chances,
        solve_chances,
        est_seconds=SECONDS,
        author=AUTHOR,
    ),
]
