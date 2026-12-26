"""Machine checks of the hand-written questions of sat-m-pda-05 added for issue #621.

Each reads every block of its question with a full match and works the answer out another way
than the explanation does.
"""

from __future__ import annotations

import math
from fractions import Fraction

from apcy.trainer.templates.sat_math._measure import exact, says, walk
from apcy.trainer.templates.sat_math._written import choose, equals, text


def _s08(q):
    n = says(
        q,
        "A rectangle ABCD is cut by segment EF, with E on side AB and F on side DC, into a "
        "left rectangle AEFD and a right rectangle EBCF. Segment AE is labeled # and "
        "segment EB is labeled #.",
        "A point is chosen at random inside rectangle \\(ABCD\\). What is the probability "
        "that it lies inside rectangle \\(AEFD\\)?",
    )
    return n[0] / (n[0] + n[1])


def _s09(q):
    n = says(
        q,
        "A bag holds # red chips and # blue chips. One chip will be chosen at random.",
        "Which change makes the probability of choosing a red chip \\(\\frac{#}{#}\\)?",
    )
    red, blue = n[0], n[1]
    changes = {
        "Put in 4 more red chips": (4, 0),
        "Take out 2 blue chips": (0, -2),
        "Add 2 chips of each color": (2, 2),
        "Swap out 2 blue chips and bring in 6 red": (6, -2),
    }
    half = n[2] / n[3]

    def works(c):
        more_red, more_blue = changes[text(c)]
        return (red + more_red) / (red + more_red + blue + more_blue) == half

    return choose(q, works)


def _s10(q):
    n = says(
        q,
        "A team's next game can end in a win, a tie or a loss. The probability of a win is "
        "#, and the probability of a tie is #.",
        "What is the probability of a loss?",
    )
    return walk(lambda loss: float(n[0] + n[1]) + loss - 1, 0, 1)


def _s11(q):
    says(
        q,
        "Each letter of the word PROBABILITY is written on its own card, and one of the "
        "cards is chosen at random.",
        "What is the probability that the card shows a vowel (A, E, I, O or U)?",
    )
    word = "PROBABILITY"
    return Fraction(sum(letter in "AEIOU" for letter in word), len(word))


def _s12(q):
    n = says(
        q,
        "Number of bicycles | Probability / # | # / # | # / # | # / # or more | #",
        "The table gives the probabilities for the number of bicycles owned by a household "
        "chosen at random. What is the probability that the household owns at least # "
        "bicycles?",
    )
    assert n[-1] == 2
    return 1 - n[1] - n[3]


def _s13(q):
    n = says(
        q,
        "A spinner was spun # times, and it stopped on blue # times.",
        "Based on these results, how many times would it be expected to stop on blue in # spins?",
    )
    return n[1] / n[0] * n[2]


def _s14(q):
    n = says(
        q,
        "A cube with faces numbered # to # is rolled once, and each face is equally likely.",
        "Which of these results has a probability of \\(\\frac{#}{#}\\)?",
    )
    faces = range(int(n[0]), int(n[1]) + 1)
    events = {
        "5 or 6": lambda f: f in (5, 6),
        "An even number": lambda f: f % 2 == 0,
        "Less than 3 or more than 4": lambda f: f < 3 or f > 4,
        "A number divisible by 6": lambda f: f % 6 == 0,
    }

    chance = {name: Fraction(sum(map(rule, faces)), len(faces)) for name, rule in events.items()}
    return choose(q, lambda c: chance[text(c)] == n[2] / n[3])


def _s15(q):
    n = says(
        q,
        "Horizontal axis: Color. Vertical axis: Number of tiles. Tiles by color: Blue: #; "
        "Green: #; Red: #.",
        "A blue tile is taken out of the bag and not put back. Then one of the tiles left "
        "is chosen at random. What is the probability that it is blue?",
    )
    return (n[0] - 1) / (n[0] + n[1] + n[2] - 1)


def _s16(q):
    n = says(
        q,
        "Grade | Students | Percent in a club / # | # | #% / # | # | #%",
        "One of these # students is chosen at random. What is the probability that the "
        "student is not in a club?",
    )
    _, ten, share_ten, _, eleven, share_eleven, total = n
    assert ten + eleven == total
    outside = ten - ten * share_ten / 100 + eleven - eleven * share_eleven / 100
    return equals(q, outside / total)


def _s17(q):
    n = says(
        q,
        "Two circles have the same center O. Point A lies on the smaller circle, and "
        "segment OA is labeled #. Point B lies on the larger circle, and segment OB is "
        "labeled #.",
        "A point is chosen at random inside the larger circle. What is the probability "
        "that it is outside the smaller circle?",
    )
    small, large = n[0], n[1]
    return equals(q, (large**2 - small**2) / large**2)


def _s18(q):
    n = says(
        q,
        "A whole number from # to # is chosen at random, and it turns out to be even.",
        "What is the probability that it is a multiple of #?",
    )
    low, high, kind = n
    even = [k for k in range(int(low), int(high) + 1) if k % 2 == 0]
    return Fraction(sum(k % int(kind) == 0 for k in even), len(even))


def _s19(q):
    n = says(
        q,
        "A company has # employees, and # of them cycle to work. When one of those who "
        "cycle is chosen at random, the probability that this person wears glasses is #.",
        "When one of all # employees is chosen at random, what is the probability that the "
        "person cycles to work and does not wear glasses?",
    )
    return n[1] * (1 - n[2]) / n[0]


def _s20(q):
    n = says(
        q,
        "A spinner stops on red, blue or green. It is twice as likely to stop on red as on "
        "blue, and the probability that it stops on green is #.",
        "What is the probability that it stops on red?",
    )
    green = n[0]
    blue = walk(lambda b: 3 * b + float(green) - 1, 0, 1)
    return exact(2 * blue)


