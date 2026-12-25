# Trainer simulation report (TE1.3, #530)

Synthetic learners only. Written by `report.test.ts`; every run is seeded. The fold is `model.ts` of TE1.2 (#529).
The index is synthetic, sized as ADR 0010 section 2.8 says.

A learner of ability a answers a medium question right with chance a, an easy one a + 0.15, a hard one a - 0.15. Every
answer closes a small share of the gap to certainty. A question takes 30 to 90 seconds and its feedback 10.

## Targets

| Acceptance line | Result |
| --- | --- |
| No item within 30 days while unseen items remain | Met for the level asked. **Missed** for the skill as a whole. |
| None twice in one set | Met. |
| No skill three times running; the retry three after a miss | Met. |
| Weak in 4 of 30: 35% in week one | **Missed** from an empty log. Met on average once every skill has three answers, not by every learner. |
| Every other skill in six weeks | **Missed** from an empty log at 5 and 10 minutes a day. Met at 20, or with three earlier answers. |
| Placement rank correlation at least 0.6 | **Missed** for all four programs. |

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
| steady, SAT RW only | 200 | 1815 | 0 | 0 | 279/279 | 742 | 10 | 0 |
| steady, content for one | 200 | 1815 | 0 | 0 | 280/280 | 729 | 10 | 0 |
| strong | 400 | 1967 | 0 | 0 | 181/181 | 309 | 128 | 76 |
| struggling | 200 | 961 | 0 | 0 | 182/182 | 0 | 128 | 107 |
| irregular | 41 | 734 | 0 | 0 | 163/163 | 17 | 128 | 100 |
| weak in 4 of 30 | 200 | 1815 | 0 | 0 | 291/291 | 587 | 30 | 0 |

"Three running" counts within a set; across the end of a set and the start of the next it happened
0 times in these runs, though no rule prevents it.

With all four programs on there are 128 skills, and at these volumes a learner meets only part of them in six weeks.
The 30-skill target below says nothing about that case.

Stretch is high once every skill is solid and little is due. Stretch skills have no order but the tie by set id, which
stays the same through a set, so such a set goes round three skills: the lowest hash not among the last two.

## Repeats within 30 days

| Learner | Repeats | Unseen at the same level | Unseen at another level of the skill | Unseen only in another skill |
| --- | --- | --- | --- | --- |
| steady, SAT RW only | 371 | 0 | 363 | 8 |
| steady, content for one | 481 | 0 | 441 | 40 |
| strong | 336 | 0 | 336 | 0 |
| struggling | 93 | 0 | 93 | 0 |
| irregular | 26 | 0 | 26 | 0 |
| weak in 4 of 30 | 9 | 0 | 9 | 0 |

**Cause.** Rule 5 fixes the level from the skill's strength before rule 6 looks at what has been seen, and a level with
only seen items is not "empty", since a seen item is still pickable. A SAT Reading and Writing skill with 60 items has
about 20 at a level, so a learner who settles at one level comes round to them while 40 others wait. Treating a level
with nothing unseen or 30 days old as empty would close the third column; that is a change to the ADR.

## Weak in 4 of 30 skills

First week: share of questions on the four weak skills. 50 learners a row, the four chosen at random.

| Minutes a day | Earlier answers | Mean share | Lowest | Reached 35% | Learners with a skill not asked in 6 weeks | Most such skills |
| --- | --- | --- | --- | --- | --- | --- |
| 5 | none | 20% | 0% | 7/50 | 50/50 | 12 |
| 5 | three a skill | 55% | 25% | 47/50 | 0/50 | 0 |
| 10 | none | 24% | 0% | 13/50 | 14/50 | 3 |
| 10 | three a skill | 55% | 29% | 48/50 | 0/50 | 0 |
| 20 | none | 32% | 12% | 19/50 | 0/50 | 0 |
| 20 | three a skill | 53% | 30% | 45/50 | 0/50 | 0 |

The 10-minute rows are the ones the test checks; the others show what practice time changes.

**Cause.** Rule 3 calls a skill weak only from three answers, and new skills arrive in curriculum order, two slots in
ten. From an empty log a weak skill late in the order is not met, or not three times, within the week. The same pace
limits six-week coverage. A short set also never reaches the later slots of the rhythm: a 5-minute set seldom passes
position 5, so it has no stretch slot and one new slot.

## Placement

Each group's ability is uniform on 0.25 to 0.95, its skills within 0.05 of that. The estimate is the group rate P of
section 3.8. "Plain" is not the picker: the share right of the same number of medium questions, spread the same way.

| Program | Groups | Correlation | Plain, same questions | Correlation if abilities spread 0.05-0.98 |
| --- | --- | --- | --- | --- |
| cy | 5 | 0.50 | 0.50 | 0.61 |
| bc | 10 | 0.40 | 0.41 | 0.52 |
| sat-rw | 4 | 0.51 | 0.53 | 0.60 |
| sat-math | 4 | 0.49 | 0.53 | 0.62 |

**Cause.** At most 12 questions and 3 a group. BC has ten groups, so eight of them get a single right-or-wrong answer.
The picker's ranking is close to what the plain count gets from as many answers, so no choice of skill or level within
those limits is likely to reach 0.6 at this spread. The wider spread is shown because the figure depends on how much a
learner's groups really differ, which nothing here measures.
