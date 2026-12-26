"""Machine checks of the hand-written questions of sat-m-pda-03 added for issue #621.

Each reads every block of its question with a full match and works the answer out another way
than the explanation does.
"""

from __future__ import annotations

from fractions import Fraction

from apcy.trainer.templates.sat_math._measure import exact, says, walk
from apcy.trainer.templates.sat_math._written import choose, statements, text, val


def _s08(q):
    n = says(
        q,
        "Horizontal axis: Number of peas. Vertical axis: Number of pods. Pods by number of "
        "peas: #: #; #: #; #: #; #: #.",
        "What fraction of the pods have more than # peas?",
    )
    pairs = [(n[i], n[i + 1]) for i in range(0, 8, 2)]
    assert n[-1] == 4
    return sum(c for v, c in pairs if v > n[-1]) / sum(c for _, c in pairs)


def _s09(q):
    says(
        q,
        "Which of these lists of numbers has the greatest standard deviation?",
    )

    def spread(c):
        values = [Fraction(v) for v in text(c).split(", ")]
        mean = sum(values) / len(values)
        return sum((v - mean) ** 2 for v in values) / len(values)

    top = max(spread(c) for c in q.options.values())
    return choose(q, lambda c: spread(c) == top)


def _s10(q):
    n = says(
        q,
        "The # households on a street own a mean of # bicycles each.",
        "How many bicycles do the households own in all?",
    )
    return walk(lambda total: total / float(n[0]) - float(n[1]), 0, 10_000)


def _s11(q):
    n = says(
        q,
        "Horizontal axis: Day. Vertical axis: Assembly time (minutes). Time by day: Mon: "
        "#; Tue: #; Wed: #; Thu: #; Fri: #; Sat: #.",
        "What is the median of the six assembly times, in minutes?",
    )
    ordered = sorted(n)
    return (ordered[2] + ordered[3]) / 2


def _s12(q):
    says(
        q,
        "For which of these lists is the mean greater than the median?",
    )

    def leans(c):
        values = sorted(Fraction(v) for v in text(c).split(", "))
        return sum(values) / 5 - values[2]

    return choose(q, lambda c: leans(c) > 0)


def _s13(q):
    n = says(
        q,
        "Machine | Mean length (cm) | Standard deviation (cm) / A | # | # / B | # | # / C "
        "| # | # / D | # | #",
        "Four machines cut rods. Which machine cuts rods that are the closest to one "
        "another in length?",
    )
    rows = [n[i : i + 2] for i in range(0, 8, 2)]
    spread = {f"Machine {m}": deviation for m, (_, deviation) in zip("ABCD", rows)}
    return choose(q, lambda c: spread[text(c)] == min(spread.values()))


