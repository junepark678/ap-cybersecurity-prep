import { describe, expect, it } from 'vitest';
import { EXAM_PROFILES } from '../content/generated/profiles';
import { createPlanAttempts } from '../storage/plan-attempts';
import { local } from '../testing/local-storage';
import { readRepoJson } from '../testing/plan-fixture';
import type { OpenVersionedExam } from '../engine/plan';
import { createPlanSession, type PlanCommand, type PlanOptions, type PlanState } from '../engine/plan-session';
import { fitsPlanSnapshot, inspectPlanSnapshot, planIdentity, type PlanSnapshot } from '../engine/plan-snapshot';
import { minute } from '../engine/time';

/**
 * Time used (#373). A new attempt records, for each timed module it locks, the time the module used and whether the
 * student ended it or its time ran out. The record is part of the saved attempt: it survives a reload, never changes
 * once written, and is refused when no sitting could have made it. An attempt saved before #373 records none.
 */

const FORM = 'fx-sat-routing';
const plan = readRepoJson(`exams/fixtures/${FORM}/plan.json`) as OpenVersionedExam['manifest']['plan'];
const keysOf = (module: string) => readRepoJson(`exams/fixtures/${FORM}/keys/${module}.json`) as Record<string, { key?: string | string[] }>;
const standard: PlanOptions = { timing: 'standard', allowEarlyEnd: true, clockOnExit: 'runs' };
const validation = { inspect: inspectPlanSnapshot, fits: fitsPlanSnapshot };
const record = (id: string) => `apcy:v2:attempt:${id}`;
let now = 0;
const clock = { now: () => now };

function exam(): OpenVersionedExam {
  const rules = new Map(plan.slots.flatMap(slot => slot.type === 'route' ? [[slot.source, slot.rule] as const] : []));
  return {
    manifest: { plan, plan_hash: 'sat-routing-hash', profile: EXAM_PROFILES['sat/1'] } as unknown as OpenVersionedExam['manifest'],
    questions: async module => ({ items: plan.modules.find(entry => entry.id === module)!.items }) as never,
    answers: async module => ({ items: keysOf(module) }) as never,
    routeKeys: async module => ({
      rule: rules.get(module)!,
      keys: Object.fromEntries(Object.entries(keysOf(module)).flatMap(([id, answer]) => answer.key ? [[id, answer.key]] : []))
    }) as never
  };
}

type Session = ReturnType<typeof createPlanSession>;
async function act(session: Session, command: PlanCommand) {
  expect(await session.dispatch(command), JSON.stringify(command)).toBe(true);
}
async function finishPart(session: Session) {
  await act(session, { type: 'review' });
  await act(session, { type: 'finish', confirmed: true });
}

/** A new attempt, saved in `source`, with its first module begun at time 0. */
async function begin(source: ReturnType<typeof local>, open: OpenVersionedExam, id: string, options = standard) {
  now = 0;
  const store = createPlanAttempts(validation, source);
  const header = { id, examId: planIdentity(open), examHash: open.manifest.plan_hash, options };
  const session = createPlanSession({ exam: open, id, options, clock, persistence: store.start(open, header) });
  expect(await session.ready).toBe(true);
  await act(session, { type: 'begin' });
  return session;
}

/** Opens a saved attempt as the app does after a reload. */
async function reopen(source: ReturnType<typeof local>, open: OpenVersionedExam, id: string) {
  const persistence = await createPlanAttempts(validation, source).open(open, id);
  const session = createPlanSession({ exam: open, id, options: persistence.options, clock, persistence });
  expect(await session.ready).toBe(true);
  return { session, persistence };
}

const saved = (source: ReturnType<typeof local>, id: string) =>
  (JSON.parse(source.raw.get(record(id))!) as { snapshot: PlanSnapshot }).snapshot;

