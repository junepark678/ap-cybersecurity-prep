"""Machine checks of the hand-written questions of sat-m-pda-07 added for issue #621.

Each reads every block of its question with a full match and works the answer out another way
than the explanation does.
"""

from __future__ import annotations

from fractions import Fraction

from apcy.trainer.templates.sat_math._measure import says
from apcy.trainer.templates.sat_math._written import choose, text


def _s14(q):
    n = says(
        q,
        "A town asked # of its adults which of three uses they would most like for an "
        "empty lot: # named a garden, # a skate park and # parking. A poster says that "
        "most of those asked named a garden.",
        "How many more of the # would have had to name a garden for the poster to be right?",
    )
    asked, garden, *_ = n
    return asked // 2 + 1 - garden


def _s17(q):
    n = says(
        q,
        "Cooking class | Passed the test | Did not pass / Took it | # | # / Did not take "
        "it | # | #",
        "The table shows the results of a food-safety test for a random sample of a city's "
        "cooks. A poster says that #% of the cooks who took the class passed.",
        "What percent of the cooks who took the class in fact passed?",
    )
    a, b, _, _, _ = n
    return a * 100 / (a + b)


def _s21(q):
    n = says(
        q,
        "A district has three high schools: Hale with # students, Moss with # and Reed "
        "with #. A researcher draws a random sample from the students of Hale and Moss "
        "only.",
        "To how many students of the district can the results reasonably be applied?",
    )
    first, second, third = n
    return first + second


def _s22(q):
    n = says(
        q,
        "In a charity drive, the # volunteers who phoned raised a mean of # dollars each, "
        "and the # who went door to door raised a mean of # dollars each.",
        "What is the least number of the volunteers who phoned that must have raised more "
        "than # dollars?",
    )
    _, phoned, _, _, mark = n
    return 1 if phoned > mark else 0


def _s23(q):
    n = says(
        q,
        "In a study of a new way to learn spelling, chance forms two groups, each of "
        "# volunteers, one for the new way and one for the old. Later, # more people who "
        "asked for the new way join its group.",
        "For how many of the people in the study was the way of learning decided by chance?",
    )
    each, late = n
    return 2 * each


def _s24(q):
    says(
        q,
        "Study | People | How they were found | Who decided the program / K | # | "
        "Volunteers | Chance / L | # | Random sample | The people / M | # | Volunteers | "
        "Chance / N | # | Random sample | The people",
        "The table describes four studies of whether a reading program raises scores. In "
        "how many of them can a higher score be called an effect of the program?",
    )
    rows = q.stem[0]["rows"]
    return Fraction(sum(row[3] == "Chance" for row in rows))


def _s25(q):
    says(
        q,
        "Study | How people were found | Who decided the hours of sleep / P | Random "
        "sample of a city's adults | The adults / Q | Adults who answered a poster | "
        "Chance / R | Adults who answered a poster | The adults / S | Random sample of a "
        "city's adults | No one; sleep was not recorded",
        "Which study can best support the claim that more sleep causes better memory in "
        "people like those studied?",
    )
    rows = q.stem[0]["rows"]
    right = [f"Study {row[0]}" for row in rows if row[2] == "Chance"]
    return choose(q, lambda c: [text(c)] == right)


def _s29(q):
    says(
        q,
        "Plan | How members are picked | Number asked / # | Random draw from members who "
        "visit on weekdays | # / # | Random draw from the full member list | # / # | "
        "Random draw from the members of the swim classes | # / # | Every member who fills "
        "in a card at the desk | #",
        "A gym wants to know what the members of its swim classes think of new pool hours. "
        "Which plan gives results that can best be applied to them?",
    )
    rows = q.stem[0]["rows"]
    right = [f"Plan {row[0]}" for row in rows if row[1].endswith("of the swim classes")]
    return choose(q, lambda c: [text(c)] == right)


def _s36(q):
    n = says(
        q,
        "Workers | Full time | Part time / Office | # | # / Warehouse | # | #",
        "A company draws a random sample from all of its part-time workers and asks about "
        "shift times.",
        "To how many workers can the results reasonably be applied?",
    )
    a, b, c, d = n
    return b + d


def _s37(q):
    n = says(
        q,
        "Group | How people were placed | Percent who improved / Tutoring | Chose it | #% "
        "/ Tutoring | By chance | #% / No tutoring | By chance | #%",
        "By how many percentage points did the share who improved rise in a way that the "
        "study can call an effect of tutoring?",
    )
    _, a, b = n
    return a - b


def _s38(q):
    n = says(
        q,
        "Horizontal axis: Group. Vertical axis: Number of people. Fell asleep sooner by "
        "group: Routine: #; Without: #. Did not by group: Routine: #; Without: #.",
        "Chance decided who followed the routine. By how many percentage points is the "
        "share who fell asleep sooner greater with the routine than without it, to the "
        "nearest whole number?",
    )
    a, b, c, d = n[:4]
    return Fraction(round(a * 100 / (a + c) - b * 100 / (b + d)))


