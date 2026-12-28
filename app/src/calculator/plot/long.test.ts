import { describe, expect, it } from 'vitest';
import { finish } from '../scheduler';
import { compileAll, type CompiledFunction } from './compile';
import { plotJob, type PlotEntry } from './jobs';
import type { Curve } from './sampler';
import type { Viewport } from './viewport';

/** Accumulation functions and derivatives are drawn whole (M3 and M8 of #720). */
const VIEW: Viewport = { xMin: -10, xMax: 10, yMin: -10, yMax: 10 };
const spec = (view: Viewport = VIEW, columns = 400) => ({ view, columns, height: 400 });
const back = <T>(list: readonly T[] | undefined, by = 1): T | undefined => list?.[list.length - by];
let round = 0;
const texts = (...rows: string[]): CompiledFunction[] => { round += 1; return compileAll(rows.map((text, index) => ({ id: `long${round}-${index}`, text })), 'radians'); };
const curveOf = (entry: PlotEntry | undefined): Curve => { expect(entry?.failure ?? null).toBeNull(); return entry!.curve!; };
const last = (rows: readonly string[], view = VIEW): Curve => curveOf(back(finish(plotJob(texts(...rows), spec(view)))));
/** The value of a curve at `x`, along its chords. */
function heightAt(curve: Curve, x: number): number {
  for (const piece of curve.segments) {
    for (let at = 2; at < piece.length; at += 2) {
      const [xa, ya, xb, yb] = piece.slice(at - 2, at + 2) as [number, number, number, number];
      if (xa <= x && x <= xb) return xb === xa ? ya : ya + (yb - ya) * (x - xa) / (xb - xa);
    }
  }
  return NaN;
}

