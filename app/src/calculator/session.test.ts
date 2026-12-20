import { beforeEach, describe, expect, it, vi } from 'vitest';
import { drive, evaluateRows, LIMITS, RowEngine, type RowInput, type RowOutput } from './index';
import { CalculatorSession, type SessionUpdate } from './index';
import { parseRow } from './parser';

// Counts every parse, and lets a test act in the middle of one, while still parsing for real.
vi.mock('./parser', async importOriginal => {
  const actual = await importOriginal<typeof import('./parser')>();
  return { ...actual, parseRow: vi.fn(actual.parseRow) };
});
const { parseRow: realParseRow } = await vi.importActual<typeof import('./parser')>('./parser');
beforeEach(() => {
  vi.mocked(parseRow).mockReset();
  vi.mocked(parseRow).mockImplementation(realParseRow);
});

/**
 * A scheduler that queues tasks for the test to run one at a time, and a clock that advances `readMs` per
 * reading. The clock only paces the turns here (with 8 ms per reading every step ends its slice, so one turn
 * is one step); how long a slice really is gets measured below, against simulated work, not clock reads.
 */
function harness(options: { readMs?: number; onRead?: (reading: number) => void } = {}) {
  const queue: (() => void)[] = [];
  const published: SessionUpdate[] = [];
  const computed: string[] = [];
  const readings: number[] = [];
  let time = 0;
  const now = () => {
    time += options.readMs ?? 1;
    readings.push(time);
    options.onRead?.(time);
    return time;
  };
  const session = new CalculatorSession({
    schedule: task => queue.push(task), now,
    onResult: update => published.push(update), onRowComputed: id => computed.push(id)
  });
  /** Runs queued tasks until none are left; returns how many there were. */
  const drain = (limit = 1_000_000) => {
    let turns = 0;
    for (; queue.length; turns += 1) {
      if (turns > limit) throw new Error('scheduler never drained');
      queue.shift()!();
    }
    return turns;
  };
  return { session, queue, published, computed, drain, readings, now: () => time };
}

/**
 * Simulated time that only work advances: reading the clock is free and changes nothing, and `meter` charges
 * `stepMs(n)` for the n-th step of a job. A slice's length is the work done between the scheduler starting it
 * and getting control back, so the number of clock reads the scheduler makes cannot hide or fake anything.
 */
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
  return {
    schedule: (task: () => void) => queue.push(task), now: () => time, meter, runAll, slices,
    get time() { return time; }, get steps() { return steps; }
  };
}

/** Planning followed by evaluation as one step-wise job, the way the session runs a request. */
function* wholeRequest(engine: RowEngine, input: readonly RowInput[]): Generator<void, readonly RowOutput[]> {
  const job = yield* engine.planSteps(input);
  return yield* job.run();
}

const longest = (slices: readonly number[]): number => slices.reduce((max, slice) => Math.max(max, slice), 0);

const rows = (...texts: string[]): RowInput[] => texts.map((text, index) => ({ id: `r${index}`, text }));
/** g<n> costs about 6*2^n steps: g13 is about 49,000 steps, one row, well under the 100,000 budget. */
const expensive = (): RowInput[] => [
  { id: 'g0', text: 'g0(x)=x' },
  ...Array.from({ length: 13 }, (_, index) => ({ id: `g${index + 1}`, text: `g${index + 1}(x)=g${index}(x)+g${index}(x)` })),
  { id: 'out', text: 'out=g13(1)' },
  { id: 'quick', text: 'quick=1+1' }
];

describe('cooperative scheduling', () => {
  it('does no work inside request(); the first slice runs on a later scheduler turn', () => {
    const { session, queue, published, computed } = harness();
    session.request(rows('1+1'));
    expect(queue).toHaveLength(1);
    expect(published).toEqual([]);
    expect(computed).toEqual([]);
    expect(parseRow).not.toHaveBeenCalled();
  });

  it('publishes the same rows a synchronous evaluation gives', () => {
    const { session, published, drain } = harness();
    const input = rows('a=2', 'f(x)=x^2+a', 'f(3)', '1/0');
    session.request(input);
    drain();
    expect(published).toHaveLength(1);
    expect(published[0]!.rows).toEqual(evaluateRows(input));
    expect(session.rows).toEqual(evaluateRows(input));
  });

  it('lets other work run between slices (the scheduler regains control while the row is unfinished)', () => {
    const { session, computed, queue } = harness();
    session.request(expensive());
    for (let turn = 0; turn < 50; turn += 1) queue.shift()!();
    expect(queue).toHaveLength(1); // the job rescheduled itself
    expect(computed).not.toContain('out'); // and is still inside the expensive rows
  });
});

