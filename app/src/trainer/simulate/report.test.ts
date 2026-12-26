// The report of the simulation of TE1.3 (#530): synthetic learners only, driven through the real set controller and
// fold, everything seeded, so the numbers repeat. It takes minutes, so it runs only when asked. It also holds the rows
// the suite leaves out. To write it again:
//   APCY_SIM_REPORT=1 npx vitest run src/trainer/simulate
import { writeFileSync } from 'node:fs';
import { beforeAll, describe, expect, it } from 'vitest';
import { practise } from './learner';
import { missing, placement, weakRuns, type Start } from './measure';
import { crowded, full, LEARNERS, longRuns, mixed, placementRuns, PROGRAMS, uniform } from './scenarios';

const STARTS: Start[] = ['empty', 'placement', 'one', 'three'];
const START_NAMES: Record<Start, string> = { empty: 'none', placement: 'a placement set a program', one: 'one a skill', three: 'three a skill' };

describe.runIf(process.env.APCY_SIM_REPORT)('the report run', () => {
  const weak = new Map<string, Awaited<ReturnType<typeof weakRuns>>>();
  const weakAt = (minutes: number, start: Start) => weak.get(`${minutes} ${start}`)!;
  let many: Awaited<ReturnType<typeof weakRuns>>;
  beforeAll(async () => {
    for (const minutes of [5, 10, 20]) {
      for (const start of STARTS) weak.set(`${minutes} ${start}`, await weakRuns(full, start, 50, minutes));
    }
    many = await weakRuns(full, 'empty', 300, 5);
  }, 900_000);

  // A third at 5 minutes a day, where a week is about 30 questions and the new skills have three places in ten (C45).
  const known: Start[] = ['placement', 'one', 'three'];
  it.each(known)('at 5 minutes a day, after %s: at least a third of the first week on the four, on average', start => {
    expect(weakAt(5, start).mean).toBeGreaterThanOrEqual(1 / 3);
  });
  it('at 10 minutes a day, after three: at least 35%', () => {
    expect(weakAt(10, 'three').mean).toBeGreaterThanOrEqual(0.35);
  });
  it('at 10 minutes a day, after three: every skill within six weeks', () => {
    expect(weakAt(10, 'three').unasked).toBe(0);
  });
  // Of 300 learners two leave a skill out from an empty log, and two after three answers a skill: these 50 do not.
  it.each(STARTS)('at 5 minutes a day, after %s: every skill within six weeks', start => {
    expect(weakAt(5, start).unasked).toBe(0);
  });
  it('at 5 minutes a day, from an empty log: of 300 learners at most 5 leave a skill out in six weeks', () => {
    expect(many.left).toBeLessThanOrEqual(5);
  });

  it('writes REPORT.md', async () => {
    const runs = await longRuns(), placed = await placementRuns();
    const percent = (share: number) => `${Math.round(share * 100)}%`;
    const table = (head: string[], rows: (string | number)[][]) =>
      [head, head.map(() => '---'), ...rows].map(row => `| ${row.join(' | ')} |`).join('\n');
    const volumes: (string | number)[][] = [];
    for (const minutes of [5, 10, 20]) {
      for (const start of STARTS) {
        const r = weakAt(minutes, start);
        volumes.push([minutes, START_NAMES[start], percent(r.mean), percent(r.lowest), `${r.reached}/50`, `${r.left}/50`, r.unasked]);
      }
    }
    const everything: (string | number)[][] = [];
    for (const [name, low, high, learns] of [['steady', 0.45, 0.75, 0.01], ['strong', 0.75, 0.9, 0.02], ['struggling', 0.25, 0.45, 0.005]] as const) {
      for (const minutes of [5, 10, 20]) {
        const asked = await practise({ seed: 6, ability: uniform(low, high), learns, sets: () => [minutes] }, full, 42);
        const left = missing(asked, full.skills.map(skill => skill.id), 42);
        everything.push([name, minutes, asked.length, left.length,
          ...PROGRAMS.map(program => full.skills.filter(skill => skill.program === program && left.includes(skill.id)).length)]);
      }
    }
    const wide: (string | number)[][] = [];
    for (const [i, program] of PROGRAMS.entries()) {
      const { correlation, groups, plain } = placed[i];
      const other = await placement(full, program, 500, [0.05, 0.98]);
      wide.push([program, groups, correlation.toFixed(2), plain.toFixed(2), other.correlation.toFixed(2)]);
    }
    const same: (string | number)[][] = [];
    for (const [name, low, high, learns] of [['steady', 0.45, 0.75, 0.01], ['struggling', 0.25, 0.45, 0.005]] as const) {
      const { thrice, narrow } = await crowded(low, high, learns);
      same.push([name, percent(thrice), percent(narrow)]);
    }
    const sources: (string | number)[][] = [];
    for (const program of PROGRAMS) {
      const r = await mixed(program);
      sources.push([program, percent(r.written), r.longest, r.twice, percent(r.weak), percent(r.due)]);
    }
    const gaps = [5, 10, 20].flatMap(minutes => STARTS.filter(start => weakAt(minutes, start).left)
      .map(start => `at ${minutes} minutes from ${START_NAMES[start]} by ${weakAt(minutes, start).left} learners in 50`));
    const leaves = `${many.left} ${many.left === 1 ? 'leaves' : 'leave'} a skill out`;
    const report = `# Trainer simulation report (TE1.3, #530)

Synthetic learners only. Written by \`report.test.ts\`; every run is seeded. The fold is \`model.ts\` of TE1.2 (#529).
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
| Weak in 4 of 30, in week one, after placement or earlier answers: a third at 5 minutes a day, 35% at 10 | Met on average, after placement by little (${percent(weakAt(5, 'placement').mean)} and ${percent(weakAt(10, 'placement').mean)}), not by every learner. |
| Every skill in six weeks, with the two SAT programs on | ${gaps.length ? `**Missed** ${gaps.join(', ')}.` : 'Met at 5, 10 and 20 minutes a day by the 50 learners of every row.'} Of 300 learners at 5 minutes a day from an empty log, ${leaves}. With all four programs on it is missed at every length. |
| Placement | 12 questions. Rank correlation above the floors of section 3.9. |

## The learners

${LEARNERS.map(({ name, what }) => `- **${name}**: ${what}.`).join('\n')}

## 200 days

${table(['Learner', 'Sets', 'Questions', 'Twice in a set', 'Three running', 'Retries given/due', 'Stretch', 'Skills on', 'Not asked in 6 weeks'],
    runs.map(r => [r.name, r.sets, r.questions, r.twiceInASet, r.tripleInSet, `${r.retriesGiven}/${r.retriesDue}`, r.stretch, r.skills, r.unasked]))}

"Three running" counts within a set; across the end of a set and the start of the next it happened
${runs.reduce((sum, r) => sum + r.tripleAcrossSets, 0)} times in these runs, though no rule prevents it.

## Repeats within 30 days

${table(['Learner', 'Repeats', 'Unseen in the skill: missed item, 3 days or more', 'Missed, under 3 days', 'Answered right', 'Unseen only in another skill'],
    runs.map(r => [r.name, r.repeats, r.missedAgain, r.missedTooSoon, r.rightAgain, r.unseenOtherSkill]))}

The third column is by design: the level the item came from had no unseen item left but held a missed one 3 days old,
so rule 5 does not count it as empty. The last column is rules 3 and 4, which choose the skill without regard to what is unseen.

## The same skill in one set

Ten-minute sets with only SAT RW on, 20 learners a row, six weeks each, the abilities of the 200-day learners.

${table(['Learner', 'Sets with one skill three times or more', 'Sets with three skills filling 80% or more'], same)}

Two questions on a skill in one set cost it nothing in the weak slot; from the third on, the other weak skills come
first. The retry and the due slot can still bring a skill back.

## Written and template questions

One program on, ten minutes a day for 200 days, ability 0.45-0.75, three learners a row. A Calculus skill has 15 written
questions here and a SAT Math one 30, a third at each level, and both have two templates. The others have written ones only. "Twice" counts one template twice in a
row on a skill while another source had an unseen question at the level.

${table(['Program', 'Written, first 30 on a skill', 'Longest run of one template there', 'Twice', 'Weak slot, first six weeks', 'Due slot, first six weeks'], sources)}

## All four programs, full content

Skills not asked in the first six weeks, of 128 (Cybersecurity 24, Calculus 74, SAT RW 10, SAT Math 20). One learner a
row, one set a day.

${table(['Learner', 'Minutes a day', 'Questions', 'Not asked', 'of cy', 'of bc', 'of sat-rw', 'of sat-math'], everything)}

**Cause.** Rule 2 gives each program the same share of the questions, however many skills it has, and rule 3 gives new
skills three places in ten. Calculus has 74 skills.

## Weak in 4 of 30 skills

First week: share of practice questions on the four weak skills. 50 learners a row, the four chosen at random. Earlier
answers are mock evidence, at half weight, in the log before the first set. "A placement set a program" is one in SAT RW
and one in SAT Math just before the first day; their own questions count neither here nor as a skill asked.

${table(['Minutes a day', 'Earlier answers', 'Mean share', 'Lowest', 'Reached 35%', 'Learners with a skill not asked in 6 weeks', 'Most such skills'], volumes)}

The suite checks the 10 minute rows from none, a placement set and one a skill. The report run checks the other 5 and 10
minute rows. The line is 35% at 10 minutes a day and a third at 5 (ADR 0010, C45).

**Cause of the low shares.** Rule 3 calls a skill weak only from three answers. A placement set asks at most three
questions a group and so leaves every SAT skill with fewer than three. Part of the first week goes to reaching three,
and at 5 minutes a day a week is about 30 questions. Single learners fall well below the mean. With one earlier answer a
skill, the share rises with the number of the four that the answer got wrong: a weak skill answered right by luck does
not look weak.

**Every skill at 5 minutes.** Rule 3 gives new skills three places in ten. With two, 16 of the 50 learners from an
empty log left a skill out, and 94 of 300. Of the 300, ${leaves} now${many.left ? `, at most ${many.unasked} of 30, in ${many.programs.join(' and ')}` : ''}. Rule 2 gives SAT Math's 20 skills the same share as SAT
RW's 10, so each gets about half as many questions, and missed skills, due at once, take the Due, Weak and retry places
before a skill not yet met or not yet due. The third place is paid for by the first week's share above: a new place
that finds a new skill is not a weak one. Once every skill is met it goes to the weak.

## Placement

Each group's ability is uniform on 0.25 to 0.95, its skills within 0.05 of that. The estimate is the group rate P of
section 3.8. "Plain" is not the picker: the share right of the same number of medium questions, spread the same way.

${table(['Program', 'Groups', 'Correlation', 'Plain, same questions', 'Correlation if abilities spread 0.05-0.98'], wide)}

At most 12 questions and 3 a group. BC has ten groups, so eight of them get a single right-or-wrong answer. The picker's
ranking is close to what the plain count gets from as many answers, so the limit is the number of answers more than the
choice of them. The wider spread is shown because the figure depends on how much a learner's groups really differ, which
nothing here measures.
`;
    writeFileSync(new URL('./REPORT.md', import.meta.url), report);
  }, 900_000);
});
