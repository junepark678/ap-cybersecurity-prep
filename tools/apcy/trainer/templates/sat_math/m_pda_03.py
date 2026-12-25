r"""One-variable data: center and spread.

``t1`` works from lists and summaries: the mean or the median of a short list (easy); a value that
gives a stated mean, and the mean of two groups together (medium); the value taken from or added to
a group when only the means are known, and the largest value a mean and a median allow (hard).
``t2`` works from tables and pairs of lists: the mode, range or total from a frequency table (easy);
a center from a frequency table, the mean after a value joins or leaves, and two lists compared by
mean and standard deviation (medium); a missing frequency from the mean or from the median (hard).

``draw`` starts from the answer or from the arithmetic of totals. The solvers read the printed
sentences and tables and go the other way: they list every value out, walk a value up until the
differences from the mean balance, or try every possibility in turn.
"""

from __future__ import annotations

import re
from collections import Counter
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
from apcy.trainer.templates.sat_math._measure import SECONDS, drawn, exact, picks, typed, walk
from apcy.trainer.templates.sat_math._measure import match as _match
from apcy.trainer.templates.sat_math._measure import number as _f
from apcy.trainer.templates.sat_math._measure import tex as _d
from apcy.trainer.templates.sat_math._measure import words as _n

SKILL = "sat-m-pda-03"
AUTHOR = "sonnet-5.6"  # of the templates; a blind solver is another line

# (the sentence with the values, the plural noun, the smallest and largest value)
LISTS = (
    ("The numbers of pages a reader finished on {n} evenings were {values}.", "page counts", 8, 45),
    (
        "The high temperatures, in degrees Celsius, on {n} days were {values}.",
        "temperatures",
        9,
        34,
    ),
    ("The lengths, in centimeters, of {n} leaves are {values}.", "lengths", 4, 26),
    ("The scores of {n} teams in a trivia contest were {values}.", "scores", 21, 60),
)


def _listing(values) -> str:
    words = [str(v) for v in values]
    return ", ".join(words[:-1]) + f", and {words[-1]}"


def _mean(values) -> Fraction:
    return Fraction(sum(values), len(values))


def _median(values) -> Fraction:
    ordered = sorted(values)
    middle = len(ordered) // 2
    if len(ordered) % 2:
        return Fraction(ordered[middle])
    return Fraction(ordered[middle - 1] + ordered[middle], 2)


def _short(value: Fraction) -> None:
    if (value * 100).denominator != 1:
        raise Reject("a short decimal")


# -- t1, easy: mean or median of a list ----------------------------------------------


def _list(rng: Random, count: int) -> tuple:
    text, noun, low, high = rng.choice(LISTS)
    values = [rng.randint(low, high) for _ in range(count)]
    if len(set(values)) < count - 1:
        raise Reject("mostly different values")
    story = text.format(n=count, values=_listing(values))
    return story, noun, values


def _mean_list(rng: Random) -> Draft:
    count = rng.choice((5, 6, 8))
    story, noun, values = _list(rng, count)
    key = _mean(values)
    _short(key)
    if key == _median(values):
        raise Reject("the mean and the median must differ")
    total = sum(values)
    question = f"What is the mean of these {noun}?"
    slips = [
        (
            _median(values),
            f"This is the median, the middle value. The mean is the total divided by {count}.",
            "center-mixed",
        ),
        (
            Fraction(total, count - 1),
            f"The total was divided by {count - 1}. There are {count} values.",
            "wrong-count",
        ),
        (total, "This is the total of the values. Divide it by how many there are.", "wrong-count"),
    ]
    return Draft(
        stem=[paragraph(story), paragraph(question)],
        answer=typed(key, slips),
        explanation=[
            paragraph(f"The {count} values add to {total}:"),
            math(rf"{total} \div {count} = {_d(key)}", display=True),
        ],
        identity=f"mean {sorted(values)}",
    )


@picks
def _median_list(rng: Random) -> Draft:
    count = rng.choice((5, 6, 7, 8))
    story, noun, values = _list(rng, count)
    key = _median(values)
    ordered = sorted(values)
    half = count // 2
    printed_middle = (
        Fraction(values[half]) if count % 2 else Fraction(values[half - 1] + values[half], 2)
    )
    if printed_middle == key:
        raise Reject("the list must need sorting")
    question = f"What is the median of these {noun}?"
    slips = [
        (
            printed_middle,
            "This is the middle of the list as it is printed. Put the values in order first.",
            "not-sorted",
        ),
        (
            _mean(values),
            "This is the mean. The median is the middle value of the ordered list.",
            "center-mixed",
        ),
    ]
    if not count % 2:
        slips += [
            (
                ordered[half - 1],
                "There are two middle values. The median is halfway between them.",
                "not-sorted",
            ),
            (
                ordered[half],
                "There are two middle values. The median is halfway between them.",
                "not-sorted",
            ),
        ]
    shown = ", ".join(str(v) for v in ordered)
    how = (
        f"the value in place {half + 1}"
        if count % 2
        else f"halfway between the values in places {half} and {half + 1}"
    )
    return Draft(
        stem=[paragraph(story), paragraph(question)],
        answer=typed(key, slips),
        explanation=[paragraph(f"In order: {shown}. With {count} values, the median is {how}.")],
        identity=f"median {values}",
    )


# -- t1, medium: the missing value, and two groups -----------------------------------