describe('generation tokens, cancellation and stale results', () => {
  it('gives each request a larger token and tags the published result with it', () => {
    const { session, published, drain } = harness();
    const first = session.request(rows('1'));
    const second = session.request(rows('2'));
    expect(second).toBeGreaterThan(first);
    expect(session.generation).toBe(second);
    drain();
    expect(published.map(update => update.generation)).toEqual([second]);
    expect(published[0]!.rows[0]!.result).toEqual({ value: 2 });
  });

  it('discards a stale job even if it was never started, and publishes only the newest result', () => {
    const { session, published, computed, drain } = harness();
    session.request(rows('10+10'));
    session.request(rows('1+1'));
    drain();
    expect(published).toHaveLength(1);
    expect(published[0]!.rows[0]!.result).toEqual({ value: 2 });
    expect(computed).toEqual(['r0']); // the stale request computed nothing
  });

  it('abandons a half-finished expensive job when a new request arrives, and never publishes it', () => {
    const { session, published, computed, queue, drain } = harness();
    session.request(expensive());
    for (let turn = 0; turn < 30; turn += 1) queue.shift()!();
    const before = computed.length;
    session.request(rows('3*3'));
    drain();
    expect(published).toHaveLength(1);
    expect(published[0]!.rows).toEqual(evaluateRows(rows('3*3')));
    expect(computed.slice(before)).toEqual(['r0']); // only the new request's row; the old job did no more work
    expect(computed).not.toContain('out');
  });

  it('cancel() stops the job and publishes nothing', () => {
    const { session, published, queue, drain, readings } = harness();
    session.request(expensive());
    for (let turn = 0; turn < 20; turn += 1) queue.shift()!();
    session.cancel();
    const readingsAtCancel = readings.length;
    drain();
    expect(published).toEqual([]);
    expect(session.rows).toEqual([]);
    expect(readings.length).toBe(readingsAtCancel); // the pending resume noticed the cancel before doing anything
  });

  it('a cancelled job does not poison the cache: the next request still computes correct results', () => {
    const { session, published, queue, drain } = harness();
    session.request(expensive());
    for (let turn = 0; turn < 40; turn += 1) queue.shift()!();
    session.cancel();
    session.request(expensive());
    drain();
    expect(published).toHaveLength(1);
    expect(published[0]!.rows).toEqual(evaluateRows(expensive()));
  });

  it('recomputes incrementally across requests: an edit recomputes the row and its dependents only', () => {
    const { session, computed, drain } = harness();
    session.request(rows('a=1', 'b=a+1', 'c=7'));
    drain();
    computed.length = 0;
    session.request(rows('a=5', 'b=a+1', 'c=7'));
    drain();
    expect(computed).toEqual(['r0', 'r1']);
    expect(session.rows.map(row => row.result)).toEqual([{ value: 5 }, { value: 6 }, { value: 7 }]);
  });

  it('reports duplicate row ids to the caller immediately', () => {
    const { session, queue } = harness();
    expect(() => session.request([{ id: 'x', text: '1' }, { id: 'x', text: '2' }])).toThrow(TypeError);
    expect(queue).toEqual([]);
  });
});

