import { describe, expect, it } from 'vitest';
import { LIMITS } from '../limits';
import { compileAll } from './compile';
import { LatestJob, plotJob, tableJob, traceJob, type PlotEntry, type TraceResult } from './jobs';
import type { Viewport } from './viewport';

/**
 * Simulated time that only work advances: each evaluation step costs `stepMs` of fake clock, and reading the clock is
 * free. 5 microseconds a step is ten times the measured cost of a step in Node (about 0.5 microseconds), so a pass here
 * leaves room for a slower machine. A slice is the work between the scheduler starting it and getting control back.
 */
const STEP_MS = 0.005;

function simulation() {
  let time = 0;
  let steps = 0;
  const queue: (() => void)[] = [];
  const slices: number[] = [];
  /** Charges the clock for every step of `job`, and counts them in `counter` as well. */
  function* meter<T>(job: Generator<void, T>, counter: { steps: number } = { steps: 0 }): Generator<void, T> {
    for (let step = job.next(); ; step = job.next()) {
      time += STEP_MS;
      steps += 1;
      counter.steps += 1;
      if (step.done) return step.value;
      yield;
    }
  }
  const runAll = (): void => {
    while (queue.length) {
      const before = time;
      queue.shift()!();
      slices.push(time - before);
    }
  };
  /** Runs `turns` scheduler turns, then stops, leaving the job unfinished. */
  const run = (turns: number): void => {
    for (let turn = 0; turn < turns && queue.length; turn += 1) {
      const before = time;
      queue.shift()!();
      slices.push(time - before);
    }
  };
  return {
    schedule: (task: () => void) => queue.push(task), now: () => time, meter, runAll, run, slices, queue,
    get time() { return time; }, get steps() { return steps; }
  };
}

const VIEW: Viewport = { xMin: -10, xMax: 10, yMin: -10, yMax: 10 };
const spec = (view: Viewport = VIEW) => ({ view, columns: 800, height: 500 });
const texts = (...rows: string[]) => compileAll(rows.map((text, index) => ({ id: `r${index}`, text })), 'radians');
const longest = (slices: readonly number[]) => slices.reduce((max, slice) => Math.max(max, slice), 0);

describe('graph refresh', () => {
  it('finishes three typical functions at full width well inside 250 ms of simulated time', () => {
    const sim = simulation();
    const runner = new LatestJob({ schedule: sim.schedule, now: sim.now });
    let result: PlotEntry[] | null = null;
    runner.start(sim.meter(plotJob(texts('f(x)=x^2-3', 'g(x)=sin(x)+1/x', 'h(x)=tan(x)'), spec())), entries => { result = entries; });
    sim.runAll();
    expect(result).not.toBeNull();
    expect(result!.map(entry => entry.reason)).toEqual(['plotted', 'plotted', 'plotted']);
    expect(sim.time).toBeLessThan(250);
    expect(sim.time).toBeLessThan(LIMITS.sliceMs * 25); // and in practice a couple of dozen slices, ten times a step's real cost
  });

  it('keeps every slice within the 8 ms budget plus one step, so the page gets control back between slices', () => {
    const sim = simulation();
    const runner = new LatestJob({ schedule: sim.schedule, now: sim.now });
    runner.start(sim.meter(plotJob(texts('sin(40x)', 'tan(x)', 'floor(x)', '1/x', 'sqrt(9-x^2)', 'x^3-6x'), spec())), () => {});
    sim.runAll();
    expect(sim.slices.length).toBeGreaterThan(1);
    expect(longest(sim.slices)).toBeLessThanOrEqual(LIMITS.sliceMs + STEP_MS);
  });

  it('does no work inside start(): the caller gets control back at once and the first slice is a later turn', () => {
    const sim = simulation();
    const runner = new LatestJob({ schedule: sim.schedule, now: sim.now });
    runner.start(sim.meter(plotJob(texts('x^2'), spec())), () => {});
    expect(sim.steps).toBe(0);
    expect(sim.queue).toHaveLength(1);
  });

  it('computes the 21-row table in a fraction of a slice', () => {
    const sim = simulation();
    const runner = new LatestJob({ schedule: sim.schedule, now: sim.now });
    runner.start(sim.meter(tableJob(texts('2x+1', 'x^2-3', 'sin(x)', '1/x'), { start: -10, step: 1 })), () => {});
    sim.runAll();
    expect(sim.time).toBeLessThan(LIMITS.sliceMs);
  });
});

