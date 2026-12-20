import { describe, expect, it } from 'vitest';
import { EXAM_PROFILES } from '../../content/generated/profiles';
import { LEGACY_NUMERIC_GRADER, NUMERIC_GRADER, type OpenVersionedExam, type Route } from '../../engine/plan';
import { createPlanSession, numericGraderOf, type PlanCommand, type PlanOptions } from '../../engine/plan-session';
import { fitsPlanSnapshot, inspectPlanSnapshot, planIdentity, type PlanSnapshot } from '../../engine/plan-snapshot';
import { createPlanAttempts, parsePlanFile, serializePlanAttempt } from '../../storage/plan-attempts';
import { local } from '../../testing/local-storage';
import { readRepoJson } from '../../testing/plan-fixture';
import { planResultsModel } from './plan-results';

/**
 * Upgrading across #372 (Astra's round 1 on #451, R2). Routing v1 counted a numeric response by trimming it and
 * comparing it with the listed forms; the shared grader takes it as typed and accepts equal values. An attempt saved by
 * v1 may already hold a route decision counted that way, and ADR 0003 makes that decision durable. So an attempt saved
 * without a `numericGrader` keeps v1's comparison for life: in any route it still has to commit, and in its results,
 * which must count what its route counted. A new attempt is graded by the shared grader in both places.
 *
 * Each case sits a real attempt through the storage adapter to the end of the first Math module, with the route keys
 * unavailable so that the saved record stops at the pending route, exactly as v1 saved it before committing. The test
 * then takes the version away (the shape every v1 record has) and resumes the attempt on this code, as a reload would
 * and as an imported file would, finishes the sitting and compares the route with the results.
 */

const FORM = 'fx-sat-routing';
const plan = readRepoJson(`exams/fixtures/${FORM}/plan.json`) as OpenVersionedExam['manifest']['plan'];
const keysOf = (module: string) => readRepoJson(`exams/fixtures/${FORM}/keys/${module}.json`) as Record<string, { key?: string | string[] }>;
const options: PlanOptions = { timing: 'standard', allowEarlyEnd: true, clockOnExit: 'runs' };
const clock = { now: () => 1000 };
const validation = { inspect: inspectPlanSnapshot, fits: fitsPlanSnapshot };
const item = (module: string, number: number) => `${FORM}-${module}-q${String(number).padStart(2, '0')}`;
const record = (id: string) => `apcy:v2:attempt:${id}`;
const mathRoute = plan.slots.find((slot): slot is Route => slot.type === 'route' && slot.source === 'm1')!;
// The first Math item's listed forms, as routing v1 compared them.
const LISTED = keysOf('m1')[item('m1', 1)].key as string[];

/** The form, with the route keys of the modules in `offline` unavailable until the test removes them. */
function exam(offline: Set<string>): OpenVersionedExam {
  const rules = new Map(plan.slots.flatMap(slot => slot.type === 'route' ? [[slot.source, slot.rule] as const] : []));
  return {
    manifest: { plan, plan_hash: 'sat-routing-hash', profile: EXAM_PROFILES['sat/1'] } as unknown as OpenVersionedExam['manifest'],
    questions: async module => ({ items: plan.modules.find(entry => entry.id === module)!.items }) as never,
    answers: async module => ({ items: keysOf(module) }) as never,
    routeKeys: async module => {
      if (offline.has(module)) throw new Error('The route keys are unavailable');
      return {
        rule: rules.get(module)!,
        keys: Object.fromEntries(Object.entries(keysOf(module)).flatMap(([id, answer]) => answer.key ? [[id, answer.key]] : []))
      } as never;
    }
  };
}

type Session = ReturnType<typeof createPlanSession>;
async function act(session: Session, command: PlanCommand) {
  expect(await session.dispatch(command), JSON.stringify(command)).toBe(true);
}
async function finishPart(session: Session) {
  await act(session, { type: 'review' });
  return session.dispatch({ type: 'finish', confirmed: true });
}

/**
 * Sits a new attempt to the end of the first Math module with the Math route keys offline: Reading and Writing blank,
 * then `response` for the numeric item and the eleven choice items after it answered correctly. Returns the saved record.
 */
