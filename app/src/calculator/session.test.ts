import { describe, expect, it } from 'vitest';
import { CalculatorSession, evaluateRows, LIMITS, type RowInput, type SessionUpdate } from './index';

/**
 * A scheduler that queues tasks for the test to run one at a time, and a clock that advances one
 * millisecond per reading, so "time" is exactly the number of readings the job takes.
 */
function harness(options: { onRead?: (reading: number) => void } = {}) {
  const queue: (() => void)[] = [];
  const published: SessionUpdate[] = [];
  const computed: string[] = [];
  const readings: number[] = [];
  let time = 0;
  const now = () => {
    time += 1;
    readings.push(time);
    options.onRead?.(time);
    return time;
  };
  const session = new CalculatorSession({
    schedule: task => queue.push(task), now,
    onResult: update => published.push(update), onRowComputed: id => computed.push(id)
  });
  /** Runs queued tasks until none are left; returns, per task, the clock span it covered. */
  const drain = (limit = 1_000_000) => {
    const slices: number[] = [];
    for (let guard = 0; queue.length; guard += 1) {
      if (guard > limit) throw new Error('scheduler never drained');
      const before = readings.length;
      queue.shift()!();
      const taken = readings.slice(before);
      slices.push(taken.length ? taken[taken.length - 1]! - taken[0]! : 0);
    }
    return slices;
  };
  return { session, queue, published, computed, drain, readings, now: () => time };
}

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

  it('keeps every slice within the 8 ms budget, including inside a single expensive row', () => {
    const { session, published, computed, drain } = harness();
    session.request(expensive());
    const slices = drain();
    expect(published).toHaveLength(1);
    expect(published[0]!.rows.find(row => row.id === 'out')!.result).toEqual({ value: 8192 });
    // About 49,000 steps at one step per millisecond reading: thousands of slices, none over 8 ms.
    expect(slices.length).toBeGreaterThan(1000);
    expect(Math.max(...slices)).toBeLessThanOrEqual(LIMITS.sliceMs);
    // The expensive row is one row: it was cut up mid-row, not just between rows.
    expect(computed.filter(id => id === 'out')).toHaveLength(1);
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

  it('observes a cancel raised in the middle of a slice within 50 ms of the clock', () => {
    let cancelAt = 0;
    let cancel: () => void = () => {};
    const { session, published, queue, drain, now } = harness({
      onRead: reading => {
        if (reading === 400) {
          cancelAt = reading;
          cancel();
        }
      }
    });
    cancel = () => session.cancel();
    session.request(expensive());
    let lastReading = 0;
    while (queue.length) {
      queue.shift()!();
      lastReading = now();
    }
    expect(cancelAt).toBe(400);
    expect(lastReading - cancelAt).toBeLessThanOrEqual(LIMITS.cancelMs);
    expect(published).toEqual([]);
    expect(drain()).toEqual([]);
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
