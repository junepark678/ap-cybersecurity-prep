// The simulation report of TE1.3 (#530): synthetic learners only, driven through the real set controller and fold. Everything is seeded, so the numbers repeat. `it.fails` marks an acceptance target that the rules of
// ADR 0010 section 3.9 do not reach; REPORT.md gives the numbers and the rule behind each. To write it again:
//   APCY_SIM_REPORT=1 npx vitest run src/trainer/simulate
import { writeFileSync } from 'node:fs';
import { beforeAll, describe, expect, it } from 'vitest';
import type { Program, TrainerIndex } from '../types';
import { FULL, syntheticIndex } from './content';
import { between, practise, type Learner } from './learner';
import { measure, missing, placement, plainCorrelation, weakInFour, weakRuns } from './measure';

const full = syntheticIndex();
const rw = syntheticIndex(skill => skill.program === 'sat-rw' ? FULL['sat-rw'] : null);
const off = { on: false, exam: null };
const uniform = (low: number, high: number) => (_: string, random: () => number) => between(random, low, high);
const PROGRAMS: Program[] = ['cy', 'bc', 'sat-rw', 'sat-math'];
const SPREAD: [number, number] = [0.25, 0.95];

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
    learner: weakInFour(1, full, false).learner }
];

let runs: (ReturnType<typeof measure> & { name: string; skills: number; unasked: number })[];
let fresh: Awaited<ReturnType<typeof weakRuns>>, known: typeof fresh;
let placed: (Awaited<ReturnType<typeof placement>> & { plain: number })[];

