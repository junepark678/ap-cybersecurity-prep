import { describe, expect, it, vi } from 'vitest';
import { fitRows } from '../fit/fit';
import type { DataRow, Model } from '../fit/state';
import type { Angle } from '../types';
import { compileAll, type PlotFunction, type PlottableFunction } from './compile';
import { fitCurve } from './fit-curve';
import { plotJob } from './jobs';
import { honestText, pointsJob, ulp, type PointsResult } from './points';
import type { Viewport } from './viewport';

/**
 * Point discovery (#349) beyond the hand-derived corpus (points.corpus.test.ts): the honest-digits rule, the paths that
 * must say something in words instead of listing a point, the step budget, and the job's shape. Expected values are
 * closed forms written here.
 */

const budget = vi.hoisted(() => ({ steps: null as number | null }));
vi.mock('../limits', async importOriginal => {
  const real = await importOriginal<typeof import('../limits')>();
  return { LIMITS: new Proxy(real.LIMITS, { get: (target, key) => (key === 'pointsJobSteps' && budget.steps !== null ? budget.steps : target[key as keyof typeof target]) }) };
});

const VIEW: Viewport = { xMin: -10, xMax: 10, yMin: -10, yMax: 10 };

/** These tests are of the kinds of #349. Where a curve crosses the y axis (#720) is left out here and has its own tests (points.meet.test.ts). */
const asBefore = (result: PointsResult): PointsResult => ({ ...result, points: result.points.filter(point => !point.kinds.includes('intercept')) });

function run(rows: readonly (string | PlotFunction)[], view: Viewport = VIEW, angle: Angle = 'radians', columns = 800): PointsResult & { yields: number; spent: number } {
  const inputs = rows.map((row, index) => (typeof row === 'string' ? { id: `r${index + 1}`, text: row } : row));
  const compiled = compileAll(inputs, angle);
  const spec = { view, columns, height: 400 };
  const plot = plotJob(compiled, spec);
  let drawn = plot.next();
  while (!drawn.done) drawn = plot.next();
  // Every evaluation step the points job spends, counted from the budgets it hands the functions.
  let spent = 0;
  const counted = compiled.filter((fn): fn is PlottableFunction => fn.ok).map(fn => ({
    ...fn,
    *evaluate(x: number, budget: { remaining: number }) {
      const before = budget.remaining;
      const value = yield* fn.evaluate(x, budget);
      spent += before - budget.remaining;
      return value;
    }
  }));
  const job = pointsJob(counted, drawn.value, spec);
  let yields = 0;
  let found = job.next();
  while (!found.done) { yields += 1; found = job.next(); }
  return { ...asBefore(found.value), yields, spent };
}

/** As `run`, over the default view, at a plot `columns` wide and `height` tall. */
function runSized(rows: readonly string[], columns: number, height: number): PointsResult {
  const compiled = compileAll(rows.map((text, index) => ({ id: `r${index + 1}`, text })), 'radians');
  const spec = { view: VIEW, columns, height };
  const plot = plotJob(compiled, spec);
  let drawn = plot.next();
  while (!drawn.done) drawn = plot.next();
  const job = pointsJob(compiled.filter((fn): fn is PlottableFunction => fn.ok), drawn.value, spec);
  let found = job.next();
  while (!found.done) found = job.next();
  return asBefore(found.value);
}

/** As `runSized`, with a fitted curve (#375) for each of `fits` after the rows, as the graph draws them: `fit1`, `fit2`, ... */
function runFitted(rows: readonly string[], fits: readonly { rows: readonly DataRow[]; model: Model }[], columns: number, height: number): PointsResult {
  const compiled = compileAll(rows.map((text, index) => ({ id: `r${index + 1}`, text })), 'radians').filter((fn): fn is PlottableFunction => fn.ok);
  for (const [index, data] of fits.entries()) {
    const result = fitRows(data.rows, data.model);
    if (result.status !== 'fit') throw new Error(`no ${data.model} fit`);
    compiled.push(fitCurve(`fit${index + 1}`, result.fit));
  }
  const spec = { view: VIEW, columns, height };
  const plot = plotJob(compiled, spec);
  let drawn = plot.next();
  while (!drawn.done) drawn = plot.next();
  const job = pointsJob(compiled, drawn.value, spec);
  let found = job.next();
  while (!found.done) found = job.next();
  return asBefore(found.value);
}

const roots = (result: PointsResult, id = 'r1') => result.points.filter(point => point.kinds.includes('root') && point.ids[0] === id).map(point => point.x);
const kinds = (result: PointsResult) => result.points.map(point => `${point.kinds.join('+')}:${point.ids.join('&')}@${point.xText}`);

