"""Machine checks of the hand-written questions of sat-m-pda-06 added for issue #621.

Each reads every block of its question with a full match and works the answer out another way
than the explanation does.
"""

from __future__ import annotations

from fractions import Fraction

from apcy.trainer.templates.sat_math._measure import says, walk
from apcy.trainer.templates.sat_math._written import choose, statements, text, val


def _s13(q):
    n = says(
        q,
        "In a random sample of # of the # students at a college, # said that they walk to class.",
        "Based on the sample, how many of all the students at the college would be "
        "expected to walk to class?",
    )
    sample, everyone, yes = n
    return yes / sample * everyone


def _s14(q):
    n = says(
        q,
        "Color | Number of cars / White | # / Blue | # / Gray | # / Other | #",
        "The table shows the colors of a random sample of # of the # cars in a city's "
        "parking garages. About how many of all the cars in the garages are blue?",
    )
    white, blue, gray, other, sample, everyone = n
    assert white + blue + gray + other == sample
    return blue * everyone / sample


def _s15(q):
    n = says(
        q,
        "A warehouse holds # parcels of one kind. The mean mass of a random sample of # of "
        "them is # kilograms.",
        "Based on the sample, what is the best estimate of the total mass, in kilograms, "
        "of all # parcels?",
    )
    everyone, _, mean, _ = n
    return sum([mean] * int(everyone))


def _s16(q):
    n = says(
        q,
        "From a random sample of a company's workers, the mean time to get to work is "
        "estimated to be # minutes, with a margin of error of # minutes.",
        "Which of these is NOT a plausible value for the mean time of all the company's workers?",
    )
    mean, margin = n
    return choose(q, lambda c: abs(Fraction(text(c).split()[0]) - mean) > margin)


def _s17(q):
    n = says(
        q,
        "A random sample gives an estimate that #% of a state's voters have visited a "
        "state park this year. The margin of error is # percentage points.",
        "What is the greatest plausible percent of the state's voters who have visited a "
        "state park this year?",
    )
    estimate, margin = n
    return estimate + margin


def _s18(q):
    n = says(
        q,
        "Poll | People asked, chosen at random from one city / A | # / B | # / C | #",
        "Three polls asked the same question in the same way. Which poll most likely has "
        "the smallest margin of error?",
    )
    sizes = dict(zip("ABC", n))
    best = max(sizes, key=sizes.get)
    return choose(q, lambda c: text(c) == f"Poll {best}")


def _s19(q):
    n = says(
        q,
        "A random sample of the teenagers in a county reports a mean of # hours of sleep "
        "on school nights, with a margin of error of # hour.",
        "Which statement is best supported?",
    )
    mean, margin = n
    low, high = f"{float(mean - margin):g}", f"{float(mean + margin):g}"
    everyone = "Every adult and teenager in the county averages "
    everyone += f"exactly {float(mean):g} hours of sleep."
    return statements(
        q,
        {
            f"A mean from {low} to {high} hours is plausible for all the county's teenagers.": True,
            f"Every teenager in the county sleeps from {low} to {high} hours.": False,
            f"Exactly {float(mean):g} hours is the mean for all teenagers in the county.": False,
            everyone: False,
        },
    )


def _s20(q):
    n = says(
        q,
        "A club has # members. From a random sample of # of them, the club estimates that "
        "#% of all members own a tent.",
        "How many of the # members in the sample said they own a tent?",
    )
    everyone, sample, share, _ = n
    return walk(lambda k: k / float(sample) - float(share) / 100, 0, float(everyone))


def _s21(q):
    n = says(
        q,
        "A report says that the percent of a town's homes with a porch is plausibly from "
        "#% to #%. These ends are the estimate minus and plus the margin of error.",
        "What is the estimate, as a percent?",
    )
    low, high = n
    return walk(lambda e: (e - float(low)) - (float(high) - e), 0, 100)


