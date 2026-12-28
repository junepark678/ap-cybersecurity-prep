import { describe, expect, it } from 'vitest';
import { finish } from '../scheduler';
import type { Angle } from '../types';
import { compileAll, type CompiledRelation, type PlottableFunction, type PlottablePath } from './compile';
import { plotJob } from './jobs';
import { pointsJob, type GraphPoint, type PointsResult } from './points';
import { sampleFunction } from './sampler';
import type { Viewport } from './viewport';

/**
 * The points of ordinary functions, every one there and right to its printed digits (#720, the third look): zeros that
 * rounding hides (A), values beside a pole (B), a derivative or an integral across a relation (F), `r = 2` beside a polar row
 * (G) and the pole (H). Expected values are closed forms, or digits worked out in 30-digit arithmetic.
 */

const VIEW: Viewport = { xMin: -10, xMax: 10, yMin: -5.8333, yMax: 5.8333 };

function run(texts: readonly string[], view: Viewport = VIEW, columns = 600, angle: Angle = 'radians'): PointsResult {
  const compiled = compileAll(texts.map((text, index) => ({ id: `r${index + 1}`, text })), angle);
  const spec = { view, columns, height: 350 };
  const entries = finish(plotJob(compiled, spec));
  return finish(pointsJob(compiled.filter((fn): fn is PlottableFunction => fn.ok), entries, spec,
    compiled.flatMap(fn => (!fn.ok && fn.relation ? [fn.relation] : [] as CompiledRelation[])),
    { paths: compiled.flatMap(fn => (!fn.ok && fn.path ? [fn.path] : [] as PlottablePath[])) }));
}

const of = (result: PointsResult, kind: GraphPoint['kinds'][number], ids: string): GraphPoint[] =>
  result.points.filter(point => point.kinds.includes(kind) && point.ids.join() === ids);

/** Exactly these places, each number right to the last digit it is printed with, and with five digits at least. */
function exact(points: readonly GraphPoint[], want: readonly (readonly [number, number])[], context: string): void {
  expect(points.map(point => [Number(point.x.toFixed(3)) + 0, Number(point.y.toFixed(3)) + 0]), context).toEqual(want.map(([x, y]) => [Number(x.toFixed(3)) + 0, Number(y.toFixed(3)) + 0]));
  for (const [index, point] of points.entries()) {
    for (const [text, truth] of [[point.xText, want[index]![0]], [point.yText, want[index]![1]]] as const) {
      const [digits, power] = text.split('e');
      const last = 10 ** (Number(power ?? 0) - (digits!.split('.')[1]?.length ?? 0));
      expect(Math.abs(Number(text) - truth), `${context}: ${text} for ${truth}`).toBeLessThanOrEqual(Math.max(1.001 * last, 1e-12));
      expect(Math.abs(Number(text) - truth), `${context}: ${text} for ${truth}`).toBeLessThanOrEqual(5e-5 * Math.max(1, Math.abs(truth)));
    }
  }
}

describe('A: a zero that rounding hides in a band too narrow to see is a dot', () => {
  // Zeros of x^3 - 3x + 1: 2cos(40), 2cos(80) and 2cos(160) degrees.
  const root = (degrees: number): readonly [number, number] => [2 * Math.cos(degrees * Math.PI / 180), 0];
  it.each([
    ['x^3-3x+1', [root(160), root(80), root(40)]],
    ['x^3-3x-1', [root(140), root(100), root(20)]],
    ['x^4-5x^2+4', [[-2, 0], [-1, 0], [1, 0], [2, 0]]],
    ['x^2-x-1', [[(1 - Math.sqrt(5)) / 2, 0], [(1 + Math.sqrt(5)) / 2, 0]]],
    ['(x-1)^2(x+2)', [[-2, 0], [1, 0]]],
    ['e^x-3', [[Math.log(3), 0]]],
    ['ln(x)-1', [[Math.E, 0]]],
    ['sin(x)-1/2', [-19, -11, -7, 1, 5, 13, 17].map(k => [k * Math.PI / 6, 0] as const)]
  ] as const)('%s', (text, want) => {
    for (const form of ['f(x)=', 'y=', '']) for (const columns of [343, 600, 935]) {
      const result = run([form + text], VIEW, columns);
      exact(of(result, 'root', 'r1'), want, `${form}${text} at ${columns}`);
      expect(result.notes.filter(note => note.kind !== 'gap')).toEqual([]);
    }
  });
});

