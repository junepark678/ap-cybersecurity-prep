import { describe, expect, it, vi } from 'vitest';
import { CalculatorSession, type SessionUpdate } from '../calculator/session';
import type { createPlanSession } from '../engine/plan-session';
import { minute } from '../engine/time';
import { finishPart as finish, planFixture as fixture } from './plan-fixture';

type Session = ReturnType<typeof createPlanSession>;

describe('BC calculator boundaries', () => {
  function calculatorAttempt(form = 'fx-bc-timed') {
    const onResult = vi.fn<(update: SessionUpdate) => void>();
    const calculator = new CalculatorSession({ schedule: queueMicrotask, now: () => 0, onResult });
    const { start, setTime } = fixture(form, {}, undefined, calculator);
    const request = () => calculator.request([{ id: 'row', text: '6*7' }]);
    async function expectCancelled(transition: () => Promise<unknown>) {
      onResult.mockClear();
      const generation = request();
      const done = transition();
      expect(calculator.generation).toBeGreaterThan(generation);
      await done;
      expect(onResult.mock.calls.every(([update]) => update.generation > generation && update.rows.length === 0)).toBe(true);
    }
    return { calculator, start, setTime, request, expectCancelled, onResult };
  }

  async function enterMcqB(session: Session) {
    await session.ready;
    await session.dispatch({ type: 'begin' });
    await finish(session);
    await session.dispatch({ type: 'begin' });
  }

  it('clears published calculator rows on entry to each following BC part that offers one, and keeps them through the part that is off', async () => {
    const { calculator, start, request } = calculatorAttempt();
    const session = start();
    await enterMcqB(session);
    request();
    await Promise.resolve();
    expect(calculator.rows[0]?.result).toEqual({ value: 42 });
    await finish(session);
    expect(calculator.rows[0]?.result).toEqual({ value: 42 });
    await session.dispatch({ type: 'skipBreak' });
    expect(calculator.rows).toEqual([]);
    await session.dispatch({ type: 'begin' });
    request();
    await Promise.resolve();
    expect(calculator.rows[0]?.result).toEqual({ value: 42 });
    // frq-b offers no calculator, so its `clear` does not apply (#350): the rows wait, untouched, as the saved state does.
    await finish(session);
    expect(session.getState().phase).toEqual({ kind: 'intro', module: 'frq-b' });
    expect(calculator.rows[0]?.result).toEqual({ value: 42 });
  });

  it('uses the shared graphing parts for the AB synthetic compatibility fixture', async () => {
    const { calculator, start } = calculatorAttempt('fx-ab-score');
    const session = start();
    await enterMcqB(session);
    expect(session.policy()?.tools.calculator.mode).toBe('graphing');
    await finish(session);
    await session.dispatch({ type: 'skipBreak' });
    await session.dispatch({ type: 'begin' });
    expect(session.policy()?.tools.calculator.mode).toBe('graphing');
  });

  it('abandons a queued calculator job when opening the first part, which offers none', async () => {
    const { calculator, start, request, onResult } = calculatorAttempt();
    const session = start();
    const generation = request();
    await session.ready;
    expect(calculator.generation).toBeGreaterThan(generation);
    expect(onResult).not.toHaveBeenCalled();
    expect(calculator.rows).toEqual([]);
  });

  it('invalidates queued jobs synchronously when either graphing part expires', async () => {
    const { start, setTime, expectCancelled } = calculatorAttempt();
    const session = start();
    await enterMcqB(session);
    setTime(38 * minute);
    await expectCancelled(() => session.dispatch({ type: 'tick' }));
    expect(session.getState().phase.kind).toBe('break');
    await session.dispatch({ type: 'skipBreak' });
    await session.dispatch({ type: 'begin' });
    setTime(68 * minute);
    await expectCancelled(() => session.dispatch({ type: 'tick' }));
    expect(session.getState().phase).toEqual({ kind: 'intro', module: 'frq-b' });
  });

  it('invalidates queued jobs on an unscheduled break and on leaving and reopening', async () => {
    const { start, expectCancelled } = calculatorAttempt();
    const session = start();
    await enterMcqB(session);
    await expectCancelled(() => session.dispatch({ type: 'pause' }));
    expect(session.getState().phase.kind).toBe('unscheduledBreak');
    await session.dispatch({ type: 'continue' });
    await expectCancelled(async () => {
      const leaving = session.dispatch({ type: 'leave' });
      expect(session.getState().left).toBe(true);
      await leaving;
      await session.dispatch({ type: 'reopen' });
    });
    expect(session.getState().left).toBe(false);
    expect(session.policy()?.tools.calculator.mode).toBe('graphing');
  });

  it('invalidates queued jobs on confirmed finish into the scheduled break and at completion', async () => {
    const { start, expectCancelled } = calculatorAttempt();
    const session = start();
    await enterMcqB(session);
    await session.dispatch({ type: 'review' });
    await expectCancelled(() => session.dispatch({ type: 'finish', confirmed: true }));
    expect(session.getState().phase.kind).toBe('break');
    await session.dispatch({ type: 'skipBreak' });
    await session.dispatch({ type: 'begin' });
    await finish(session);
    await session.dispatch({ type: 'begin' });
    await session.dispatch({ type: 'review' });
    await expectCancelled(() => session.dispatch({ type: 'finish', confirmed: true }));
    expect(session.getState().phase.kind).toBe('finished');
  });

  it('locks a graphing part that expired while closed without publishing its queued job', async () => {
    const { calculator, start, setTime, request, expectCancelled } = calculatorAttempt();
    const session = start();
    await enterMcqB(session);
    await expectCancelled(() => session.dispatch({ type: 'leave' }));
    setTime(38 * minute);
    const queued = request();
    await session.dispatch({ type: 'reopen' });
    expect(calculator.generation).toBeGreaterThan(queued);
    expect(session.getState().locked).toEqual(['mcq-a', 'mcq-b']);
    expect(session.getState().phase.kind).toBe('break');
    expect(calculator.rows).toEqual([]);
  });
});