def _s23(q):
    n = says(
        q,
        "Horizontal axis: School. Vertical axis: Percent of sample. Percent by school: "
        "Oak: #; Pine: #; Elm: #.",
        "The margin of error for each school is # percentage points. What is the greatest "
        "plausible percent of all students at Elm who play a school sport?",
    )
    *shares, margin = n
    return shares[-1] + margin


def _s24(q):
    n = says(
        q,
        "Horizontal axis: Snack. Vertical axis: Number of students. Students by snack: "
        "Fruit: #; Nuts: #; Crackers: #.",
        "The students in the graph are a random sample from a school of #. About how many "
        "students at the school have fruit as their favorite snack?",
    )
    fruit, nuts, crackers, everyone = n
    return fruit / (fruit + nuts + crackers) * everyone


def _s26(q):
    n = says(
        q,
        "Horizontal axis: Hours in a week. Vertical axis: Number of campers. Camp A by "
        "hours in a week: #: #; #: #; #: #; #: #; #: #. Camp B by hours in a week: #: #; "
        "#: #; #: #; #: #; #: #.",
        "Each sample has # campers, and both sample means are # hours. Which statement "
        "about the margins of error of the two camps' estimated means is most likely true?",
    )
    hours, a, b = n[0:10:2], n[1:10:2], n[11:20:2]

    def spread(counts):
        return sum(c * (h - 3) ** 2 for h, c in zip(hours, counts)) / sum(counts)

    assert sum(a) == sum(b) == n[20]
    wide, even = spread(b) > spread(a), spread(a) == spread(b)
    tall = spread(a) > spread(b)
    return statements(
        q,
        {
            "Camp B's margin is larger, as its answers are more spread out.": wide,
            "The margin for camp A is larger, since one of its bars is far taller.": tall,
            "Both margins match, as each sample has 50 campers and a mean of 3.": even,
            "No margin is needed for camp B, where each answer came up equally often.": False,
        },
    )


def _s27(q):
    n = says(
        q,
        "Grade | Drive to school | Do not drive | Total / # | # | # | # / # | # | # | #",
        "The table shows a random sample from each grade of students. The school has # "
        "students in grade # and # in grade #. Based on the samples, about how many grade "
        "# students drive to school?",
    )
    _, drive, _, total, _, _, _, _, students, *_ = n
    return drive * students / total


def _s28(q):
    n = says(
        q,
        "In a random sample of the households in a city, #% have a fire extinguisher. The "
        "margin of error is # percentage points.",
        "Which statement is best supported?",
    )
    share, margin = n
    low, high = share - margin, share + margin
    near_low, near_high = round(share * (1 - margin / 100)), round(share * (1 + margin / 100))
    narrow = f"From {near_low}% to {near_high}%"
    narrow += " is the plausible range for the city as a whole."
    sure = "Without doubt, the share for all of the city's households lies from "
    sure += f"{near_low}% to {near_high}%."
    return statements(
        q,
        {
            f"For all the city's households, a share from {low}% to {high}% is plausible.": True,
            f"In the sample itself, the share with one is plausibly {low}% to {high}%.": False,
            narrow: False,
            sure: False,
        },
    )


def _s29(q):
    n = says(
        q,
        "A maker tests a random sample of # lamps from a large shipment. Their mean life "
        "is # hours, with a margin of error of # hours.",
        "Which claim about the whole shipment is best supported?",
    )
    _, mean, margin = n
    low = mean - margin
    return statements(
        q,
        {
            "The mean life of its lamps is plausibly more than 9,000 hours.": low > 9000,
            "Each one of the lamps in the shipment will last at least 9,200 hours of use.": False,
            "A shipment mean above 9,500 hours is the only plausible kind.": low >= 9500,
            "Its lamps average exactly 9,400 hours.": False,
        },
    )


def _s30(q):
    n = says(
        q,
        "Horizontal axis: Neighborhood. Vertical axis: Percent of sample in favor. Percent "
        "by neighborhood: North: #; East: #; South: #; West: #; Center: #.",
        "The margin of error for each neighborhood is # percentage points. In how many of "
        "the neighborhoods do the data support that more than half of all residents are in "
        "favor?",
    )
    *shares, margin = n
    return Fraction(sum(s - margin > 50 for s in shares))


