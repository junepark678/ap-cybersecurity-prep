import { describe, expect, it } from 'vitest';
import { compileAll } from '../plot/compile';
import { traceJob } from '../plot/jobs';
import type { PlottableFunction } from '../plot/compile';
import { Sampling, Turns, type Wanted } from './sampling';

/** Turns of the scheduler that the test runs itself, and a clock that never ends a slice early. */
function turns() {
  const queue: (() => void)[] = [];
  return {
    options: { schedule: (task: () => void) => { queue.push(task); }, now: () => 0 },
    run(count = Infinity): number { let ran = 0; while (queue.length && ran < count) { queue.shift()!(); ran += 1; } return ran; }
  };
}

const VIEW = { xMin: -10, xMax: 10, yMin: -10, yMax: 10 };
const rows = (...texts: string[]) => compileAll(texts.map((text, at) => ({ id: `r${at}`, text, visible: true })), 'radians');
const wanted = (texts: string[], view = VIEW, moving = false): Wanted => ({ rows: rows(...texts), signature: texts.join(';'), spec: { view, columns: 200, height: 200 }, moving });

describe('the sampling of the rows', () => {
  it('shows a row as soon as it is sampled and looks for points when all are in', () => {
    const time = turns();
    let changes = 0;
    const sampling = new Sampling(time.options, () => { changes += 1; });
    sampling.want(wanted(['x^2-3', 'sin(x)']));
    expect(sampling.busy).toBe(true);
    time.run();
    expect([...sampling.entries.keys()]).toEqual(['r0', 'r1']);
    expect(changes).toBeGreaterThanOrEqual(3);
    expect(sampling.busy).toBe(false);
    // The roots of x^2 - 3 are among the points.
    expect(sampling.found!.result.points.some(point => Math.abs(point.x - Math.sqrt(3)) < 1e-6 && Math.abs(point.y) < 1e-6)).toBe(true);
  });

  it('does nothing for what it has already', () => {
    const time = turns();
    let changes = 0;
    const sampling = new Sampling(time.options, () => { changes += 1; });
    sampling.want(wanted(['x']));
    time.run();
    const before = changes;
    sampling.want(wanted(['x']));
    expect(time.run()).toBe(0);
    expect(changes).toBe(before);
  });

  it('lets a job finish while the view moves, and then takes the newest view only', () => {
    const time = turns();
    const sampling = new Sampling(time.options, () => undefined);
    const first = { xMin: -9, xMax: 11, yMin: -10, yMax: 10 }, second = { xMin: -8, xMax: 12, yMin: -10, yMax: 10 }, third = { xMin: -7, xMax: 13, yMin: -10, yMax: 10 };
    sampling.want(wanted(['x^2-3', 'sin(x)'], first, true));
    time.run(1);
    sampling.want(wanted(['x^2-3', 'sin(x)'], second, true));
    sampling.want(wanted(['x^2-3', 'sin(x)'], third, true));
    time.run();
    // What is on screen was sampled for the last view; no points are looked for while it moves.
    const segments = sampling.entries.get('r1')!.curve!.segments;
    expect(Math.min(...segments.map(segment => segment[0]!))).toBeCloseTo(-7, 6);
    expect(sampling.found).toBeNull();
    expect(sampling.busy).toBe(false);
  });

  it('starts at once for the view that came to rest and for changed rows', () => {
    const time = turns();
    const sampling = new Sampling(time.options, () => undefined);
    sampling.want(wanted(['x^2-3', 'sin(x)'], VIEW, true));
    time.run(1);
    sampling.want(wanted(['x^2-3', 'cos(x)'], VIEW, true));
    time.run();
    expect(sampling.entries.get('r1')!.curve!.segments[0]![1]).toBeCloseTo(Math.cos(-10), 6);
    sampling.want(wanted(['x^2-3', 'cos(x)'], VIEW, false));
    time.run();
    expect(sampling.found).not.toBeNull();
  });

  it('takes a row that is gone off the picture at once and keeps the others until they come again', () => {
    const time = turns();
    const sampling = new Sampling(time.options, () => undefined);
    sampling.want(wanted(['x', 'x+1', 'x+2']));
    time.run();
    const kept = sampling.entries.get('r0');
    sampling.want(wanted(['x', 'x+5']));
    expect([...sampling.entries.keys()]).toEqual(['r0', 'r1']);
    expect(sampling.entries.get('r0')).toBe(kept);
    expect(sampling.found).toBeNull();
    sampling.stop();
    expect(sampling.busy).toBe(false);
    expect(time.run()).toBeLessThanOrEqual(2);
  });
});

describe('a row that takes long (#720)', () => {
  it('has a first look only while the view moves, and is whole with its points at rest', () => {
    const time = turns();
    const sampling = new Sampling(time.options, () => undefined);
    sampling.want(wanted(['integral(sin(t), 0, x)'], VIEW, true));
    time.run();
    expect(sampling.entries.get('r0')!.curve!.growing).toBe(true);
    expect(sampling.found).toBeNull();
    sampling.want(wanted(['integral(sin(t), 0, x)']));
    time.run();
    expect(sampling.entries.get('r0')!.curve!.growing).toBeFalsy();
    // 1 - cos(x) is highest at pi.
    expect(sampling.found!.result.points.some(point => point.kinds.includes('maximum') && Math.abs(point.x - Math.PI) < 1e-5 && point.yText === '2')).toBe(true);
  });
});

describe('the order of the search (#720)', () => {
  const texts = ['x', 'x+1', '2-x', 'x^2-3', '5-x^2', '3x-4'];
  const chosen = (id: string | null): Wanted => ({ ...wanted(texts), chosen: id });

  it('hands over the points of the chosen row before the search is at its end', () => {
    const time = turns();
    // A clock that goes on, so that the search takes many turns.
    let clock = 0;
    const sampling = new Sampling({ ...time.options, now: () => (clock += 1) }, () => undefined);
    sampling.want(chosen('r5'));
    while (!sampling.found && time.run(1));
    expect(sampling.found!.whole).toBe(false);
    expect(sampling.busy).toBe(true);
    expect(sampling.found!.result.points.length).toBeGreaterThan(0);
    expect(sampling.found!.result.points.every(point => point.ids.includes('r5'))).toBe(true);
    time.run();
    expect(sampling.found!.whole).toBe(true);
    expect(sampling.busy).toBe(false);
    // Every pair of the six has its point.
    expect(sampling.found!.result.points.some(point => point.ids.includes('r0') && point.ids.includes('r2') && Math.abs(point.x - 1) < 1e-9)).toBe(true);
  });

  it('does not search again for another chosen row when all was found', () => {
    const time = turns();
    const sampling = new Sampling(time.options, () => undefined);
    sampling.want(chosen('r5'));
    time.run();
    const found = sampling.found;
    sampling.want(chosen('r1'));
    expect(time.run()).toBe(0);
    expect(sampling.found).toBe(found);
  });
});

describe('one job at a time', () => {
  it('runs the newest of those asked for meanwhile and drops the ones between', () => {
    const time = turns();
    const one = new Turns(time.options);
    const fn = rows('x^2')[0] as PlottableFunction;
    const seen: number[] = [];
    for (const x of [1, 2, 3, 4]) one.run(() => traceJob(fn, x, 0.1), result => { seen.push(result.value as number); });
    time.run();
    expect(seen).toEqual([1, 16]);
    one.run(() => traceJob(fn, 5, 0.1), result => { seen.push(result.value as number); });
    one.cancel();
    time.run();
    expect(seen).toEqual([1, 16]);
  });
});
