import { describe, expect, it } from 'vitest';
import { EXAM_PROFILES } from '../../content/generated/profiles';
import { NUMERIC_GRADER } from '../../engine/plan';
import { numericGraderOf } from '../../engine/plan-session';
import { finishPart, planFixture, readRepoJson } from '../../testing/plan-fixture';
import { planResultsModel } from './plan-results';

/**
 * Routing and results share one correctness rule for student-produced responses (#372, carried in from #371). A SAT
 * sitting answers the first Math module's numeric item with each #371 boundary fixture, and eleven choice items
 * correctly, so the route turns on that one response. The route's saved count and the results' outcome for every item
 * of that module must agree, and must give the grader's verdict: the unlisted equivalent 2/4, which routing v1 did not
 * count, is correct, and the spaces v1 trimmed away make a response wrong.
 */

const FORM = 'fx-sat-routing';
const item = (mid: string, number: number) => `${FORM}-${mid}-q${String(number).padStart(2, '0')}`;
const whitespace = readRepoJson('tests/fixtures/plans/route-key-whitespace.json') as { character: string }[];
const LISTED = ['0.5', '.5', '1/2'];
const BOUNDARY: [response: string | undefined, correct: boolean][] = [
  ...LISTED.map(form => [form, true] as [string, boolean]),
  ...LISTED.map(form => [` ${form} `, false] as [string, boolean]),
  ['2/4', true], ['0.50', true], ['5/10', true], ['  ', false], ['', false], [undefined, false],
  ...whitespace.map(({ character }) => [`${character}1/2${character}`, false] as [string, boolean]),
];

async function sit(response: string | undefined) {
  const { start, exam } = planFixture(FORM);
  exam.manifest = { ...exam.manifest, profile: EXAM_PROFILES['sat/1'] } as typeof exam.manifest;
  const session = start();
  expect(await session.ready).toBe(true);
  const dispatch = async (command: Parameters<typeof session.dispatch>[0]) => expect(await session.dispatch(command)).toBe(true);
  // Reading and Writing left blank: both of its modules, then the break.
  await dispatch({ type: 'begin' });
  await finishPart(session);
  await dispatch({ type: 'begin' });
  await finishPart(session);
  await dispatch({ type: 'skipBreak' });
  await dispatch({ type: 'begin' });
  if (response !== undefined) await dispatch({ type: 'respond', id: item('m1', 1), value: response });
  for (let number = 2; number <= 12; number++) {
    await dispatch({ type: 'go', id: item('m1', number) });
    await dispatch({ type: 'respond', id: item('m1', number), value: 'A' });
  }
  await finishPart(session);
  const routed = session.getState().routes.m1;
  await dispatch({ type: 'begin' });
  await finishPart(session);
  const answers = await session.results();
  const questions = await session.reviewQuestions();
  const { visited, routes, items, decisions } = session.getState();
  // A new attempt is graded by the shared grader in routing and in results alike.
  expect(session.getState().numericGrader).toBe(NUMERIC_GRADER);
  const model = planResultsModel({
    manifest: session.manifest, answers: new Map(answers!), questions: new Map(questions!), visited, routes, items, decisions,
    numericGrader: numericGraderOf(session.getState())
  });
  const mathOne = [...model.input.results.values()].filter(result => result.item.id.startsWith(`${FORM}-m1-`));
  return { routed, items, mathOne };
}

describe('routing counts and results agree on the #371 boundary fixtures', () => {
  it.each(BOUNDARY.map(([response, correct]) => [JSON.stringify(response) ?? 'no answer', response, correct] as const))(
    '%s', async (_name, response, correct) => {
      const { routed, items, mathOne } = await sit(response);
      const counted = mathOne.filter(result => result.outcome === 'correct').length;
      // The grader's verdict, in both places.
      expect(routed).toMatchObject({ branch: correct ? 'upper' : 'lower', counts: { correct: 11 + (correct ? 1 : 0), scorable: 20 } });
      expect(counted).toBe(routed!.counts!.correct);
      const first = mathOne.find(result => result.item.id === item('m1', 1))!;
      expect(first.outcome).toBe(correct ? 'correct' : response?.trim() ? 'incorrect' : 'blank');
      // The response reaches both exactly as typed.
      expect(items[item('m1', 1)]?.response ?? undefined).toBe(response);
    });
});
