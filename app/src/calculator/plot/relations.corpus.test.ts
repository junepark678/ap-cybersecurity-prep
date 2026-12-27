import { describe, expect, it } from 'vitest';
import corpus from './relations-corpus.json';
import { finish } from '../scheduler';
import { compileAll, type CompiledRelation, type PlottableFunction } from './compile';
import { overlapJob, plotJob, type PlotEntry } from './jobs';
import { pointsJob, type GraphPoint } from './points';
import { insideDrawn } from './relation';
import type { Viewport } from './viewport';

/**
 * The implementation against relations-corpus.json (#376): points, regions and overlaps derived by hand, checked on their own
 * by tests/test_graph_relations_corpus.py. Every listed point is found and nothing else; each lies within its claimed
 * half-widths of the exact point and prints only digits that are right; every note is there; every sample point is inside
 * exactly the drawn regions the fixture says; the overlap is found or not as it says, and a witness shown satisfies every row
 * when evaluated here, apart from the calculator; every drawn boundary lies within a pixel of the true curve; and a row the
 * graph does not draw is reported as unsupported, never drawn.
 */

interface ExpectedPoint { readonly kinds: string[]; readonly ids: number[]; readonly x: string; readonly y: string; readonly touch?: boolean }
interface Sample { readonly x: string; readonly y: string; readonly in: number[]; readonly out: number[] }
interface CorpusRecord {
  readonly name: string; readonly rows: string[]; readonly view?: Viewport; readonly columns?: number; readonly height?: number;
  readonly points: ExpectedPoint[]; readonly notes: { kind: string; ids: number[] }[]; readonly inside: Sample[];
  readonly overlap?: { readonly found: boolean; readonly witness?: boolean }; readonly unsupported?: number[];
}

/**
 * A row's value at (x, y), written here apart from the calculator: numbers, x, y, sqrt, + - * / ^, parentheses, and a number,
 * x, y or ')' before a name or '(' multiplying (2x, 2(x+1)). NaN where it has no real value.
 */
export function valueAt(source: string, x: number, y: number): number {
  const tokens = source.replace(/\s+/g, '').match(/\d+(?:\.\d+)?|[a-z]+|[-+*/^()]/g) ?? [];
  let at = 0;
  const peek = (): string | undefined => tokens[at];
  const take = (): string => tokens[at++]!;
  const startsAtom = (token: string | undefined): boolean => token !== undefined && (token === '(' || /^[a-z\d]/.test(token));
  const sum = (): number => {
    let value = product();
    while (peek() === '+' || peek() === '-') value = take() === '+' ? value + product() : value - product();
    return value;
  };
  const product = (): number => {
    let value = unary();
    for (;;) {
      if (peek() === '*' || peek() === '/') value = take() === '*' ? value * unary() : value / unary();
      else if (startsAtom(peek())) value *= power();
      else return value;
    }
  };
  const unary = (): number => (peek() === '-' ? (take(), -unary()) : power());
  const power = (): number => {
    const base = atom();
    return peek() === '^' ? (take(), base ** unary()) : base;
  };
  const atom = (): number => {
    const token = take();
    if (token === '(') { const value = sum(); take(); return value; }
    if (token === 'x') return x;
    if (token === 'y') return y;
    if (token === 'sqrt') { take(); const value = sum(); take(); return value < 0 ? Number.NaN : Math.sqrt(value); }
    if (/^\d/.test(token)) return Number(token);
    throw new Error(`${source}: unexpected ${token}`);
  };
  const value = sum();
  if (at !== tokens.length) throw new Error(`${source}: trailing ${tokens.slice(at).join('')}`);
  return value;
}

/** A row split at its comparison: the two sides and the operator. */
function sidesOf(row: string): { left: string; op: string; right: string } {
  const match = /^(.*?)(<=|>=|<|>|=)(.*)$/.exec(row);
  if (!match) throw new Error(`${row}: no comparison`);
  return { left: match[1]!, op: match[2]!, right: match[3]! };
}

/** Whether the row holds at (x, y), evaluated here: false where a side has no value. */
function holdsAt(row: string, x: number, y: number): boolean {
  const { left, op, right } = sidesOf(row);
  const a = valueAt(left, x, y), b = valueAt(right, x, y);
  if (Number.isNaN(a) || Number.isNaN(b)) return false;
  switch (op) {
    case '<': return a < b;
    case '<=': return a <= b;
    case '>': return a > b;
    case '>=': return a >= b;
    default: return a === b;
  }
}

const records = (corpus as unknown as { records: CorpusRecord[] }).records;
const { defaults } = corpus as unknown as { defaults: { columns: number; height: number; view: Viewport } };