describe('honest digits', () => {
  it('prints the digits a half-width allows, to the last place within it, and no more than twelve', () => {
    expect(honestText(Math.SQRT2, 1e-15)).toBe('1.41421356237');
    expect(honestText(Math.PI / 2, 2.4e-7)).toBe('1.570796');
    expect(honestText(1234.5678, 0.01)).toBe('1234.57');
    expect(honestText(-2.5e-7, 1e-20)).toBe('-2.5e-7');
    expect(honestText(1.0000004, 1e-5)).toBe('1');
    // A value smaller than its last place is 0, never -0 and never a string of noise.
    expect(honestText(3e-19, 1e-15)).toBe('0');
    expect(honestText(-3e-19, 1e-15)).toBe('0');
    // No half-width below the spacing of doubles is believed.
    expect(honestText(0.1, 0)).toBe('0.1');
  });

  it('measures the spacing of doubles', () => {
    expect(ulp(1)).toBe(2 ** -52);
    expect(ulp(1.5)).toBe(2 ** -52);
    expect(ulp(2)).toBe(2 ** -51);
    expect(ulp(-1000)).toBe(2 ** -43);
    expect(ulp(0)).toBe(2 ** -1074);
    expect(ulp(Infinity)).toBe(Infinity);
  });
});

describe('what is never a root', () => {
  it('lists no pole, jump or hole as a root, at any of several views', () => {
    const views: Viewport[] = [VIEW, { xMin: -3, xMax: 3, yMin: -5, yMax: 5 }, { xMin: -1000, xMax: 1000, yMin: -10, yMax: 10 }, { xMin: 0.5, xMax: 1.5, yMin: -1, yMax: 1 }];
    for (const view of views) {
      expect(roots(run(['1/x'], view)), JSON.stringify(view)).toEqual([]);
      expect(roots(run(['1/(x-1)^2'], view))).toEqual([]);
      expect(roots(run(['abs(x-1)/(x-1)'], view))).toEqual([]);
      // The hole at 1 is not a root; -1 is, when in view.
      expect(roots(run(['(x^2-1)/(x-1)'], view))).toEqual(view.xMin < -1 ? [-1] : []);
      // floor(x) - 0.5 is never 0: it steps over zero at x = 1.
      expect(roots(run(['floor(x)-0.5'], view))).toEqual([]);
    }
  });

  it('lists the roots of tan(x) at k pi and none at its poles, over several periods', () => {
    const found = roots(run(['tan(x)'], { xMin: -10, xMax: 10, yMin: -10, yMax: 10 }));
    expect(found.map(x => Math.round(x / Math.PI))).toEqual([-3, -2, -1, 0, 1, 2, 3]);
    for (const x of found) expect(Math.abs(x - Math.round(x / Math.PI) * Math.PI)).toBeLessThan(1e-14);
  });

  it('lists nothing for a row it cannot draw, and says why: a syntax error, an unknown name', () => {
    for (const bad of ['2x+', 'foo(x)', 'x^']) {
      const result = run([bad, 'x^2-1']);
      expect(result.points.every(point => point.ids.every(id => id === 'r2')), bad).toBe(true);
      expect(roots(result, 'r2')).toEqual([-1, 1]);
      const note = result.notes.find(each => each.kind === 'notDrawn');
      expect(note && note.kind === 'notDrawn' && note.failure?.message, bad).toBeTruthy();
      // No intersections either: half a pair is no pair.
      expect(result.points.some(point => point.kinds.includes('intersection'))).toBe(false);
    }
  });

  it('skips variables, blank rows and hidden rows, without a note; a constant row is a level line that can be met', () => {
    const result = run(['a=3', '', { id: 'r3', text: 'x^2-4', visible: false }, 'x-1']);
    expect(kinds(result)).toEqual(['root:r4@1']);
    expect(result.notes).toEqual([]);
    // 3 + 4 is drawn as the line y = 7: no root, no extremum (it is level everywhere, so says nothing), met by x - 1 at 8.
    const constant = run(['3+4', 'x-1']);
    expect(kinds(constant)).toEqual(['root:r2@1', 'intersection:r1&r2@8']);
    expect(constant.notes).toEqual([]);
  });
});