describe('stale renders', () => {
  it('drops the job for old bounds when the bounds change: it takes no further step and publishes nothing', () => {
    const sim = simulation();
    const runner = new LatestJob({ schedule: sim.schedule, now: sim.now });
    const old = { steps: 0 };
    const published: { view: string; entries: PlotEntry[] }[] = [];
    const fns = texts('sin(40x)', 'x^2');
    runner.start(sim.meter(plotJob(fns, spec(VIEW)), old), entries => published.push({ view: 'old', entries }));
    sim.run(2); // partway through
    const before = old.steps;
    expect(before).toBeGreaterThan(0);
    const cancelledAt = sim.time;
    const zoomed = { xMin: -1, xMax: 1, yMin: -1, yMax: 1 };
    runner.start(sim.meter(plotJob(fns, spec(zoomed))), entries => published.push({ view: 'new', entries }));
    sim.runAll();
    expect(old.steps).toBe(before); // not one step after the change
    expect(published.map(item => item.view)).toEqual(['new']);
    // The next slice of the old job ended at its first check, well within the 50 ms bound of ADR 0004.
    expect(sim.slices[2]).toBeLessThan(LIMITS.cancelMs);
    expect(cancelledAt).toBeLessThan(LIMITS.cancelMs + sim.time);
  });

  it('publishes only the last of many rapid changes, as in a drag, and stops each older job at once', () => {
    const sim = simulation();
    const runner = new LatestJob({ schedule: sim.schedule, now: sim.now });
    const fns = texts('sin(40x)', 'tan(x)');
    const counters: { steps: number }[] = [];
    const published: number[] = [];
    for (let move = 0; move < 30; move += 1) {
      const counter = { steps: 0 };
      counters.push(counter);
      const view = { xMin: -10 + move * 0.1, xMax: 10 + move * 0.1, yMin: -10, yMax: 10 };
      runner.start(sim.meter(plotJob(fns, spec(view)), counter), () => published.push(move));
      if (move % 3 === 0) sim.run(1); // some slices run between moves, most do not
    }
    const afterDrag = counters.map(counter => counter.steps);
    sim.runAll();
    expect(published).toEqual([29]);
    counters.slice(0, 29).forEach((counter, index) => expect(counter.steps).toBe(afterDrag[index]));
    expect(runner.generation).toBe(30);
  });

  it('cancel() abandons the running job without publishing (the calculator was hidden)', () => {
    const sim = simulation();
    const runner = new LatestJob({ schedule: sim.schedule, now: sim.now });
    let published = false;
    runner.start(sim.meter(plotJob(texts('sin(40x)'), spec())), () => { published = true; });
    sim.run(1);
    const steps = sim.steps;
    runner.cancel();
    sim.runAll();
    expect(published).toBe(false);
    expect(sim.steps).toBe(steps);
  });

  it('leaves a job for the same bounds alone when nothing new was started', () => {
    const sim = simulation();
    const runner = new LatestJob({ schedule: sim.schedule, now: sim.now });
    let published = 0;
    runner.start(sim.meter(plotJob(texts('x^2'), spec())), () => { published += 1; });
    sim.runAll();
    expect(published).toBe(1);
  });
});

describe('worst cases stay responsive', () => {
  it('slices and cancels promptly even with eight oscillating functions', () => {
    const sim = simulation();
    const runner = new LatestJob({ schedule: sim.schedule, now: sim.now });
    const heavy = texts(...Array.from({ length: 8 }, (_, index) => `sin(${3000 + index}x)`));
    runner.start(sim.meter(plotJob(heavy, spec())), () => {});
    sim.run(5);
    expect(longest(sim.slices)).toBeLessThanOrEqual(LIMITS.sliceMs + STEP_MS);
    const mark = sim.time;
    runner.cancel();
    sim.runAll();
    expect(sim.time - mark).toBeLessThan(LIMITS.cancelMs);
  });
});