def _missing_value(rng: Random) -> Draft:
    count = rng.choice((4, 5, 6))
    mean = rng.randint(62, 88)
    others = [rng.randint(mean - 18, mean + 12) for _ in range(count - 1)]
    last = mean * count - sum(others)
    if not 40 <= last <= 100 or last == mean:
        raise Reject("a score")
    story = (
        f"A student takes {count} tests with a mean score of {mean}. The scores on the first "
        f"{count - 1} tests are {_listing(others)}."
    )
    question = f"What is the score on test number {count}?"
    average = Fraction(sum(others), count - 1)
    slips = [
        (
            mean,
            f"{mean} is the mean of all {count} tests, not the score on one of them.",
            "center-mixed",
        ),
        (
            2 * mean - average,
            f"This balances the mean of the first {count - 1} as if it were one score. The "
            f"{count - 1} tests together count {count - 1} times.",
            "wrong-count",
        ),
        (average, f"This is the mean of the first {count - 1} tests.", "center-mixed"),
    ]
    return Draft(
        stem=[paragraph(story), paragraph(question)],
        answer=typed(last, slips),
        explanation=[
            paragraph(
                f"All {count} scores add to {count} times {mean}, which is {count * mean}. Take "
                f"away the first {count - 1}, which add to {sum(others)}:"
            ),
            math(rf"{count * mean} - {sum(others)} = {last}", display=True),
        ],
        identity=f"missing {mean} {sorted(others)}",
    )


def _combined(rng: Random) -> Draft:
    first, second = rng.sample((8, 12, 15, 16, 20, 24, 25, 30), 2)
    a, b = rng.sample(range(62, 90), 2)
    total = first + second
    key = Fraction(first * a + second * b, total)
    _short(key)
    if (key * 10).denominator != 1 or abs(a - b) < 4:
        raise Reject("a short mean")
    story = (
        f"A morning class of {first} students has a mean score of {a} on a test. An afternoon "
        f"class of {second} students has a mean score of {b} on the same test."
    )
    question = "What is the mean score of all the students in both classes?"
    slips = [
        (
            Fraction(a + b, 2),
            "The two means were averaged. The classes are not the same size, so they do not count "
            "equally.",
            "wrong-count",
        ),
        (
            Fraction(second * a + first * b, total),
            "Each mean was weighted by the size of the other class.",
            "wrong-count",
        ),
        (
            Fraction(first * a + second * b, max(first, second)),
            "The total was divided by one class size. Divide by all the students.",
            "wrong-count",
        ),
    ]
    return Draft(
        stem=[paragraph(story), paragraph(question)],
        answer=typed(key, slips),
        explanation=[
            paragraph("Find the total of all scores, then divide by all the students:"),
            math(rf"\frac{{{first} \cdot {a} + {second} \cdot {b}}}{{{total}}} = {_d(key)}", True),
        ],
        identity=f"combined {first} {a} {second} {b}",
    )


# -- t1, hard: a value known only by the means, and the largest a set can hold --------


def _removed(rng: Random) -> Draft:
    count = rng.randint(6, 12)
    mean = rng.randint(14, 48)
    move = rng.choice((-4, -3, -2, 2, 3, 4))
    gone = rng.random() < 0.6
    other = mean + move
    size = count - 1 if gone else count + 1
    value = count * mean - size * other if gone else size * other - count * mean
    if not 2 <= value <= 150 or abs(value - mean) < 6:
        raise Reject("a value that can be a parcel")
    change = (
        f"One parcel is then taken off the shelf, and the mean mass of the {size} parcels left is "
        f"{other} kilograms."
        if gone
        else "One more parcel is then put on the shelf, and the mean mass of the "
        f"{size} parcels is {other} kilograms."
    )
    story = f"The mean mass of {count} parcels on a shelf is {mean} kilograms. {change}"
    question = (
        "What is the mass, in kilograms, of the parcel that was taken off?"
        if gone
        else "What is the mass, in kilograms, of the parcel that was put on?"
    )
    slips = [
        (
            abs(mean - other),
            "This is the change in the mean. One parcel changes the total for all the others too.",
            "center-mixed",
        ),
        (
            abs(count * mean - count * other),
            f"Both totals used {count} parcels. After the change there are {size}.",
            "wrong-count",
        ),
        (
            mean + count * ((mean - other) if gone else (other - mean)),
            "The change in the mean was counted for the wrong number of parcels.",
            "wrong-count",
        ),
        (other, "This is the new mean, not the mass of one parcel.", "center-mixed"),
    ]
    first_total, second_total = count * mean, size * other
    high, low = max(first_total, second_total), min(first_total, second_total)
    return Draft(
        stem=[paragraph(story), paragraph(question)],
        answer=typed(value, slips),
        explanation=[
            paragraph(
                f"The totals are {count} times {mean}, which is {first_total}, and {size} times "
                f"{other}, which is {second_total}. The parcel is the difference:"
            ),
            math(rf"{high} - {low} = {value}", display=True),
        ],
        identity=f"removed {count} {mean} {other} {gone}",
    )