function expectPointLocations(result: PointsResult, expected: string[], where: string): void {
  const actual = kinds(result);
  const bands = result.notes.filter(note => note.kind === 'rootBand');
  const fixed = expected.filter(item => {
    const match = item.match(/^root:([^@]+)@(.+)$/);
    if (!match || actual.includes(item)) return true;
    const x = Number(match[2]);
    const index = bands.findIndex(note => note.ids[0] === match[1] &&
      note.from <= x + 5e-12 * Math.abs(x) && note.to >= x - 5e-12 * Math.abs(x) && note.to - note.from <= 1e-10);
    if (index < 0) return true;
    bands.splice(index, 1);
    return false;
  });
  expect(actual, where).toEqual(fixed);
  expect(bands, `${where}: unmatched root bands`).toEqual([]);
}

describe('every canvas width', () => {
  // Found in the sitting's calculator panel: at an odd number of columns the samples either side of a turn at x = 0 can be
  // a rounding error apart, and the turn was taken for rounding (or two equal samples for a level stretch).
  it('finds the same points at every width from 150 to 900 columns, and says nothing else', () => {
    const cases: [string[], Viewport, string[]][] = [
      [['x^2-2', 'x'], VIEW, ['root:r1@-1.41421356237', 'intersection:r1&r2@-1', 'root:r2@0', 'minimum:r1@0', 'root:r1@1.41421356237', 'intersection:r1&r2@2']],
      [['x^3-3x'], { xMin: -3, xMax: 3, yMin: -5, yMax: 5 }, ['root:r1@-1.73205080757', 'maximum:r1@-1', 'root:r1@0', 'minimum:r1@1', 'root:r1@1.73205080757']],
      [['sin(x)^2+cos(x)^2'], { xMin: -10, xMax: 10, yMin: 0, yMax: 2 }, []]
    ];
    for (const [rows, view, expected] of cases) {
      for (let columns = 150; columns <= 900; columns += 7) {
        const result = run(rows, view, 'radians', columns);
        const where = `${rows.join(', ')} at ${columns} columns`;
        expectPointLocations(result, expected, where);
        expect(result.notes.filter(note => note.kind !== 'rootBand'), where).toEqual([]);
      }
    }
  }, 60_000);

  // Found by review in the calculator at its default size (321 by 199): each was wrong at some width. Every one is right at
  // every width now, and the corpus pins each at 321 by 199.
  it('never lists a pole or a hole, never drops one of two close roots, and finds every minimum and end root, at every width', () => {
    // A gap, where there is one, is a note about x = 1, and nothing else is said. Whether f - g is seen to cross zero beside
    // a pole depends on where the samples fall (one can land on x = 1 itself); a crossing is never listed either way.
    const cases: [string[], string[], 'gap' | 'none' | 'gap if any'][] = [
      [['1/(x-1)', '1/(x-1)+x-1'], ['maximum:r2@0', 'minimum:r2@2'], 'gap if any'],
      [['(x^2-1)/(x-1)', '2'], ['root:r1@-1'], 'gap if any'],
      [['(x^2-1)/(x-1)-2'], [], 'gap if any'],
      [['x^2-0.0001'], ['root:r1@-0.01', 'minimum:r1@0', 'root:r1@0.01'], 'none'],
      [['x^2', '0.0001'], ['intersection:r1&r2@-0.01', 'root+minimum:r1@0', 'intersection:r1&r2@0.01'], 'none'],
      [['(x-1)(x-1.02)'], ['root:r1@1', 'minimum:r1@1.01', 'root:r1@1.02'], 'none'],
      [['sqrt(4-x^2)'], ['root+endpoint:r1@-2', 'maximum:r1@0', 'root+endpoint:r1@2'], 'none'],
      [['sqrt(x-1)', 'x-1'], ['root+endpoint:r1@1', 'root:r2@1', 'intersection:r1&r2@1', 'intersection:r1&r2@2'], 'none'],
      [['(x-5)^2'], ['root+minimum:r1@5'], 'none']
    ];
    const gaps = new Map<string, number>();
    for (const [rows, expected, notes] of cases) {
      for (let columns = 150; columns <= 900; columns += 37) {
        for (const height of [199, 400]) {
          const result = runSized(rows, columns, height);
          const where = `${rows.join(', ')} at ${columns} by ${height}`;
          expectPointLocations(result, expected, where);
          const ordinaryNotes = result.notes.filter(note => note.kind !== 'rootBand');
          if (notes === 'none') expect(ordinaryNotes, where).toEqual([]);
          else for (const note of ordinaryNotes) expect(note, where).toMatchObject({ kind: 'gap', at: 1, atText: '1' });
          gaps.set(rows.join(', '), (gaps.get(rows.join(', ')) ?? 0) + result.notes.length);
        }
      }
    }
    // The holes are said at nearly every width.
    for (const rows of ['(x^2-1)/(x-1), 2', '(x^2-1)/(x-1)-2']) expect(gaps.get(rows), rows).toBeGreaterThan(30);
    // sin(x)/x approaches 1 at 0, where it has no value: no maximum there.
    for (let columns = 150; columns <= 900; columns += 37) {
      const result = runSized(['sin(x)/x'], columns, 199);
      expect(kinds(result).filter(kind => !kind.startsWith('root')), `sin(x)/x at ${columns}`)
        .toEqual(['maximum:r1@-7.725252', 'minimum:r1@-4.493409', 'minimum:r1@4.493409', 'maximum:r1@7.725252']);
      for (const note of result.notes) expect(note, `sin(x)/x at ${columns}`).toMatchObject({ kind: 'gap', at: 0, atText: '0' });
    }
  }, 120_000);
});

