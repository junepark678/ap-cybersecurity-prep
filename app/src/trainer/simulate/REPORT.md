# Trainer simulation report (TE1.3, #530)

Synthetic learners only. Written by `report.test.ts`; every run is seeded. The fold is `model.ts` of TE1.2 (#529).
The index is synthetic, sized to the raised targets of ADR 0010 section 2.8 (C37).

A learner of ability a answers a medium question right with chance a, an easy one a + 0.15, a hard one a - 0.15. Every
answer closes a small share of the gap to certainty. A question takes 30 to 90 seconds and its feedback 10. These
learners never forget, skip or quit, so the report says nothing about whether the due dates are right.

## Targets

| Acceptance line | Result |
| --- | --- |
| No item within 30 days while unseen items remain | Met, except that a missed item may come back after 3 days, as rules 5 and 6 say. |
| None twice in one set | Met. |
| No skill three times running; the retry three after a miss | Met. |
| Weak in 4 of 30, in week one, after placement or earlier answers: a third at 5 minutes a day, 35% at 10 | Met on average, after placement by little (34% and 39%), not by every learner. |
| Every skill in six weeks, with the two SAT programs on | Met at 5, 10 and 20 minutes a day by the 50 learners of every row. Of 300 learners at 5 minutes a day from an empty log, 2 leave a skill out. With all four programs on it is missed at every length. |
| Placement | 12 questions. Rank correlation above the floors of section 3.9. |

## The learners

- **steady, SAT RW only**: only SAT RW on, 120 items a skill; ability 0.45-0.75; 10 minutes a day.
- **strong**: all four on, full content; ability 0.75-0.9; two 5-minute sets a day.
- **struggling**: all four on, full content; ability 0.25-0.45; one 5-minute set a day.
- **irregular**: all four on, SAT RW exam on 2027-03-06; a 20-minute set on one day in five.
- **weak in 4 of 30**: SAT RW and SAT Math on; 0.25 in four skills, 0.9 in the rest; 10 minutes a day.

## 200 days

| Learner | Sets | Questions | Twice in a set | Three running | Retries given/due | Stretch | Skills on | Not asked in 6 weeks |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| steady, SAT RW only | 200 | 1848 | 0 | 0 | 278/278 | 764 | 10 | 0 |
| strong | 400 | 2003 | 0 | 0 | 205/205 | 407 | 128 | 43 |
| struggling | 200 | 993 | 0 | 0 | 203/203 | 2 | 128 | 79 |
| irregular | 42 | 755 | 0 | 0 | 182/182 | 21 | 128 | 84 |
| weak in 4 of 30 | 200 | 1843 | 0 | 0 | 295/295 | 630 | 30 | 0 |

"Three running" counts within a set; across the end of a set and the start of the next it happened
0 times in these runs, though no rule prevents it.

## Repeats within 30 days

| Learner | Repeats | Unseen in the skill: missed item, 3 days or more | Missed, under 3 days | Answered right | Unseen only in another skill |
| --- | --- | --- | --- | --- | --- |
| steady, SAT RW only | 0 | 0 | 0 | 0 | 0 |
| strong | 0 | 0 | 0 | 0 | 0 |
| struggling | 3 | 3 | 0 | 0 | 0 |
| irregular | 0 | 0 | 0 | 0 | 0 |
| weak in 4 of 30 | 0 | 0 | 0 | 0 | 0 |

The third column is by design: the level the item came from had no unseen item left but held a missed one 3 days old,
so rule 5 does not count it as empty. The last column is rules 3 and 4, which choose the skill without regard to what is unseen.

## The same skill in one set

Ten-minute sets with only SAT RW on, 20 learners a row, six weeks each, the abilities of the 200-day learners.

| Learner | Sets with one skill three times or more | Sets with three skills filling 80% or more |
| --- | --- | --- |
| steady | 50% | 10% |
| struggling | 39% | 7% |

Two questions on a skill in one set cost it nothing in the weak slot; from the third on, the other weak skills come
first. The retry and the due slot can still bring a skill back.

## Written and template questions

One program on, ten minutes a day for 200 days, ability 0.45-0.75, three learners a row. A Calculus skill has 15 written
questions here and a SAT Math one 30, a third at each level, and both have two templates. The others have written ones only. "Twice" counts one template twice in a
row on a skill while another source had an unseen question at the level.

| Program | Written, first 30 on a skill | Longest run of one template there | Twice | Weak slot, first six weeks | Due slot, first six weeks |
| --- | --- | --- | --- | --- | --- |
| cy | 100% | 0 | 0 | 42% | 24% |
| bc | 34% | 1 | 0 | 31% | 23% |
| sat-rw | 100% | 0 | 0 | 43% | 22% |
| sat-math | 33% | 1 | 0 | 43% | 23% |

## All four programs, full content

Skills not asked in the first six weeks, of 128 (Cybersecurity 24, Calculus 74, SAT RW 10, SAT Math 20). One learner a
row, one set a day.

| Learner | Minutes a day | Questions | Not asked | of cy | of bc | of sat-rw | of sat-math |
| --- | --- | --- | --- | --- | --- | --- | --- |
| steady | 5 | 208 | 71 | 10 | 61 | 0 | 0 |
| steady | 10 | 383 | 51 | 0 | 51 | 0 | 0 |
| steady | 20 | 748 | 30 | 0 | 30 | 0 | 0 |
| strong | 5 | 208 | 66 | 11 | 55 | 0 | 0 |
| strong | 10 | 383 | 40 | 0 | 40 | 0 | 0 |
| strong | 20 | 748 | 22 | 0 | 22 | 0 | 0 |
| struggling | 5 | 208 | 79 | 14 | 61 | 0 | 4 |
| struggling | 10 | 383 | 49 | 1 | 46 | 0 | 2 |
| struggling | 20 | 748 | 34 | 0 | 34 | 0 | 0 |

**Cause.** Rule 2 gives each program the same share of the questions, however many skills it has, and rule 3 gives new
skills three places in ten. Calculus has 74 skills.

## Weak in 4 of 30 skills

First week: share of practice questions on the four weak skills. 50 learners a row, the four chosen at random. Earlier
answers are mock evidence, at half weight, in the log before the first set. "A placement set a program" is one in SAT RW
and one in SAT Math just before the first day; their own questions count neither here nor as a skill asked.

| Minutes a day | Earlier answers | Mean share | Lowest | Reached 35% | Learners with a skill not asked in 6 weeks | Most such skills |
| --- | --- | --- | --- | --- | --- | --- |
| 5 | none | 22% | 0% | 8/50 | 0/50 | 0 |
| 5 | a placement set a program | 34% | 9% | 24/50 | 0/50 | 0 |
| 5 | one a skill | 39% | 6% | 30/50 | 0/50 | 0 |
| 5 | three a skill | 55% | 22% | 46/50 | 0/50 | 0 |
| 10 | none | 28% | 5% | 11/50 | 0/50 | 0 |
| 10 | a placement set a program | 39% | 11% | 34/50 | 0/50 | 0 |
| 10 | one a skill | 39% | 6% | 33/50 | 0/50 | 0 |
| 10 | three a skill | 51% | 31% | 47/50 | 0/50 | 0 |
| 20 | none | 34% | 16% | 25/50 | 0/50 | 0 |
| 20 | a placement set a program | 38% | 11% | 35/50 | 0/50 | 0 |
| 20 | one a skill | 39% | 15% | 35/50 | 0/50 | 0 |
| 20 | three a skill | 48% | 28% | 43/50 | 0/50 | 0 |

The suite checks the 10 minute rows from none, a placement set and one a skill. The report run checks the other 5 and 10
minute rows. The line is 35% at 10 minutes a day and a third at 5 (ADR 0010, C45).

**Cause of the low shares.** Rule 3 calls a skill weak only from three answers. A placement set asks at most three
questions a group and so leaves every SAT skill with fewer than three. Part of the first week goes to reaching three,
and at 5 minutes a day a week is about 30 questions. Single learners fall well below the mean. With one earlier answer a
skill, the share rises with the number of the four that the answer got wrong: a weak skill answered right by luck does
not look weak.

**Every skill at 5 minutes.** Rule 3 gives new skills three places in ten. With two, 16 of the 50 learners from an
empty log left a skill out, and 94 of 300. Of the 300, 2 leave a skill out now, at most 4 of 30, in sat-math. Rule 2 gives SAT Math's 20 skills the same share as SAT
RW's 10, so each gets about half as many questions, and missed skills, due at once, take the Due, Weak and retry places
before a skill not yet met or not yet due. The third place is paid for by the first week's share above: a new place
that finds a new skill is not a weak one. Once every skill is met it goes to the weak.

## Placement

Each group's ability is uniform on 0.25 to 0.95, its skills within 0.05 of that. The estimate is the group rate P of
section 3.8. "Plain" is not the picker: the share right of the same number of medium questions, spread the same way.

| Program | Groups | Correlation | Plain, same questions | Correlation if abilities spread 0.05-0.98 |
| --- | --- | --- | --- | --- |
| cy | 5 | 0.50 | 0.50 | 0.61 |
| bc | 10 | 0.40 | 0.41 | 0.52 |
| sat-rw | 4 | 0.51 | 0.53 | 0.60 |
| sat-math | 4 | 0.49 | 0.53 | 0.62 |

At most 12 questions and 3 a group. BC has ten groups, so eight of them get a single right-or-wrong answer. The picker's
ranking is close to what the plain count gets from as many answers, so the limit is the number of answers more than the
choice of them. The wider spread is shown because the figure depends on how much a learner's groups really differ, which
nothing here measures.