def _s39(q):
    says(
        q,
        "Class | How the method was decided | Students / A | Coin toss for each student | "
        "# / B | Students chose | # / C | Coin toss for each student | # / D | Teacher "
        "placed the strongest | #",
        "For how many students was the method decided by chance?",
    )
    rows = q.stem[0]["rows"]
    return sum(Fraction(row[2]) for row in rows if row[1].startswith("Coin"))


def _s40(q):
    says(
        q,
        "Study | People | How they were found | Who decided the program / K | # | "
        "Volunteers | Chance / L | # | Random sample | The people / M | # | Random sample "
        "| Chance / N | # | Volunteers | The people",
        "How many people in all were in studies whose results can be applied to a larger "
        "group from which they were drawn?",
    )
    rows = q.stem[0]["rows"]
    return sum(Fraction(row[1]) for row in rows if row[2] == "Random sample")


def _s48(q):
    n = says(
        q,
        "A health office posts a call for volunteers. Of a city's adults, # sign up "
        "online and # by mail. The office drops the # sign-ups of people who live "
        "outside the city, then draws # of the rest at random and asks how often they"
        " see a dentist. The city has # adults.",
        "To how many adults can the results reasonably be applied?",
    )
    online, mail, outside, _, _ = n
    return online + mail - outside


def _s53(q):
    n = says(
        q,
        "Group | Method | Time of class | Percent who passed / # | New | Morning | #% / # "
        "| Old | Morning | #% / # | New | Evening | #% / # | Old | Evening | #%",
        "Students were placed in groups # to # by chance. In the evening classes, by how "
        "many percentage points does the share who passed differ between the methods?",
    )
    _, _, _, _, _, p3, _, p4 = n[:8]
    return p3 - p4


def _s54(q):
    says(
        q,
        "Study | Who decided | People in each group | Percent with fewer colds: vitamin | "
        "Percent with fewer colds: none / X | The people | # | #% | #% / Y | Chance | # | "
        "#% | #%",
        "By how many percentage points does the study that can show cause find that the "
        "vitamin helps?",
    )
    rows = q.stem[0]["rows"]
    row = next(r for r in rows if r[1] == "Chance")
    return Fraction(row[3].rstrip("%")) - Fraction(row[4].rstrip("%"))


def _s55(q):
    says(
        q,
        "Study | People | How they were found | Who decided the program / K | # | Random "
        "sample | The people / L | # | Volunteers | Chance / M | # | Random sample | "
        "Chance / N | # | Random sample | Chance / P | # | Volunteers | The people",
        "How many people in all were in studies that can show cause and can also apply "
        "that to the larger group from which the people were drawn?",
    )
    rows = q.stem[0]["rows"]
    return sum(Fraction(r[1]) for r in rows if r[2] == "Random sample" and r[3] == "Chance")


def _s56(q):
    says(
        q,
        "Age | Speaks a second language | Does not / Under # | # | # / # or over | # | #",
        "The table shows a random sample of a town's workers. A report points out that "
        "most of those in the sample who speak a second language are under #.",
        "By how many percentage points is a worker of # or over in the sample more likely "
        "than a worker under # to speak a second language?",
    )
    rows = q.stem[0]["rows"]
    a, b = Fraction(rows[0][1]), Fraction(rows[0][2])
    c, d = Fraction(rows[1][1]), Fraction(rows[1][2])
    return 100 * c / (c + d) - 100 * a / (a + b)


def _s58(q):
    says(
        q,
        "Study | How people were found | Who decided who exercised / # | Random sample of "
        "all adults of a county | Chance / # | Adults who answered a flyer | Chance / # | "
        "Random sample of all adults of a county | The adults / # | Adults who answered a "
        "flyer | The adults",
        "Which study supports a claim that exercise caused a change, but only for people "
        "like those who took part?",
    )
    rows = q.stem[0]["rows"]
    flyer = [r for r in rows if r[1].startswith("Adults who answered")]
    right = [f"Study {r[0]}" for r in flyer if r[2] == "Chance"]
    return choose(q, lambda c: [text(c)] == right)


CHECKS = {
    "s14": _s14,
    "s17": _s17,
    "s21": _s21,
    "s22": _s22,
    "s23": _s23,
    "s24": _s24,
    "s25": _s25,
    "s29": _s29,
    "s36": _s36,
    "s37": _s37,
    "s38": _s38,
    "s39": _s39,
    "s40": _s40,
    "s48": _s48,
    "s53": _s53,
    "s54": _s54,
    "s55": _s55,
    "s56": _s56,
    "s58": _s58,
}
