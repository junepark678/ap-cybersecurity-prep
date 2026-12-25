// The simulation report of TE1.3 (#530): synthetic learners only, driven through the real set controller and fold. Everything is seeded, so the numbers repeat. `it.fails` marks an acceptance target that the rules of
// ADR 0010 section 3.9 do not reach; REPORT.md gives the numbers and the rule behind each. To write it again:
//   APCY_SIM_REPORT=1 npx vitest run src/trainer/simulate
import { writeFileSync } from 'node:fs';
import { beforeAll, describe, expect, it } from 'vitest';
import type { Program, TrainerIndex } from '../types';
import { FULL, syntheticIndex } from './content';
import { between, practise, type Learner } from './learner';
import { measure, missing, placement, plainCorrelation, weakInFour, weakRuns, type Start } from './measure';

const full = syntheticIndex();
const rw = syntheticIndex(skill => skill.program === 'sat-rw' ? FULL['sat-rw'] : null);
const off = { on: false, exam: null };
const uniform = (low: number, high: number) => (_: string, random: () => number) => between(random, low, high);
const PROGRAMS: Program[] = ['cy', 'bc', 'sat-rw', 'sat-math'];
const SPREAD: [number, number] = [0.25, 0.95];
/** Just under what was measured (ADR 0010 section 3.9). */
const FLOOR: Record<Program, number> = { cy: 0.45, bc: 0.35, 'sat-rw': 0.45, 'sat-math': 0.45 };
const STARTS: Start[] = ['empty', 'placement', 'one', 'three'];
const START_NAMES: Record<Start, string> = { empty: 'none', placement: 'a placement set a program', one: 'one a skill', three: 'three a skill' };

const LEARNERS: { name: string; what: string; index: TrainerIndex; learner: Learner }[] = [
  { name: 'steady, SAT RW only', what: 'only SAT RW on, 60 items a skill; ability 0.45-0.75; 10 minutes a day', index: rw,
    learner: { seed: 1, ability: uniform(0.45, 0.75), learns: 0.01, sets: () => [10], programs: { cy: off, bc: off, 'sat-math': off } } },
  { name: 'steady, content for one', what: 'all four on, content only for SAT RW; otherwise as above', index: rw,
    learner: { seed: 2, ability: uniform(0.45, 0.75), learns: 0.01, sets: () => [10] } },
  { name: 'strong', what: 'all four on, full content; ability 0.75-0.9; two 5-minute sets a day', index: full,
    learner: { seed: 3, ability: uniform(0.75, 0.9), learns: 0.02, sets: () => [5, 5] } },
  { name: 'struggling', what: 'all four on, full content; ability 0.25-0.45; one 5-minute set a day', index: full,
    learner: { seed: 4, ability: uniform(0.25, 0.45), learns: 0.005, sets: () => [5] } },
  { name: 'irregular', what: 'all four on, SAT RW exam on 2027-03-06; a 20-minute set on one day in five', index: full,
    learner: { seed: 5, ability: uniform(0.45, 0.75), learns: 0.01, sets: (_, random) => random() < 0.2 ? [20] : [],
      programs: { 'sat-rw': { on: true, exam: '2027-03-06' } } } },
  { name: 'weak in 4 of 30', what: 'SAT RW and SAT Math on; 0.25 in four skills, 0.9 in the rest; 10 minutes a day', index: full,
    learner: weakInFour(1, full, 'empty').learner }
];

let runs: (ReturnType<typeof measure> & { name: string; skills: number; unasked: number })[];
const weak = new Map<string, Awaited<ReturnType<typeof weakRuns>>>();
const weakAt = (minutes: number, start: Start) => weak.get(`${minutes} ${start}`)!;
let placed: (Awaited<ReturnType<typeof placement>> & { plain: number })[];

beforeAll(async () => {
  runs = [];
  for (const { name, index, learner } of LEARNERS) {
    const asked = await practise(learner, index, 200);
    const skills = index.skills.filter(skill => index.pools[skill.id] && learner.programs?.[skill.program]?.on !== false).map(skill => skill.id);
    runs.push({ name, ...measure(asked, index), skills: skills.length, unasked: missing(asked, skills, 42).length });
  }
  for (const minutes of [5, 10]) {
    for (const start of STARTS) weak.set(`${minutes} ${start}`, await weakRuns(full, start, 50, minutes));
  }
  placed = [];
  for (const program of PROGRAMS) {
    const result = await placement(full, program, 500, SPREAD);
    placed.push({ ...result, plain: plainCorrelation(result.groups, 12, 3, 20_000, SPREAD) });
  }
}, 900_000);