describe('B: a value is known as well as the curve near it, whatever it does at a pole', () => {
  type Places = readonly (readonly [number, number])[];
  type Want = Readonly<Record<string, Partial<Record<'root' | 'maximum' | 'minimum', Places>>>>;
  const pi = (parts: readonly number[], y: number): Places => parts.map(k => [k * Math.PI, y] as const);
  const none = { root: [], maximum: [], minimum: [] };
  const cases: readonly (readonly [string, Want])[] = [
    ['tan(x)', { r2: { minimum: pi([-3, -2, -1, 0, 1, 2, 3], 1) }, r3: { root: pi([-3, -2, -1, 0, 1, 2, 3], 0) } }],
    ['x/(x^2-4)', { r2: { root: [], maximum: [[0, -0.25]] }, r3: { root: [[0, 0]] } }],
    // f' = 1 - 5/(x - 2)^2.
    ['(x^2+1)/(x-2)', { r1: { maximum: [[2 - Math.sqrt(5), 4 - 2 * Math.sqrt(5)]] }, r2: { root: [[2 - Math.sqrt(5), 0], [2 + Math.sqrt(5), 0]] }, r3: none }],
    // f' = 1 - 4/(x - 1)^2.
    ['(x^2-3x+6)/(x-1)', { r1: { maximum: [[-1, -5]], minimum: [[3, 3]] }, r2: { root: [[-1, 0], [3, 0]] } }],
    ['x^2/(x-3)', { r1: { root: [[0, 0]], maximum: [[0, 0]], minimum: [[6, 12]] }, r2: { root: [[0, 0], [6, 0]] } }],
    ['1/(x-1)^2', { r1: none, r2: none, r3: none }],
    ['5/(1-x)', { r1: none, r2: none, r3: none }],
    // The second derivative of sec is sec (2 sec^2 - 1), with no zero.
    ['1/cos(x)', { r2: { root: pi([-3, -2, -1, 0, 1, 2, 3], 0) }, r3: { root: [], minimum: pi([-2, 0, 2], 1), maximum: pi([-3, -1, 1, 3], -1) } }],
    // f' is lowest where 1 + 2x is 0, and f'' is zero there.
    ['e^(1/x)', { r2: { root: [], minimum: [[-0.5, -4 * Math.exp(-2)]] }, r3: { root: [[-0.5, 0]] } }]
  ];
  it.each(cases)('%s with its two derivatives', (text, wants) => {
    const result = run([`f(x)=${text}`, "y=f'(x)", "y=f''(x)"], { ...VIEW, yMin: -13, yMax: 13 });
    for (const [id, want] of Object.entries(wants)) for (const [kind, places] of Object.entries(want)) {
      exact(of(result, kind as 'root', id), places, `${text} ${id} ${kind}`);
    }
    // Nothing is printed that is as uncertain as it is large.
    for (const point of result.points) for (const [value, error] of [[point.x, point.xError], [point.y, point.yError]] as const) {
      if (value !== 0 && error > 1e-4) expect(error, `${text}: ${JSON.stringify(point)}`).toBeLessThan(Math.abs(value));
    }
  }, 60_000);

  it('a hole is no minimum of a second derivative, and a level top at 0 is at 0', () => {
    // The second derivative of sin(x)/x has a minimum in x = 0 only if the hole there were filled.
    const hole = run(['f(x)=sin(x)/x', "y=f''(x)"]);
    expect(of(hole, 'minimum', 'r2').filter(point => Math.abs(point.x) < 0.5)).toEqual([]);
    const level = run(['g(x)=integral(cos(t^2),0,x)', "y=g'(x)"], { xMin: -3, xMax: 3, yMin: -2, yMax: 2 });
    exact(of(level, 'maximum', 'r2'), [[-Math.sqrt(2 * Math.PI), 1], [0, 1], [Math.sqrt(2 * Math.PI), 1]], 'cos(x^2)');
    expect(level.notes).toEqual([]);
  }, 60_000);

  it('two functions that take long and touch have the point where they do', () => {
    // Half of x^2 and 2x - 2 are 2 at 2, both with the slope 2.
    const result = run(['y=integral(t,0,x)', 'f(x)=x^2-2x', "y=f'(x)"]);
    exact(of(result, 'intersection', 'r1,r3'), [[2, 2]], 'x^2/2 and 2x - 2');
  }, 60_000);
});

