import { writeFileSync } from 'node:fs';
import { describe, expect, it } from 'vitest';
import corpus from './points-corpus.json';
import { compileAll, type PlottableFunction } from './compile';
import { plotJob } from './jobs';
import { pointsJob, type GraphPoint, type PointKind, type PointsResult } from './points';
import type { Viewport } from './viewport';

/**
 * The implementation against points-corpus.json (#349): closed forms written by hand, checked on their own by
 * tests/test_graph_points_corpus.py. Every listed point is found, nothing else is; each claim holds (the exact value lies
 * within the half-width the check reports, and the printed digits are right to their last place); the half-widths are
 * as small as the fixture asks; and every note is there. Set APCY_POINTS_DUMP to a file to write what was found, to
 * compare runs (a clean offline checkout against this one).
 */

interface ExpectedPoint {
  readonly kinds: PointKind[]; readonly ids: string[]; readonly x: string; readonly y: string;
  readonly touch?: boolean; readonly text?: string; readonly maxXError?: number; readonly maxYError?: number;
}
interface CorpusRecord {
  readonly name: string; readonly rows: string[]; readonly view?: Viewport; readonly columns?: number; readonly height?: number;
  readonly points: ExpectedPoint[]; readonly notes: ExpectedNote[]; readonly malformed?: string[];
}
/** A note by kind and rows; a stretch with its ends, and a gap with its place, as closed forms and as printed. */
interface ExpectedNote {
  readonly kind: string; readonly ids: string[]; readonly code?: string;
  readonly from?: string; readonly to?: string; readonly y?: string; readonly fromText?: string; readonly toText?: string;
  readonly at?: string; readonly atText?: string;
}

/** A closed form's value: numbers, pi, sqrt, ln, + - * / ^ and parentheses. Written here, apart from the calculator. */
export function closedForm(source: string): number {
  const tokens = source.replace(/\s+/g, '').match(/\d+(?:\.\d+)?(?:e[+-]?\d+)?|[a-z]+|[-+*/^()]/g) ?? [];
  let at = 0;
  const peek = (): string | undefined => tokens[at];
  const take = (expected?: string): string => {
    const token = tokens[at++];
    if (token === undefined || (expected !== undefined && token !== expected)) throw new Error(`closed form ${source}: expected ${expected ?? 'more'}`);
    return token;
  };
  const sum = (): number => {
    let value = product();
    while (peek() === '+' || peek() === '-') value = take() === '+' ? value + product() : value - product();
    return value;
  };
  const product = (): number => {
    let value = unary();
    while (peek() === '*' || peek() === '/') value = take() === '*' ? value * unary() : value / unary();
    return value;
  };
  const unary = (): number => (peek() === '-' ? (take(), -unary()) : power());
  const power = (): number => {
    const base = atom();
    return peek() === '^' ? (take(), base ** unary()) : base;
  };
  const atom = (): number => {
    const token = take();
    if (token === '(') { const value = sum(); take(')'); return value; }
    if (token === 'pi') return Math.PI;
    if (token === 'sqrt' || token === 'ln') {
      take('(');
      const value = sum();
      take(')');
      return token === 'sqrt' ? Math.sqrt(value) : Math.log(value);
    }
    if (/^\d/.test(token)) return Number(token);
    throw new Error(`closed form ${source}: unexpected ${token}`);
  };
  const value = sum();
  if (at !== tokens.length) throw new Error(`closed form ${source}: trailing ${tokens.slice(at).join('')}`);
  return value;
}

export function findPoints(rows: readonly string[], view: Viewport, columns: number, height: number): PointsResult {
  const compiled = compileAll(rows.map((text, index) => ({ id: `r${index + 1}`, text })), 'radians');
  const spec = { view, columns, height };
  const plot = plotJob(compiled, spec);
  let drawn = plot.next();
  while (!drawn.done) drawn = plot.next();
  const job = pointsJob(compiled.filter((fn): fn is PlottableFunction => fn.ok), drawn.value, spec);
  let found = job.next();
  while (!found.done) found = job.next();
  // The corpus is of the kinds of #349: where a curve crosses the y axis (#720) has its own tests (points.meet.test.ts).
  return { ...found.value, points: found.value.points.filter(point => !point.kinds.includes('intercept')) };
}

const KIND_ORDER: PointKind[] = ['root', 'intersection', 'maximum', 'minimum', 'endpoint'];
const label = (point: { kinds: readonly string[]; ids: readonly string[] }): string => `${point.kinds.join('+')} of ${point.ids.join('&')}`;
/** Along x (to a millionth, so a found point and its exact value sort alike), then by kind, then by rows. */
const order = <T extends { kinds: readonly string[]; ids: readonly string[] }>(x: (point: T) => number) => (a: T, b: T): number =>
  Math.round(x(a) * 1e6) - Math.round(x(b) * 1e6) || KIND_ORDER.indexOf(a.kinds[0] as PointKind) - KIND_ORDER.indexOf(b.kinds[0] as PointKind) ||
  a.ids.join().localeCompare(b.ids.join());

/** The unit of the last printed digit, as honestText chooses it: at or above the half-width, at most 12 significant digits. */
function lastPlace(value: number, error: number): number {
  const floor = Math.abs(value) > 0 ? 2 ** (Math.floor(Math.log2(Math.abs(value))) - 52) : Number.MIN_VALUE;
  const place = 10 ** Math.ceil(Math.log10(Math.max(error, floor)));
  return value === 0 ? place : Math.max(place, 10 ** (Math.floor(Math.log10(Math.abs(value))) - 11));
}

const records = (corpus as unknown as { records: CorpusRecord[] }).records;
const { defaults } = corpus as unknown as { defaults: { columns: number; height: number; view: Viewport } };
const dump: Record<string, unknown> = {};

