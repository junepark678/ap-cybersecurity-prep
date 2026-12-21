// @vitest-environment jsdom
import { h, render } from 'preact';
import { act } from 'preact/test-utils';
import { afterEach, describe, expect, it, vi } from 'vitest';
import type { CompiledFunction } from './compile';
import { GraphPanel } from './GraphPanel';
import { defaultPlotState } from './state';

/** Evaluation steps taken while no scheduler turn is running, and calls to the one-shot `valueAt`: both are work done during a render. */
const tally = { outside: 0, inTurn: 0 };
const turn = { on: false };

vi.mock('./compile', async importOriginal => {
  const real = await importOriginal<typeof import('./compile')>();
  function* counted<T>(job: Generator<void, T>): Generator<void, T> {
    for (let step = job.next(); ; step = job.next()) {
      if (turn.on) tally.inTurn += 1; else tally.outside += 1;
      if (step.done) return step.value;
      yield;
    }
  }
  return {
    ...real,
    compileAll: (inputs: Parameters<typeof real.compileAll>[0], angle: Parameters<typeof real.compileAll>[1]): CompiledFunction[] => real.compileAll(inputs, angle).map(fn => fn.ok
      ? { ...fn, evaluate: (x, budget) => counted(fn.evaluate(x, budget)), definition: () => counted(fn.definition()), valueAt: x => { tally.outside += 1; return fn.valueAt(x); } }
      : fn)
  };
});

/**
 * Reading the trace is work (the first reading prepares every row a function names, and that can be tens of thousands of
 * steps), so it runs in a scheduled job, never inside a render (A-J3 of #348). The scheduler here holds every turn until the
 * test runs it, and counts the evaluation steps taken outside one: there must be none while the trace moves.
 */
describe('the graph panel reads the trace in a scheduled job', () => {
  let host: HTMLElement | null = null;
  const queue: (() => void)[] = [];
  afterEach(() => { if (host) render(null, host); host?.remove(); host = null; queue.length = 0; });

  const rows = [
    { id: 'q0', text: 'q0(x)=x', visible: false },
    ...Array.from({ length: 12 }, (_, index) => ({ id: `q${index + 1}`, text: `q${index + 1}(x)=q${index}(x)+q${index}(x)`, visible: false })),
    { id: 'z', text: 'z=q12(1)', visible: false },
    { id: 'row', text: 'x+z-z' }
  ];

  function mount(): void {
    host = document.createElement('div');
    document.body.append(host);
    act(() => { render(h(GraphPanel, { functions: rows, state: defaultPlotState(), onStateChange: () => {}, schedule: task => queue.push(task), now: () => 0 }), host!); });
  }
  const runTurns = (): void => {
    act(() => {
      turn.on = true;
      try { while (queue.length) queue.shift()!(); } finally { turn.on = false; }
    });
  };
  const readout = (): string => host!.querySelector('.Graph__readout')!.textContent ?? '';

  it('does no evaluation while rendering, says it is reading, and shows the value once its turns have run', () => {
    tally.outside = 0; tally.inTurn = 0;
    mount();
    expect(readout()).toContain('Reading');
    expect(tally.outside).toBe(0);
    runTurns();
    expect(readout()).not.toContain('Reading');
    expect(readout()).toMatch(/^y\d+: x = /);
    expect(tally.inTurn).toBeGreaterThan(1000); // the hidden rows were prepared, in turns
    expect(tally.outside).toBe(0);
  });

  it('does none either when the trace moves: the old reading is dropped, the new one is read in turns', () => {
    tally.outside = 0; tally.inTurn = 0;
    mount();
    runTurns();
    const slider = host!.querySelector<HTMLInputElement>('input[type=range]')!;
    const before = readout();
    act(() => { slider.value = '2'; slider.dispatchEvent(new Event('input', { bubbles: true })); });
    expect(readout()).toContain('Reading');
    expect(readout()).not.toBe(before);
    expect(tally.outside).toBe(0);
    runTurns();
    expect(readout()).toContain('x = 2');
    expect(tally.outside).toBe(0);
  });
});