def _s31(q):
    n = says(
        q,
        "Horizontal axis: Answer. Vertical axis: Number of adults. Adults by answer: Yes: "
        "#; No: #.",
        "A random sample of adults in a region was asked whether they keep a garden. The "
        "graph shows their answers. The margin of error is # percentage points. What is "
        "the smallest plausible percent of all adults in the region who keep a garden?",
    )
    yes, no, margin = n
    return yes * 100 / (yes + no) - margin


def _s32(q):
    n = says(
        q,
        "Survey | Riders asked | Riders who said yes / # | # | # / # | # | #",
        "Two surveys asked random samples of the riders of one train line the same "
        "question. Which statement is most likely true?",
    )
    _, small, first, _, large, second = n[:6]
    assert first / small == second / large
    return statements(
        q,
        {
            "The margin of error of survey 1 is the larger one.": small < large,
            "Survey 2 has the larger margin of error, as more people said yes.": False,
            "Its two margins are equal, since both surveys found 60%.": small == large,
            "Neither has a margin of error, since both drew at random.": False,
        },
    )


def _s33(q):
    n = says(
        q,
        "Horizontal axis: Year. Vertical axis: Percent in favor. Percent by year: #: #; #: "
        "#; #: #; #: #.",
        "Each year a new random sample was drawn, with a margin of error of # percentage "
        "points. Between which two years in a row do the data best support that the share "
        "of all voters in favor went up?",
    )
    *pairs, margin = n
    shares = pairs[1::2]
    years = ["2022 and 2023", "2023 and 2024", "2024 and 2025"]
    clear = [y for y, a, b in zip(years, shares, shares[1:]) if b - margin > a + margin]
    wanted = clear[0] if len(clear) == 1 else "None of the pairs"
    return choose(q, lambda c: text(c) == wanted)


def _s34(q):
    n = says(
        q,
        "A researcher marks # turtles in a pond and releases them. A week later the "
        "researcher catches a random sample of # turtles from the pond, and # of them are "
        "marked.",
        "Based on the sample, what is the best estimate of the number of turtles in the pond?",
    )
    marked, caught, found = n
    return walk(lambda total: float(marked) / total - float(found / caught), 1, 100_000)


def _s35(q):
    n = says(
        q,
        "A city has # households. A random sample of # of them gives an estimate that # "
        "households in the city have a rain barrel.",
        "How many of the # households in the sample have a rain barrel?",
    )
    everyone, sample, estimate, _ = n
    return walk(lambda k: k / float(sample) * float(everyone) - float(estimate), 0, float(sample))


def _s36(q):
    n = says(
        q,
        "A random sample of a country's drivers gives an estimate that #% carry a first "
        "aid kit, with a margin of error of # percentage points.",
        "Which statement is correct?",
    )
    share, margin = n
    low, high = share - margin, share + margin
    plausible = f"Values from {low}% to {high}% are plausible for all drivers,"
    sure = f"Certainly the whole country's figure is within {margin} drivers"
    sure += f" of the {share}% that was found."
    return statements(
        q,
        {
            f"{plausible} but none is certain.": True,
            f"The true percent for all drivers must lie from {low}% to {high}%.": False,
            f"Values from {low}% to {high}% are plausible for the drivers in the sample, "
            "but none is certain.": False,
            sure: False,
        },
    )


def _s37(q):
    n = says(
        q,
        "A school has # students. In a random sample of them, the mean number of hours of "
        "volunteer work last year was #, with a margin of error of # hour.",
        "The greatest plausible total number of volunteer hours for all the students is "
        "how much more than the smallest plausible total?",
    )
    everyone, mean, margin = n
    return everyone * (mean + margin) - everyone * (mean - margin)