describe('point discovery against the hand-derived corpus (points-corpus.json)', () => {
  for (const record of records) {
    it(record.name, () => {
      const view = record.view ?? defaults.view;
      const result = findPoints(record.rows, view, record.columns ?? defaults.columns, record.height ?? defaults.height);
      dump[record.name] = { points: result.points.map(point => ({ kinds: point.kinds, ids: point.ids, x: point.xText, y: point.yText, touch: point.touch })), notes: result.notes };

      const bands = result.notes.filter(note => note.kind === 'rootBand');
      const expected = record.points.map(point => ({ ...point, xValue: closedForm(point.x), yValue: closedForm(point.y) }))
        .filter(point => {
          if (!point.kinds.includes('root')) return true;
          const index = bands.findIndex(band => band.ids.join() === point.ids.join() &&
            band.from <= point.xValue && band.to >= point.xValue);
          if (index < 0) return true;
          const band = bands.splice(index, 1)[0]!;
          expect(band.to - band.from, record.name).toBeLessThanOrEqual(
            2 * (point.maxXError ?? (point.touch ? 1e-6 : 1e-12) * Math.max(1, Math.abs(point.xValue))));
          return false;
        }).sort(order(point => point.xValue));
      expect(bands, `${record.name}: unmatched root bands`).toEqual([]);
      const found = [...result.points].sort(order((point: GraphPoint) => point.x));
      // Exactly the listed points: by kind and rows, in order along x.
      expect(found.map(label), record.name).toEqual(expected.map(label));

      expected.forEach((want, index) => {
        const got = found[index]!;
        const what = `${record.name}: ${label(want)} at x = ${want.x}`;
        const scale = (value: number): number => Math.max(1, Math.abs(value));
        const extremum = want.kinds.some(kind => kind === 'maximum' || kind === 'minimum') && !want.kinds.includes('root');
        const maxX = want.maxXError ?? (extremum || want.touch ? 1e-6 : 1e-12) * scale(want.xValue);
        const maxY = want.maxYError ?? 1e-12 * scale(want.yValue);
        // The claim holds: the exact point is within the half-widths the check reports. The check works on the function as
        // the calculator holds it, whose typed decimals (1.001) are already rounded to binary; that moves a point by less
        // than the twelfth significant digit, the most the panel prints, so it is allowed for apart.
        const typed = (value: number): number => 1e-12 * Math.abs(value);
        expect(Math.abs(got.x - want.xValue), `${what}: x within its claimed half-width`).toBeLessThanOrEqual(got.xError + typed(want.xValue));
        expect(Math.abs(got.y - want.yValue), `${what}: y within its claimed half-width`).toBeLessThanOrEqual(got.yError + typed(want.yValue));
        // The claim is useful: no wider than the fixture allows.
        expect(got.xError, `${what}: x half-width`).toBeLessThanOrEqual(maxX);
        expect(got.yError, `${what}: y half-width`).toBeLessThanOrEqual(maxY);
        // Every printed digit is right: the exact value is within a unit and a half of the last printed place.
        expect(Math.abs(Number(got.xText) - want.xValue), `${what}: printed x ${got.xText}`).toBeLessThanOrEqual(1.5 * lastPlace(got.x, got.xError));
        expect(Math.abs(Number(got.yText) - want.yValue), `${what}: printed y ${got.yText}`).toBeLessThanOrEqual(1.5 * lastPlace(got.y, got.yError));
        expect(got.touch, `${what}: touching`).toBe(want.touch ?? false);
        if (want.text) expect(`(${got.xText}, ${got.yText})`, what).toBe(want.text);
      });

      // Every note by kind and rows, and the ends of a stretch and the place of a gap as printed.
      const notesWithoutBands = result.notes.filter(note => note.kind !== 'rootBand');
      const notes = notesWithoutBands.map(note => ({
        kind: note.kind, ids: 'ids' in note ? note.ids : [],
        ...(note.kind === 'notDrawn' && note.failure ? { code: note.failure.code } : {}),
        ...(note.kind === 'zero' || note.kind === 'level' ? { fromText: note.fromText, toText: note.toText } : {}),
        ...(note.kind === 'gap' ? { atText: note.atText } : {})
      }));
      expect(notes, `${record.name}: notes`).toEqual(record.notes.map(({ from: _from, to: _to, y: _y, at: _at, ...printed }) => printed));
      // The ends and places found are the closed forms, to the twelfth digit at most.
      notesWithoutBands.forEach((note, index) => {
        const want = record.notes[index]!;
        const near = (got: number, form: string, what: string): void => {
          expect(Math.abs(got - closedForm(form)), `${record.name}: ${note.kind} ${what}`).toBeLessThanOrEqual(1e-12 * Math.max(1, Math.abs(closedForm(form))));
        };
        if ((note.kind === 'zero' || note.kind === 'level') && want.from && want.to) { near(note.from, want.from, 'from'); near(note.to, want.to, 'to'); }
        if (note.kind === 'level' && want.y) near(note.y, want.y, 'y');
        if (note.kind === 'gap' && want.at) near(note.at, want.at, 'at');
      });
      // A malformed row gives a diagnostic and no partial result: no point names it.
      for (const id of record.malformed ?? []) expect(result.points.some(point => point.ids.includes(id)), `${record.name}: ${id} listed`).toBe(false);
    });
  }

  it('writes what it found when asked, for comparing runs', () => {
    const file = process.env.APCY_POINTS_DUMP;
    if (file) writeFileSync(file, `${JSON.stringify(dump, null, 2)}\n`);
    expect(Object.keys(dump)).toHaveLength(records.length);
  });
});