describe('what is said in words', () => {
  it('says where sin(1/x) could not be resolved and that there are more roots; every root it lists is one', () => {
    const result = run(['sin(1/x)'], { xMin: -1, xMax: 1, yMin: -2, yMax: 2 });
    expect(result.notes.map(note => note.kind)).toEqual(expect.arrayContaining(['unresolved', 'more']));
    // A pole that is too steep to follow hides none.
    expect(run(['e^(1/x)']).notes.map(note => note.kind)).not.toContain('more');
    const listed = roots(result);
    expect(listed.length).toBeGreaterThan(10);
    for (const x of listed) {
      // sin(1/x) = 0 at x = 1/(k pi).
      const k = Math.round(1 / (x * Math.PI));
      expect(Math.abs(x - 1 / (k * Math.PI)), `x = ${x}`).toBeLessThan(1e-15);
    }
  });

  it('says a function is zero on a stretch, and level at its extreme, instead of listing a point', () => {
    // The ends are where the stretch really stops, found to adjacent doubles, never where samples happened to fall.
    expect(run(['floor(x)'], { xMin: -2.5, xMax: 2.5, yMin: -3, yMax: 3 }).notes).toEqual([
      { kind: 'zero', ids: ['r1'], from: 0, to: 1 - 2 ** -53, fromText: '0', toText: '1' }
    ]);
    const level = run(['max(1,x^2)']);
    expect(level.points).toEqual([]);
    expect(level.notes).toEqual([{ kind: 'level', ids: ['r1'], extreme: 'minimum', y: 1, from: -1, to: 1, fromText: '-1', toText: '1' }]);
    const top = run(['min(4,9-x^2)'], { xMin: -4, xMax: 4, yMin: -10, yMax: 10 });
    expect(top.notes.filter(note => note.kind === 'level').map(note => note.kind === 'level' && note.extreme)).toEqual(['maximum']);
    expect(roots(top).map(x => x / 3)).toEqual([-1, 1]);
  });

  it('lists rounding noise as nothing: sin(x)^2 + cos(x)^2 has no point', () => {
    const result = run(['sin(x)^2+cos(x)^2'], { xMin: -10, xMax: 10, yMin: 0, yMax: 2 });
    expect(result.points).toEqual([]);
    expect(result.notes).toEqual([]);
  });

  it('pairs every drawn function, however many there are (#720)', () => {
    const rows = [...Array.from({ length: 9 }, (_, index) => `x-${index}`), '8-x'];
    const result = run(rows);
    expect(result.notes).toEqual([]);
    // Parallel lines never meet; each has its root at its own integer, and the tenth row crosses every one of them.
    expect(roots(result, 'r10')).toEqual([8]);
    expect(result.points.filter(point => point.kinds.includes('intersection')).map(point => [point.ids.join(), point.x, point.y]))
      .toEqual(Array.from({ length: 9 }, (_, index) => [`r${index + 1},r10`, 4 + index / 2, 4 - index / 2]));
  });
});

