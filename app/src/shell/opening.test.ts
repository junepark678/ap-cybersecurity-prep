import { describe, expect, it } from 'vitest';
import type { PracticeOptions } from '../engine';
import { createPlanSession, type PlanOptions } from '../engine/plan-session';
import { fitsPlanSnapshot, inspectPlanSnapshot, planIdentity } from '../engine/plan-snapshot';
import { createLocalStorage } from '../storage';
import { createPlanAttempts } from '../storage/plan-attempts';
import { local } from '../testing/local-storage';
import { planFixture } from '../testing/plan-fixture';
import { FakeClock, practice } from '../testing/session-fixtures';
import { harness } from '../testing/session-support';
import { noteTrainer, opensInTrainer } from './opening';

const NOTE = 'apcy:opens-in-trainer', MINUTE = 60_000;
/** A device on which the Trainer was used last. */
function device() {
  const source = local();
  noteTrainer(true, () => source);
  return source;
}
/** An exam of the first form, saved as the app does after `steps`. */
function sitting(steps: (h: ReturnType<typeof harness>) => void, options: PracticeOptions = practice) {
  const source = device(), clock = new FakeClock(), h = harness(undefined, clock);
  h.start('I', options);
  steps(h);
  createLocalStorage(source).write(h.engine.snapshot());
  return { opens: (after = 0) => opensInTrainer(clock.now() + after, () => source) };
}
/** The same with an exam of several sections. */
async function planned(steps: (send: (command: Parameters<ReturnType<typeof createPlanSession>['dispatch']>[0]) => Promise<void>) => Promise<void>, clockOnExit: PlanOptions['clockOnExit'] = 'runs') {
  const source = device(), { exam } = planFixture('fx-paper4'), now = 1000;
  const options: PlanOptions = { timing: 'standard', allowEarlyEnd: true, clockOnExit };
  const store = createPlanAttempts({ inspect: inspectPlanSnapshot, fits: fitsPlanSnapshot }, source);
  const session = createPlanSession({
    exam, id: 'one', options, clock: { now: () => now },
    persistence: store.start(exam, { id: 'one', examId: planIdentity(exam), examHash: exam.manifest.plan_hash, options }),
  });
  expect(await session.ready).toBe(true);
  await steps(async command => { expect(await session.dispatch(command)).toBe(true); });
  await session.dispatch({ type: 'flush' });
  expect([...source.raw.keys()].some(key => key.startsWith('apcy:v2:attempt:'))).toBe(true);
  return { opens: (after = 0) => opensInTrainer(now + after, () => source) };
}

describe('where the app opens', () => {
  it('is Home the first time, the Trainer after it was used last, and Home again after Home was', () => {
    const source = local();
    expect(opensInTrainer(0, () => source)).toBe(false);
    noteTrainer(true, () => source);
    expect(opensInTrainer(0, () => source)).toBe(true);
    noteTrainer(false, () => source);
    expect(opensInTrainer(0, () => source)).toBe(false);
    expect([...source.raw.keys()], 'nothing is left behind').toEqual(['other']);
  });

  it('is Home where the browser keeps nothing', () => {
    const none = () => { throw new Error('denied'); };
    expect(() => noteTrainer(true, none)).not.toThrow();
    expect(opensInTrainer(0, none)).toBe(false);
  });
});

describe('a mock exam that is under way', () => {
  it('comes first while the clock of its section runs, and no longer than that', () => {
    const { opens } = sitting(() => {});
    expect(opens()).toBe(false);
    expect(opens(MINUTE)).toBe(false);
    expect(opens(24 * 60 * MINUTE)).toBe(true);
  });

  it('comes first after it was left with its clock going on', () => {
    expect(sitting(h => h.send({ type: 'exitToHome', confirmed: true })).opens()).toBe(false);
  });

  it('comes first in its break, and on the page where answers are reviewed', () => {
    expect(sitting(h => h.end()).opens()).toBe(false);
    expect(sitting(h => h.send({ type: 'openReview' })).opens()).toBe(false);
  });

  it('waits when it was left with a frozen clock, or has no clock, or is over', () => {
    expect(sitting(h => h.send({ type: 'exitToHome', confirmed: true }), { ...practice, clockOnExit: 'freezes' }).opens()).toBe(true);
    expect(sitting(() => {}, { ...practice, timing: 'untimed' }).opens()).toBe(true);
    expect(sitting(h => { h.end(); h.send({ type: 'skipBreak' }); h.end(); }).opens()).toBe(true);
  });

  it('comes first with a form of several sections too', async () => {
    const { opens } = await planned(async send => { await send({ type: 'begin' }); });
    expect(opens()).toBe(false);
    expect(opens(24 * 60 * MINUTE)).toBe(true);
  });

  it('comes first when such a form was left and its clock goes on, and not when that stood still', async () => {
    const leave = async (send: (command: { type: 'begin' | 'leave' }) => Promise<void>) => { await send({ type: 'begin' }); await send({ type: 'leave' }); };
    expect((await planned(leave)).opens()).toBe(false);
    expect((await planned(leave, 'freezes')).opens()).toBe(true);
  });

  it('is not one that cannot be read', () => {
    const source = device();
    for (const [key, value] of [['v1:attempt:a', '{'], ['v1:attempt:b', 'null'], ['v2:attempt:c', '{}'], ['v1:index', '["a"]']]) source.raw.set(`apcy:${key}`, value);
    expect(opensInTrainer(0, () => source)).toBe(true);
    expect(source.raw.get('apcy:v1:attempt:a')).toBe('{');
    expect(source.raw.has(NOTE)).toBe(true);
  });
});