beforeAll(async () => {
  runs = [];
  for (const { name, index, learner } of LEARNERS) {
    const asked = await practise(learner, index, 200);
    const skills = index.skills.filter(skill => index.pools[skill.id] && learner.programs?.[skill.program]?.on !== false).map(skill => skill.id);
    runs.push({ name, ...measure(asked, index), skills: skills.length, unasked: missing(asked, skills, 42).length });
  }
  fresh = await weakRuns(full, false, 50);
  known = await weakRuns(full, true, 50);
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
  it('repeats no item within 30 days while its skill has unseen items at the level asked', () => {
    for (const run of runs) expect(run.unseenSameLevel, run.name).toBe(0);
  });
  it.fails('repeats no item within 30 days while its skill has any unseen item (missed: rule 5 before rule 6)', () => {
    for (const run of runs) expect(run.unseenOtherLevel, run.name).toBe(0);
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
  it('with three earlier answers a skill: at least 35% of the first week on average, every other skill in six weeks', () => {
    expect(known.mean).toBeGreaterThanOrEqual(0.35);
    expect(known.unasked).toBe(0);
  });
  it.fails('with three earlier answers a skill: 35% for every one of them (missed: chance in three answers)', () => {
    expect(known.reached).toBe(known.seeds);
  });
  it.fails('from an empty log: at least 35% of the first week (missed: rule 3, weak needs three answers)', () => {
    expect(fresh.mean).toBeGreaterThanOrEqual(0.35);
  });
  it.fails('from an empty log: every other skill in six weeks (missed: new skills arrive two or so a day)', () => {
    expect(fresh.unasked).toBe(0);
  });
});

describe('placement, 500 learners a program', () => {
  it('asks 12 questions', () => {
    for (const { fewest, most } of placed) expect([fewest, most]).toEqual([12, 12]);
  });
  // Not the target: a guard, so that a broken placement does not hide behind the known misses below.
  it('ranks the groups far better than chance', () => {
    for (const { program, correlation } of placed) expect(correlation, program).toBeGreaterThan(0.35);
  });
  it.fails.each(PROGRAMS)('ranks the groups of %s with a mean correlation of 0.6 (missed: 12 questions, 3 a group)', program => {
    expect(placed.find(result => result.program === program)!.correlation).toBeGreaterThanOrEqual(0.6);
  });
});

it.runIf(process.env.APCY_SIM_REPORT)('writes REPORT.md', async () => {
  const percent = (share: number) => `${Math.round(share * 100)}%`;
  const table = (head: string[], rows: (string | number)[][]) =>
    [head, head.map(() => '---'), ...rows].map(row => `| ${row.join(' | ')} |`).join('\n');
  const volumes: (string | number)[][] = [];
  for (const minutes of [5, 10, 20]) {
    for (const before of [false, true]) {
      const r = await weakRuns(full, before, 50, minutes);
      volumes.push([minutes, before ? 'three a skill' : 'none', percent(r.mean), percent(r.lowest), `${r.reached}/50`, `${r.left}/50`, r.unasked]);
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
| No item within 30 days while unseen items remain | Met for the level asked. **Missed** for the skill as a whole. |
| None twice in one set | Met. |
| No skill three times running; the retry three after a miss | Met. |
| Weak in 4 of 30: 35% in week one | **Missed** from an empty log. Met on average once every skill has three answers, not by every learner. |
| Every other skill in six weeks | **Missed** from an empty log at 5 and 10 minutes a day. Met at 20, or with three earlier answers. |
| Placement rank correlation at least 0.6 | **Missed** for all four programs. |

## The learners

${LEARNERS.map(({ name, what }) => `- **${name}**: ${what}.`).join('\n')}

## 200 days

${table(['Learner', 'Sets', 'Questions', 'Twice in a set', 'Three running', 'Retries given/due', 'Stretch', 'Skills on', 'Not asked in 6 weeks'],
    runs.map(r => [r.name, r.sets, r.questions, r.twiceInASet, r.tripleInSet, `${r.retriesGiven}/${r.retriesDue}`, r.stretch, r.skills, r.unasked]))}

"Three running" counts within a set; across the end of a set and the start of the next it happened
${runs.reduce((sum, r) => sum + r.tripleAcrossSets, 0)} times in these runs, though no rule prevents it.

With all four programs on there are 128 skills, and at these volumes a learner meets only part of them in six weeks.
The 30-skill target below says nothing about that case.

Stretch is high once every skill is solid and little is due. Stretch skills have no order but the tie by set id, which
stays the same through a set, so such a set goes round three skills: the lowest hash not among the last two.

## Repeats within 30 days

${table(['Learner', 'Repeats', 'Unseen at the same level', 'Unseen at another level of the skill', 'Unseen only in another skill'],
    runs.map(r => [r.name, r.repeats, r.unseenSameLevel, r.unseenOtherLevel, r.unseenOtherSkill]))}

**Cause.** Rule 5 fixes the level from the skill's strength before rule 6 looks at what has been seen, and a level with
only seen items is not "empty", since a seen item is still pickable. A SAT Reading and Writing skill with 60 items has
about 20 at a level, so a learner who settles at one level comes round to them while 40 others wait. Treating a level
with nothing unseen or 30 days old as empty would close the third column; that is a change to the ADR.

## Weak in 4 of 30 skills

First week: share of questions on the four weak skills. 50 learners a row, the four chosen at random.

${table(['Minutes a day', 'Earlier answers', 'Mean share', 'Lowest', 'Reached 35%', 'Learners with a skill not asked in 6 weeks', 'Most such skills'], volumes)}

The 10-minute rows are the ones the test checks; the others show what practice time changes.

**Cause.** Rule 3 calls a skill weak only from three answers, and new skills arrive in curriculum order, two slots in
ten. From an empty log a weak skill late in the order is not met, or not three times, within the week. The same pace
limits six-week coverage. A short set also never reaches the later slots of the rhythm: a 5-minute set seldom passes
position 5, so it has no stretch slot and one new slot.

## Placement

Each group's ability is uniform on 0.25 to 0.95, its skills within 0.05 of that. The estimate is the group rate P of
section 3.8. "Plain" is not the picker: the share right of the same number of medium questions, spread the same way.

${table(['Program', 'Groups', 'Correlation', 'Plain, same questions', 'Correlation if abilities spread 0.05-0.98'], wide)}

**Cause.** At most 12 questions and 3 a group. BC has ten groups, so eight of them get a single right-or-wrong answer.
The picker's ranking is close to what the plain count gets from as many answers, so no choice of skill or level within
those limits is likely to reach 0.6 at this spread. The wider spread is shown because the figure depends on how much a
learner's groups really differ, which nothing here measures.
`;
  writeFileSync(new URL('./REPORT.md', import.meta.url), report);
}, 900_000);