describe('200 days', () => {
  it('shows no item twice in a set', () => {
    for (const run of runs) expect(run.twiceInASet, run.name).toBe(0);
  });
  it('repeats no item within 30 days while its skill has unseen ones, save one missed 3 days or more before', () => {
    for (const run of runs) expect([run.rightAgain, run.missedTooSoon], run.name).toEqual([0, 0]);
  });
  it('asks no skill three times running', () => {
    for (const run of runs) expect(run.tripleInSet, run.name).toBe(0);
  });
  it('brings every retry three questions after its miss, as another item', () => {
    for (const run of runs) {
      expect(run.retriesDue, run.name).toBeGreaterThan(50);
      expect(run.retriesGiven, run.name).toBe(run.retriesDue);
    }
  });
});

describe('weak in 4 of 30 skills, 50 learners', () => {
  const known: Start[] = ['placement', 'one', 'three'];
  it.each(known)('at 10 minutes a day, after %s: at least 35% of the first week on the four, on average', start => {
    expect(weakAt(10, start).mean).toBeGreaterThanOrEqual(0.35);
  });
  it.each(known.slice(1))('at 5 minutes a day, after %s: the same', start => {
    expect(weakAt(5, start).mean).toBeGreaterThanOrEqual(0.35);
  });
  it.fails('at 5 minutes a day, after placement: the same (missed: Weak needs three answers)', () => {
    expect(weakAt(5, 'placement').mean).toBeGreaterThanOrEqual(0.35);
  });
  it.each(STARTS)('at 10 minutes a day, after %s: every other skill within six weeks', start => {
    expect(weakAt(10, start).unasked).toBe(0);
  });
  it.each(known)('at 5 minutes a day, after %s: every other skill within six weeks', start => {
    expect(weakAt(5, start).unasked).toBe(0);
  });
  it.fails('at 5 minutes a day, from an empty log: every other skill within six weeks (missed: rules 2 and 3)', () => {
    expect(weakAt(5, 'empty').unasked).toBe(0);
  });
});

describe('placement, 500 learners a program', () => {
  it('asks 12 questions', () => {
    for (const { fewest, most } of placed) expect([fewest, most]).toEqual([12, 12]);
  });
  it.each(PROGRAMS)('ranks the groups of %s no worse than the floor', program => {
    expect(placed.find(result => result.program === program)!.correlation).toBeGreaterThanOrEqual(FLOOR[program]);
  });
});

it.runIf(process.env.APCY_SIM_REPORT)('writes REPORT.md', async () => {
  const percent = (share: number) => `${Math.round(share * 100)}%`;
  const table = (head: string[], rows: (string | number)[][]) =>
    [head, head.map(() => '---'), ...rows].map(row => `| ${row.join(' | ')} |`).join('\n');
  const volumes: (string | number)[][] = [];
  for (const minutes of [5, 10, 20]) {
    for (const start of STARTS) {
      const r = minutes === 20 ? await weakRuns(full, start, 50, minutes) : weakAt(minutes, start);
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
  const report = `# Trainer simulation report (TE1.3, #530)

Synthetic learners only. Written by \`report.test.ts\`; every run is seeded. The fold is \`model.ts\` of TE1.2 (#529).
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

## All four programs, full content

Skills not asked in the first six weeks, of 128 (Cybersecurity 24, Calculus 74, SAT RW 10, SAT Math 20). One learner a
row, one set a day.

${table(['Learner', 'Minutes a day', 'Questions', 'Not asked', 'of cy', 'of bc', 'of sat-rw', 'of sat-math'], everything)}

**Cause.** Rule 2 gives each program the same share of the questions, however many skills it has, and rule 3 gives new
skills two places in ten. Calculus has 74 skills.

## Weak in 4 of 30 skills

First week: share of practice questions on the four weak skills. 50 learners a row, the four chosen at random. Earlier
answers are mock evidence, at half weight, in the log before the first set. "A placement set a program" is one in SAT RW
and one in SAT Math just before the first day; their own questions count neither here nor as a skill asked.

${table(['Minutes a day', 'Earlier answers', 'Mean share', 'Lowest', 'Reached 35%', 'Learners with a skill not asked in 6 weeks', 'Most such skills'], volumes)}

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

${table(['Program', 'Groups', 'Correlation', 'Plain, same questions', 'Correlation if abilities spread 0.05-0.98'], wide)}

At most 12 questions and 3 a group. BC has ten groups, so eight of them get a single right-or-wrong answer. The picker's
ranking is close to what the plain count gets from as many answers, so the limit is the number of answers more than the
choice of them. The wider spread is shown because the figure depends on how much a learner's groups really differ, which
nothing here measures.
`;
  writeFileSync(new URL('./REPORT.md', import.meta.url), report);
}, 900_000);
