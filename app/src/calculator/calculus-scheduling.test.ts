import { describe, expect, it } from 'vitest';
import { CalculatorSession, drive, evaluateExpression, isFailure, LIMITS, RowEngine, type RowInput, type RowOutput, type SessionUpdate } from './index';
import { valueOf } from './testing';

/**
 * Procedural gates of the calculus contract (reconciliation K11): the sin(100*x) job under cancellation and
 * replacement, 8 ms slices, the 50 ms cancellation bound, a ticking exam clock between slices, and a job that runs
 * out of budget inside a nested calculation. They drive the real evaluator with simulated time (work advances the
 * clock; reading it is free), the same way session.test.ts does for arithmetic.
 */

/** The 159-period integral of the contract corpus: about 8,300 samples, a few hundred thousand evaluator steps. */
const HEAVY = 'integral(sin(100*x),0,10)';
const HEAVY_VALUE = (1 - Math.cos(1000)) / 100;

function simulation(stepMs: (step: number) => number) {
  let time = 0;
  let steps = 0;
  const queue: (() => void)[] = [];
  const slices: number[] = [];
  function* meter<T>(job: Generator<void, T>, afterStep: () => void = () => {}): Generator<void, T> {
    for (let step = job.next(); ; step = job.next()) {
      time += stepMs(steps);
      steps += 1;
      afterStep();
      if (step.done) return step.value;
      yield;
    }
  }
  const runAll = () => {
    while (queue.length) {
      const before = time;
      queue.shift()!();
      slices.push(time - before);
    }
  };
  return { schedule: (task: () => void) => queue.push(task), now: () => time, meter, runAll, slices, get time() { return time; }, get steps() { return steps; } };
}

function* wholeRequest(engine: RowEngine, input: readonly RowInput[]): Generator<void, readonly RowOutput[]> {
  const job = yield* engine.planSteps(input);
  return yield* job.run();
}

const longest = (slices: readonly number[]): number => slices.reduce((max, slice) => Math.max(max, slice), 0);

describe('cancellation and replacement of the sin(100*x) job', () => {
  it('stops an integral that is already sampling: nothing is published, cached or computed afterwards', () => {
    const callbacks: (() => void)[] = [];
    const published: SessionUpdate[] = [];
    const computed: string[] = [];
    let time = 0;
    const session = new CalculatorSession({
      schedule: task => callbacks.push(task), now: () => time++, onResult: update => published.push(update), onRowComputed: id => computed.push(id)
    });
    const stale = session.request([{ id: 'i', text: HEAVY }]);
    for (let slice = 0; slice < 200; slice += 1) callbacks.shift()!();
    expect(time).toBeGreaterThan(1000);
    expect(callbacks).toHaveLength(1); // unfinished, and has asked to continue
    expect(published).toEqual([]);

    session.cancel();
    const before = time;
    while (callbacks.length) callbacks.shift()!();
    expect(time).toBe(before); // the queued continuation did no work at all
    expect(published).toEqual([]);
    expect(computed).toEqual([]);
    expect(session.rows).toEqual([]); // nothing was committed to the cache

    // A replacement starts from nothing, computes afresh, and alone is published.
    const fresh = session.request([{ id: 'i', text: 'integral(x,0,1)' }]);
    expect(fresh).toBe(stale + 2);
    while (callbacks.length) callbacks.shift()!();
    expect(computed).toEqual(['i']);
    expect(published).toHaveLength(1);
    expect(published[0]!.generation).toBe(fresh);
    expect(valueOf(published[0]!.rows[0]!.result)).toBeCloseTo(0.5, 12);
  });

  it('is superseded by a newer request mid-sample, and the old job never publishes', () => {
    const callbacks: (() => void)[] = [];
    const published: SessionUpdate[] = [];
    let time = 0;
    const session = new CalculatorSession({ schedule: task => callbacks.push(task), now: () => time++, onResult: update => published.push(update) });
    const stale = session.request([{ id: 'i', text: HEAVY }]);
    for (let slice = 0; slice < 200; slice += 1) callbacks.shift()!();
    const fresh = session.request([{ id: 'i', text: '1+1' }]);
    while (callbacks.length) callbacks.shift()!();
    expect(published.map(update => update.generation)).toEqual([fresh]);
    expect(fresh).toBeGreaterThan(stale);
    expect(isFailure(published[0]!.rows[0]!.result)).toBe(false);
  });

  it('finishes when left alone, with the corpus value', () => {
    const callbacks: (() => void)[] = [];
    const published: SessionUpdate[] = [];
    let time = 0;
    const session = new CalculatorSession({ schedule: task => callbacks.push(task), now: () => time++, onResult: update => published.push(update) });
    session.request([{ id: 'i', text: HEAVY }]);
    while (callbacks.length) callbacks.shift()!();
    expect(published).toHaveLength(1);
    expect(Math.abs(valueOf(published[0]!.rows[0]!.result) - HEAVY_VALUE)).toBeLessThanOrEqual(1e-9 * Math.abs(HEAVY_VALUE));
  });
});

