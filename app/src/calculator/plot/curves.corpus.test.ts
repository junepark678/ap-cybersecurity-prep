import { describe, expect, it } from 'vitest';
import corpus from './curves-corpus.json';
import { LIMITS } from '../limits';
import { parseRow } from '../parser';
import { finish } from '../scheduler';
import type { Angle } from '../types';
import { compileAll, type CompiledFunction, type PlottableFunction } from './compile';
import { plotJob, type PlotEntry } from './jobs';
import type { Viewport } from './viewport';

/**
 * The implementation against curves-corpus.json (#363): the ends of pieces, the values of piecewise functions, the points of
 * parametric and polar paths in both angle units, the sums, the terms of sequences and the refusals, all derived by hand and
 * checked on their own by tests/test_graph_curves_corpus.py. Nothing here reads the expectations from the implementation.
 */

interface Mark { readonly x: string; readonly y: string; readonly closed: boolean }
interface Record363 {
  readonly kind: string; readonly name: string; readonly rows?: string[]; readonly angle?: Angle; readonly tolerance?: string;
  readonly marks?: Mark[]; readonly values?: { x: string; y: string | null }[]; readonly segments?: number; readonly jumps?: string[];
  readonly range?: { from: string; to: string; fromClosed: boolean; toClosed: boolean };
  readonly samples?: { parameter: string; x: string; y: string; r?: string }[];
  readonly ends?: Mark[]; readonly on?: { circle?: string; line?: { m: string; b: string }; cardioid?: boolean }; readonly gaps?: string[];
  readonly sums?: { row?: string; rows?: string[]; value: string }[];
  readonly sequences?: { row: string; terms: [string, string][]; undefined: string[] }[];
  readonly rejects?: { row: string; where: 'graph' | 'calculator'; reason?: string; code?: string; terms?: number; limit?: string }[];
}

const defaults = corpus.defaults as { columns: number; height: number; view: Viewport; tolerance: string };
const records = corpus.records as unknown as Record363[];
const spec = { view: defaults.view, columns: defaults.columns, height: defaults.height };

const input = (rows: readonly string[]) => rows.map((text, index) => ({ id: `row-${index + 1}`, text }));
function draw(rows: readonly string[], angle: Angle = 'radians'): { compiled: CompiledFunction[]; entry: PlotEntry } {
  const compiled = compileAll(input(rows), angle);
  const entries = finish(plotJob(compiled, spec));
  return { compiled, entry: entries[entries.length - 1]! };
}
const near = (actual: number, expected: string, tolerance = defaults.tolerance): void => {
  const want = Number(expected);
  expect(Math.abs(actual - want), `${actual} vs ${expected}`).toBeLessThanOrEqual(Number(tolerance) * Math.max(1, Math.abs(want)));
};

describe('piecewise functions', () => {
  for (const record of records.filter(item => item.kind === 'piecewise')) {
    it(record.name, () => {
      const { compiled, entry } = draw(record.rows!);
      const fn = compiled[compiled.length - 1] as PlottableFunction;
      expect(fn.ok, JSON.stringify(entry.failure)).toBe(true);
      // Ends, open or closed as written.
      const order = (a: { x: number; y: number; closed: boolean }, b: { x: number; y: number; closed: boolean }): number => a.x - b.x || a.y - b.y || Number(a.closed) - Number(b.closed);
      const got = (entry.marks?.marks ?? []).map(mark => ({ x: mark.x, y: mark.y, closed: mark.closed })).sort(order);
      const want = record.marks!.map(mark => ({ x: Number(mark.x), y: Number(mark.y), closed: mark.closed })).sort(order);
      expect(got).toHaveLength(want.length);
      for (const [index, mark] of want.entries()) {
        expect(got[index]!.closed).toBe(mark.closed);
        expect(got[index]!.x).toBeCloseTo(mark.x, 9);
        expect(got[index]!.y).toBeCloseTo(mark.y, 9);
      }
      expect(entry.marks?.unmarked).toEqual([]);
      // Values, and no value where no piece applies.
      for (const { x, y } of record.values!) {
        const value = fn.valueAt(Number(x));
        if (y === null) expect(typeof value, `x = ${x}`).not.toBe('number');
        else near(value as number, y);
      }
      // Drawn pieces, and none joined across a jump.
      expect(entry.curve!.segments).toHaveLength(record.segments!);
      for (const jump of record.jumps!.map(Number)) {
        for (const segment of entry.curve!.segments) {
          const xs = segment.filter((_, at) => at % 2 === 0);
          expect(xs.some(x => x < jump - 1e-12) && xs.some(x => x > jump + 1e-12), `a piece spans the jump at ${jump}`).toBe(false);
        }
      }
    });
  }
});

/** Whether a point is on the curve an `on` invariant names. */
function onCurve(on: NonNullable<Record363['on']>, x: number, y: number): boolean {
  if (on.circle) return Math.abs(Math.hypot(x, y) - Number(on.circle)) < 1e-9;
  if (on.line) return Math.abs(y - (Number(on.line.m) * x + Number(on.line.b))) < 1e-9 * Math.max(1, Math.abs(y));
  const sum = x * x + y * y;
  return Math.abs((sum - x) ** 2 - sum) < 1e-9 * Math.max(1, sum * sum);
}