describe('endpoints', () => {
  it('lists the end of a domain at the edge of the view only where the domain ends exactly there', () => {
    expect(kinds(run(['sqrt(x)'], { xMin: 0, xMax: 4, yMin: -1, yMax: 3 }))).toEqual(['root+endpoint:r1@0']);
    // Its lowest value in view is at the edge, which is no minimum: the curve goes on beyond the view.
    expect(kinds(run(['x^2'], { xMin: 0, xMax: 4, yMin: -1, yMax: 20 }))).toEqual(['root:r1@0']);
    expect(kinds(run(['x+1'], { xMin: 0, xMax: 4, yMin: -1, yMax: 20 }))).toEqual([]);
  });

  it('prints an end that does not fall on a round number on the side where the curve has a value', () => {
    // sqrt(3 - x^2) ends at +-sqrt(3) = +-1.7320508075688772...; to the nearest twelve digits that is 1.73205080757, where
    // it has no value, so it is printed 1.73205080756, one unit of the last digit in.
    const result = run(['sqrt(3-x^2)'], VIEW, 'radians', 321);
    expect(kinds(result)).toEqual(['root+endpoint:r1@-1.73205080756', 'maximum:r1@0', 'root+endpoint:r1@1.73205080756']);
    expect(result.notes).toEqual([]);
    for (const point of [result.points[0]!, result.points[2]!]) {
      expect(Math.abs(Math.abs(point.x) - Math.sqrt(3))).toBeLessThanOrEqual(point.xError);
      expect(Math.sqrt(3 - Number(point.xText) ** 2)).not.toBeNaN();
    }
  });

  it('says where a curve runs up to a point it has no value at, and lists no endpoint where it runs off: x ln(x) and ln(x) at 0', () => {
    // x ln x approaches (0, 0) but has no value at 0: an open end, said in words, not listed as a point of the graph.
    const settles = run(['x*ln(x)'], { xMin: -1, xMax: 2, yMin: -1, yMax: 2 });
    expect(kinds(settles)).toEqual(['minimum:r1@0.3678794', 'root:r1@1']);
    expect(settles.notes).toEqual([{ kind: 'gap', ids: ['r1'], at: 0, atText: '0' }]);
    // The minimum of x ln x is at 1/e, y = -1/e.
    const minimum = settles.points[0]!;
    expect(Math.abs(minimum.x - Math.exp(-1))).toBeLessThanOrEqual(minimum.xError);
    expect(Math.abs(minimum.y + Math.exp(-1))).toBeLessThanOrEqual(minimum.yError);
    expect(kinds(run(['ln(x)'], { xMin: -1, xMax: 2, yMin: -3, yMax: 2 }))).toEqual(['root:r1@1']);
  });
});

describe('the job', () => {
  it('yields with every evaluation step, so it can be sliced and cancelled, and gives the same result every time', () => {
    const first = run(['x^3-3x', 'x']);
    const second = run(['x^3-3x', 'x']);
    expect(first.yields).toBeGreaterThanOrEqual(first.spent);
    expect(first.spent).toBeGreaterThan(100);
    expect(first.spent).toBeLessThanOrEqual(600_000);
    expect(second).toEqual(first);
  });

  it('reads trigonometric rows in the angle unit of the calculator', () => {
    const found = roots(run(['sin(x)'], { xMin: -200, xMax: 200, yMin: -2, yMax: 2 }, 'degrees'));
    expect(found).toEqual([-180, 0, 180]);
  });

  it('stops at its step budget, keeps what it had checked, and says what is unfinished', () => {
    const whole = run(['sin(x)', 'cos(x)']);
    expect(whole.notes).toEqual([]);
    budget.steps = 4_000;
    try {
      const result = run(['sin(x)', 'cos(x)']);
      // Each of the three searches has no more than the job's steps, and a step or two over: an evaluation finishes its step.
      expect(result.spent).toBeLessThanOrEqual(3 * (4_000 + 4));
      expect(result.points.length).toBeLessThan(whole.points.length);
      expect(result.notes.filter(note => note.kind === 'unfinished').length).toBeGreaterThan(0);
      // Whatever it listed is still right: roots of sin at k pi, of cos at pi/2 + k pi.
      for (const point of result.points.filter(each => each.kinds.includes('root'))) {
        const offset = point.ids[0] === 'r1' ? 0 : Math.PI / 2;
        const k = Math.round((point.x - offset) / Math.PI);
        expect(Math.abs(point.x - offset - k * Math.PI)).toBeLessThanOrEqual(point.xError + 1e-15);
      }
    } finally {
      budget.steps = null;
    }
  });
});