function run(record: CorpusRecord) {
  const view = record.view ?? defaults.view;
  const spec = { view, columns: record.columns ?? defaults.columns, height: record.height ?? defaults.height };
  const compiled = compileAll(record.rows.map((text, index) => ({ id: `r${index}`, text })), 'radians');
  const entries = finish(plotJob(compiled, spec));
  const functions = compiled.filter((fn): fn is PlottableFunction => fn.ok);
  const relations = compiled.flatMap(fn => (!fn.ok && fn.relation ? [fn.relation] : [] as CompiledRelation[]));
  const all = finish(pointsJob(functions, entries, spec, relations));
  // The corpus is of the kinds of #376: the y-intercepts and the top, bottom, left and right of a closed border (#720) have
  // their own tests (points.meet.test.ts).
  const points = {
    ...all, points: all.points.filter(point => !point.kinds.some(kind => kind === 'intercept' || kind === 'left' || kind === 'right'
      || ((kind === 'maximum' || kind === 'minimum') && relations.some(relation => relation.id === point.ids[0]))))
  };
  const overlap = finish(overlapJob(compiled, entries, spec));
  return { spec, compiled, entries, points, overlap };
}

const label = (kinds: readonly string[], ids: readonly (string | number)[]): string => `${kinds.join('+')} of ${ids.join('&')}`;
const byPlace = <T>(x: (point: T) => number, y: (point: T) => number, name: (point: T) => string) => (a: T, b: T): number =>
  Math.round(x(a) * 1e6) - Math.round(x(b) * 1e6) || Math.round(y(a) * 1e6) - Math.round(y(b) * 1e6) || name(a).localeCompare(name(b));

/** The unit of the last printed digit, as honestText chooses it: at or above the half-width, at most 12 significant digits. */
function lastPlace(value: number, error: number): number {
  const floor = Math.abs(value) > 0 ? 2 ** (Math.floor(Math.log2(Math.abs(value))) - 52) : Number.MIN_VALUE;
  const place = 10 ** Math.ceil(Math.log10(Math.max(error, floor)));
  return value === 0 ? place : Math.max(place, 10 ** (Math.floor(Math.log10(Math.abs(value))) - 11));
}

/** A closed form of the corpus: a row's grammar with no x or y. */
const closed = (form: string): number => valueAt(form, Number.NaN, Number.NaN);

/** How far (x, y) is from the curve left = right of `row`, to first order: |F| over the size of its gradient, here. */
function distanceToCurve(row: string, x: number, y: number): number {
  const { left, right } = sidesOf(row);
  const F = (px: number, py: number): number => valueAt(left, px, py) - valueAt(right, px, py);
  const h = 1e-6;
  // Central differences, or one-sided at the edge of a domain (sqrt(x) at 0), where one side has no value.
  const slope = (ahead: number, here: number, behind: number): number =>
    !Number.isNaN(ahead) && !Number.isNaN(behind) ? (ahead - behind) / (2 * h) : !Number.isNaN(ahead) ? (ahead - here) / h : (here - behind) / h;
  const here = F(x, y);
  const gx = slope(F(x + h, y), here, F(x - h, y)), gy = slope(F(x, y + h), here, F(x, y - h));
  return Math.abs(here) / Math.hypot(gx, gy);
}

