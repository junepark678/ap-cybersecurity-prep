# Trainer simulation report (TE1.3, #530)

Synthetic learners only. Written by `report.test.ts`; every run is seeded. The fold is `model.ts` of TE1.2 (#529).
The index is synthetic, sized as ADR 0010 section 2.8 says.

A learner of ability a answers a medium question right with chance a, an easy one a + 0.15, a hard one a - 0.15. Every
answer closes a small share of the gap to certainty. A question takes 30 to 90 seconds and its feedback 10.

## Targets

| Acceptance line | Result |
| --- | --- |
| No item within 30 days while unseen items remain | Met, except that a missed item may come back after 3 days, as rules 5 and 6 say. |
| None twice in one set | Met. |
| No skill three times running; the retry three after a miss | Met. |
| Weak in 4 of 30: 35% in week one, after placement or earlier answers | Met on average at 10 minutes a day (by little after placement), not by every learner. **Missed** at 5 minutes after placement. |
| Every other skill in six weeks | Met, except **missed** from an empty log at 5 minutes a day. |
| Placement | 12 questions. Rank correlation above the floors of section 3.9. |

## The learners

- **steady, SAT RW only**: only SAT RW on, 60 items a skill; ability 0.45-0.75; 10 minutes a day.
- **steady, content for one**: all four on, content only for SAT RW; otherwise as above.
- **strong**: all four on, full content; ability 0.75-0.9; two 5-minute sets a day.
- **struggling**: all four on, full content; ability 0.25-0.45; one 5-minute set a day.
- **irregular**: all four on, SAT RW exam on 2027-03-06; a 20-minute set on one day in five.
- **weak in 4 of 30**: SAT RW and SAT Math on; 0.25 in four skills, 0.9 in the rest; 10 minutes a day.

## 200 days

| Learner | Sets | Questions | Twice in a set | Three running | Retries given/due | Stretch | Skills on | Not asked in 6 weeks |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| steady, SAT RW only | 200 | 1815 | 0 | 0 | 278/278 | 736 | 10 | 0 |
| steady, content for one | 200 | 1815 | 0 | 0 | 275/275 | 770 | 10 | 0 |
| strong | 400 | 1967 | 0 | 0 | 177/177 | 378 | 128 | 56 |
| struggling | 200 | 961 | 0 | 0 | 194/194 | 1 | 128 | 91 |
| irregular | 41 | 734 | 0 | 0 | 168/168 | 25 | 128 | 89 |
| weak in 4 of 30 | 200 | 1815 | 0 | 0 | 292/292 | 616 | 30 | 0 |

"Three running" counts within a set; across the end of a set and the start of the next it happened
0 times in these runs, though no rule prevents it.

## Repeats within 30 days

| Learner | Repeats | Unseen in the skill: missed item, 3 days or more | Missed, under 3 days | Answered right | Unseen only in another skill |
| --- | --- | --- | --- | --- | --- |
| steady, SAT RW only | 160 | 141 | 0 | 0 | 19 |
| steady, content for one | 198 | 177 | 0 | 0 | 21 |
| strong | 79 | 72 | 0 | 0 | 7 |
| struggling | 55 | 55 | 0 | 0 | 0 |
| irregular | 14 | 14 | 0 | 0 | 0 |
| weak in 4 of 30 | 0 | 0 | 0 | 0 | 0 |

The third column is by design: the level the item came from had no unseen item left but held a missed one 3 days old,
so rule 5 does not count it as empty. The last column is rules 3 and 4, which choose the skill without regard to what is unseen.

## All four programs, full content

Skills not asked in the first six weeks, of 128 (Cybersecurity 24, Calculus 74, SAT RW 10, SAT Math 20). One learner a
row, one set a day.

| Learner | Minutes a day | Questions | Not asked | of cy | of bc | of sat-rw | of sat-math |
| --- | --- | --- | --- | --- | --- | --- | --- |
| steady | 5 | 207 | 87 | 12 | 62 | 4 | 9 |
| steady | 10 | 382 | 63 | 6 | 53 | 0 | 4 |
| steady | 20 | 747 | 44 | 0 | 44 | 0 | 0 |
| strong | 5 | 207 | 82 | 10 | 65 | 0 | 7 |
| strong | 10 | 382 | 59 | 5 | 52 | 0 | 2 |
| strong | 20 | 747 | 43 | 0 | 43 | 0 | 0 |
| struggling | 5 | 207 | 88 | 14 | 61 | 0 | 13 |
| struggling | 10 | 382 | 68 | 8 | 57 | 0 | 3 |
| struggling | 20 | 747 | 44 | 0 | 44 | 0 | 0 |

**Cause.** Rule 2 gives each program the same share of the questions, however many skills it has, and rule 3 gives new
skills two places in ten. Calculus has 74 skills.

## Weak in 4 of 30 skills

First week: share of practice questions on the four weak skills. 50 learners a row, the four chosen at random. Earlier
answers are mock evidence, at half weight, in the log before the first set. "A placement set a program" is one in SAT RW
and one in SAT Math just before the first day; their own questions count neither here nor as a skill asked.

| Minutes a day | Earlier answers | Mean share | Lowest | Reached 35% | Learners with a skill not asked in 6 weeks | Most such skills |
| --- | --- | --- | --- | --- | --- | --- |
| 5 | none | 22% | 0% | 7/50 | 5/50 | 6 |
| 5 | a placement set a program | 31% | 6% | 20/50 | 0/50 | 0 |
| 5 | one a skill | 37% | 6% | 29/50 | 0/50 | 0 |
| 5 | three a skill | 55% | 29% | 45/50 | 0/50 | 0 |
| 10 | none | 31% | 2% | 19/50 | 0/50 | 0 |
| 10 | a placement set a program | 36% | 20% | 25/50 | 0/50 | 0 |
| 10 | one a skill | 42% | 6% | 35/50 | 0/50 | 0 |
| 10 | three a skill | 54% | 28% | 46/50 | 0/50 | 0 |
| 20 | none | 36% | 18% | 28/50 | 0/50 | 0 |
| 20 | a placement set a program | 40% | 19% | 38/50 | 0/50 | 0 |
| 20 | one a skill | 42% | 16% | 39/50 | 0/50 | 0 |
| 20 | three a skill | 52% | 31% | 44/50 | 0/50 | 0 |

The test checks the 5 and 10 minute rows.

**Cause of the low shares.** Rule 3 calls a skill weak only from three answers. A placement set asks at most three
questions a group and so leaves every SAT skill with fewer than three. Part of the first week goes to reaching three,
and at 5 minutes a day a week is about 30 questions. Single learners fall well below the mean. With one earlier answer a
skill, the share rises with the number of the four that the answer got wrong: a weak skill answered right by luck does
not look weak.

**Cause of the gap at 5 minutes from an empty log.** Every skill left out is in SAT Math. Rule 2 gives its 20 skills the
same share as SAT RW's 10, and under rule 3 a new skill waits while missed skills, due at once, take the Due, Weak and
retry places.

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