describe('the same curve twice, to within rounding (review round 3 of #460)', () => {
  const SIZES = [[321, 199], [800, 400]] as const;
  const LINE: readonly DataRow[] = [['1', '1'], ['2', '2'], ['3', '3'], ['4', '4']];
  /** One stretch across the whole view where the rows `ids` are equal (or the row is zero). */
  const equalEverywhere = (ids: string[]) => [{ kind: 'zero', ids, from: -10, to: 10, fromText: '-10', toText: '10' }];
  const intersections = (result: PointsResult) => result.points.filter(point => point.kinds.includes('intersection'));

  it('fits the line through (1, 1) to (4, 4) as exactly y = x, whose centred evaluation still rounds differently from x', () => {
    const result = fitRows(LINE, 'linear');
    expect(result.status === 'fit' && result.fit.model === 'linear' && [result.fit.m, result.fit.b]).toEqual([1, 0]);
    const fit = result.status === 'fit' ? result.fit : null;
    const xs = Array.from({ length: 2001 }, (_, i) => -10 + i / 100);
    expect(xs.some(x => fit!.predict(x) !== x)).toBe(true);
  });

  it.each(SIZES)('says a fitted line and the row it fits exactly are equal across the view, with no intersection, at %i by %i', (columns, height) => {
    const result = runFitted(['x'], [{ rows: LINE, model: 'linear' }], columns, height);
    expect(intersections(result)).toEqual([]);
    expect(result.notes).toEqual(equalEverywhere(['r1', 'fit1']));
  });

  it.each(SIZES)('says an exact quadratic fit and x^2, and an exact exponential fit and 2^x, are equal across the view, at %i by %i', (columns, height) => {
    const quadratic = runFitted(['x^2'], [{ rows: [['-1', '1'], ['0', '0'], ['1', '1'], ['2', '4']], model: 'quadratic' }], columns, height);
    expect(intersections(quadratic)).toEqual([]);
    expect(quadratic.notes).toEqual(equalEverywhere(['r1', 'fit1']));
    const exponential = runFitted(['2^x'], [{ rows: [['0', '1'], ['1', '2'], ['2', '4'], ['3', '8']], model: 'exponential' }], columns, height);
    expect(intersections(exponential)).toEqual([]);
    expect(exponential.notes).toEqual(equalEverywhere(['r1', 'fit1']));
  });

  it.each(SIZES)('says rows typed two ways are equal, and a row zero only to within rounding is zero, at %i by %i', (columns, height) => {
    for (const rows of [['x', '(x+0.1)-0.1'], ['(x-1)(x+1)', 'x^2-1'], ['sin(x)^2+cos(x)^2', '1']]) {
      const result = runSized(rows, columns, height);
      expect(intersections(result), rows.join(' and ')).toEqual([]);
      expect(result.notes, rows.join(' and ')).toEqual(equalEverywhere(['r1', 'r2']));
    }
    const identity = runSized(['sin(x)^2+cos(x)^2-1'], columns, height);
    expect(identity.points).toEqual([]);
    expect(identity.notes).toContainEqual({ kind: 'rootBand', ids: ['r1'], from: -10, to: 10, unresolved: true });
  });

  it.each(SIZES)('still lists the one crossing of a fitted line a hair off y = x, at 5/3, at %i by %i', (columns, height) => {
    // Through (1, 1), (2, 2), (3, 3) and (4, 4.0001): y = 1.00003x - 0.00005, which meets y = x at x = 5/3.
    const result = runFitted(['x'], [{ rows: [['1', '1'], ['2', '2'], ['3', '3'], ['4', '4.0001']], model: 'linear' }], columns, height);
    const [crossing, ...others] = intersections(result);
    expect(others).toEqual([]);
    expect(crossing!.ids).toEqual(['r1', 'fit1']);
    expect(Math.abs(crossing!.x - 5 / 3)).toBeLessThanOrEqual(crossing!.xError + 1e-9);
    expect(result.notes).toEqual([]);
  });
});