describe('slices of at most 8 ms inside calculus', () => {
  it.each([1, 3, 8])('keeps every slice at or under 8 ms of work when each step takes %s ms', stepMs => {
    const sim = simulation(() => stepMs);
    const engine = new RowEngine();
    let result: readonly RowOutput[] | null = null;
    drive(sim.meter(wholeRequest(engine, [{ id: 'i', text: HEAVY }])), { schedule: sim.schedule, now: sim.now, isCurrent: () => true, onDone: output => { result = output; } });
    sim.runAll();
    expect(Math.abs(valueOf(result![0]!.result) - HEAVY_VALUE)).toBeLessThanOrEqual(1e-9 * Math.abs(HEAVY_VALUE));
    expect(sim.steps).toBeGreaterThan(50_000); // far more than one slice's worth
    expect(sim.slices.length).toBeGreaterThan(1000);
    expect(longest(sim.slices)).toBeLessThanOrEqual(LIMITS.sliceMs);
    expect(longest(sim.slices)).toBeGreaterThan(LIMITS.sliceMs - stepMs); // not giving the budget up needlessly
  });

  it('keeps slices within the budget in a derivative job as well', () => {
    const sim = simulation(() => 3);
    const engine = new RowEngine();
    let result: readonly RowOutput[] | null = null;
    drive(sim.meter(wholeRequest(engine, [{ id: 'd', text: 'derivative(exp(x^2),1)' }])), { schedule: sim.schedule, now: sim.now, isCurrent: () => true, onDone: output => { result = output; } });
    sim.runAll();
    expect(Math.abs(valueOf(result![0]!.result) - 2 * Math.E)).toBeLessThanOrEqual(1e-8 * 2 * Math.E);
    expect(longest(sim.slices)).toBeLessThanOrEqual(LIMITS.sliceMs);
  });
});

describe('cancellation within 50 ms of work inside calculus', () => {
  it.each([['an integral', HEAVY, 3000], ['a derivative', 'derivative(x^1000,1)', 12], ['a nested integral', 'integral(integral(x^2,0,x),0,1)', 600]])(
    'stops %s at the next step, not later than the bound', (_name, text, cancelAfterMs) => {
      const sim = simulation(() => 3);
      const engine = new RowEngine();
      let cancelledAt: number | null = null;
      let done = false;
      const job = sim.meter(wholeRequest(engine, [{ id: 'i', text }]), () => {
        if (cancelledAt === null && sim.time >= cancelAfterMs) cancelledAt = sim.time;
      });
      drive(job, { schedule: sim.schedule, now: sim.now, isCurrent: () => cancelledAt === null, onDone: () => { done = true; } });
      sim.runAll();
      expect(cancelledAt).not.toBeNull();
      expect(sim.time - cancelledAt!).toBeLessThanOrEqual(LIMITS.cancelMs);
      expect(sim.time - cancelledAt!).toBe(0); // the step that was running when the cancel came was the last one
      expect(done).toBe(false);
    }
  );
});

describe('a ticking exam clock between slices of a slow job', () => {
  it('gets a turn between every two slices, and expiry cancels the job at once', () => {
    const queue: (() => void)[] = [];
    const published: SessionUpdate[] = [];
    let work = 0; // evaluator steps done so far, read by the session's clock: one tick of 1 ms per step
    const session = new CalculatorSession({ schedule: task => queue.push(task), now: () => work++, onResult: update => published.push(update) });
    session.request([{ id: 'i', text: HEAVY }]);
    let examSeconds = 0;
    let turns = 0;
    let workWhenExpired = -1;
    const EXPIRY_TURN = 150;
    while (queue.length) {
      queue.shift()!();
      turns += 1;
      examSeconds += 1; // the exam clock ticks on every turn the job gives back
      if (turns === EXPIRY_TURN) {
        workWhenExpired = work;
        session.cancel(); // the section expired: calculator access is lost
      }
    }
    expect(turns).toBe(EXPIRY_TURN + 1); // one more turn: the pending slice noticed the cancel and did nothing
    expect(examSeconds).toBe(EXPIRY_TURN + 1);
    expect(work).toBe(workWhenExpired);
    expect(published).toEqual([]);
    expect(session.rows).toEqual([]);
  });

  it('lets the clock tick many times before a slow job finishes', () => {
    const queue: (() => void)[] = [];
    const published: SessionUpdate[] = [];
    let work = 0;
    const session = new CalculatorSession({ schedule: task => queue.push(task), now: () => work++, onResult: update => published.push(update) });
    session.request([{ id: 'i', text: HEAVY }]);
    let ticks = 0;
    while (queue.length) {
      queue.shift()!();
      ticks += 1;
    }
    expect(ticks).toBeGreaterThan(1000);
    expect(published).toHaveLength(1);
  });
});

describe('an over-budget job keeps its own code through nested calculus', () => {
  it('reports budgetExceeded from the innermost integral, not a calculus failure', () => {
    const result = evaluateExpression('integral(integral(sin(100*x),0,1),0,1)');
    expect(result).toMatchObject({ code: 'budgetExceeded' });
    expect(result).not.toHaveProperty('value');
  });
  it('keeps it through a derivative around an integral too', () => {
    const result = evaluateExpression('derivative(integral(integral(sin(100*x),0,1),0,x),1)');
    expect(result).toMatchObject({ code: 'budgetExceeded' });
  });
  it('is not reported as undefinedInInterval or notConverged from a stale outer sample', () => {
    const result = evaluateExpression('integral(derivative(integral(sin(100*x*t),0,1,t),x),0,1)');
    expect(isFailure(result) && result.code).toBe('budgetExceeded');
  });
});