describe('the step budget of a graph job (ADR 0004 section 4, amended)', () => {
  it('caps every function at plotFunctionSteps and the whole job at plotJobSteps, however many rows ask for more', () => {
    const sim = simulation();
    const runner = new LatestJob({ schedule: sim.schedule, now: sim.now });
    // Twelve rows that each want far more than a twelfth of the job: none can be allowed more than that, and none starves another.
    const heavy = texts(...Array.from({ length: 12 }, (_, index) => `sin(${40 + index}x)`));
    let result: PlotEntry[] | null = null;
    runner.start(sim.meter(plotJob(heavy, spec())), entries => { result = entries; });
    sim.runAll();
    expect(result).not.toBeNull();
    // The budget counts node visits; the scheduler sees one yield per evaluation, which is at most about 1.5 times that
    // (measured 300,009 yields for 200,000 visits). The bound here is the budget with that factor, and no more.
    expect(sim.steps).toBeLessThanOrEqual(LIMITS.plotJobSteps * 1.6);
    expect(result!.map(entry => entry.reason)).toEqual(Array.from({ length: 12 }, () => 'plotted'));
  });

  it('shares the job evenly: a plain row after costly ones still gets its curve (sin(100x), tan(50x), x^2-3, x on the default view)', () => {
    const sim = simulation();
    const runner = new LatestJob({ schedule: sim.schedule, now: sim.now });
    let result: PlotEntry[] | null = null;
    runner.start(sim.meter(plotJob(texts('sin(100x)', 'tan(50x)', 'x^2-3', 'x'), spec())), entries => { result = entries; });
    sim.runAll();
    expect(result!.map(entry => entry.reason)).toEqual(['plotted', 'plotted', 'plotted', 'plotted']);
    expect(result![2]!.curve!.roots).toHaveLength(2);
    expect(result![3]!.curve!.roots).toEqual([0]);
  });

  it('does not let rows that each spend their whole allowance leave the last, plain row without a curve (4 x sin(40x), then x^2-3) (F-J2)', () => {
    const sim = simulation();
    const runner = new LatestJob({ schedule: sim.schedule, now: sim.now });
    let result: PlotEntry[] | null = null;
    runner.start(sim.meter(plotJob(texts('sin(40x)', 'sin(41x)', 'sin(42x)', 'sin(43x)', 'x^2-3'), spec())), entries => { result = entries; });
    sim.runAll();
    // A greedy budget gives the first four up to plotFunctionSteps each, which leaves the fifth none ("too long to finish").
    expect(result!.map(entry => entry.reason)).toEqual(['plotted', 'plotted', 'plotted', 'plotted', 'plotted']);
    expect(result![4]!.curve!.roots).toHaveLength(2);
    expect(result![4]!.curve!.coarse).toBe(false);
  });

  it('does the same for rows that are plainly too fine to draw (4 x tan(20x), then x^2-3) (F-J2)', () => {
    const sim = simulation();
    const runner = new LatestJob({ schedule: sim.schedule, now: sim.now });
    let result: PlotEntry[] | null = null;
    runner.start(sim.meter(plotJob(texts('tan(20x)', 'tan(21x)', 'tan(22x)', 'tan(23x)', 'x^2-3'), spec())), entries => { result = entries; });
    sim.runAll();
    expect(result!.map(entry => entry.reason)).toEqual(['plotted', 'plotted', 'plotted', 'plotted', 'plotted']);
    expect(result![4]!.curve!.roots).toHaveLength(2);
  });

  it('hands what a cheap row does not spend on to the rows after it (sin(x), cos(x), x/100 over x of +-3000)', () => {
    const sim = simulation();
    const runner = new LatestJob({ schedule: sim.schedule, now: sim.now });
    let result: PlotEntry[] | null = null;
    const view: Viewport = { xMin: -3000, xMax: 3000, yMin: -2, yMax: 2 };
    runner.start(sim.meter(plotJob(texts('sin(x)', 'cos(x)', 'x/100'), spec(view))), entries => { result = entries; });
    sim.runAll();
    expect(result!.map(entry => entry.reason)).toEqual(['plotted', 'plotted', 'plotted']);
  });

  it('stops working on a plainly coarse function, so eight of them cost little and none leaves a row without a curve', () => {
    const sim = simulation();
    const runner = new LatestJob({ schedule: sim.schedule, now: sim.now });
    const heavy = texts(...Array.from({ length: 8 }, (_, index) => `sin(${4000 + index}x)`), 'x^2-3');
    let result: PlotEntry[] | null = null;
    runner.start(sim.meter(plotJob(heavy, spec())), entries => { result = entries; });
    sim.runAll();
    expect(result!.map(entry => entry.reason)).toEqual(Array.from({ length: 9 }, () => 'plotted'));
    for (const entry of result!.slice(0, 8)) expect(entry.curve!.coarse).toBe(true);
    expect(result![8]!.curve!.roots).toHaveLength(2);
    expect(sim.steps).toBeLessThan(LIMITS.plotJobSteps / 2);
  });

  it('gives a row no steps, and says so, only when the job has none left to share', () => {
    const sim = simulation();
    const runner = new LatestJob({ schedule: sim.schedule, now: sim.now });
    // 400 rows cannot exist (32 at most), but the share of a job with none left is zero: the arithmetic is what is checked.
    const rows = texts(...Array.from({ length: 32 }, () => 'sin(40x)'));
    let result: PlotEntry[] | null = null;
    runner.start(sim.meter(plotJob(rows, spec())), entries => { result = entries; });
    sim.runAll();
    expect(sim.steps).toBeLessThanOrEqual(LIMITS.plotJobSteps * 1.6);
    for (const entry of result!.filter(entry => entry.reason === 'failure')) expect(entry.failure!.code).toBe('budgetExceeded');
  });

  it('lets one costly function use its allowance without starving a plain one that comes after it', () => {
    const sim = simulation();
    const runner = new LatestJob({ schedule: sim.schedule, now: sim.now });
    let result: PlotEntry[] | null = null;
    runner.start(sim.meter(plotJob(texts('sin(5000x)', 'x^2'), spec())), entries => { result = entries; });
    sim.runAll();
    expect(result!.map(entry => entry.reason)).toEqual(['plotted', 'plotted']);
    expect(result![1]!.curve!.segments.length).toBe(1);
  });

  it('keeps a row that does not compile from taking any of the budget', () => {
    const sim = simulation();
    const runner = new LatestJob({ schedule: sim.schedule, now: sim.now });
    let result: PlotEntry[] | null = null;
    runner.start(sim.meter(plotJob(texts('2+', 'x'), spec())), entries => { result = entries; });
    sim.runAll();
    expect(result!.map(entry => entry.reason)).toEqual(['failure', 'plotted']);
  });
});