def _greatest(rng: Random) -> Draft:
    different = rng.random() < 0.6
    mean = rng.randint(20, 60)
    median = rng.randint(5, mean + 8)
    if different:
        key = 5 * mean - 1 - 2 - median - (median + 1)
        smallest = f"1, 2, {median}, and {median + 1}"
    else:
        key = 5 * mean - 1 - 1 - median - median
        smallest = f"1, 1, {median}, and {median}"
    if key <= median + 1:
        raise Reject("a largest value")
    kind = "different positive whole numbers" if different else "positive whole numbers"
    note = "" if different else " Some of them may be equal."
    story = f"A list holds 5 {kind}. Their mean is {mean} and their median is {median}.{note}"
    question = "What is the greatest possible value of the largest number in the list?"
    slips = [
        (
            5 * mean - 2 - 2 * median,
            "This lets two numbers be equal. The numbers must all be different.",
            None,
        )
        if different
        else (
            5 * mean - 4 - 2 * median,
            "This keeps the numbers different. They may be equal here, so the small ones can be 1.",
            None,
        ),
        (
            5 * mean - (10 if different else 4),
            "The median was not used. The third number in order must be the median.",
            "center-mixed",
        ),
        (
            5 * mean - median,
            "Only the median was taken from the total. The other four numbers are positive too, "
            "and two of them are at or above the median.",
            "wrong-count",
        ),
        (
            5 * mean - (3 if different else 2) - median,
            "This leaves out the fourth number in order. It has to be at least the median too.",
            None,
        ),
    ]
    return Draft(
        stem=[paragraph(story), paragraph(question)],
        answer=typed(key, slips),
        explanation=[
            paragraph(
                f"The five numbers add to {5 * mean}. Make the other four as small as possible: "
                f"{smallest}."
            ),
            math(
                rf"{5 * mean} - ({smallest.replace(', and ', ' + ').replace(', ', ' + ')}) = {key}",
                display=True,
            ),  # fmt: skip
        ],
        identity=f"greatest {mean} {median} {different}",
    )


T1 = {
    "easy": (_mean_list, _median_list),
    "medium": (_missing_value, _combined),
    "hard": (_removed, _greatest),
}


def draw_lists(rng: Random, level: str) -> Draft:
    return drawn(T1[level], rng)


# -- t2, easy: what a frequency table says ------------------------------------------

# (the sentence, the value column, the count column, the noun of the values)
COUNTED = (
    ("The table shows how many pets each student in a class has.", "Pets", "Students", "pets"),
    (
        "The table shows how many goals a team scored in each of its matches.",
        "Goals",
        "Matches",
        "goals",
    ),  # fmt: skip
    (
        "The table shows how many books each member of a club read last month.",
        "Books",
        "Members",
        "books",
    ),  # fmt: skip
    (
        "The table shows how many siblings each runner on a team has.",
        "Siblings",
        "Runners",
        "siblings",
    ),  # fmt: skip
)


def _rows(rng: Random, length: int, start: int) -> list[tuple[int, int]]:
    counts = [rng.randint(1, 9) for _ in range(length)]
    return [(start + i, c) for i, c in enumerate(counts)]


def _sheet(value_name: str, count_name: str, rows) -> dict:
    return table([value_name, count_name], [[str(v), str(c)] for v, c in rows])


def _expand(rows) -> list[int]:
    return [v for v, c in rows for _ in range(c)]


@picks
def _mode_or_range(rng: Random) -> Draft:
    text, values, counts, noun = rng.choice(COUNTED)
    asks_mode = rng.random() < 0.5
    if asks_mode:
        rows = _rows(rng, 5, rng.choice((0, 1)))
    else:
        # Rows of other lengths and with gaps, or every range would be the same number.
        found = sorted(rng.sample(range(1, 10), rng.choice((4, 5, 6))))
        rows = [(value, rng.randint(1, 9)) for value in found]
    top = max(c for _, c in rows)
    if [c for _, c in rows].count(top) != 1:
        raise Reject("one mode")
    mode = next(v for v, c in rows if c == top)
    spread = rows[-1][0] - rows[0][0]
    if asks_mode:
        if mode == top or mode == rows[2][0]:
            raise Reject("the mode must differ from its count and the middle row")
        question = f"What is the mode of the numbers of {noun}?"
        key = mode
        slips = [
            (
                top,
                f"{top} is how many times the value occurs. The mode is the value itself.",
                "count-or-value",
            ),
            (
                rows[2][0],
                "This is the middle row. The mode is the value that occurs most often.",
                "center-mixed",
            ),
        ]
        why = [paragraph(f"The largest count is {top}, in the row for {mode}.")]
    else:
        low, high = min(c for _, c in rows), top
        question = f"What is the range of the numbers of {noun}?"
        key = spread
        slips = [
            (
                high - low,
                "This is the range of the counts. The range is for the values.",
                "count-or-value",
            ),
            (
                rows[-1][0],
                f"This is the largest number of {noun}. Take away the smallest.",
                "center-mixed",
            ),
            (
                len(rows) - 1,
                "This goes by the number of rows. The range is the largest value minus the "
                "smallest.",
                "center-mixed",
            ),
        ]
        why = [
            paragraph(f"The values run from {rows[0][0]} to {rows[-1][0]}:"),
            math(f"{rows[-1][0]} - {rows[0][0]} = {spread}", display=True),
        ]
    return Draft(
        stem=[paragraph(text), _sheet(values, counts, rows), paragraph(question)],
        answer=typed(key, slips, minimum=1),
        explanation=why,
        identity=f"mode {rows} {question}",
    )


def _total(rng: Random) -> Draft:
    text, values, counts, noun = rng.choice(COUNTED)
    rows = _rows(rng, 5, rng.choice((0, 1)))
    key = sum(v * c for v, c in rows)
    question = f"How many {noun} are counted in all?"
    slips = [
        (
            sum(c for _, c in rows),
            f"This counts the {counts.lower()}, not the {noun}.",
            "count-or-value",
        ),
        (
            sum(v for v, _ in rows),
            "The values were added once each. Each value counts as often as its row says.",
            "wrong-count",
        ),
        (
            sum(v + c for v, c in rows),
            "Each value was added to its count. Multiply them.",
            "count-or-value",
        ),
    ]
    terms = " + ".join(rf"{v} \cdot {c}" for v, c in rows if v)
    return Draft(
        stem=[paragraph(text), _sheet(values, counts, rows), paragraph(question)],
        answer=typed(key, slips),
        explanation=[
            paragraph("Multiply each value by its count and add:"),
            math(rf"{terms} = {key}", display=True),
        ],
        identity=f"total {rows}",
    )