def _s21(q):
    says(
        q,
        "A box holds only red, green and blue buttons. There are twice as many red buttons "
        "as green buttons, and three times as many blue buttons as red buttons.",
        "One button is chosen at random from the box. What is the probability that it is red?",
    )
    green = 1
    red = 2 * green
    blue = 3 * red
    return Fraction(red, green + red + blue)


def _s22(q):
    n = says(
        q,
        "Size | Vanilla | Chocolate / Small | # | # / Large | # | #",
        "The table gives the share of all the customers of a stand who bought each kind of "
        "cone. A customer who bought a small cone is chosen at random. What is the "
        "probability that the cone was vanilla?",
    )
    a, b, c, d = n
    assert a + b + c + d == 1
    return equals(q, a / (a + b))


def _s23(q):
    n = says(
        q,
        "A box holds red, blue and green pens. The probability that a pen chosen at random "
        "is red is \\(\\frac{#}{#}\\), and the probability that it is blue is "
        "\\(\\frac{#}{#}\\). The box holds # green pens.",
        "How many pens are in the box?",
    )
    one, three, one2, four, green = n
    return walk(lambda t: t * float(one / three + one2 / four) + float(green) - t, 1, 1000)


def _s24(q):
    n = says(
        q,
        "Grade | Answered yes | Answered no / Junior | x | # / Senior | # | #",
        "When one of the students who answered yes is chosen at random, the probability "
        "that the student is a junior is \\(\\frac{#}{#}\\). What is the value of \\(x\\)?",
    )
    no_junior, yes_senior, _, five, eight = n
    return walk(lambda x: x / (x + float(yes_senior)) - float(five / eight), 0, 10_000)


def _s25(q):
    n = says(
        q,
        "The probability that a song chosen at random from a playlist is a jazz song is "
        "\\(\\frac{#}{#}\\). After # more jazz songs are added to the playlist, the "
        "probability is \\(\\frac{#}{#}\\).",
        "How many songs were on the playlist at first?",
    )
    two, seven, nine, one, half = n
    (total,) = [t for t in range(1, 1000) if (t * two / seven + nine) / (t + nine) == one / half]
    return Fraction(total)


def _s26(q):
    n = says(
        q,
        "A rectangle ABCD has side AB labeled #. Inside it are two circles of the same "
        "size, side by side. They touch each other, and each touches the top, the bottom "
        "and one of the other two sides of the rectangle.",
        "The two circles are the same size. A point is chosen at random inside the "
        "rectangle. What is the probability that it is outside both circles?",
    )
    width = n[0]
    radius = width / 4
    return equals(q, 1 - 2 * math.pi * float(radius) ** 2 / float(width * 2 * radius))


def _s27(q):
    n = says(
        q,
        "School A has # students, and #% of them study music. School B has # students, and "
        "\\(x\\)% of them study music. When one of the # students is chosen at random, the "
        "probability that the student studies music is #.",
        "What is the value of \\(x\\)?",
    )
    first, share, second, whole, mean = n

    def off(x):
        return float(first * share) / 100 + float(second) * x / 100 - float(mean * whole)

    return walk(off, 0, 100)


def _s28(q):
    n = says(
        q,
        "Horizontal axis: Town. Vertical axis: Percent who prefer tea. Percent by town: "
        "East: #; West: #.",
        "In East, # people were asked, and in West, # people were asked. One of the people "
        "who prefer tea is chosen at random. What is the probability that the person is "
        "from East?",
    )
    east, west, asked_east, asked_west = n
    first, second = east * asked_east / 100, west * asked_west / 100
    return first / (first + second)


def _s29(q):
    n = says(
        q,
        "Group | Passed | Did not pass / P | # | # / Q | k | #",
        "One member of group P is chosen at random, and one of all the people who passed is "
        "chosen at random. The probability that the member of group P passed is half the "
        "probability that the person who passed is in group P. What is the value of \\(k\\)?",
    )
    passed, failed, _ = n[0], n[1], n[2]
    member = passed / (passed + failed)
    return walk(lambda k: float(passed) / (float(passed) + k) - 2 * float(member), 0.001, 10_000)


def _s30(q):
    n = says(
        q,
        "A box holds # green balls and # white balls. Some white balls are to be taken out "
        "so that the probability of choosing a green ball at random is greater than "
        "\\(\\frac{#}{#}\\).",
        "What is the least number of white balls that must be taken out?",
    )
    green, white, three, five = n
    return Fraction(
        next(k for k in range(int(white) + 1) if green / (green + white - k) > three / five)
    )


def _s31(q):
    n = says(
        q,
        "The probability that a household chosen at random in a town has a garden is #. Of "
        "the households with a garden, half also have a shed. The probability that a "
        "household has neither a garden nor a shed is #.",
        "What is the probability that a household chosen at random has a shed?",
    )
    garden, neither = n[0], n[1]
    both = garden / 2
    return both + (1 - neither - garden)


CHECKS = {
    "s08": _s08,
    "s09": _s09,
    "s10": _s10,
    "s11": _s11,
    "s12": _s12,
    "s13": _s13,
    "s14": _s14,
    "s15": _s15,
    "s16": _s16,
    "s17": _s17,
    "s18": _s18,
    "s19": _s19,
    "s20": _s20,
    "s21": _s21,
    "s22": _s22,
    "s23": _s23,
    "s24": _s24,
    "s25": _s25,
    "s26": _s26,
    "s27": _s27,
    "s28": _s28,
    "s29": _s29,
    "s30": _s30,
    "s31": _s31,
}