def _s14(q):
    n = says(
        q,
        "The # pumpkins at a show all have different masses.",
        "How many of the pumpkins are heavier than the pumpkin with the median mass?",
    )
    [count] = n
    ordered = list(range(int(count)))
    return sum(mass > ordered[len(ordered) // 2] for mass in ordered)


def _s15(q):
    n = says(
        q,
        "Horizontal axis: Hours of sleep. Vertical axis: Number of people. Group X by "
        "hours of sleep: #: #; #: #; #: #; #: #. Group Y by hours of sleep: #: #; #: #; #: "
        "#; #: #.",
        "By how many hours is the median of group Y greater than the median of group X?",
    )

    def median(block):
        values = [hour for hour, count in zip(block[::2], block[1::2]) for _ in range(int(count))]
        return sorted(values)[len(values) // 2]

    return median(n[8:]) - median(n[:8])


def _s16(q):
    n = says(
        q,
        "A set of values has a mean of # and a standard deviation of #. A new set is made "
        "by multiplying every value by # and then subtracting #.",
        "What is the standard deviation of the new set?",
    )
    mean, sd, times, less = map(float, n)
    values = [mean - sd, mean + sd]
    moved = [times * v - less for v in values]
    middle = sum(moved) / 2
    return exact((sum((v - middle) ** 2 for v in moved) / 2) ** 0.5)


def _s17(q):
    n = says(
        q,
        "A list is #, #, #, #, #.",
        "Which number, when added to the list, leaves the median the same and makes the "
        "range greater?",
    )
    listed = n

    def works(c):
        new = sorted([*listed, val(c)])
        median = (new[2] + new[3]) / 2
        old = sorted(listed)
        return median == old[2] and new[-1] - new[0] > old[-1] - old[0]

    return choose(q, works)


def _s18(q):
    n = says(
        q,
        "Time (minutes) | Number of students / # to # | # / # to # | # / # to # | #",
        "The table shows the times, in whole minutes, that # students took to finish a "
        "puzzle. What is the least possible mean of the # times, in minutes?",
    )
    rows = [n[i : i + 3] for i in range(0, 9, 3)]
    times = [abs(low) for low, _, count in rows for _ in range(int(count))]
    assert len(times) == n[-2]
    return sum(times) / len(times)


def _s19(q):
    n = says(
        q,
        "The mean of # numbers is #. Each of the # greatest of them is then increased by #.",
        "What is the mean of the # numbers after that?",
    )
    count, mean, up, step, _ = n
    values = [mean] * int(count)
    for k in range(int(up)):
        values[k] += step
    return sum(values) / count


def _s20(q):
    n = says(
        q,
        "The hourly pay, in dollars, of five workers is #, #, #, # and #.",
        "If the # is removed from the list, which of these changes by the greatest amount?",
    )
    gone, *values = [n[-1], *n[:5]]

    def stats(list_):
        ordered = sorted(list_)
        size = len(ordered)
        middle = (ordered[(size - 1) // 2] + ordered[size // 2]) / 2
        return {
            "The range": ordered[-1] - ordered[0],
            "The mean": sum(ordered) / size,
            "The median": middle,
            "The mode": max(ordered, key=ordered.count),
        }

    before, after = stats(values), stats([v for v in values if v != gone])
    change = {k: abs(before[k] - after[k]) for k in before}
    return choose(q, lambda c: change[text(c)] == max(change.values()))


def _s21(q):
    n = says(
        q,
        "Horizontal axis: Month. Vertical axis: Rainfall (millimeters). Rain by month: "
        "Jan: #; Feb: #; Mar: #; Apr: #; May: #; Jun: #.",
        "In how many of the six months was the rainfall greater than the mean monthly "
        "rainfall for the six months?",
    )
    return Fraction(sum(v > sum(n) / len(n) for v in n))


def _s22(q):
    n = says(
        q,
        "Number of errors | Morning shifts | Evening shifts / # | # | # / # | # | # / # | "
        "# | # / # | # | #",
        "The table shows the number of errors found in each of # shifts. What is the "
        "median number of errors for all # shifts together?",
    )
    values = []
    for errors, morning, evening in (n[i : i + 3] for i in range(0, 12, 3)):
        values += [errors] * int(morning + evening)
    values.sort()
    assert len(values) == n[-2] == n[-1]
    return (values[13] + values[14]) / 2


def _s23(q):
    n = says(
        q,
        "The mean of # consecutive even integers is #.",
        "What is the greatest of the # integers?",
    )
    count, mean, _ = n

    def off(a):
        return sum(a + 2 * k for k in range(int(count))) / float(count) - float(mean)

    first = walk(off, -1000, 1000)
    return exact(first + 2 * (float(count) - 1))


def _s24(q):
    n = says(
        q,
        "A club's # members have a mean score of # in a game. Some new players join, and "
        "each of them scores #.",
        "What is the least number of new players that makes the mean score of all the "
        "players at least #?",
    )
    members, mean, score, goal = n
    return Fraction(
        next(k for k in range(10_000) if (members * mean + k * score) / (members + k) >= goal)
    )


def _s25(q):
    n = says(
        q,
        "In a school, the mean score of the students in group A is #, the mean score of "
        "the students in group B is #, and the mean score of all the students in both "
        "groups is #.",
        "The number of students in group B is how many times the number in group A?",
    )
    a, b, both = map(float, n)
    return exact(walk(lambda times: (a + times * b) / (1 + times) - both, 0, 1000))


def _s26(q):
    n = says(
        q,
        "Number of suitcases | Number of passengers / # | a / # | # / # | b / # | #",
        "The table summarizes the suitcases of # passengers. The mean number of suitcases "
        "per passenger is #. What is the value of \\(b\\)?",
    )
    one, two, eight, three, four, five, total, mean = n
    for b in range(int(total)):
        a = total - eight - five - b
        if a >= 0 and (a * one + eight * two + b * three + five * four) / total == mean:
            return Fraction(b)


def _s27(q):
    n = says(
        q,
        "A data set has # different values. Each of the # smallest values is decreased by "
        "#, and each of the # greatest is increased by #.",
        "Which of the following changes: the mean, the median or the standard deviation?",
    )
    count, few, down, many, up = n
    base = [Fraction(k * 7) for k in range(int(count))]
    moved = list(base)
    for i in range(int(few)):
        moved[i] -= down
    for i in range(int(many)):
        moved[-1 - i] += up

    def measures(values):
        mean = sum(values) / count
        return mean, sorted(values)[len(values) // 2], sum((v - mean) ** 2 for v in values)

    changed = [a != b for a, b in zip(measures(base), measures(moved))]
    names = {
        (False, False, True): "The standard deviation only",
        (True, False, False): "The mean only",
        (True, True, False): "Both the mean and the median",
        (False, True, False): "The median only",
    }
    return choose(q, lambda c: text(c) == names[tuple(changed)])


def _s28(q):
    n = says(
        q,
        "Horizontal axis: Hours. Vertical axis: Number of players. Players by hours: #: #; "
        "#: #; #: #; #: #; #: #.",
        "Then # more players report, and each of them practiced # hours. What is the "
        "median number of hours for all the players?",
    )
    extra, hours = n[-2], n[-1]
    values = [h for h, c in zip(n[0:10:2], n[1:10:2]) for _ in range(int(c))] + [hours] * int(extra)
    return sorted(values)[len(values) // 2]


def _s29(q):
    n = says(
        q,
        "A student's # quiz scores have a mean of #. Without the lowest score, the mean of "
        "the other # is #. Without the highest score, the mean of the other # is #.",
        "What is the range of the # scores?",
    )
    count, mean, rest, no_low, rest2, no_high, _ = n
    low = walk(lambda x: (float(count * mean) - x) / float(rest) - float(no_low), -1000, 1000)
    high = walk(lambda x: (float(count * mean) - x) / float(rest2) - float(no_high), -1000, 1000)
    return exact(high - low)


def _s30(q):
    n = says(
        q,
        "One data set has # values and a median of #. A second data set has # values and a "
        "median of #. The # values are put together.",
        "Which of the following must be true of the median of the # values?",
    )
    size, low, size2, high, *_ = n
    assert size == size2 == 9

    def sets(median):
        for below in range(5):
            for above in range(5):
                under = [-1000] * below + [median] * (4 - below)
                over = [1000] * above + [median] * (4 - above)
                yield under + [median] + over

    found = set()
    for a in sets(low):
        for b in sets(high):
            both = sorted(a + b)
            found.add((both[8] + both[9]) / 2)
    claims = {
        "At least 20 and at most 30": all(low <= m <= high for m in found),
        "Halfway between the two medians, at 25": found == {(low + high) / 2},
        "Equal to 20, the smaller median": found == {low},
        "Possibly less than 20": any(m < low for m in found),
    }
    return statements(q, claims)


def _s31(q):
    n = says(
        q,
        "The mean of some numbers is #. When the number # is added to them, the mean becomes #.",
        "How many numbers were there before # was added?",
    )
    old, added, new = n[0], n[1], n[2]
    (count,) = [k for k in range(1, 10_000) if (old * k + added) / (k + 1) == new]
    return Fraction(count)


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