describe('slices of at most 8 ms of work', () => {
  it.each([1, 2.5, 3, 5, 7, 8])('keeps every slice at or under 8 ms when each step takes %s ms, inside a single expensive row too', stepMs => {
    const sim = simulation(() => stepMs);
    const computed: string[] = [];
    const engine = new RowEngine({ onRowComputed: id => computed.push(id) });
    let result: readonly RowOutput[] | null = null;
    drive(sim.meter(wholeRequest(engine, expensive())), { schedule: sim.schedule, now: sim.now, isCurrent: () => true, onDone: output => { result = output; } });
    sim.runAll();
    expect(result!.find(row => row.id === 'out')!.result).toEqual({ value: 8192 });
    expect(sim.steps).toBeGreaterThan(49_000); // about 49,000 evaluation steps, thousands of slices
    expect(sim.slices.length).toBeGreaterThan(1000);
    expect(longest(sim.slices)).toBeLessThanOrEqual(LIMITS.sliceMs);
    // It does not give up the budget needlessly either: a slice stops only when one more step would not fit.
    expect(longest(sim.slices)).toBeGreaterThan(LIMITS.sliceMs - stepMs);
    expect(computed.filter(id => id === 'out')).toHaveLength(1); // one row, cut up mid-row
  });

  it('keeps slices within the budget plus one constant step when step costs differ inside a slice', () => {
    // Constant-cost steps of different sizes: seven cheap steps, then a dearer one, so the longest step seen so
    // far understates the next (the case that makes a slice overshoot). Nothing costs more than 3 ms here.
    const costs = [1, 1, 1, 1, 1, 1, 1, 3, 2, 1, 3, 1, 1, 2];
    const sim = simulation(step => costs[step % costs.length]!);
    const engine = new RowEngine();
    let result: readonly RowOutput[] | null = null;
    drive(sim.meter(wholeRequest(engine, expensive())), { schedule: sim.schedule, now: sim.now, isCurrent: () => true, onDone: output => { result = output; } });
    sim.runAll();
    expect(result!.find(row => row.id === 'out')!.result).toEqual({ value: 8192 });
    const maxStep = Math.max(...costs);
    expect(sim.slices.length).toBeGreaterThan(1000);
    expect(longest(sim.slices)).toBeLessThanOrEqual(LIMITS.sliceMs + maxStep); // at most one step past the budget
    expect(longest(sim.slices)).toBeGreaterThan(LIMITS.sliceMs); // and the overshoot really does happen here
    expect(sim.slices.filter(slice => slice > LIMITS.sliceMs).length).toBeGreaterThan(0);
  });

  it('a step longer than the budget runs alone in its slice; it cannot be split', () => {
    const sim = simulation(step => step === 3 ? 20 : 5); // 5 ms steps fill a slice alone: one more would pass 8 ms
    const job = (function* () { for (let n = 0; n < 8; n += 1) yield; return 'done'; })();
    drive(sim.meter(job), { schedule: sim.schedule, now: sim.now, isCurrent: () => true, onDone: () => {} });
    sim.runAll();
    expect(sim.slices.filter(slice => slice > LIMITS.sliceMs)).toEqual([20]);
  });

  it('keeps slices within the budget while planning a request far past the row and character limits', () => {
    const huge = '9'.repeat(1_000_000);
    const input: RowInput[] = [
      ...Array.from({ length: 30 }, (_, index) => ({ id: `r${index}`, text: index === 0 ? '1' : `r${index - 1}+1`.replace(/^/, `r${index}=`) })),
      { id: 'long', text: huge },
      { id: 'edge', text: '1' },
      // 20,000 rows past the limit; their ids repeat on purpose, since rows past the limit are only marked.
      ...Array.from({ length: 20_000 }, (_, index) => ({ id: `extra${index % 7}`, text: index % 2 ? huge : '1+1' }))
    ];
    const sim = simulation(() => 3);
    const engine = new RowEngine();
    let result: readonly RowOutput[] | null = null;
    drive(sim.meter(wholeRequest(engine, input)), { schedule: sim.schedule, now: sim.now, isCurrent: () => true, onDone: output => { result = output; } });
    sim.runAll();
    expect(longest(sim.slices)).toBeLessThanOrEqual(LIMITS.sliceMs);
    expect(result).toHaveLength(input.length);
    // Rows 32 on are marked and nothing else: their text is never parsed, and each costs a handful of steps.
    expect(vi.mocked(parseRow).mock.calls.length).toBeLessThanOrEqual(LIMITS.maxRows);
    expect(Math.max(...vi.mocked(parseRow).mock.calls.map(([text]) => text.length))).toBe(huge.length);
    expect(sim.steps).toBeLessThan(10 * input.length);
    expect(result![0]).toMatchObject({ result: { value: 1 } });
    expect(result![30]!.result).toMatchObject({ code: 'limitExceeded', span: { start: LIMITS.maxCharacters, end: huge.length } });
    expect(result![32]!.result).toMatchObject({ code: 'limitExceeded', span: { start: 0, end: 3 } });
    expect(result![33]!.result).toMatchObject({ code: 'limitExceeded', span: { start: 0, end: huge.length } });
  });
});