# -- t2, medium: a center from a table, a changed mean, two lists --------------------


@picks
def _center(rng: Random) -> Draft:
    text, values, counts, noun = rng.choice(COUNTED)
    rows = _rows(rng, 5, rng.choice((0, 1)))
    data = _expand(rows)
    size = len(data)
    middle = _median(data)
    listed = Fraction(rows[2][0])
    if rng.random() < 0.5:
        key = middle
        if key == listed:
            raise Reject("the median must not be the middle row")
        question = f"What is the median of the numbers of {noun}?"
        counted = sorted(c for _, c in rows)
        slips = [
            (
                listed,
                "This is the middle row. The median is the middle of all the values, each counted "
                "as often as its row says.",
                "wrong-count",
            ),
            (counted[2], "This is the median of the counts.", "count-or-value"),
            (_mean(data), "This is the mean of the values.", "center-mixed"),
        ]
        places = (
            f"the value in place {size // 2 + 1}"
            if size % 2
            else f"halfway between the values in places {size // 2} and {size // 2 + 1}"
        )
        why = [paragraph(f"There are {size} values, so the median is {places}: {_n(key)}.")]
    else:
        key = _mean(data)
        _short(key)
        if key == listed or key == middle:
            raise Reject("the mean must differ from the middle row and the median")
        question = f"What is the mean number of {noun}?"
        total = sum(data)
        slips = [
            (
                Fraction(sum(v for v, _ in rows), 5),
                "This averages the five listed values. Each value counts as often as its row says.",
                "wrong-count",
            ),
            (
                Fraction(total, 5),
                f"The total was divided by the 5 rows. Divide by all {size} values.",
                "wrong-count",
            ),
            (middle, "This is the median, the middle value.", "center-mixed"),
        ]
        why = [
            paragraph(f"The values add to {total}, and there are {size} of them:"),
            math(rf"{total} \div {size} = {_d(key)}", display=True),
        ]
    return Draft(
        stem=[paragraph(text), _sheet(values, counts, rows), paragraph(question)],
        answer=typed(key, slips),
        explanation=why,
        identity=f"center {rows} {question}",
    )


# (what is in the list, the unit words)
GROUPS = (
    ("parcels", "mass", "kilograms"),
    ("fish", "length", "centimeters"),
    ("phone calls", "length", "minutes"),
    ("plants", "height", "centimeters"),
)


def _changed_mean(rng: Random) -> Draft:
    thing, measure, unit = rng.choice(GROUPS)
    count = rng.randint(4, 15)
    mean = rng.randint(12, 60)
    joins = rng.random() < 0.55
    value = mean + rng.choice((-1, 1)) * rng.randint(3, 25)
    size = count + 1 if joins else count - 1
    key = Fraction(count * mean + (value if joins else -value), size)
    _short(key)
    if value <= 0 or key <= 0:
        raise Reject("a positive value")
    event = (
        f"Another one with a {measure} of {value} {unit} is added to the group."
        if joins
        else f"One with a {measure} of {value} {unit} is removed from the group."
    )
    story = f"The mean {measure} of {count} {thing} is {mean} {unit}. {event}"
    question = f"What is the mean {measure}, in {unit}, of the group now?"
    total = count * mean + (value if joins else -value)
    slips = [
        (
            Fraction(mean + value, 2),
            f"The old mean and the new value were averaged. The mean stands for {count} of them.",
            "wrong-count",
        ),
        (
            Fraction(total, count),
            f"The new total was divided by the old count. There are now {size}.",
            "wrong-count",
        ),
        (
            mean,
            "One value changed the total, so the mean changes unless it equals the mean.",
            "center-mixed",
        ),
    ]
    return Draft(
        stem=[paragraph(story), paragraph(question)],
        answer=typed(key, slips),
        explanation=[
            paragraph(f"The total was {count * mean}. It is now {total}, shared among {size}:"),
            math(rf"{total} \div {size} = {_d(key)}", display=True),
        ],
        identity=f"changed {count} {mean} {value} {joins}",
    )


def _spread(values) -> Fraction:
    center = _mean(values)
    return sum((Fraction(v) - center) ** 2 for v in values) / len(values)


# (the sentence, what one list belongs to)
PAIRED = (
    ("The numbers of calls answered at two help desks on 6 days are listed.", "Desk"),
    ("The numbers of loaves sold by two bakeries on 6 days are listed.", "Bakery"),
    ("The points scored by two teams in 6 games are listed.", "Team"),
    ("The minutes two buses were late on 6 mornings are listed.", "Bus"),
)