async function sitToMathRoute(source: ReturnType<typeof local>, open: OpenVersionedExam, id: string, response: string) {
  const store = createPlanAttempts(validation, source);
  const header = { id, examId: planIdentity(open), examHash: open.manifest.plan_hash, options };
  const session = createPlanSession({ exam: open, id, options, clock, persistence: store.start(open, header) });
  expect(await session.ready).toBe(true);
  await act(session, { type: 'begin' });
  expect(await finishPart(session)).toBe(true);
  await act(session, { type: 'begin' });
  expect(await finishPart(session)).toBe(true);
  await act(session, { type: 'skipBreak' });
  await act(session, { type: 'begin' });
  await act(session, { type: 'respond', id: item('m1', 1), value: response });
  for (let number = 2; number <= 12; number++) {
    await act(session, { type: 'go', id: item('m1', number) });
    await act(session, { type: 'respond', id: item('m1', number), value: 'A' });
  }
  // The keys are offline: the module locks and the saved record waits at the route, with nothing counted yet.
  expect(await finishPart(session)).toBe(false);
  const saved = JSON.parse(source.raw.get(record(id))!) as { owner: string; order: number; snapshot: PlanSnapshot };
  expect(saved.snapshot.state.phase).toEqual({ kind: 'routePending', source: 'm1' });
  expect(saved.snapshot.state.routes.m1).toBeUndefined();
  expect(saved.snapshot.state.numericGrader).toBe(NUMERIC_GRADER);
  return saved;
}

/** Opens a saved attempt as the app does after a reload, then finishes its second Math module. */
async function resumeAndFinish(source: ReturnType<typeof local>, open: OpenVersionedExam, id: string) {
  const persistence = await createPlanAttempts(validation, source).open(open, id);
  const session = createPlanSession({ exam: open, id, options: persistence.options, clock, persistence });
  expect(await session.ready).toBe(true);
  const routed = session.getState().routes.m1;
  expect(session.getState().active).toBe(mathRoute[routed.branch]);
  await act(session, { type: 'begin' });
  expect(await finishPart(session)).toBe(true);
  expect(session.getState().phase.kind).toBe('finished');
  const [answers, questions] = await Promise.all([session.results(), session.reviewQuestions()]);
  const { visited, routes, items, decisions } = session.getState();
  const model = planResultsModel({
    manifest: session.manifest, answers: new Map(answers!), questions: new Map(questions!), visited, routes, items, decisions,
    numericGrader: numericGraderOf(session.getState())
  });
  const mathOne = [...model.input.results.values()].filter(result => result.item.id.startsWith(`${FORM}-m1-`));
  return {
    state: session.getState(), routed,
    counted: mathOne.filter(result => result.outcome === 'correct').length,
    first: mathOne.find(result => result.item.id === item('m1', 1))!.outcome,
    stored: JSON.parse(source.raw.get(record(id))!) as { snapshot: PlanSnapshot }
  };
}

// Routing v1's verdicts, worked by hand: it trims the response and looks for it among the listed forms.
const CASES = [
  // 2/4 equals 1/2 but is not listed: v1 counted 11 and routed lower; the shared grader counts 12 and routes upper.
  { response: '2/4', v1: { correct: 11, branch: 'lower' }, v2: { correct: 12, branch: 'upper' } },
  // " 1/2 " trims to the listed 1/2: v1 counted 12 and routed upper; as typed, with its spaces, it is not correct.
  { response: ' 1/2 ', v1: { correct: 12, branch: 'upper' }, v2: { correct: 11, branch: 'lower' } },
] as const;