describe('a small difference that is far above its own rounding is real (review round 4 of #460)', () => {
  const SIZES = [[321, 199], [800, 400]] as const;
  const intersections = (result: PointsResult) => result.points.filter(point => point.kinds.includes('intersection'));
  const zeroNotes = (result: PointsResult) => result.notes.map(note => note.kind === 'zero' ? `${note.ids.join('&')} ${note.fromText}..${note.toText}` : note.kind);

  it.each(SIZES)('says e^(-2x^2) has one maximum and is zero nowhere, though it is below 1e-20 past x = 4.6, at %i by %i', (columns, height) => {
    // At x = 5 it is 1.9e-22, and its rounding there is about 1e-37: tiny, but nothing like rounding.
    const result = runSized(['e^(-2x^2)'], columns, height);
    expect(kinds(result)).toEqual(['maximum:r1@0']);
    expect(result.notes).toEqual([]);
    const beside = runSized(['e^(-2x^2)', '0'], columns, height);
    expect(intersections(beside)).toEqual([]);
    expect(zeroNotes(beside)).toEqual(['r2 -10..10']);
  });

  it.each(SIZES)('keeps the roots of e^(-2x^2)sin(x) at every multiple of pi in the view and its eight extrema, at %i by %i', (columns, height) => {
    // At 3pi the value is near 1e-77 on either side, yet each sign change is a real root.
    const result = runSized(['e^(-2x^2)*sin(x)'], columns, height);
    expect(result.points).toHaveLength(15);
    const found = roots(result);
    expect(found).toHaveLength(7);
    found.forEach((x, index) => expect(Math.abs(x - (index - 3) * Math.PI)).toBeLessThanOrEqual(1e-9));
    expect(result.points.filter(point => point.kinds.includes('maximum') || point.kinds.includes('minimum'))).toHaveLength(8);
    expect(result.notes).toEqual([]);
  });

  it.each(SIZES)('lists one crossing of sin(x) and x - x^3/6 + x^5/120, at the origin, not a stretch where they are equal, at %i by %i', (columns, height) => {
    // They differ by about x^7/5040, under a unit in the last place of x within a few hundredths of 0.
    const result = runSized(['sin(x)', 'x-x^3/6+x^5/120'], columns, height);
    const [crossing, ...others] = intersections(result);
    expect(others).toEqual([]);
    expect(crossing!.ids).toEqual(['r1', 'r2']);
    expect(Math.abs(crossing!.x)).toBeLessThanOrEqual(crossing!.xError);
    expect([crossing!.xText, crossing!.yText]).toEqual(['0', '0']);
    expect(result.points).toHaveLength(19);
    expect(result.notes).toEqual([]);
  });

  it.each(SIZES)('keeps the crossing of floor(x) and floor(x) + 0.00001(x - 0.5) at 1/2, though each jumps by 1, at %i by %i', (columns, height) => {
    // The jumps of floor make the values beside them wander by 1; samples beside a break are not asked how much they wander.
    const result = runSized(['floor(x)', 'floor(x)+0.00001(x-0.5)'], columns, height);
    const [crossing, ...others] = intersections(result);
    expect(others).toEqual([]);
    expect([crossing!.xText, crossing!.yText]).toEqual(['0.5', '0']);
    expect(zeroNotes(result)).toEqual(['r1 0..1']);
  });
});

