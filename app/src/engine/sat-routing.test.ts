import { afterEach, expect, it, vi } from 'vitest';
import type { RouteCheckpointPort } from './plan-session';
import * as plan from './plan';
import { minute } from './time';
import { finishPart, planFixture, readRepoJson } from '../testing/plan-fixture';

afterEach(() => vi.restoreAllMocks());

// The #371 boundary fixtures: the listed forms, each with surrounding spaces, the unlisted equivalent 2/4 that routing v1
// did not count, white space only, no answer, and 1/2 wrapped in each character of the white-space fixture.
const whitespaceFixture = readRepoJson('tests/fixtures/plans/route-key-whitespace.json');
if (!Array.isArray(whitespaceFixture)) throw new Error('route-key-whitespace fixture must be an array');
const LISTED = ['0.5', '.5', '1/2'];
const BOUNDARY: [response: string | undefined, correct: boolean][] = [
  ...LISTED.map(form => [form, true] as [string, boolean]),
  ...LISTED.map(form => [` ${form} `, false] as [string, boolean]),
  ['2/4', true], ['0.50', true], ['  ', false], ['', false], [undefined, false],
  ...(whitespaceFixture as { character: string }[]).map(({ character }) => [`${character}1/2${character}`, false] as [string, boolean]),
];

it('grades numeric responses with the shared grader and choice keys exactly', () => {
  const grader = plan.NUMERIC_GRADER;
  for (const [response, correct] of BOUNDARY)
    expect(plan.routeKeyMatches('numeric', LISTED, response, grader), JSON.stringify(response)).toBe(correct);
  // A single key value accepts every equal form; the listed forms are no longer the whole of it.
  expect(plan.routeKeyMatches('numeric', '1/2', '2/4', grader)).toBe(true);
  expect(plan.routeKeyMatches('numeric', '1/2', '.5', grader)).toBe(true);
  expect(plan.routeKeyMatches('choice', 'A', 'A', grader)).toBe(true);
  expect(plan.routeKeyMatches('choice', 'A', ' A ', grader)).toBe(false);
});

it('keeps routing v1\'s comparison for an attempt created before the shared grader (ADR 0003)', () => {
  const legacy = plan.LEGACY_NUMERIC_GRADER;
  // v1 trims the response and compares it with the listed forms as text.
  for (const form of LISTED) {
    expect(plan.routeKeyMatches('numeric', LISTED, form, legacy)).toBe(true);
    expect(plan.routeKeyMatches('numeric', LISTED, ` ${form} `, legacy)).toBe(true);
  }
  for (const response of ['2/4', '0.50', '  ', '', undefined])
    expect(plan.routeKeyMatches('numeric', LISTED, response, legacy), JSON.stringify(response)).toBe(false);
  expect(plan.routeKeyMatches('numeric', '1/2', '1/2', legacy)).toBe(true);
  expect(plan.routeKeyMatches('choice', 'A', ' A ', legacy)).toBe(false);
});

type Session = ReturnType<ReturnType<typeof planFixture>['start']>;
const id = (mid: string, number: number) => `fx-sat-routing-${mid}-q${String(number).padStart(2, '0')}`;

async function respond(session: Session, mid: string, count: number, first = 'A') {
  expect(await session.dispatch({ type: 'begin' })).toBe(true);
  for (let number = 1; number <= count; number++) {
    expect(await session.dispatch({ type: 'respond', id: id(mid, number), value: number === 1 ? first : 'A' })).toBe(true);
    expect(await session.dispatch({ type: 'next' })).toBe(true);
  }
}

it.each([[14, 11], [14, 12], [15, 11], [15, 12], [16, 13]])(
  'routes independently with %i Reading and Writing and %i Math correct', async (rw, math) => {
    const { start, exam, setTime } = planFixture('fx-sat-routing');
    const session = start();
    await session.ready;
    await respond(session, 'r1', rw);
    await session.dispatch({ type: 'go', id: id('r1', 26) });
    await session.dispatch({ type: 'respond', id: id('r1', 26), value: 'A' });
    await finishPart(session);
    const reading = rw >= 15 ? 'upper' : 'lower';
    expect(session.getState().active).toBe(`r2-${reading}`);
    await session.dispatch({ type: 'begin' });
    await finishPart(session);
    await session.dispatch({ type: 'skipBreak' });
    // The grader (#372) counts the unlisted equivalent 2/4 and rejects the spaces routing v1 trimmed away.
    await respond(session, 'm1', 12 + (math === 13 ? 1 : 0), math === 11 ? ' 1/2 ' : '2/4');
    setTime(35 * minute);
    expect(await session.dispatch({ type: 'tick' })).toBe(true);
    const maths = math >= 12 ? 'upper' : 'lower';
    expect(session.getState().active).toBe(`m2-${maths}`);
    expect(session.getState().routes).toEqual({
      r1: { branch: reading, rule: { kind: 'min-correct', v: 1, threshold: 15 }, counts: { correct: rw, scorable: 25 } },
      m1: { branch: maths, rule: { kind: 'min-correct', v: 1, threshold: 12 }, counts: { correct: math, scorable: 20 } }
    });
    expect(vi.mocked(exam.questions).mock.calls.flat()).toEqual(['r1', `r2-${reading}`, 'm1', `m2-${maths}`]);
    expect(vi.mocked(exam.routeKeys).mock.calls.flat()).toEqual(['r1', 'm1']);
    expect(exam.answers).not.toHaveBeenCalled();
    expect(await session.results()).toBeNull();
    await session.dispatch({ type: 'begin' });
    await finishPart(session);
    await session.results();
    expect(vi.mocked(exam.answers).mock.calls.flat()).toEqual(['r1', `r2-${reading}`, 'm1', `m2-${maths}`]);
  }
);