describe('attempts saved before #372 keep routing v1 in their route and their results (ADR 0003)', () => {
  it('works the v1 verdicts from the listed forms', () => {
    expect(LISTED).toEqual(['0.5', '.5', '1/2']);
    expect(LISTED.includes('2/4'.trim())).toBe(false);
    expect(LISTED.includes(' 1/2 '.trim())).toBe(true);
  });

  it.each(CASES)('$response: a route still pending at the upgrade is counted by v1, as the results are', async ({ response, v1 }) => {
    const source = local();
    const offline = new Set(['m1']);
    const open = exam(offline);
    const saved = await sitToMathRoute(source, open, 'pending', response);
    // The record as v1 saved it: no grader version.
    delete saved.snapshot.state.numericGrader;
    source.raw.set(record('pending'), JSON.stringify(saved));
    offline.clear();
    const { state, routed, counted, first, stored } = await resumeAndFinish(source, open, 'pending');
    expect(routed).toEqual({ branch: v1.branch, rule: mathRoute.rule, counts: { correct: v1.correct, scorable: 20 } });
    expect(counted).toBe(routed.counts!.correct);
    expect(first).toBe(v1.correct === 12 ? 'correct' : 'incorrect');
    expect(state.items[item('m1', 1)].response).toBe(response);
    // The attempt stays a v1 attempt: no version is added to it.
    expect(numericGraderOf(state)).toBe(LEGACY_NUMERIC_GRADER);
    expect(stored.snapshot.state.numericGrader).toBeUndefined();
  });

  it.each(CASES)('$response: a route v1 already committed keeps its branch, and the results count what it counted', async ({ response, v1 }) => {
    const source = local();
    const open = exam(new Set(['m1']));
    const saved = await sitToMathRoute(source, open, 'committed', response);
    // The record as v1 saved it once it had committed the route, before it opened the next module: v1's count, no
    // grader version. Routing the same responses now would give the other branch.
    delete saved.snapshot.state.numericGrader;
    saved.snapshot.state.routes = {
      ...saved.snapshot.state.routes,
      m1: { branch: v1.branch, rule: mathRoute.rule, counts: { correct: v1.correct, scorable: 20 } }
    };
    // It reaches this code by a file as well as by a reload: export it, and import it into an empty store.
    const file = serializePlanAttempt(saved.snapshot);
    const elsewhere = local();
    const routeless = exam(new Set(['m1']));
    await createPlanAttempts(validation, elsewhere).import(routeless, parsePlanFile(file));
    const { state, routed, counted, first } = await resumeAndFinish(elsewhere, routeless, 'committed');
    expect(routed).toEqual({ branch: v1.branch, rule: mathRoute.rule, counts: { correct: v1.correct, scorable: 20 } });
    expect(counted).toBe(routed.counts!.correct);
    expect(first).toBe(v1.correct === 12 ? 'correct' : 'incorrect');
    expect(state.visited).toContain(mathRoute[v1.branch]);
    expect(numericGraderOf(state)).toBe(LEGACY_NUMERIC_GRADER);
  });

  it.each(CASES)('$response: a new attempt is graded by the shared grader in its route and its results', async ({ response, v2 }) => {
    const source = local();
    const offline = new Set(['m1']);
    const open = exam(offline);
    await sitToMathRoute(source, open, 'current', response);
    offline.clear();
    const { state, routed, counted, first, stored } = await resumeAndFinish(source, open, 'current');
    expect(routed).toEqual({ branch: v2.branch, rule: mathRoute.rule, counts: { correct: v2.correct, scorable: 20 } });
    expect(counted).toBe(routed.counts!.correct);
    expect(first).toBe(v2.correct === 12 ? 'correct' : 'incorrect');
    expect(numericGraderOf(state)).toBe(NUMERIC_GRADER);
    expect(stored.snapshot.state.numericGrader).toBe(NUMERIC_GRADER);
  });

  it('never lets a saved attempt change its grader, and refuses a grader it does not know', async () => {
    const source = local();
    const open = exam(new Set(['m1']));
    const saved = await sitToMathRoute(source, open, 'fixed', '2/4');
    const store = createPlanAttempts(validation, source);
    const persistence = await store.open(open, 'fixed');
    expect(() => persistence.save({ ...persistence.initial, numericGrader: LEGACY_NUMERIC_GRADER })).toThrow('Attempt grader cannot change');
    const { numericGrader: _version, ...unversioned } = persistence.initial;
    expect(() => persistence.save(unversioned)).toThrow('Attempt grader cannot change');
    for (const numericGrader of [0, 3, '2', null])
      expect(() => inspectPlanSnapshot(open, { ...saved.snapshot, state: { ...saved.snapshot.state, numericGrader } }), String(numericGrader))
        .toThrow('Invalid attempt file');
  });
});