describe('relations against the hand-derived corpus (relations-corpus.json)', () => {
  for (const record of records) {
    it(record.name, () => {
      const { spec, entries, points, overlap } = run(record);
      const id = (index: number): string => `r${index}`;

      // Exactly the listed points, by kind and rows, in order along x then y.
      const expected = record.points.map(point => ({ ...point, xValue: closed(point.x), yValue: closed(point.y), ids: point.ids.map(id) }))
        .sort(byPlace(p => p.xValue, p => p.yValue, p => label(p.kinds, p.ids)));
      const found = [...points.points].sort(byPlace((p: GraphPoint) => p.x, p => p.y, p => label(p.kinds, p.ids)));
      expect(found.map(p => label(p.kinds, p.ids)), record.name).toEqual(expected.map(p => label(p.kinds, p.ids)));
      expected.forEach((want, index) => {
        const got = found[index]!;
        const what = `${record.name}: ${label(want.kinds, want.ids)} at (${want.x}, ${want.y})`;
        const typed = (value: number): number => 1e-12 * Math.max(1, Math.abs(value));
        expect(Math.abs(got.x - want.xValue), `${what}: x within its half-width`).toBeLessThanOrEqual(got.xError + typed(want.xValue));
        expect(Math.abs(got.y - want.yValue), `${what}: y within its half-width`).toBeLessThanOrEqual(got.yError + typed(want.yValue));
        // Useful: a crossing to the ninth digit at least, a touch or the x of an extremum to a millionth.
        const extremum = want.kinds.some(kind => kind === 'maximum' || kind === 'minimum');
        const most = (value: number, loose: boolean): number => (loose ? 1e-6 : 1e-9) * Math.max(1, Math.abs(value));
        expect(got.xError, `${what}: x half-width`).toBeLessThanOrEqual(most(want.xValue, want.touch === true || extremum));
        expect(got.yError, `${what}: y half-width`).toBeLessThanOrEqual(most(want.yValue, want.touch === true));
        expect(Math.abs(Number(got.xText) - want.xValue), `${what}: printed x ${got.xText}`).toBeLessThanOrEqual(1.5 * lastPlace(got.x, got.xError));
        expect(Math.abs(Number(got.yText) - want.yValue), `${what}: printed y ${got.yText}`).toBeLessThanOrEqual(1.5 * lastPlace(got.y, got.yError));
        expect(got.touch, `${what}: touching`).toBe(want.touch ?? false);
      });

      expect(points.notes.map(note => ({ kind: note.kind, ids: 'ids' in note ? note.ids : [] })), `${record.name}: notes`)
        .toEqual(record.notes.map(note => ({ kind: note.kind, ids: note.ids.map(id) })));

      // Rows the graph does not draw are said to be unsupported, with nothing drawn.
      for (const index of record.unsupported ?? []) {
        const entry = entries.find(candidate => candidate.id === id(index))!;
        expect(entry.reason, `${record.name}: row ${index}`).toBe('unsupported');
        expect(entry.curve ?? entry.relation, `${record.name}: row ${index} drawn`).toBeNull();
        expect(entry.failure?.message, `${record.name}: row ${index} reason`).toMatch(/not graphed|nothing to graph/);
      }

      // Each sample is inside exactly the drawn regions the fixture says, and the fixture agrees with the rows.
      const shapeOf = (index: number): PlotEntry['relation'] => entries.find(candidate => candidate.id === id(index))!.relation;
      for (const sample of record.inside) {
        const x = closed(sample.x), y = closed(sample.y);
        for (const index of sample.in) {
          expect(holdsAt(record.rows[index]!, x, y), `${record.name}: fixture, (${sample.x}, ${sample.y}) in row ${index}`).toBe(true);
          expect(insideDrawn(shapeOf(index)!, x, y), `${record.name}: (${sample.x}, ${sample.y}) drawn in row ${index}`).toBe(true);
        }
        for (const index of sample.out) {
          expect(holdsAt(record.rows[index]!, x, y), `${record.name}: fixture, (${sample.x}, ${sample.y}) out of row ${index}`).toBe(false);
          const shape = shapeOf(index);
          if (shape) expect(insideDrawn(shape, x, y), `${record.name}: (${sample.x}, ${sample.y}) drawn out of row ${index}`).toBe(false);
        }
      }

      // The overlap of the shaded regions, and a witness that holds for every row, evaluated here.
      if (record.overlap) {
        expect(overlap, `${record.name}: overlap`).not.toBeNull();
        expect(overlap!.found, `${record.name}: overlap found`).toBe(record.overlap.found);
        if (record.overlap.witness) {
          const witness = overlap!.witness!;
          expect(witness, `${record.name}: witness`).not.toBeNull();
          expect([Number(witness.xText), Number(witness.yText)]).toEqual([witness.x, witness.y]);
          record.rows.forEach((row, index) => {
            const shaded = entries.find(candidate => candidate.id === id(index))!.relation?.region;
            if (shaded) expect(holdsAt(row, witness.x, witness.y), `${record.name}: witness (${witness.xText}, ${witness.yText}) in row ${index}`).toBe(true);
          });
        } else {
          expect(overlap!.witness, `${record.name}: no witness`).toBeNull();
        }
      }

      // Every drawn boundary of a relation lies on its curve, to within a pixel.
      const pixel = Math.max((spec.view.xMax - spec.view.xMin) / spec.columns, (spec.view.yMax - spec.view.yMin) / spec.height);
      record.rows.forEach((row, index) => {
        const entry = entries.find(candidate => candidate.id === id(index))!;
        if (!entry.relation || (record.unsupported ?? []).includes(index)) return;
        let worst = 0;
        for (const piece of entry.relation.boundary) {
          for (let at = 0; at < piece.length; at += 2) {
            const x = piece[at]!, y = piece[at + 1]!;
            if (x < spec.view.xMin || x > spec.view.xMax || y < spec.view.yMin || y > spec.view.yMax) continue;
            worst = Math.max(worst, distanceToCurve(row, x, y));
          }
        }
        expect(worst, `${record.name}: row ${index} boundary off its curve`).toBeLessThanOrEqual(pixel);
        expect(entry.relation.boundary.length, `${record.name}: row ${index} has a boundary`).toBeGreaterThan(0);
      });
    });
  }
});