describe('planning is part of the cooperative job', () => {
  const sample = Array.from({ length: 12 }, (_, index) => `v${index}=${index === 0 ? 1 : `v${index - 1}+1`}`);

  it('parses and links one unit per turn, never all of a request at once', () => {
    const { session, queue, computed } = harness({ readMs: LIMITS.sliceMs });
    session.request(rows(...sample));
    let turns = 0;
    let mostParsesInOneTurn = 0;
    while (queue.length && computed.length === 0) {
      const before = vi.mocked(parseRow).mock.calls.length;
      queue.shift()!();
      turns += 1;
      mostParsesInOneTurn = Math.max(mostParsesInOneTurn, vi.mocked(parseRow).mock.calls.length - before);
    }
    expect(mostParsesInOneTurn).toBe(1);
    expect(vi.mocked(parseRow)).toHaveBeenCalledTimes(sample.length);
    // After the parses come the definitions, the dependency links, the ordering and the checks: at least one
    // more turn per row for each, before the first row can be evaluated.
    expect(turns).toBeGreaterThanOrEqual(sample.length * 4);
  });

  it('plans an incremental request in turns too, and still recomputes only what changed', () => {
    const { session, queue, computed, drain } = harness({ readMs: LIMITS.sliceMs });
    session.request(rows(...sample));
    drain();
    computed.length = 0;
    vi.mocked(parseRow).mockClear();
    session.request(rows(...sample.slice(0, 11), 'v11=100'));
    expect(parseRow).not.toHaveBeenCalled();
    const turns = drain();
    expect(turns).toBeGreaterThan(sample.length * 2);
    expect(computed).toEqual(['r11']);
  });

  it('a cancel between turns stops parsing and publishes nothing', () => {
    const { session, queue, published, computed, drain } = harness({ readMs: LIMITS.sliceMs });
    session.request(rows(...sample));
    for (let turn = 0; turn < 5; turn += 1) queue.shift()!();
    const parsed = vi.mocked(parseRow).mock.calls.length;
    expect(parsed).toBe(5); // one step per turn, and each of the first steps parses one row
    session.cancel();
    expect(drain()).toBe(1); // the pending turn noticed at once and did nothing
    expect(parseRow).toHaveBeenCalledTimes(parsed);
    expect(published).toEqual([]);
    expect(computed).toEqual([]);
    expect(session.rows).toEqual([]);
  });

  it('a cancel raised inside a parse lets that row finish and then does no more work', () => {
    const { session, published, computed, drain } = harness({ readMs: LIMITS.sliceMs });
    vi.mocked(parseRow).mockImplementation(text => {
      if (vi.mocked(parseRow).mock.calls.length === 3) session.cancel();
      return realParseRow(text);
    });
    session.request(rows(...sample));
    drain();
    expect(parseRow).toHaveBeenCalledTimes(3);
    expect(published).toEqual([]);
    expect(computed).toEqual([]);
  });

  it('a newer request replaces a request that is still being planned', () => {
    const { session, queue, published, computed, drain } = harness({ readMs: LIMITS.sliceMs });
    session.request(rows(...sample));
    for (let turn = 0; turn < 4; turn += 1) queue.shift()!();
    const parsedForOld = vi.mocked(parseRow).mock.calls.length;
    session.request(rows('7*6'));
    drain();
    expect(vi.mocked(parseRow).mock.calls.length).toBe(parsedForOld + 1);
    expect(published).toHaveLength(1);
    expect(published[0]!.rows).toEqual(evaluateRows(rows('7*6')));
    expect(computed).toEqual(['r0']);
  });

  it('never parses a row past the row limit, however many or however long', () => {
    const { session, published, drain } = harness();
    const huge = '9'.repeat(1_000_000);
    const input = rows(...Array.from({ length: 32 }, (_, index) => `${index}`), ...Array.from({ length: 5000 }, (_, index) => index % 2 ? huge : 'not even valid ((('));
    session.request(input);
    drain();
    expect(vi.mocked(parseRow).mock.calls.length).toBe(32);
    expect(published).toHaveLength(1);
    expect(published[0]!.rows.slice(32).every(row => 'code' in row.result && row.result.code === 'limitExceeded')).toBe(true);
    expect(published[0]!.rows[33]!.result).toMatchObject({ span: { start: 0, end: huge.length } });
    expect(published[0]!.rows[32]!.result).toMatchObject({ span: { start: 0, end: 'not even valid((('.length + 1 } });
  });
});

describe('cancellation within 50 ms of work', () => {
  it.each([['while planning', 10], ['while evaluating', 3000]])('stops %s at the next step, not later than the bound', (_phase, cancelAfterMs) => {
    const sim = simulation(() => 3);
    const computed: string[] = [];
    const engine = new RowEngine({ onRowComputed: id => computed.push(id) });
    let cancelledAt: number | null = null;
    let parsedAtCancel = 0;
    let computedAtCancel = 0;
    let done = false;
    const job = sim.meter(wholeRequest(engine, expensive()), () => {
      if (cancelledAt === null && sim.time >= cancelAfterMs) {
        cancelledAt = sim.time;
        parsedAtCancel = vi.mocked(parseRow).mock.calls.length;
        computedAtCancel = computed.length;
      }
    });
    drive(job, { schedule: sim.schedule, now: sim.now, isCurrent: () => cancelledAt === null, onDone: () => { done = true; } });
    sim.runAll();
    expect(cancelledAt).not.toBeNull();
    expect(sim.time - cancelledAt!).toBeLessThanOrEqual(LIMITS.cancelMs);
    expect(sim.time - cancelledAt!).toBe(0); // the step that was running when the cancel came was the last one
    expect(done).toBe(false);
    expect(vi.mocked(parseRow).mock.calls.length).toBe(parsedAtCancel);
    expect(computed.length).toBe(computedAtCancel);
    if (cancelAfterMs < 100) expect(computedAtCancel).toBe(0); // it really was still planning
  });
});