describe('parametric and polar paths', () => {
  for (const record of records.filter(item => item.kind === 'parametric' || item.kind === 'polar')) {
    it(`${record.kind}: ${record.name}`, () => {
      const angle = record.angle ?? 'radians';
      const { compiled, entry } = draw(record.rows!, angle);
      const path = (compiled[compiled.length - 1] as { path: { evaluate: (p: number, b: { remaining: number }) => Generator<void, { x: number; y: number; r?: number } | { code: string }> } }).path;
      expect(entry.path, JSON.stringify(entry.failure)).toBeTruthy();
      const shape = entry.path!;
      expect(shape.range).toMatchObject({ fromClosed: record.range!.fromClosed, toClosed: record.range!.toClosed });
      near(shape.range.from, record.range!.from);
      near(shape.range.to, record.range!.to);
      for (const sample of record.samples!) {
        const point = finish(path.evaluate(Number(sample.parameter), { remaining: LIMITS.maxSteps }));
        expect('code' in point, `${record.name} at ${sample.parameter}`).toBe(false);
        const { x, y, r } = point as { x: number; y: number; r?: number };
        near(x, sample.x);
        near(y, sample.y);
        if (sample.r !== undefined) near(r!, sample.r);
      }
      expect(shape.segments).toHaveLength(record.segments!);
      if (record.on) {
        for (const segment of shape.segments) {
          for (let at = 0; at < segment.length; at += 2) {
            // Inside the view only: far from it a pole's samples are astronomical and the invariant loses digits.
            const [x, y] = [segment[at]!, segment[at + 1]!];
            expect(onCurve(record.on, x, y), `(${x}, ${y})`).toBe(true);
          }
        }
      }
      if (record.ends) {
        expect(shape.ends).toHaveLength(record.ends.length);
        for (const [index, end] of record.ends.entries()) {
          near(shape.ends[index]!.x, end.x);
          near(shape.ends[index]!.y, end.y);
          expect(shape.ends[index]!.closed).toBe(end.closed);
        }
      }
      expect(shape.gaps).toHaveLength(record.gaps!.length);
      for (const [index, gap] of record.gaps!.entries()) expect(Math.abs(shape.gaps[index]! - Number(gap))).toBeLessThan(1e-3);
      expect(shape.coarse).toBe(false);
      expect(shape.samples).toBeLessThanOrEqual(6000);
    });
  }
});

/** The value of the last row of `rows` as an expression, or the code of its failure. */
function valueOrCode(rows: readonly string[]): number | string {
  const last = (() => { const all = compileAll(input(rows), "radians"); return all[all.length - 1]!; })();
  if (!last.ok) return last.failure?.code ?? 'none';
  const value = last.valueAt(0);
  return typeof value === 'number' ? value : value.code;
}

describe('sums', () => {
  for (const record of records.filter(item => item.kind === 'sum')) {
    for (const sum of record.sums!) {
      it(sum.row ?? sum.rows!.join(' | '), () => {
        const value = valueOrCode(sum.rows ?? [sum.row!]);
        expect(typeof value).toBe('number');
        near(value as number, sum.value, '1e-12');
      });
    }
  }
});

describe('sequences', () => {
  for (const record of records.filter(item => item.kind === 'sequence')) {
    for (const sequence of record.sequences!) {
      it(sequence.row, () => {
        const { entry } = draw([sequence.row], record.angle);
        expect(entry.sequence, JSON.stringify(entry.failure)).toBeTruthy();
        expect(entry.sequence!.terms).toHaveLength(sequence.terms.length);
        for (const [index, [n, y]] of sequence.terms.entries()) {
          expect(entry.sequence!.terms[index]!.n).toBe(Number(n));
          near(entry.sequence!.terms[index]!.y, y);
        }
        expect(entry.sequence!.undefinedAt).toEqual(sequence.undefined.map(Number));
      });
    }
  }
});

describe('rows that are refused', () => {
  for (const record of records.filter(item => item.kind === 'rejects')) {
    for (const reject of record.rejects!) {
      it(`${reject.row} (${reject.where})`, () => {
        if (reject.where === 'calculator') {
          const parsed = parseRow(reject.row);
          const code = parsed.ok ? valueOrCode([reject.row]) : parsed.failure.code;
          expect(code).toBe(reject.code);
        } else {
          const { entry } = draw([reject.row]);
          expect(entry.reason).toBe(reject.reason);
          expect(entry.curve ?? entry.path ?? entry.sequence ?? entry.relation).toBeNull();
          if (reject.code) expect(entry.failure?.code).toBe(reject.code);
          expect(entry.failure?.message).toBeTruthy();
        }
        if (reject.limit) {
          expect(reject.terms!).toBe(LIMITS[reject.limit as 'maxSumTerms' | 'maxSequenceTerms'] + 1);
        }
      });
    }
  }
});