def _s39(q):
    n = says(
        q,
        "Random sample | Commuters asked | Standard deviation of commute times (minutes) / "
        "J | # | # / K | # | # / L | # | # / M | # | #",
        "Each sample was drawn from the commuters of one city to estimate their mean "
        "commute time. A larger standard deviation means the times are more spread out. "
        "Which sample most likely gives the smallest margin of error?",
    )
    rows = {f"Sample {name}": n[2 * i : 2 * i + 2] for i, name in enumerate("JKLM")}
    return choose(q, lambda c: text(c) == min(rows, key=lambda r: rows[r][1] ** 2 / rows[r][0]))


def _s40(q):
    n = says(
        q,
        "Horizontal axis: People in the random sample. Vertical axis: Margin of error "
        "(percentage points). Margin by people in the random sample: #: #; #: #; #: #; #: "
        "#; #: #.",
        "A group wants its plausible range, from one margin of error below the estimate to "
        "one above it, to be no more than # percentage points wide. What is the smallest "
        "sample size in the graph that does this?",
    )
    pairs = n[:-1]
    width = n[-1]
    return min(size for size, margin in zip(pairs[::2], pairs[1::2]) if 2 * margin <= width)


def _s41(q):
    n = says(
        q,
        "Pets in the household | Households in the sample / # | # / # | # / # | # / # | #",
        "The table shows a random sample of # of the # households of a town. Based on the "
        "sample, about how many pets do all the households of the town have together?",
    )
    *cells, sample, everyone = n
    pets, homes = cells[::2], cells[1::2]
    assert sum(homes) == sample
    return sum(p * h for p, h in zip(pets, homes)) * everyone / sample


def _s42(q):
    n = says(
        q,
        "A random sample of the residents of a town of # gives an estimate that #% support "
        "a new trail, with a margin of error of # percentage points. A student finds the "
        "greatest plausible number of supporters in three steps.",
        "Step 1: #% of # is #.",
        "Step 2: #% of # is #.",
        "Step 3: # plus # is #.",
        "Which is the first step that is wrong?",
    )
    everyone, share, margin, first, base, estimate, part, whole, amount, start, added, total = n
    right = [
        first == share and base == everyone and estimate == first * base / 100,
        part == margin and whole == everyone and amount == part * whole / 100,
        start == estimate and added == amount and total == start + added,
    ]
    wanted = f"Step {right.index(False) + 1}" if False in right else "No step is wrong"
    return choose(q, lambda c: text(c) == wanted)


def _s43(q):
    n = says(
        q,
        "In a random sample of the subscribers of a magazine, # people read it on paper. "
        "This led to an estimate that #% of all subscribers read it on paper.",
        "How many subscribers were in the sample?",
    )
    yes, share = n
    return walk(lambda size: size * float(share) / 100 - float(yes), 1, 100_000)


def _s44(q):
    n = says(
        q,
        "A random sample of # of a county's adults gave an estimate of #% who fish, with a "
        "margin of error of # percentage points. A new random sample of # of the county's "
        "adults is asked the same question.",
        "Which result is the most likely for the new sample?",
    )
    small, share, margin, large = n
    first = f"An estimate near {share}% and a margin near 3.5 points"
    near = {first: large > small and 3.5 < margin}
    near[f"Nearly {share}% once more, but a margin near {2 * margin} points"] = large < small
    near[f"About {2 * share}%, with a margin near 3.5 points"] = False
    near[f"Roughly {2 * share}% together with a margin near {2 * margin} points"] = False
    return statements(q, near)


def _s45(q):
    n = says(
        q,
        "A city has # registered voters. A random sample of them gives an estimate that #% "
        "support a new pool, with a margin of error of # percentage points. Every voter "
        "either supports it or opposes it.",
        "By at least how many voters is it plausible that supporters outnumber opponents? "
        "Give the smallest plausible difference.",
    )
    voters, share, margin = n
    low = share - margin
    return voters * low / 100 - voters * (100 - low) / 100


def _s46(q):
    n = says(
        q,
        "Group | Estimated percent who cook daily | Margin of error (percentage points) / "
        "Under # | # | # / # and over | # | #",
        "The groups were sampled at random. What is the greatest plausible difference, in "
        "percentage points, between the percents for all people in the two groups?",
    )
    _, young, m1, _, old, m2 = n
    ends = [(old + i * m2) - (young + j * m1) for i in (-1, 1) for j in (-1, 1)]
    return max(ends)


