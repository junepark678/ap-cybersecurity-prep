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
| Weak in 4 of 30: 35% in week one, after placement or earlier answers | Met on average at 5 and 10 minutes a day, after placement by little (37% and 40%), not by every learner. |
| Every skill in six weeks | Met at 10 and 20 minutes a day. **Missed** at 5: from an empty log by 16 learners in 50 and after three answers a skill by 2; after one by 0. |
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
| steady, SAT RW only | 200 | 1848 | 0 | 0 | 287/287 | 733 | 10 | 0 |
| strong | 400 | 2003 | 0 | 0 | 198/198 | 437 | 128 | 56 |
| struggling | 200 | 993 | 0 | 0 | 199/199 | 3 | 128 | 92 |
| irregular | 42 | 755 | 0 | 0 | 174/174 | 17 | 128 | 96 |
| weak in 4 of 30 | 200 | 1843 | 0 | 0 | 301/301 | 625 | 30 | 0 |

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
| steady | 52% | 12% |
| struggling | 37% | 8% |

Two questions on a skill in one set cost it nothing in the weak slot; from the third on, the other weak skills come
first. The retry and the due slot can still bring a skill back.

## Written and template questions

One program on, ten minutes a day for 200 days, ability 0.45-0.75, three learners a row. A Calculus skill has 15 written
questions here and a SAT Math one 30, a third at each level, and both have two templates. The others have written ones only. "Twice" counts one template twice in a
row on a skill while another source had an unseen question at the level.

| Program | Written, first 30 on a skill | Longest run of one template there | Twice | Weak slot, first six weeks | Due slot, first six weeks |
| --- | --- | --- | --- | --- | --- |
| cy | 100% | 0 | 0 | 41% | 24% |
| bc | 34% | 1 | 0 | 31% | 24% |
| sat-rw | 100% | 0 | 0 | 44% | 22% |
| sat-math | 33% | 1 | 0 | 42% | 24% |

## All four programs, full content

Skills not asked in the first six weeks, of 128 (Cybersecurity 24, Calculus 74, SAT RW 10, SAT Math 20). One learner a
row, one set a day.

| Learner | Minutes a day | Questions | Not asked | of cy | of bc | of sat-rw | of sat-math |
| --- | --- | --- | --- | --- | --- | --- | --- |
| steady | 5 | 208 | 89 | 18 | 60 | 0 | 11 |
| steady | 10 | 383 | 75 | 10 | 60 | 0 | 5 |
| steady | 20 | 748 | 33 | 0 | 33 | 0 | 0 |
| strong | 5 | 208 | 84 | 15 | 60 | 0 | 9 |
| strong | 10 | 383 | 64 | 8 | 55 | 0 | 1 |
| strong | 20 | 748 | 36 | 0 | 36 | 0 | 0 |
| struggling | 5 | 208 | 94 | 17 | 62 | 4 | 11 |
| struggling | 10 | 383 | 71 | 10 | 56 | 0 | 5 |
| struggling | 20 | 748 | 45 | 0 | 45 | 0 | 0 |

**Cause.** Rule 2 gives each program the same share of the questions, however many skills it has, and rule 3 gives new
skills two places in ten. Calculus has 74 skills.

## Weak in 4 of 30 skills

First week: share of practice questions on the four weak skills. 50 learners a row, the four chosen at random. Earlier
answers are mock evidence, at half weight, in the log before the first set. "A placement set a program" is one in SAT RW
and one in SAT Math just before the first day; their own questions count neither here nor as a skill asked.

| Minutes a day | Earlier answers | Mean share | Lowest | Reached 35% | Learners with a skill not asked in 6 weeks | Most such skills |
| --- | --- | --- | --- | --- | --- | --- |
| 5 | none | 25% | 0% | 13/50 | 16/50 | 5 |
| 5 | a placement set a program | 37% | 9% | 26/50 | 0/50 | 0 |
| 5 | one a skill | 41% | 6% | 35/50 | 0/50 | 0 |
| 5 | three a skill | 56% | 25% | 47/50 | 2/50 | 3 |
| 10 | none | 30% | 3% | 19/50 | 0/50 | 0 |
| 10 | a placement set a program | 40% | 11% | 31/50 | 0/50 | 0 |
| 10 | one a skill | 41% | 15% | 37/50 | 0/50 | 0 |
| 10 | three a skill | 52% | 29% | 46/50 | 0/50 | 0 |
| 20 | none | 36% | 16% | 26/50 | 0/50 | 0 |
| 20 | a placement set a program | 40% | 21% | 34/50 | 0/50 | 0 |
| 20 | one a skill | 40% | 20% | 36/50 | 0/50 | 0 |
| 20 | three a skill | 48% | 26% | 42/50 | 0/50 | 0 |

The suite checks the 10 minute rows from none, a placement set and one a skill. The report run checks the other 5 and 10
minute rows.

**Cause of the low shares.** Rule 3 calls a skill weak only from three answers. A placement set asks at most three
questions a group and so leaves every SAT skill with fewer than three. Part of the first week goes to reaching three,
and at 5 minutes a day a week is about 30 questions. Single learners fall well below the mean. With one earlier answer a
skill, the share rises with the number of the four that the answer got wrong: a weak skill answered right by luck does
not look weak.

**Cause of the gaps at 5 minutes.** The skills left out are in sat-math, at most 5 of 30 for one learner
from an empty log and 3 after earlier answers. Rule 2 gives SAT Math's 20 skills the same share as SAT
RW's 10, so each gets about half as many questions, and missed skills, due at once, take the Due, Weak and retry places
before a skill not yet met or not yet due.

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