describe('the time each module used (#373)', () => {
  it('records an early end and a time-up, keeps both through a reload, and never lets them change', async () => {
    const source = local();
    const open = exam();
    const session = await begin(source, open, 'timed');
    now = 20 * minute + 1234;
    await finishPart(session);
    expect(session.getState().times).toEqual({ r1: { used: 20 * minute + 1234, endedBy: 'student' } });

    await act(session, { type: 'begin' });
    expect(session.getState().active).toBe('r2-lower');
    // Away well past the deadline: the module used all of its own time and no more.
    now = session.getState().deadline! + 5 * minute;
    await act(session, { type: 'tick' });
    const times = {
      r1: { used: 20 * minute + 1234, endedBy: 'student' },
      'r2-lower': { used: 32 * minute, endedBy: 'timeUp' }
    };
    expect(session.getState().times).toEqual(times);
    expect(saved(source, 'timed').state.times).toEqual(times);

    const { session: resumed, persistence } = await reopen(source, open, 'timed');
    expect(resumed.getState().times).toEqual(times);
    const changed = { ...persistence.initial, times: { ...times, r1: { used: 0, endedBy: 'student' } } } as PlanState;
    expect(() => persistence.save(changed)).toThrow('Recorded time cannot change');
    const { times: _times, ...untimed } = persistence.initial;
    expect(() => persistence.save(untimed)).toThrow('Recorded time cannot change');
  });

  it('refuses a time no sitting could have recorded', async () => {
    const source = local();
    const open = exam();
    const session = await begin(source, open, 'checked');
    now = 10 * minute;
    await finishPart(session);
    const snapshot = saved(source, 'checked');
    const withTimes = (times: unknown) => ({ ...snapshot, state: { ...snapshot.state, times } });
    expect(() => inspectPlanSnapshot(open, withTimes({}))).not.toThrow();
    expect(() => inspectPlanSnapshot(open, withTimes({ r1: { used: 32 * minute, endedBy: 'timeUp' } }))).not.toThrow();
    const { times: _times, ...unrecorded } = snapshot.state;
    expect(() => inspectPlanSnapshot(open, { ...snapshot, state: unrecorded })).not.toThrow();
    for (const [what, times] of [
      ['a module not yet locked', { r1: { used: 0, endedBy: 'student' }, m1: { used: 0, endedBy: 'student' } }],
      ['more than the module allows', { r1: { used: 32 * minute + 1, endedBy: 'student' } }],
      ['a time-up short of the full time', { r1: { used: 31 * minute, endedBy: 'timeUp' } }],
      ['part of a millisecond', { r1: { used: 0.5, endedBy: 'student' } }],
      ['a negative time', { r1: { used: -1, endedBy: 'student' } }],
      ['an unknown ending', { r1: { used: 0, endedBy: 'left' } }],
      ['another member', { r1: { used: 0, endedBy: 'student', note: 'x' } }],
      ['a list', []],
      ['nothing', null]
    ] as const)
      expect(() => inspectPlanSnapshot(open, withTimes(times)), what).toThrow('Invalid attempt file');
  });

  it('records nothing for an untimed sitting or an attempt saved before times were recorded', async () => {
    const source = local();
    const open = exam();
    const untimed = await begin(source, open, 'untimed', { ...standard, timing: 'untimed' });
    now = 20 * minute;
    await finishPart(untimed);
    expect(untimed.getState().times).toEqual({});

    await begin(source, open, 'earlier');
    // The record as it was saved before #373: no `times`.
    const earlier = JSON.parse(source.raw.get(record('earlier'))!) as { snapshot: PlanSnapshot };
    delete earlier.snapshot.state.times;
    source.raw.set(record('earlier'), JSON.stringify(earlier));
    const { session } = await reopen(source, open, 'earlier');
    now = 20 * minute;
    await finishPart(session);
    expect(session.getState().locked).toEqual(['r1']);
    expect(session.getState().times).toBeUndefined();
    expect(saved(source, 'earlier').state.times).toBeUndefined();
  });

  it('reserves room in the attempt file for every time the sitting may still record', async () => {
    const source = local();
    const open = exam();
    await begin(source, open, 'room');
    const snapshot = saved(source, 'room');
    const need = (value: PlanSnapshot) => {
      let low = 0, high = 10_000_000;
      while (low < high) {
        const middle = Math.floor((low + high) / 2);
        if (fitsPlanSnapshot(value, middle, open)) high = middle;
        else low = middle + 1;
      }
      return low;
    };
    const { times: _times, ...unrecorded } = snapshot.state;
    expect(need(snapshot)).toBeLessThan(10_000_000);
    const reserved = need(snapshot) - need({ ...snapshot, state: unrecorded as PlanState });
    // The most the record can grow: each module of a path ends early with as long a time as it can hold.
    const allowed = { r1: 32, 'r2-upper': 32, m1: 35, 'm2-upper': 35 };
    const longest = Object.fromEntries(Object.entries(allowed).map(([id, minutes]) =>
      [id, { used: minutes * minute - 1, endedBy: 'student' }]));
    const bytes = (value: unknown) => new TextEncoder().encode(JSON.stringify(value)).length;
    expect(bytes(longest) - bytes({})).toBeLessThanOrEqual(reserved);
  });
});