def _s47(q):
    n = says(
        q,
        "A random sample gives an estimate that #% of a county's adults recycle paper. A "
        "report will say that a majority recycle only if every plausible value is above #%.",
        "What is the greatest whole-number margin of error, in percentage points, that "
        "still lets the report say so?",
    )
    share, line = n
    return Fraction(max(m for m in range(100) if share - m > line))


def _s48(q):
    n = says(
        q,
        "A region has # farms. From a random sample of them, the total number of fruit "
        "trees on all farms is plausibly from # to #. These ends come from the mean number "
        "of trees per farm, one margin of error below and above its estimate.",
        "What is the margin of error of the mean number of trees per farm?",
    )
    farms, low, high = n
    return (high / farms - low / farms) / 2


def _s49(q):
    n = says(
        q,
        "Kind of worker | Workers in the company | Percent of a random sample who drive to "
        "work / Office | # | #% / Field | # | #%",
        "Based on the samples, what percent of all the company's workers drive to work?",
    )
    office, first, field, second = n
    return (office * first + field * second) / (office + field)


def _s50(q):
    n = says(
        q,
        "A random sample of a union's members gives an estimate that #% favor a change, "
        "with a margin of error of # percentage points. A much larger random sample gives "
        "the same estimate, with a margin of error of # percentage points.",
        "How many whole-number percents are plausible by the first sample but not by the second?",
    )
    share, wide, narrow = n
    return Fraction(sum(abs(p - share) <= wide and abs(p - share) > narrow for p in range(101)))


def _s51(q):
    n = says(
        q,
        "A garden will be built if at least # of a district's # residents would use it. In "
        "a random sample, #% said they would, with a margin of error of # percentage "
        "points.",
        "Which conclusion is best supported?",
    )
    need, everyone, share, margin = n
    low, high = everyone * (share - margin) / 100, everyone * (share + margin) / 100
    return statements(
        q,
        {
            "The data do not show whether 3,000 or more would use it.": low < need <= high,
            "At least 3,000 would use it, since 58% of 5,500 is 3,190.": low >= need,
            "Fewer than 3,000 would use it, since 54% of 5,500 is 2,970.": high < need,
            "The data do not show whether more than half of the residents would use it.": (
                share - margin <= 50 < share + margin
            ),
        },
    )


def _s52(q):
    n = says(
        q,
        "Random sample | Percent who own a bike lock | Margin of error (percentage points) "
        "/ First | #% | # / Second | #% | #",
        "Both samples were drawn from the adults of one city. What is the least percent "
        "that is plausible for all adults of the city by both samples?",
    )
    first, m1, second, m2 = n
    return max(first - m1, second - m2)


def _s53(q):
    n = says(
        q,
        "A hatchery released # tagged fish into a lake that already held some untagged "
        "fish of the same kind. Later, a random sample of # fish of that kind from the "
        "lake included # tagged ones.",
        "Based on the sample, how many untagged fish of that kind are in the lake?",
    )
    tagged, sample, found = n
    return tagged * (sample - found) / found


def _s54(q):
    n = says(
        q,
        "A co-op has # members. A random sample of # of them was asked a yes-or-no "
        "question, and # said yes.",
        "If all members answer the question as they would have answered the survey, which "
        "number of yes answers is impossible?",
    )
    everyone, sample, yes = n
    low, high = yes, everyone - (sample - yes)
    return choose(q, lambda c: not low <= val(c) <= high)


def _s55(q):
    n = says(
        q,
        "A tenants' group has # members. In a random sample of # of them, # said they rent "
        "by the month. Suppose that every member answers the same question, and the sampled "
        "members answer as they did before.",
        "The greatest possible number of members who could say they do not rent by the "
        "month is how much greater than the best estimate of that number, based on the "
        "sample?",
    )
    everyone, sample, yes = n
    return (everyone - yes) - everyone * (sample - yes) / sample