it.each([14, 15])('recovers a failed decision save with %i locked correct responses', async correct => {
  let stored: unknown = null;
  let fail = true;
  const port: RouteCheckpointPort = {
    read: () => stored,
    write(_key, expected, next) {
      expect(stored).toEqual(expected);
      if (fail && 'branch' in next) throw new Error('Interrupted decision save');
      stored = structuredClone(next);
    }
  };
  const uninterrupted = planFixture('fx-sat-routing').start();
  await uninterrupted.ready;
  await respond(uninterrupted, 'r1', correct);
  await finishPart(uninterrupted);

  const { start, exam } = planFixture('fx-sat-routing', {}, port);
  const interrupted = start();
  await interrupted.ready;
  await respond(interrupted, 'r1', correct);
  await interrupted.dispatch({ type: 'review' });
  expect(await interrupted.dispatch({ type: 'finish', confirmed: true })).toBe(false);
  expect(stored).toMatchObject({ routePending: true });
  expect(interrupted.getState().locked).toEqual(['r1']);
  expect(await interrupted.dispatch({ type: 'respond', id: id('r1', 1), value: 'B' })).toBe(false);
  expect(exam.questions).toHaveBeenCalledExactlyOnceWith('r1');
  fail = false;

  const evaluate = vi.spyOn(plan, 'routeKeyMatches');
  const resumed = start();
  expect(await resumed.ready).toBe(true);
  expect(resumed.getState().routes).toEqual(uninterrupted.getState().routes);
  expect(resumed.getState().active).toBe(uninterrupted.getState().active);
  expect(resumed.getState().items[id('r1', 1)].response).toBe('A');
  expect(await resumed.dispatch({ type: 'respond', id: id('r1', 1), value: 'B' })).toBe(false);
  expect(stored).toEqual(resumed.getState().routes.r1);
  expect(exam.routeKeys).toHaveBeenCalledTimes(2);
  expect(evaluate).toHaveBeenCalledTimes(25);
  const committed = start();
  expect(await committed.ready).toBe(true);
  expect(committed.getState().routes).toEqual(resumed.getState().routes);
  expect(committed.getState().locked).toEqual(['r1']);
  expect(await committed.dispatch({ type: 'respond', id: id('r1', 1), value: 'B' })).toBe(false);
  expect(exam.routeKeys).toHaveBeenCalledTimes(2);
  expect(exam.answers).not.toHaveBeenCalled();
  expect(evaluate).toHaveBeenCalledTimes(25);
});

it.each([
  ['missing counts', 'upper', undefined],
  ['branch contradicts counts', 'upper', { correct: 0, scorable: 25 }],
  ['count exceeds scorable', 'upper', { correct: 999, scorable: 25 }],
  ['extra count fields', 'lower', { correct: 0, scorable: 25, extra: 1 }],
  ['fractional count', 'lower', { correct: 0.5, scorable: 25 }]
] as const)('rejects a standalone SAT checkpoint with %s without evaluating', async (_case, branch, counts) => {
  const decision = { branch, rule: { kind: 'min-correct', v: 1, threshold: 15 }, ...(counts && { counts }) };
  const { start, exam, checkpoint } = planFixture('fx-sat-routing', {}, {
    read: () => decision,
    write: vi.fn()
  });
  const session = start();
  expect(await session.ready).toBe(false);
  expect(session.getState()).toMatchObject({ phase: { kind: 'routePending', source: 'r1' }, locked: ['r1'], error: true });
  expect(await session.dispatch({ type: 'begin' })).toBe(false);
  expect(exam.questions).toHaveBeenCalledExactlyOnceWith('r1');
  expect(exam.routeKeys).not.toHaveBeenCalled();
  expect(checkpoint.write).not.toHaveBeenCalled();
});
