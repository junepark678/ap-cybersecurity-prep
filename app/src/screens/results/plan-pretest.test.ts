import { describe, expect, it } from 'vitest';
import { EXAM_PROFILES } from '../../content/generated/profiles';
import { numericGraderOf } from '../../engine/plan-session';
import { planFixture, readRepoJson } from '../../testing/plan-fixture';
import { text } from '../../text/catalogue';
import { planBreakdown } from './breakdown';
import { planResultsModel } from './plan-results';

// fx-branch has a pretest item in each of its modules: the loader forbids a key for one, so results must carry it
// as unscored rather than look for a key (#361). Both routes are sat, since each takes different modules.
const keysOf = (module: string) => readRepoJson(`exams/fixtures/fx-branch/keys/${module}.json`) as Record<string, { key?: string }>;

async function sat(route: 'lower' | 'upper') {
  const { exam, start } = planFixture('fx-branch');
  exam.manifest = { ...exam.manifest, profile: EXAM_PROFILES['fixture-branch/1'] } as typeof exam.manifest;
  const session = start();
  await session.ready;
  const finish = async () => {
    expect(await session.dispatch({ type: 'review' })).toBe(true);
    expect(await session.dispatch({ type: 'finish', confirmed: true })).toBe(true);
  };
  // Two right sends a sitting to the upper branch of each route; none, to the lower.
  const answerKeys = () => route === 'upper';
  while (session.getState().phase.kind !== 'finished') {
    const { phase } = session.getState();
    if (phase.kind === 'intro') { expect(await session.dispatch({ type: 'begin' })).toBe(true); continue; }
    if (phase.kind === 'break') { expect(await session.dispatch({ type: 'skipBreak' })).toBe(true); continue; }
    expect(phase.kind).toBe('item');
    const module = session.getState().active!;
    for (const [id, answer] of Object.entries(keysOf(module))) {
      if (!answer.key || !answerKeys()) continue;
      expect(await session.dispatch({ type: 'go', id })).toBe(true);
      expect(await session.dispatch({ type: 'respond', id, value: answer.key })).toBe(true);
    }
    await finish();
  }
  const answers = await session.results();
  const questions = await session.reviewQuestions();
  const { visited, routes, items, decisions } = session.getState();
  const model = planResultsModel({ manifest: session.manifest, answers: new Map(answers!), questions: new Map(questions!), visited, routes, items, decisions,
    numericGrader: numericGraderOf(session.getState()) });
  return { model, breakdown: planBreakdown(model.input), visited, session };
}

describe.each(['lower', 'upper'] as const)('results of the %s route of a form with pretest items', route => {
  it('keeps each pretest item in the result map, unscored, and opens', async () => {
    const { model, visited } = await sat(route);
    expect(visited).toEqual(['r1', `r2-${route}`, 'm1', `m2-${route}`]);
    const pretest = [...model.input.results.values()].filter(result => result.item.pretest);
    expect(pretest.map(result => result.item.id)).toEqual(route === 'upper'
      ? ['fx-branch-r1-q04', 'fx-branch-r2-upper-q03', 'fx-branch-m1-q04', 'fx-branch-m2-upper-q02']
      : ['fx-branch-r1-q04', 'fx-branch-r2-lower-q03', 'fx-branch-m1-q04', 'fx-branch-m2-lower-q02']);
    for (const result of pretest) expect(result).toMatchObject({ outcome: null, rubric: null });
    // A result for every item of every part sat, which the provider requires.
    const taken = model.input.path.flatMap(id => [...model.input.subject.parts.get(id)!.items]);
    expect(model.input.results.size).toBe(taken.length);
  });

  it('has no written questions to mark, and tells the student pretest items are not scored', async () => {
    const { model, breakdown } = await sat(route);
    expect(model.frqs).toEqual([]);
    expect(breakdown.notes).toContain(text.summaryPretestUnscored);
  });
});