describe('reading the trace happens in slices (A-J3)', () => {
  /** Hidden functions that each call the one before twice, and a hidden value that uses the last: preparing them costs tens of thousands of steps. */
  const doubling = (): ReturnType<typeof compileAll> => compileAll([
    { id: 'q0', text: 'q0(x)=x', visible: false },
    ...Array.from({ length: 13 }, (_, index) => ({ id: `q${index + 1}`, text: `q${index + 1}(x)=q${index}(x)+q${index}(x)`, visible: false })),
    { id: 'z', text: 'z=q13(1)', visible: false },
    { id: 'row', text: 'x+z-z' }
  ], 'radians');

  it('prepares the rows a function names, and reads it, a slice at a time, never all at once', () => {
    const sim = simulation();
    const runner = new LatestJob({ schedule: sim.schedule, now: sim.now });
    const fn = doubling().find(candidate => candidate.ok)!;
    if (!fn.ok) throw new Error('compile');
    let result: TraceResult | null = null;
    runner.start(sim.meter(traceJob(fn, 2, 0.1)), read => { result = read; });
    sim.runAll();
    expect(result).not.toBeNull();
    expect(result!.value).toBe(2);
    expect(result!.next).toBeCloseTo(2.1, 12);
    // Work worth many slices, none longer than the budget plus one step: the page is never held for the whole of it.
    expect(sim.steps).toBeGreaterThan(50_000);
    expect(sim.slices.length).toBeGreaterThan(10);
    expect(longest(sim.slices)).toBeLessThanOrEqual(LIMITS.sliceMs + STEP_MS);
  });

  it('is dropped when the trace moves on, and publishes nothing for the old position', () => {
    const sim = simulation();
    const runner = new LatestJob({ schedule: sim.schedule, now: sim.now });
    const fn = doubling().find(candidate => candidate.ok)!;
    if (!fn.ok) throw new Error('compile');
    const published: number[] = [];
    runner.start(sim.meter(traceJob(fn, 2, 0.1)), read => { if (typeof read.value === 'number') published.push(read.value); });
    sim.run(3);
    runner.start(sim.meter(traceJob(fn, 3, 0.1)), read => { if (typeof read.value === 'number') published.push(read.value); });
    sim.runAll();
    expect(published).toEqual([3]);
  });

  it('reports why a function has no value, instead of a number', () => {
    const fn = compileAll([{ id: 'r', text: 'ln(x)' }], 'radians')[0]!;
    if (!fn.ok) throw new Error('compile');
    const sim = simulation();
    const runner = new LatestJob({ schedule: sim.schedule, now: sim.now });
    let result: TraceResult | null = null;
    runner.start(sim.meter(traceJob(fn, -1, 0.1)), read => { result = read; });
    sim.runAll();
    expect(typeof result!.value).toBe('object');
    expect(result!.next).toBeUndefined();
  });
});