def _s56(q):
    n = says(
        q,
        "A random sample gives an estimate that #% of a town's residents use its trails, "
        "with a margin of error of # percentage points. By this, the smallest plausible "
        "number of residents who use the trails is #.",
        "What is the number of residents of the town?",
    )
    share, margin, smallest = n
    return walk(lambda t: t * float(share - margin) / 100 - float(smallest), 1, 10**7)


def _s57(q):
    n = says(
        q,
        "A center has # members. From a random sample of # of them, the number of all "
        "members who swim is plausibly from # to #, one margin of error below and above "
        "the estimate.",
        "How many of the # members in the sample said that they swim?",
    )
    everyone, sample, low, high, _ = n
    return (low + high) / 2 * sample / everyone


def _s58(q):
    n = says(
        q,
        "Horizontal axis: Class. Vertical axis: Percent who joined. Percent by class: "
        "First: #; Second: #.",
        "Class | Students / First | # / Second | #",
        "Based on the samples, about how many students in the two classes together have "
        "joined a club?",
    )
    first, second, small, large = n
    return first * small / 100 + second * large / 100


def _s59(q):
    n = says(
        q,
        "School | Students | Percent of a random sample who bike / P | # | #% / Q | # | #%",
        "Each estimate has a margin of error of # percentage points. What is the greatest "
        "plausible number of students at the two schools together who bike?",
    )
    first, share, second, other, margin = n
    return first * (share + margin) / 100 + second * (other + margin) / 100


def _s60(q):
    n = says(
        q,
        "Household | Has a dog | No dog / With a yard | # | # / Without a yard | # | #",
        "The table shows a random sample of # of a town's # households. The margin of "
        "error for the percent of all households with a dog is # percentage points. What "
        "is the smallest plausible number of the town's households with no dog?",
    )
    a, b, c, d, sample, everyone, margin = n
    assert a + b + c + d == sample
    return everyone - everyone * ((a + c) * 100 / sample + margin) / 100


def _s61(q):
    n = says(
        q,
        "Week | Containers checked | Percent damaged | Margin of error (percentage points) "
        "/ First | # | #% | # / Second | # | #% | #",
        "Each week a random sample of the containers stored in a port was checked. No "
        "containers were added or removed. Which conclusion is best supported?",
    )
    _, first, margin, _, second, _ = n
    inside = abs(second - first) <= margin
    usual = "A difference this small between samples is ordinary, as 9% fits the first range."
    newer = "The second sample, being newer, shows that the first week's estimate was wrong."
    return statements(
        q,
        {
            usual: inside,
            newer: not inside,
            "Damage rose by 1 percentage point during the week.": not inside,
            "Exactly 8.5% of the containers in the port are damaged.": False,
        },
    )


CHECKS = {
    "s13": _s13,
    "s14": _s14,
    "s15": _s15,
    "s16": _s16,
    "s17": _s17,
    "s18": _s18,
    "s19": _s19,
    "s20": _s20,
    "s21": _s21,
    "s23": _s23,
    "s24": _s24,
    "s26": _s26,
    "s27": _s27,
    "s28": _s28,
    "s29": _s29,
    "s30": _s30,
    "s31": _s31,
    "s32": _s32,
    "s33": _s33,
    "s34": _s34,
    "s35": _s35,
    "s36": _s36,
    "s37": _s37,
    "s39": _s39,
    "s40": _s40,
    "s41": _s41,
    "s42": _s42,
    "s43": _s43,
    "s44": _s44,
    "s45": _s45,
    "s46": _s46,
    "s47": _s47,
    "s48": _s48,
    "s49": _s49,
    "s50": _s50,
    "s51": _s51,
    "s52": _s52,
    "s53": _s53,
    "s54": _s54,
    "s55": _s55,
    "s56": _s56,
    "s57": _s57,
    "s58": _s58,
    "s59": _s59,
    "s60": _s60,
    "s61": _s61,
}
