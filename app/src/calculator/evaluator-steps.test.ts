import { describe, expect, it, vi } from 'vitest';
import { factorial } from './functions';
import { RowEngine, type RowInput } from './index';

// Counts every factorial the evaluator computes, still computing for real, so a test can see how many happen
// between two yields to the scheduler.
vi.mock('./functions', async importOriginal => {
  const actual = await importOriginal<typeof import('./functions')>();
  return { ...actual, factorial: vi.fn(actual.factorial) };
});

/**
 * Runs a request to the end, stepping the job by hand, and reports how many steps it took and the most
 * factorials computed between two consecutive yields.
 */
function measure(input: readonly RowInput[]) {
  vi.mocked(factorial).mockClear();
  const engine = new RowEngine();
  const job = (function* () {
    const planned = yield* engine.planSteps(input);
    return yield* planned.run();
  })();
  let steps = 0;
  let mostPerStep = 0;
  let before = 0;
  for (let step = job.next(); ; step = job.next()) {
    const calls = vi.mocked(factorial).mock.calls.length;
    mostPerStep = Math.max(mostPerStep, calls - before);
    before = calls;
    if (step.done) return { outputs: step.value, steps, mostPerStep, factorials: calls };
    steps += 1;
  }
}

describe('every unit of evaluator work is its own constant-cost step', () => {
  /** Each f_k applies f_(k-1) and then 254 factorials (256 nodes, the most a row may have): 31 * 254 pending applications. */
  const chain = (): RowInput[] => [
    { id: 'f0', text: `f0(x)=x${'!'.repeat(254)}` },
    ...Array.from({ length: 30 }, (_, index) => ({ id: `f${index + 1}`, text: `f${index + 1}(x)=f${index}(x)${'!'.repeat(254)}` })),
    { id: 'out', text: 'out=f30(1)' }
  ];

  it('yields between the applications of a chain of thousands of pending factorials, never draining them in one step', () => {
    const { outputs, steps, mostPerStep, factorials } = measure(chain());
    expect(outputs.find(row => row.id === 'out')!.result).toEqual({ value: 1 });
    expect(factorials).toBe(31 * 254);
    expect(mostPerStep).toBe(1); // one factorial per step, not 7,874 in a row
    // Each factorial is its own apply step, on top of the visit steps that scheduled it.
    expect(steps).toBeGreaterThan(2 * factorials);
  });

  it('yields once per pending task while a failure unwinds, and once more for each wrapper of an enclosing call', () => {
    const terms = 100;
    const alone = measure([{ id: 'a', text: '1/0' }]);
    const withPending = measure([{ id: 'a', text: `1/0${'+1'.repeat(terms)}` }]);
    expect(alone.outputs[0]!.result).toMatchObject({ code: 'divisionByZero' });
    expect(withPending.outputs[0]!.result).toMatchObject({ code: 'divisionByZero' });
    // Each `+1` adds a visit of the sum on the way down, and leaves two tasks pending when the division fails
    // (its apply and the visit of the 1): the unwind drops each with a step of its own, 3 steps per term.
    expect(withPending.steps - alone.steps).toBe(3 * terms);
  });

  it('does not spend the job budget on applications or unwinds: only visited nodes count toward 100,000', () => {
    const doubling = (levels: number): RowInput[] => [
      { id: 'g0', text: 'g0(x)=x' },
      ...Array.from({ length: levels }, (_, index) => ({ id: `g${index + 1}`, text: `g${index + 1}(x)=g${index}(x)+g${index}(x)` })),
      { id: 'out', text: `out=g${levels}(1)` }
    ];
    // About 6 * 2^14 = 98,000 visits, and about as many applications again: it fits only if applications are free.
    const last = (levels: number) => { const { outputs } = measure(doubling(levels)); return outputs[outputs.length - 1]!.result; };
    expect(last(14)).toEqual({ value: 2 ** 14 });
    expect(last(15)).toMatchObject({ code: 'budgetExceeded' });
  });
});