def _compare(rng: Random) -> Draft:
    text, what = rng.choice(PAIRED)
    mean_more, spread_more = rng.random() < 0.5, rng.random() < 0.5
    center = rng.randint(25, 45)
    shift = rng.randint(2, 4)
    first_center = center + (shift if mean_more else -shift)
    wide, narrow = rng.randint(8, 14), rng.randint(1, 4)

    def around(middle: int, reach: int) -> list[int]:
        half = [rng.randint(max(1, reach // 2), reach) for _ in range(2)] + [reach]
        values = [middle - h for h in half] + [middle + h for h in half]
        rng.shuffle(values)
        return values

    first = around(first_center, wide if spread_more else narrow)
    second = around(center, narrow if spread_more else wide)
    if min(first + second) < 1:
        raise Reject("counts")
    low, high = _spread(first), _spread(second)
    if max(low, high) < 3 * min(low, high):
        raise Reject("a clear difference in spread")

    def statement(mean_bigger: bool, spread_bigger: bool) -> str:
        return (
            f"{what} A has a {'greater' if mean_bigger else 'smaller'} mean and a "
            f"{'greater' if spread_bigger else 'smaller'} standard deviation than {what} B."
        )

    def note(mean_bigger: bool, spread_bigger: bool) -> str:
        wrong = []
        if mean_bigger != mean_more:
            wrong.append(
                f"the mean for {what} A is {_n(_mean(first))} and for {what} B is "
                f"{_n(_mean(second))}"
            )
        if spread_bigger != spread_more:
            wrong.append(
                f"the values for {what} A lie {'farther from' if spread_more else 'closer to'} "
                f"their mean than those for {what} B, so its standard deviation is "
                f"{'greater' if spread_more else 'smaller'}"
            )
        joined = ". Also, ".join(wrong)
        return joined[0].upper() + joined[1:] + "."

    wrong = [
        (statement(m, s), note(m, s), "center-mixed")
        for m in (True, False)
        for s in (True, False)
        if (m, s) != (mean_more, spread_more)
    ]
    story = [
        paragraph(text),
        paragraph(f"{what} A: {_listing(first)}"),
        paragraph(f"{what} B: {_listing(second)}"),
        paragraph("Which statement about the two lists is true?"),
    ]
    return Draft(
        stem=story,
        answer=distract.choices(
            statement(mean_more, spread_more),
            wrong,
            why=(
                f"The means are {_n(_mean(first))} and {_n(_mean(second))}, and the values for "
                f"{what} {'A' if spread_more else 'B'} are spread wider."
            ),
        ),
        explanation=[
            paragraph(
                f"Compare the means: {_n(_mean(first))} for {what} A and {_n(_mean(second))} for "
                f"{what} B."
            ),
            paragraph(
                "Then compare how far the values lie from their own mean. Farther apart means a "
                "greater standard deviation; no calculation of it is needed."
            ),
        ],
        identity=f"compare {sorted(first)} {sorted(second)}",
    )


# -- t2, hard: a missing frequency ---------------------------------------------------


def _missing_frequency(rng: Random) -> Draft:
    text, values, counts, noun = rng.choice(COUNTED)
    rows = _rows(rng, 5, rng.choice((0, 1)))
    gap = rng.randrange(5)
    value, hidden = rows[gap]
    data = _expand(rows)
    mean = _mean(data)
    _short(mean)
    if abs(Fraction(value) - mean) < Fraction(1, 2):
        raise Reject("a row away from the mean")
    shown = [(v, "k" if i == gap else str(c)) for i, (v, c) in enumerate(rows)]
    question = "What is the value of \\(k\\)?"
    stem = [
        paragraph(f"{text} One count is written as \\(k\\)."),
        table([values, counts], [[str(v), c] for v, c in shown]),
        paragraph(f"The mean number of {noun} is {_n(mean)}."),
        paragraph(question),
    ]
    known_total = sum(v * c for i, (v, c) in enumerate(rows) if i != gap)
    known_count = sum(c for i, (v, c) in enumerate(rows) if i != gap)
    slips = [
        (
            (mean * known_count - known_total) / value if value else 0,
            "The k values were left out of the number of values. They count in the total and in "
            "the number.",
            "wrong-count",
        ),
        (
            abs(mean * 5 - sum(v for i, (v, c) in enumerate(rows) if i != gap)),
            "This treats the table as 5 values. Each row stands for as many values as its count.",
            "wrong-count",
        ),
        (
            abs(known_total - mean * known_count),
            "This is how far the known values are from the mean in all. Each of the k values "
            f"makes up only the distance from {value} to the mean.",
            "count-or-value",
        ),
    ]
    slips = [row for row in slips if row[0] > 0 and row[0] != hidden]
    added = "" if not value else " + k" if value == 1 else f" + {value}k"
    return Draft(
        stem=stem,
        answer=typed(hidden, slips),
        explanation=[
            paragraph(
                f"The other rows hold {known_count} values that add to {known_total}. The total "
                f"over the number of values is the mean:"
            ),
            math(
                rf"\frac{{{known_total}{added}}}{{{known_count} + k}} = {_d(mean)}",
                display=True,
            ),
            paragraph(rf"Solving gives \(k = {hidden}\)."),
        ],
        identity=f"frequency {rows} {gap}",
    )


def _median_missing(rng: Random) -> Draft:
    text, values, counts, noun = rng.choice(COUNTED)
    start = rng.choice((0, 1))
    counts_shown = [rng.randint(2, 9) for _ in range(5)]
    rows = [(start + i, c) for i, c in enumerate(counts_shown)]
    greatest = rng.random() < 0.5
    gap = rng.choice((0, 4))
    median = rows[2][0]
    rest = [(v, c) for i, (v, c) in enumerate(rows) if i != gap]
    size = sum(c for _, c in rest)
    # k sits on one side of the median; count the known values as far as the median from the other
    within = sum(c for v, c in rest if (v <= median if gap == 4 else v >= median))
    beyond = sum(c for v, c in rest if (v < median if gap == 4 else v > median))
    high, low = 2 * within - 1 - size, 2 * beyond + 1 - size
    if low < 1 or high <= low:
        raise Reject("a run of counts")
    key, other = (high, low) if greatest else (low, high)
    if key < 2 or key - 1 == other:
        raise Reject("a run of counts")
    shown = [(v, "k" if i == gap else str(c)) for i, (v, c) in enumerate(rows)]
    question = f"What is the {'greatest' if greatest else 'least'} possible value of \\(k\\)?"
    stem = [
        paragraph(f"{text} One count is written as \\(k\\)."),
        table([values, counts], [[str(v), c] for v, c in shown]),
        paragraph(f"The median number of {noun} is {median}."),
        paragraph(question),
    ]
    step = 1 if greatest else -1
    slips = [
        (
            key + step,
            "Check this count: the two middle values then fall in different rows, and the median "
            f"is not {median}.",
            "not-sorted",
        ),
        (
            other,
            f"This is the {'least' if greatest else 'greatest'} count that works. The question "
            f"asks for the {'greatest' if greatest else 'least'}.",
            "center-mixed",
        ),
        (
            abs(sum(c for v, c in rest if v <= median) - sum(c for v, c in rest if v > median)),
            "The rows were compared without placing the median row. Count where the middle values "
            "fall.",
            "count-or-value",
        ),
    ]
    total = size + key
    return Draft(
        stem=stem,
        answer=typed(key, slips, minimum=1),
        explanation=[
            paragraph(
                f"The middle of the ordered list has to fall among the values equal to {median}."
            ),
            paragraph(
                f"With k = {key} there are {total} values and the middle one is still {median}; "
                f"with one {'more' if greatest else 'fewer'} it is not."
            ),
        ],
        identity=f"median {rows} {gap} {greatest}",
    )


T2 = {
    "easy": (_mode_or_range, _total),
    "medium": (_center, _changed_mean, _compare),
    "hard": (_missing_frequency, _median_missing),
}


def draw_tables(rng: Random, level: str) -> Draft:
    return drawn(T2[level], rng)


# -- solvers ------------------------------------------------------------------------


def _numbers(text: str) -> list[int]:
    return [int(v) for v in re.findall(r"\d+", text)]


def _listed(values: str) -> list[int]:
    if not re.fullmatch(r"(\d+, )+and \d+", values):
        raise ValueError(f"not a list: {values!r}")
    return _numbers(values)


def _found(value) -> Fraction:
    return exact(float(value))


def _solve_list(story: str, question: str) -> Fraction:
    for text, noun, _, _ in LISTS:
        pattern = re.escape(text).replace(re.escape("{n}"), r"(\d+)")
        pattern = pattern.replace(re.escape("{values}"), "(.+)")
        if found := re.fullmatch(pattern, story):
            break
    else:
        raise ValueError(f"unknown sentence: {story!r}")
    values = _listed(found[2])
    if len(values) != int(found[1]):
        raise ValueError("the list is not as long as stated")
    if question == f"What is the mean of these {noun}?":
        return _found(walk(lambda m: sum(v - m for v in values) * -1, 0.0, 1000.0))
    if question != f"What is the median of these {noun}?":
        raise ValueError(f"unknown question: {question!r}")
    ordered = sorted(values)
    while len(ordered) > 2:
        ordered = ordered[1:-1]
    return Fraction(sum(ordered), len(ordered))


def _solve_missing_value(story: str, question: str) -> Fraction:
    count, mean, first, others = _match(
        r"A student takes N tests with a mean score of N\. The scores on the first N tests are "
        r"(.+)\.",
        story,
    ).groups()
    count, mean, first = int(count), int(mean), int(first)
    values = _listed(others)
    if first != count - 1 or len(values) != first:
        raise ValueError("the counts do not agree")
    if question != f"What is the score on test number {count}?":
        raise ValueError(f"unknown question: {question!r}")
    return _found(walk(lambda x: sum(values) + x - mean * count, -1000.0, 1000.0))


def _solve_combined(story: str, question: str) -> Fraction:
    p, a, q, b = map(
        int,
        _match(
            r"A morning class of N students has a mean score of N on a test\. An afternoon class "
            r"of N students has a mean score of N on the same test\.",
            story,
        ).groups(),
    )
    if question != "What is the mean score of all the students in both classes?":
        raise ValueError(f"unknown question: {question!r}")
    return _mean([a] * p + [b] * q)


def _solve_removed(story: str, question: str) -> Fraction:
    found = _match(
        r"The mean mass of N parcels on a shelf is N kilograms\. (One parcel is then taken off "
        r"the shelf, and the mean mass of the N parcels left is N kilograms\.|One more parcel is "
        r"then put on the shelf, and the mean mass of the N parcels is N kilograms\.)",
        story,
    )
    count, mean = int(found[1]), int(found[2])
    change = found[3]
    size, other = _numbers(change)
    gone = "taken off" in change
    if size != (count - 1 if gone else count + 1):
        raise ValueError("the counts do not agree")
    way = "taken off" if gone else "put on"
    if question != f"What is the mass, in kilograms, of the parcel that was {way}?":
        raise ValueError(f"unknown question: {question!r}")
    before, after = [mean] * count, [other] * size
    value = abs(sum(before) - sum(after))
    if (sum(after) > sum(before)) == gone or value <= 0:
        raise ValueError("no parcel does that")
    return Fraction(value)


def _solve_greatest(story: str, question: str) -> Fraction:
    different, mean, median, note = _match(
        r"A list holds 5 (different )?positive whole numbers\. Their mean is N and their median "
        r"is N\.( Some of them may be equal\.)?",
        story,
    ).groups()
    if bool(different) == bool(note):
        raise ValueError("the story does not say whether numbers may repeat")
    if question != "What is the greatest possible value of the largest number in the list?":
        raise ValueError(f"unknown question: {question!r}")
    mean, median = int(mean), int(median)
    best = 0
    for a in range(1, median + 1):
        for b in range(a, median + 1):
            for d in range(median, median + 6):
                largest = 5 * mean - a - b - median - d
                if largest < d:
                    continue
                five = [a, b, median, d, largest]
                if different and len(set(five)) != 5:
                    continue
                best = max(best, largest)
    if not best:
        raise ValueError("no such list")
    return Fraction(best)


def _counted(q: Printed) -> tuple:
    (block,) = [b for b in q.stem if b["type"] == "table"]
    for text, values, counts, noun in COUNTED:
        if block["columns"] == [values, counts]:
            return text, noun, block["rows"]
    raise ValueError(f"unknown table: {block['columns']}")


def _solve_table(q: Printed) -> Fraction:
    text, noun, rows = _counted(q)
    story, question = q.stem[0]["text"], plain_text(q.stem[-1:])
    hidden = [i for i, row in enumerate(rows) if row[1] == "k"]
    if story != text + (" One count is written as \\(k\\)." if hidden else ""):
        raise ValueError(f"unknown sentence: {story!r}")
    pairs = [(int(v), c) for v, c in rows]
    if not hidden:
        data = [v for v, c in pairs for _ in range(int(c))]
        if question == f"What is the mode of the numbers of {noun}?":
            common = Counter(data).most_common(2)
            if common[0][1] == common[1][1]:
                raise ValueError("two modes")
            return Fraction(common[0][0])
        if question == f"What is the range of the numbers of {noun}?":
            return Fraction(max(data) - min(data))
        if question == f"How many {noun} are counted in all?":
            return Fraction(sum(data))
        if question == f"What is the median of the numbers of {noun}?":
            while len(data) > 2:
                data = data[1:-1]
            return Fraction(sum(data), len(data))
        if question == f"What is the mean number of {noun}?":
            return _found(walk(lambda m: -sum(v - m for v in data), -100.0, 1000.0))
        raise ValueError(f"unknown question: {question!r}")
    (gap,) = hidden

    def data_with(k: int) -> list[int]:
        return [v for i, (v, c) in enumerate(pairs) for _ in range(k if i == gap else int(c))]

    given = plain_text(q.stem[-2:-1])
    if found := re.fullmatch(rf"The mean number of {noun} is ([\d.]+)\.", given):
        if question != "What is the value of \\(k\\)?":
            raise ValueError(f"unknown question: {question!r}")
        target = _f(found[1])
        (k,) = [k for k in range(0, 500) if _mean(data_with(k) or [0]) == target]
        return Fraction(k)
    found = _match(rf"The median number of {noun} is N\.", given)
    way = _match(r"What is the (greatest|least) possible value of \\\(k\\\)\?", question)[1]
    fits = [k for k in range(0, 500) if _median(data_with(k)) == int(found[1])]
    if not fits or fits[-1] > 400:
        raise ValueError("no bound")
    return Fraction(fits[-1] if way == "greatest" else fits[0])


def _solve_changed_mean(story: str, question: str) -> Fraction:
    things = "|".join(row[0] for row in GROUPS)
    found = _match(
        rf"The mean (mass|length|height) of N ({things}) is N (kilograms|centimeters|minutes)\. "
        r"(Another one with a (mass|length|height) of N (kilograms|centimeters|minutes) is added "
        r"to the group\.|One with a (mass|length|height) of N (kilograms|centimeters|minutes) is "
        r"removed from the group\.)",
        story,
    )
    measure, count, thing, mean, unit = found.groups()[:5]
    if (thing, measure, unit) not in GROUPS:
        raise ValueError("no such group")
    joins = found[6].startswith("Another")
    words = found.groups()[6:9] if joins else found.groups()[9:12]
    if (words[0], words[2]) != (measure, unit):
        raise ValueError("another measure or unit")
    if question != f"What is the mean {measure}, in {unit}, of the group now?":
        raise ValueError(f"unknown question: {question!r}")
    values = [Fraction(int(mean))] * int(count)
    value = Fraction(int(words[1]))
    if joins:
        values.append(value)
    else:
        values = values[:-1]
        spare = Fraction(int(mean)) - value
        values = [v + spare / len(values) for v in values]
    return sum(values) / len(values)


def _solve_compare(q: Printed) -> list[str]:
    text, first, second, question = (plain_text([b]) for b in q.stem)
    what = next((what for story, what in PAIRED if story == text), None)
    if what is None or question != "Which statement about the two lists is true?":
        raise ValueError("unknown story")
    a = _listed(_match(rf"{what} A: (.+)", first)[1])
    b = _listed(_match(rf"{what} B: (.+)", second)[1])

    def center(values):
        return Fraction(sum(values), len(values))

    def distance(values):
        return sum((v - center(values)) ** 2 for v in values) / len(values)

    def holds(content) -> bool:
        mean, spread = _match(
            rf"{what} A has a (greater|smaller) mean and a (greater|smaller) standard deviation "
            rf"than {what} B\.",
            plain_text(content),
        ).groups()
        return (mean == "greater") == (center(a) > center(b)) and (spread == "greater") == (
            distance(a) > distance(b)
        )

    if center(a) == center(b) or distance(a) == distance(b):
        raise ValueError("neither is greater")
    return [ident for ident, content in q.options if holds(content)]


def solve_lists(q: Printed):
    story, question = q.stem[0]["text"], plain_text(q.stem[-1:])
    if " tests with a mean score of " in story:
        return _solve_missing_value(story, question)
    if " class of " in story:
        return _solve_combined(story, question)
    if " parcels on a shelf " in story:
        return _solve_removed(story, question)
    if story.startswith("A list holds "):
        return _solve_greatest(story, question)
    return _solve_list(story, question)


def solve_tables(q: Printed):
    story, question = q.stem[0]["text"], plain_text(q.stem[-1:])
    if question == "Which statement about the two lists is true?":
        return _solve_compare(q)
    if any(block["type"] == "table" for block in q.stem):
        return _solve_table(q)
    return _solve_changed_mean(story, question)


# -- checks of the hand-written questions ------------------------------------------


def _described(q) -> str:
    return q.stem[0]["long_description"]


def _asked(q, question: str) -> None:
    _match(question, plain_text(q.stem[-1:]))


def _option(q, test) -> str:
    (found,) = [ident for ident, content in q.options.items() if test(plain_text(content))]
    return found


def _siblings(q) -> Fraction:
    """s01: the students are lined up by their number of siblings and trimmed from both ends."""
    heights = _match(
        r"The horizontal axis is the number of siblings, 0 to 4\. The vertical axis is the number "
        r"of students, 0 to 10\. The bar heights are: 0 siblings N, 1 sibling N, 2 siblings N, 3 "
        r"siblings N, 4 siblings N\.",
        _described(q),
    ).groups()
    _asked(q, r"What is the median number of siblings of these students\?")
    line = [value for value, count in enumerate(heights) for _ in range(int(count))]
    while len(line) > 2:
        line = line[1:-1]
    return Fraction(sum(line), len(line))


def _groups(q) -> tuple[list[int], list[int]]:
    found = _match(
        r"The horizontal axis is the score, 1 to 5\. The vertical axis is the number of students, "
        r"0 to 10\. For scores 1 to 5 the Red group has N, N, N, N and N students, and the Blue "
        r"group has N, N, N, N and N students\.",
        _described(q),
    ).groups()
    return [int(v) for v in found[:5]], [int(v) for v in found[5:]]


def _wider(q) -> str:
    """s02: both variances are worked out, and the statement must name the larger."""
    _asked(
        q,
        r"Both groups have a mean score of 3\. Which statement about the standard deviations of "
        r"the scores is true\?",
    )
    spread = []
    for counts in _groups(q):
        scores = [score for score, n in zip(range(1, 6), counts, strict=True) for _ in range(n)]
        if _mean(scores) != 3:
            raise ValueError("the mean is not 3")
        spread.append(_spread(scores))
    red, blue = spread
    if red == blue:
        raise ValueError("equal spread")
    name = "Red" if red > blue else "Blue"
    return _option(q, lambda text: text.startswith(f"The {name} group’s is greater, because "))


def _shifted(q) -> str:
    """s03: a list and the list with 5 added are compared statistic by statistic."""
    _asked(q, r"Which statement describes how the statistics of the scores change\?")
    (amount,) = _match(
        r"A teacher adds N points to every score on a test\.", q.stem[0]["text"]
    ).groups()
    old = [61, 70, 74, 88, 97]
    new = [v + int(amount) for v in old]
    moved = {
        "mean": _mean(new) - _mean(old),
        "median": _median(new) - _median(old),
        "standard deviation": _spread(new) - _spread(old),
        "range": (max(new) - min(new)) - (max(old) - min(old)),
    }

    def true(text: str) -> bool:
        one, two, amount_said, three, four = _match(
            r"The (mean|standard deviation) and (median|standard deviation|range) go up by N; the "
            r"(standard deviation|median|mean) and (range|standard deviation|median) stay the "
            r"same\.",
            text,
        ).groups()
        rise = int(amount_said)
        return moved[one] == moved[two] == rise and moved[three] == moved[four] == 0

    return _option(q, true)


def _more_red(q) -> Fraction:
    """s04: the two bars at the asked score."""
    (score,) = _match(
        r"How many more students in the Red group than in the Blue group scored N\?",
        plain_text(q.stem[-1:]),
    ).groups()
    red, blue = _groups(q)
    return Fraction(red[int(score) - 1] - blue[int(score) - 1])


def _rows_of(q) -> list[tuple[int, int, int]]:
    (block,) = [b for b in q.stem if b["type"] == "table"]
    rows = []
    for span, count in block["rows"]:
        low, high = span.split("–")
        rows.append((int(low), int(high), int(count)))
    return rows


def _middle_time(q) -> str:
    """s05: the times are filled in at the low end of each row and at the high end, and the median
    must lie between the two medians."""
    _asked(q, r"Which of these could be the median of the 40 times, in minutes\?")
    rows = _rows_of(q)
    lows = [low for low, _, n in rows for _ in range(n)]
    highs = [high for _, high, n in rows for _ in range(n)]
    if len(lows) != 40:
        raise ValueError("not 40 runners")
    return _option(q, lambda text: _median(lows) <= int(text) <= _median(highs))


def _younger(q) -> Fraction:
    """s06: every member is given the youngest age the row allows."""
    (limit,) = _match(
        r"What is the greatest possible number of members who are younger than N\?",
        plain_text(q.stem[-1:]),
    ).groups()
    youngest = [low for low, _, n in _rows_of(q) for _ in range(n)]
    return Fraction(sum(1 for age in youngest if age < int(limit)))


def _corrected(q) -> Fraction:
    """s07: both means are worked out."""
    _asked(
        q,
        r"By how many dollars does the mean of the nine prices go up when it is corrected\?",
    )
    found = _match(
        r"The prices, in dollars, of nine used bikes are recorded as (.+)\. The last price should "
        r"have been N\.",
        q.stem[0]["text"],
    )
    recorded = _listed(found[1])
    right = [*recorded[:-1], int(found[2])]
    if len(recorded) != 9:
        raise ValueError("not nine prices")
    return _mean(right) - _mean(recorded)


CHECKS = {
    "s01": _siblings,
    "s02": _wider,
    "s03": _shifted,
    "s04": _more_red,
    "s05": _middle_time,
    "s06": _younger,
    "s07": _corrected,
}

TEMPLATES = [
    Template(
        "t1",
        1,
        ("easy", "medium", "hard"),
        draw_lists,
        solve_lists,
        est_seconds=SECONDS,
        author=AUTHOR,
    ),
    Template(
        "t2",
        1,
        ("easy", "medium", "hard"),
        draw_tables,
        solve_tables,
        est_seconds=SECONDS,
        author=AUTHOR,
    ),
]