describe('F: a derivative or an integral across a circle or another relation', () => {
  it.each([
    [['f(x)=x^3-3x', "y=f'(x)", 'x^2+y^2=4'], 'r2,r3', [[-1.23469084094653, 1.57338441815176], [-0.603678238941604, -1.90671775148509], [0.603678238941604, -1.90671775148509], [1.23469084094653, 1.57338441815176]]],
    [['f(x)=x^2/2', "y=f'(x)", 'x^2+y^2=9'], 'r2,r3', [[-1.5 * Math.SQRT2, -1.5 * Math.SQRT2], [1.5 * Math.SQRT2, 1.5 * Math.SQRT2]]],
    [['y=integral(cos(t),0,x)', 'x^2+y^2=4'], 'r1,r2', null]
  ] as const)('%s', (rows, ids, want) => {
    const points = of(run(rows), 'intersection', ids);
    // sin(x)^2 + x^2 = 4.
    const x = points[points.length - 1]!.x;
    exact(points, want ?? [[-x, -Math.sin(x)], [x, Math.sin(x)]], rows.join('; '));
    for (const point of points) {
      expect(point.xText.replace(/[-.]/g, '').replace(/^0+/, '').length, point.xText).toBeGreaterThanOrEqual(9);
      expect(point.yText.replace(/[-.]/g, '').replace(/^0+/, '').length, point.yText).toBeGreaterThanOrEqual(9);
      if (!want) expect(Math.abs(Math.hypot(point.x, Math.sin(point.x)) - 2)).toBeLessThan(1e-10);
    }
  }, 60_000);
});

describe('G: r = a number beside a polar row', () => {
  const kinds = (...texts: string[]) => compileAll(texts.map((text, index) => ({ id: `r${index + 1}`, text })), 'radians').map(fn => (fn.ok ? 'curve' : fn.path ? fn.path.kind : 'value'));

  it('is a circle there, and a value for the others; alone it is a value only', () => {
    expect(kinds('r=2')).toEqual(['value']);
    expect(kinds('r=2', 'y=r x')).toEqual(['value', 'curve']);
    expect(kinds('r=2', 'r=3+2cos(theta)')).toEqual(['polar', 'polar']);
    expect(kinds('r=2', 'r=r cos(theta)', 'y=r x')).toEqual(['polar', 'polar', 'curve']);
    expect(kinds('a=2', 'r=3+2cos(theta)')).toEqual(['value', 'polar']);
  });

  it('r = 2 crosses r = 3 + 2cos(theta) at (-1, sqrt(3)) and (-1, -sqrt(3))', () => {
    const points = of(run(['r=2', 'r=3+2cos(theta)']), 'intersection', 'r1,r2').sort((a, b) => a.y - b.y);
    exact(points, [[-1, -Math.sqrt(3)], [-1, Math.sqrt(3)]], 'the circle');
    expect(Number(points[1]!.params![1])).toBeCloseTo(2 * Math.PI / 3, 9);
  });
});

describe('H: the pole is a point of a polar curve that goes through it', () => {
  const pole = (text: string, angle: Angle = 'radians'): number[][] => of(run([text], VIEW, 600, angle), 'pole', 'r1').map(point => {
    expect([point.x, point.y, point.xText, point.yText]).toEqual([0, 0, '0', '0']);
    return point.params![0]!.split(', ').map(Number);
  });

  it.each([
    ['r=2+2cos(theta)', [1]],
    ['r=3sin(theta)', [0, 1]],
    ['r=cos(2theta)', [1 / 4, 3 / 4, 5 / 4, 7 / 4]],
    ['r=1+2cos(theta)', [2 / 3, 4 / 3]],
    ['r=theta', [0]]
  ])('%s', (text, want) => {
    const [angles] = pole(text);
    expect(angles).toHaveLength(want.length);
    for (const [index, angle] of angles!.entries()) expect(angle).toBeCloseTo(want[index]! * Math.PI, 5);
  });

  it('in degrees too, and none where the curve stays away from it', () => {
    expect(pole('r=2+2cos(theta)', 'degrees')[0]![0]).toBeCloseTo(180, 4);
    expect(pole('r=3+2cos(theta)')).toEqual([]);
    expect(pole('r=e^(theta/5)')).toEqual([]);
  });
});

describe('a curve that takes too long', () => {
  it('keeps the part that was drawn, and has no points of it', () => {
    const [fn] = compileAll([{ id: 'r1', text: 'sin(5000x)' }], 'radians') as [PlottableFunction];
    const spec = { view: VIEW, columns: 600, height: 350 };
    const curve = finish(sampleFunction(fn, spec, { remaining: 900 }, () => undefined));
    expect(curve).toMatchObject({ cut: true, growing: true, failure: null });
    // A search that samples for itself (f - g) is not told that a part is the whole.
    expect(finish(sampleFunction(fn, spec, { remaining: 900 }))).toMatchObject({ segments: [], failure: { code: 'budgetExceeded' } });
    const entry = { id: 'r1', label: 'y1', text: '', curve, relation: null, failure: null, reason: 'plotted' as const };
    expect(finish(pointsJob([fn], [entry], spec))).toEqual({ points: [], notes: [], holes: [] });
  });
});