describe('the battery that defines done for rows equal to within rounding (review round 5 of #460)', () => {
  const SIZES = [[321, 199], [800, 400]] as const;
  const crossingsOf = (result: PointsResult, ids: string[]) =>
    result.points.filter(point => point.kinds.includes('intersection') && point.ids.join() === ids.join());
  const notesOf = (result: PointsResult, ids: string[]) =>
    result.notes.filter(note => 'ids' in note && note.ids.join() === ids.join())
      .map(note => note.kind === 'zero' ? `zero ${note.fromText}..${note.toText}` : note.kind);
  const unfinished = (result: PointsResult) => result.notes.some(note => note.kind === 'unfinished');
  const EQUAL = [
    ['cos(x)', 'sin(pi/2-x)'], ['sin(x)', 'sin(x-2pi)'], ['sin(2x)', '2sin(x)cos(x)'], ['x', '(x+0.1)-0.1'], ['sin(x)^2+cos(x)^2', '1'],
    ['e^(x)*e^(-x)', '1'], ['(x+1)^2', 'x^2+2x+1'], ['ln(e^x)', 'x']
  ];
  const FITS: [string, DataRow[], Model][] = [
    ['x', [['1', '1'], ['2', '2'], ['3', '3'], ['4', '4']], 'linear'],
    ['x^2', [['-1', '1'], ['0', '0'], ['1', '1'], ['2', '4']], 'quadratic'],
    ['2^x', [['0', '1'], ['1', '2'], ['2', '4'], ['3', '8']], 'exponential']
  ];

  it.each(SIZES)('says each of eight pairs of rows that are one curve is equal across the view, with no intersection, at %i by %i', (columns, height) => {
    for (const rows of EQUAL) {
      const result = runSized(rows, columns, height);
      expect(crossingsOf(result, ['r1', 'r2']), rows.join(' and ')).toEqual([]);
      expect(notesOf(result, ['r1', 'r2']), rows.join(' and ')).toEqual(['zero -10..10']);
      expect(unfinished(result), rows.join(' and ')).toBe(false);
    }
  });

  it.each(SIZES)('says the exact linear, quadratic and exponential fits and the rows they fit are equal across the view, at %i by %i', (columns, height) => {
    for (const [row, data, model] of FITS) {
      const result = runFitted([row], [{ rows: data, model }], columns, height);
      expect(crossingsOf(result, ['r1', 'fit1']), model).toEqual([]);
      expect(notesOf(result, ['r1', 'fit1']), model).toEqual(['zero -10..10']);
    }
  });

  it.each(SIZES)('keeps the true points: e^(-2x^2) has no zero stretch, and e^(-2x^2)sin(x) has 15 points, at %i by %i', (columns, height) => {
    const bell = runSized(['e^(-2x^2)'], columns, height);
    expect(kinds(bell)).toEqual(['maximum:r1@0']);
    expect(bell.notes).toEqual([]);
    const damped = runSized(['e^(-2x^2)*sin(x)'], columns, height);
    expect(damped.points).toHaveLength(15);
    expect(damped.notes).toEqual([]);
  });

  it.each(SIZES)('keeps one crossing where there is one: sin and its Taylor polynomial at 0, two steps at 1/2, floor(max(1, x)) and a line a millionth off it at 1/2, x^3 and 0 at 0, at %i by %i', (columns, height) => {
    // max(1, x) returns 1 unchanged below 1, so the step it feeds is exact there and the line 2.5e-6 off it at x = -2 is not equal to it.
    for (const [rows, at, text] of [
      [['sin(x)', 'x-x^3/6+x^5/120'], 0, '0'], [['floor(x)', 'floor(x)+0.00001(x-0.5)'], 0.5, '0.5'],
      [['floor(max(1,x))', '1+1e-6*(x-0.5)'], 0.5, '0.5'], [['x^3', '0'], 0, '0']
    ] as const) {
      const result = runSized(rows, columns, height);
      const [crossing, ...others] = crossingsOf(result, ['r1', 'r2']);
      expect(others, rows.join(' and ')).toEqual([]);
      expect(Math.abs(crossing!.x - at), rows.join(' and ')).toBeLessThanOrEqual(crossing!.xError + 1e-12);
      expect([crossing!.xText, crossing!.touch], rows.join(' and ')).toEqual([text, false]);
      expect(notesOf(result, ['r1', 'r2']), rows.join(' and ')).toEqual([]);
    }
    const tangent = runSized(['x^2', '0'], columns, height);
    expect(crossingsOf(tangent, ['r1', 'r2']).map(point => [point.xText, point.touch])).toEqual([['0', true]]);
    expect(notesOf(tangent, ['r1', 'r2'])).toEqual([]);
  });

  it.each(SIZES)('says x and x + 1e-6, and sin(x) and sin(x) + 1e-4, neither meet nor are equal anywhere, at %i by %i', (columns, height) => {
    for (const rows of [['x', 'x+1e-6'], ['sin(x)', 'sin(x)+1e-4']]) {
      const result = runSized(rows, columns, height);
      expect(crossingsOf(result, ['r1', 'r2']), rows.join(' and ')).toEqual([]);
      expect(notesOf(result, ['r1', 'r2']), rows.join(' and ')).toEqual([]);
    }
  });

  it.each(SIZES)('still lists the one crossing of the fitted line a hair off y = x, at 5/3, at %i by %i', (columns, height) => {
    const result = runFitted(['x'], [{ rows: [['1', '1'], ['2', '2'], ['3', '3'], ['4', '4.0001']], model: 'linear' }], columns, height);
    const [crossing, ...others] = crossingsOf(result, ['r1', 'fit1']);
    expect(others).toEqual([]);
    expect(Math.abs(crossing!.x - 5 / 3)).toBeLessThanOrEqual(crossing!.xError + 1e-9);
    expect(result.notes).toEqual([]);
  });

  it.each(SIZES)('says rows equal on both sides of a hole or a pole they share are equal across it, and of a gap, on each side, at %i by %i', (columns, height) => {
    // At 800 by 400 a sample falls on x = 1 and within an ulp of 0.1; at 321 by 199 none does. The answer is the same.
    for (const rows of [['(x^2-1)/(x-1)', 'x+1'], ['(x^2-0.01)/(x-0.1)', 'x+0.1'], ['x/x', '1'], ['tan(x)', 'sin(x)/cos(x)']]) {
      const result = runSized(rows, columns, height);
      expect(notesOf(result, ['r1', 'r2']), rows.join(' and ')).toEqual(['zero -10..10']);
      expect(crossingsOf(result, ['r1', 'r2']), rows.join(' and ')).toEqual([]);
    }
    const apart = runSized(['sqrt(x^2-1)', 'sqrt(x^2-1)'], columns, height);
    expect(notesOf(apart, ['r1', 'r2'])).toEqual(['zero -10..-1', 'zero 1..10']);
    expect(crossingsOf(apart, ['r1', 'r2'])).toEqual([]);
  });

  it.each(SIZES)('says a single row that is zero only to within rounding, (x + 0.1) - 0.1 - x, is zero across the view, at %i by %i', (columns, height) => {
    const result = runSized(['(x+0.1)-0.1-x'], columns, height);
    expect(result.points).toEqual([]);
    expect(result.notes).toContainEqual({ kind: 'rootBand', ids: ['r1'], from: -10, to: 10, unresolved: true });
  });
});