describe('a curve that takes long', () => {
  it.each<[string[], (x: number) => number]>([
    [['integral(t^2 - 3t, 0, x)'], x => x ** 3 / 3 - 1.5 * x ** 2], [['integral(sin(t), 0, x)'], x => 1 - Math.cos(x)], [['g(x) = integral(3t^2, -2, x)'], x => x ** 3 + 8],
    [['integral(t, x, x^2)'], x => (x ** 4 - x ** 2) / 2], [['integral(e^(-t), x, 3)'], x => Math.exp(-x) - Math.exp(-3)], [['derivative(x^3 - 3x, x)'], x => 3 * x ** 2 - 3],
    [['f(x) = x^3 - 3x', "f'(x)"], x => 3 * x ** 2 - 3], [['f(x) = x^3 - 3x', "f''(x)"], x => 6 * x], [['f(x) = integral(cos(t^2), 0, x)', "f'(x)"], x => Math.cos(x * x)],
    [['d(x) = derivative(sin(t), x, t)'], Math.cos], [['f(x) = integral(sin(t), 0, x^2)', "f'(x)"], x => 2 * x * Math.sin(x * x)], [['f(x) = integral(sin(t)/t, 1, x)', "f'(x)"], x => (x ? Math.sin(x) / x : 1)],
    [['f(x) = integral(e^(sin(t)), 0, x)', "f''(x)"], x => Math.cos(x) * Math.exp(Math.sin(x))]
  ])('%j is one piece from side to side', (rows, truth) => {
    const curve = last(rows);
    expect(curve.segments).toHaveLength(1);
    expect(curve.unresolved).toEqual([]);
    expect(curve.breaks).toEqual([]);
    expect(curve.segments[0]![0]).toBe(-10);
    expect(back(curve.segments[0], 2)!).toBe(10);
    for (const x of [-9.3, -4.1, -1, -0.2, 0, 0.7, 1, 2.45, 6.6, 9.9]) {
      if (Math.abs(truth(x)) < 30) expect(Math.abs(heightAt(curve, x) - truth(x))).toBeLessThan(0.02);
    }
  }, 30_000);

  it('has the zeros of a derivative as its roots', () => { expect(last(['derivative(x^3 - 3x, x)']).roots.map(x => +x.toFixed(6))).toEqual([-1, 1]); });

  it('ends where it is undefined, and only there', () => {
    const root = last(['integral(sqrt(1 + t^3), 0, x)']);
    expect(root.segments).toHaveLength(1);
    expect(root.segments[0]![0]).toBeCloseTo(-1, 3);
    expect(back(root.segments[0], 2)!).toBe(10);
    const log = last(['integral(1/t, 1, x)']);
    expect(log.segments).toHaveLength(1);
    expect(log.segments[0]![0]).toBeLessThan(1e-3);
    // The slope of an integral goes as far as the integral does.
    const slope = last(['f(x) = integral(ln(t), 1, x)', "f'(x)"]);
    expect(slope.segments).toHaveLength(1);
    expect(slope.segments[0]![1]).toBeLessThan(-10);
    const jump = last(['f(x) = integral({t < 1: 1, 2}, 0, x)', "f'(x)"]);
    expect([heightAt(jump, 0.9), heightAt(jump, 1.1)]).toEqual([1, 2]);
    expect(jump.segments).toHaveLength(2);
    // A corner has no slope: a gap in the derivative, and a level on each side.
    const step = last(['derivative(abs(x), x)']);
    expect(step.segments).toHaveLength(2);
    expect([heightAt(step, -4), heightAt(step, 4)].map(y => +y.toFixed(6))).toEqual([-1, 1]);
  }, 30_000);

  it('keeps the part that was drawn when the steps run out, and marks no gap in it', () => {
    const [entry] = finish(plotJob(texts('sum(sum(sin(n k x), n, 1, 400), k, 1, 400)'), spec()));
    expect(entry).toMatchObject({ failure: null, curve: { growing: true, cut: true, breaks: [] } });
    expect(entry!.curve!.segments.length).toBeGreaterThan(0);
  }, 60_000);

  it('grows to its end, comes after the short ones, and takes its place among them', () => {
    const rows = texts('integral(sin(cos(t)), 0, x)', 'x^2', "f(x) = integral(e^(sin(t)), 0, x)", 'integral(e^(sin(x t)), 0, 3, t)');
    const heard: { id: string; growing: boolean; end: number }[] = [];
    const entries = finish(plotJob(rows, spec(), entry => {
      heard.push({ id: entry.id.split('-')[1]!, growing: entry.curve?.growing ?? false, end: back(back(entry.curve?.segments), 2) ?? NaN });
    }));
    expect(heard[0]).toMatchObject({ id: '1', growing: false });
    expect(entries.map(entry => entry.id)).toEqual(rows.map(row => row.id));
    expect(entries.every(entry => !entry.curve!.growing)).toBe(true);
    const slow = heard.filter(({ id }) => id === '3');
    expect(slow.length).toBeGreaterThan(2);
    expect(slow.map(({ growing }) => growing)).toEqual([...slow.slice(1).map(() => true), false]);
    // It only ever grows.
    for (let at = 1; at < slow.length; at += 1) expect(slow[at]!.end).toBeGreaterThanOrEqual(slow[at - 1]!.end);
  }, 30_000);

  it('is not drawn again for another row, and shows no part of itself in place of an older curve', () => {
    const rows = [{ id: 'slow', text: 'f(x) = integral(e^(sin(t)), 0, x)' }, { id: 'slope', text: "f'(x)" }];
    const draw = (more: string, view = VIEW, moving = false) => {
      const compiled = compileAll([...rows, { id: 'other', text: more }], 'radians');
      let steps = 0;
      const heard: PlotEntry[] = [];
      const job = plotJob(compiled, spec(view), entry => { if (entry.id === 'slope') heard.push(entry); }, moving);
      let next = job.next();
      for (; !next.done; next = job.next()) steps += 1;
      return { steps, heard, entries: next.value };
    };
    const first = draw('x');
    const again = draw('x^2');
    expect(again.steps).toBeLessThan(first.steps / 20);
    expect(again.entries[1]!.curve!.segments).toEqual(first.entries[1]!.curve!.segments);
    const shifted = { ...VIEW, xMin: -9, xMax: 11 };
    // While the view moves only the first look is taken, all the way across.
    const moving = draw('x^2', shifted, true);
    expect(moving.steps).toBeLessThan(first.steps / 3);
    expect(moving.heard).toHaveLength(1);
    const after = draw('x^2', shifted);
    expect(after.heard.map(entry => back(back(entry.curve!.segments), 2))).toEqual([11, 11]);
    expect(after.entries[1]!.curve!.growing).toBeFalsy();
  }, 60_000);
});

it('draws a logarithm down to the edge on both sides of its pole (C11 of #720)', () => {
  for (const columns of [399, 400, 701]) {
    const curve = curveOf(finish(plotJob(texts('ln(abs(x))'), spec(VIEW, columns)))[0]);
    const [left, right] = curve.segments;
    expect(curve.segments).toHaveLength(2);
    expect([back(left)! < -10, right![1]! < -10]).toEqual([true, true]);
  }
});
