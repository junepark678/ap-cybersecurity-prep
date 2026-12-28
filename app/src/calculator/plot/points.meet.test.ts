import { describe, expect, it } from 'vitest';
import { finish } from '../scheduler';
import { compileAll, type CompiledRelation, type PlottableFunction, type PlottablePath } from './compile';
import { plotJob } from './jobs';
import { POINTS, pointsJob, type GraphPoint, type PointsOptions, type PointsResult } from './points';
import { pointName } from './points-text';
import type { Viewport } from './viewport';

/**
 * The fix round after the first look (#720): where two relations meet, every row searched and the chosen one first, holes,
 * the y-intercept and the four sides of a closed curve, and where two paths cross. Expected values are closed forms.
 */

const VIEW: Viewport = { xMin: -10, xMax: 10, yMin: -10, yMax: 10 };

function run(rows: readonly string[], view: Viewport = VIEW, options: PointsOptions = {}): PointsResult {
  const compiled = compileAll(rows.map((text, index) => ({ id: `r${index + 1}`, text })), 'radians');
  const spec = { view, columns: 720, height: 420 };
  const entries = finish(plotJob(compiled, spec));
  const functions = compiled.filter((fn): fn is PlottableFunction => fn.ok);
  const relations = compiled.flatMap(fn => (!fn.ok && fn.relation ? [fn.relation] : [] as CompiledRelation[]));
  const paths = compiled.flatMap(fn => (!fn.ok && fn.path ? [fn.path] : [] as PlottablePath[]));
  return finish(pointsJob(functions, entries, spec, relations, { paths, ...options }));
}

const meets = (result: PointsResult, ids = 'r1,r2'): GraphPoint[] =>
  result.points.filter(point => point.kinds.includes('intersection') && point.ids.join() === ids).sort((a, b) => a.x - b.x || a.y - b.y);
const places = (points: readonly GraphPoint[]): number[][] => points.map(point => [point.x, point.y]);
const of = (result: PointsResult, kind: string, id = 'r1'): GraphPoint[] => result.points.filter(point => point.kinds.includes(kind as GraphPoint['kinds'][number]) && point.ids.join() === id);

/** Every coordinate within its own half-width of the exact one, and that half-width small. */
function exact(points: readonly GraphPoint[], want: readonly (readonly [number, number])[], most = 1e-9): void {
  expect(points).toHaveLength(want.length);
  for (const [index, point] of points.entries()) {
    const [x, y] = want[index]!;
    expect(Math.abs(point.x - x), `x of ${index}`).toBeLessThanOrEqual(point.xError + 1e-12);
    expect(Math.abs(point.y - y), `y of ${index}`).toBeLessThanOrEqual(point.yError + 1e-12);
    expect(point.xError, `x half-width of ${index}`).toBeLessThanOrEqual(most);
    expect(point.yError, `y half-width of ${index}`).toBeLessThanOrEqual(most);
    expect(Math.abs(Number(point.xText) - x)).toBeLessThanOrEqual(1e-8);
    expect(Math.abs(Number(point.yText) - y)).toBeLessThanOrEqual(1e-8);
  }
}

describe('where two relations meet (M4)', () => {
  it('two lines written as equations in x and y meet where the same lines as functions do, with the same digits', () => {
    const lines = meets(run(['3x+2y=16', '4x-7y=3']));
    exact(lines, [[118 / 29, 55 / 29]], 1e-12);
    const functions = meets(run(['(16-3x)/2', '(4x-3)/7']));
    expect(lines[0]!.xText.slice(0, 11)).toBe(functions[0]!.xText.slice(0, 11));
    expect(lines[0]!.yText.slice(0, 11)).toBe(functions[0]!.yText.slice(0, 11));
    expect(lines[0]!.xText).toMatch(/^4\.0689655172/);
    expect(lines[0]!.yText).toMatch(/^1\.8965517241/);
  });

  it('a circle and a line that is not solved for y', () => {
    // 25x^2 - 42x - 351 = 0: x = -3 and 4.68.
    exact(meets(run(['x^2+y^2=25', '3x+4y=7'])), [[-3, 4], [4.68, -1.76]]);
    exact(meets(run(['3x+4y=7', 'x^2+y^2=25'])), [[-3, 4], [4.68, -1.76]]);
  });

  it('two circles, along the border', () => {
    exact(meets(run(['x^2+y^2=25', '(x-4)^2+y^2=9'])), [[4, -3], [4, 3]]);
    const far = run(['x^2+y^2=4', '(x-7)^2+y^2=4']);
    expect(meets(far)).toEqual([]);
    expect(far.notes).toEqual([]);
  });

  it('a circle and a hyperbola that is linear in y, and a parabola that is linear in x', () => {
    exact(meets(run(['x^2+y^2=25', 'x*y=12'])), [[-4, -3], [-3, -4], [3, 4], [4, 3]]);
    exact(meets(run(['x+y^2=4', 'x^2+y^2=10'])), [[-2, -Math.sqrt(6)], [-2, Math.sqrt(6)], [3, -1], [3, 1]]);
  });

  it('an ellipse and a circle about another centre', () => {
    // x^2/16 + y^2/4 = 1 and (x - 1)^2 + y^2 = 4: 3x^2 - 8x + 4 = 0, x = 2/3 and 2.
    const low = Math.sqrt(35) / 3, high = Math.sqrt(3);
    exact(meets(run(['x^2/16+y^2/4=1', '(x-1)^2+y^2=4'])), [[2 / 3, -low], [2 / 3, low], [2, -high], [2, high]]);
  });

  it('the borders of two inequalities meet as the equations do', () => {
    exact(meets(run(['x^2+y^2<=25', '(x-4)^2+y^2<9'])), [[4, -3], [4, 3]]);
  });
});

describe('every row is searched, the chosen one first (M5)', () => {
  const ten = ['x^2-3', 'sin(x)', '2x+1', 'sqrt(x+8)', '1/x', 'abs(x)-5', 'cos(2x)+4', 'x/3', '-x', 'e^x'];

  it('the tenth and the twelfth row have their meeting points, and nothing is left unfinished', () => {
    const result = run([...ten, 'x-2', '3-x/2']);
    expect(result.notes.filter(note => note.kind === 'unfinished')).toEqual([]);
    exact(meets(result, 'r3,r10').slice(0, 1), [[0, 1]], 1e-9);
    expect(meets(result, 'r9,r10')).toHaveLength(1);
    exact(meets(result, 'r11,r12'), [[10 / 3, 4 / 3]]);
  });

  it('hands over what it has after every row and pair: the chosen row and its pairs before any other', () => {
    const seen: string[] = [];
    let before = 0;
    run(ten, VIEW, {
      chosen: 'r4',
      each: result => {
        const ids = new Set(result.points.slice().sort((a, b) => a.key.localeCompare(b.key)).map(point => point.ids.join()));
        for (const id of ids) if (!seen.includes(id)) seen.push(id);
        expect(result.points.length).toBeGreaterThanOrEqual(before);
        before = result.points.length;
      }
    });
    const firstOther = seen.findIndex(id => !id.split(',').includes('r4'));
    const lastChosen = seen.map(id => id.split(',').includes('r4')).lastIndexOf(true);
    expect(seen[0]).toBe('r4');
    expect(lastChosen).toBeLessThan(firstOther);
    // Then from the newest row.
    expect(seen[firstOther]).toBe('r10');
  });
});

describe('holes (M6)', () => {
  it('finds the hole of a quotient and lists no point there', () => {
    const result = run(['(x^2-4)/(x-2)']);
    expect(result.holes).toHaveLength(1);
    expect(result.holes[0]).toMatchObject({ id: 'r1', x: 2, xText: '2' });
    expect(result.holes[0]!.y).toBeCloseTo(4, 6);
    expect(result.points.some(point => Math.abs(point.x - 2) < 0.01)).toBe(false);
  });

  it('finds the hole of sin(x)/x at 0, where the y-intercept would be', () => {
    const result = run(['sin(x)/x']);
    expect(result.holes.map(hole => [hole.x, hole.xText])).toEqual([[0, '0']]);
    expect(result.holes[0]!.y).toBeCloseTo(1, 9);
    expect(of(result, 'intercept')).toEqual([]);
  });

  it('finds a hole between the round numbers when a column falls on it, and one a root was left out for', () => {
    expect(run(['(x^2-0.25)/(x-0.5)']).holes.map(hole => hole.x)).toEqual([0.5]);
    const zero = run(['(x^2-1)/(x-1)*(x-1)/(x-1)*0+(x-3)*(x-3)/(x-3)']);
    expect(zero.holes.map(hole => hole.x)).toContain(3);
    expect(zero.points.some(point => point.kinds.includes('root'))).toBe(false);
  });

  it('a pole, a jump and the end of a square root are not holes', () => {
    for (const row of ['1/x', '1/x^2', 'tan(x)', 'floor(x)', 'sqrt(x)', 'ln(x)', 'abs(x)/x']) expect(run([row]).holes, row).toEqual([]);
  });

  it('the open end of a domain is one: x ln(x) runs up to (0, 0)', () => {
    const result = run(['x*ln(x)'], { xMin: -2, xMax: 4, yMin: -2, yMax: 4 });
    expect(result.holes.map(hole => hole.x)).toEqual([0]);
    expect(Math.abs(result.holes[0]!.y)).toBeLessThan(1e-3);
  });
});

describe('the y-intercept and the sides of a closed curve (S5)', () => {
  it('a line has a point where it crosses the y axis', () => {
    const result = run(['2x+1']);
    expect(of(result, 'intercept').map(point => [point.x, point.y, point.xText, point.yText])).toEqual([[0, 1, '0', '1']]);
    expect(of(result, 'root').map(point => point.x)).toEqual([-0.5]);
  });

  it('a point that is at x = 0 already is not listed twice, and no intercept is listed outside the view or where there is no value', () => {
    expect(run(['x^2']).points.map(point => point.kinds.join('+'))).toEqual(['root+minimum']);
    expect(run(['cos(x)']).points.filter(point => point.x === 0 || Math.abs(point.x) < 1e-6).map(point => point.kinds.join('+'))).toEqual(['maximum']);
    expect(of(run(['2x+1'], { xMin: 1, xMax: 5, yMin: -10, yMax: 10 }), 'intercept')).toEqual([]);
    expect(of(run(['1/x']), 'intercept')).toEqual([]);
    expect(of(run(['e^x']), 'intercept').map(point => point.yText)).toEqual(['1']);
  });

  it('a circle has its two y-intercepts, and its top, bottom, left and right', () => {
    const result = run(['(x-1)^2+(y-2)^2=16']);
    exact(of(result, 'intercept').sort((a, b) => a.y - b.y), [[0, 2 - Math.sqrt(15)], [0, 2 + Math.sqrt(15)]]);
    exact(of(result, 'root').sort((a, b) => a.x - b.x), [[1 - Math.sqrt(12), 0], [1 + Math.sqrt(12), 0]]);
    // The x of a top is known to the spacing its slope is taken at.
    exact(of(result, 'maximum'), [[1, 6]], 1e-4);
    exact(of(result, 'minimum'), [[1, -2]], 1e-4);
    exact(of(result, 'left'), [[-3, 2]], 1e-4);
    exact(of(result, 'right'), [[5, 2]], 1e-4);
    expect(of(result, 'maximum')[0]).toMatchObject({ xText: '1', yText: '6' });
    expect(of(result, 'left')[0]).toMatchObject({ xText: '-3', yText: '2' });
  });

  it('a circle about the origin has four points, each once', () => {
    const result = run(['x^2+y^2=25']);
    expect(places(result.points.slice().sort((a, b) => a.x - b.x || a.y - b.y))).toEqual([[-5, 0], [0, -5], [0, 5], [5, 0]]);
  });

  it('a circle that the view cuts has the sides that are in sight', () => {
    const result = run(['(x-1)^2+(y-2)^2=16'], { xMin: -10, xMax: 10, yMin: -5.5, yMax: 5.5 });
    expect(of(result, 'maximum')).toEqual([]);
    exact(of(result, 'minimum'), [[1, -2]], 1e-4);
    exact(of(result, 'left'), [[-3, 2]], 1e-4);
    exact(of(result, 'right'), [[5, 2]], 1e-4);
  });

  it('a parabola on its side has its leftmost point, and upright lines have none', () => {
    exact(of(run(['y^2-4y=x-1']), 'left'), [[-3, 2]], 1e-4);
    expect(run(['x+0y=3', 'y+0x=2']).points.filter(point => point.ids.length === 1 && !point.kinds.includes('root') && !point.kinds.includes('intercept'))).toEqual([]);
  });

  it('a line written in x and y has both intercepts, and a border that leaves the view has no sides', () => {
    const line = run(['3x+2y=16']);
    exact(of(line, 'intercept'), [[0, 8]]);
    exact(of(line, 'root'), [[16 / 3, 0]]);
    const wide = run(['x^2+y^2=400']);
    expect(wide.points).toEqual([]);
  });
});

describe('where two paths cross (S13)', () => {
  it('a cardioid and a circle through the pole: the pole, and (180/169, 432/169) at the angle 2 atan(2/3)', () => {
    const result = run(['r = 2 + 2cos(theta)', 'r = 3sin(theta)'], { xMin: -3, xMax: 5, yMin: -2.5, yMax: 3.2 });
    const found = meets(result);
    expect(found).toHaveLength(2);
    const [pole, other] = found as [GraphPoint, GraphPoint];
    expect(Math.hypot(pole.x, pole.y)).toBeLessThan(1e-9);
    expect([pole.xText, pole.yText]).toEqual(['0', '0']);
    exact([other], [[180 / 169, 432 / 169]]);
    const angle = 2 * Math.atan(2 / 3);
    expect(other.params!.map(Number).map(value => Math.abs(value - angle) < 1e-9)).toEqual([true, true]);
  });

  it('two parametric paths cross where neither has the same parameter, and a path is not searched against a function', () => {
    // (t, t^2) and (s^2 - 2, s): t = s^2 - 2 and s = t^2, so t^4 - t - 2 = 0, which has two real roots, -1 and one near 1.35.
    const result = run(['(t, t^2) : -3 <= t <= 3', '(t^2 - 2, t) : -3 <= t <= 3', 'x']);
    const found = meets(result);
    expect(found.length).toBe(2);
    expect(found[0]).toMatchObject({ xText: '-1', yText: '1', params: ['-1', '1'] });
    for (const point of found) {
      const [t, s] = point.params!.map(Number) as [number, number];
      expect(Math.abs(t - (s * s - 2))).toBeLessThan(1e-8);
      expect(Math.abs(s - t * t)).toBeLessThan(1e-8);
      expect(Math.abs(point.x - t)).toBeLessThan(1e-8);
    }
    expect(result.points.some(point => point.ids.includes('r3') && point.ids.length > 1)).toBe(false);
  });
});

describe('functions that take long: an integral, a derivative (M3 and M8)', () => {
  it('an accumulation function has its roots and its turning points, as exact as the function itself gives them', () => {
    // The integral of t^2 - 3t from 0 is x^3/3 - 3x^2/2: it touches zero at 0 and crosses at 4.5; lowest at (3, -4.5).
    const result = run(['integral(t^2 - 3t, 0, x)']);
    expect(result.notes).toEqual([]);
    const roots = of(result, 'root').sort((a, b) => a.x - b.x);
    expect(roots.map(point => point.xText)).toEqual(['0', '4.5']);
    expect(Math.abs(roots[1]!.x - 4.5)).toBeLessThanOrEqual(roots[1]!.xError);
    expect(roots[1]!.xError).toBeLessThan(1e-10);
    const low = of(result, 'minimum');
    expect(low).toHaveLength(1);
    expect(low[0]).toMatchObject({ yText: '-4.5' });
    expect(Math.abs(low[0]!.x - 3)).toBeLessThanOrEqual(low[0]!.xError);
  });

  it('a root where the curve only touches zero is known to fewer digits, and says no more than that', () => {
    // 1 - cos(x) touches zero at -2 pi and 2 pi.
    const result = run(['integral(sin(t), 0, x)']);
    for (const root of of(result, 'root')) {
      const exact = Math.round(root.x / (2 * Math.PI)) * 2 * Math.PI;
      expect(Math.abs(root.x - exact)).toBeLessThanOrEqual(root.xError);
      expect(Math.abs(Number(root.xText) - exact)).toBeLessThanOrEqual(2 * root.xError + 1e-12);
    }
    expect(of(result, 'maximum').map(point => point.yText)).toEqual(['2', '2', '2', '2']);
  });

  it('meets another row where it does: 1 - cos(x) and 1 at the odd multiples of pi/2', () => {
    const result = run(['integral(sin(t), 0, x)', '1']);
    exact(meets(result), [-2.5, -1.5, -0.5, 0.5, 1.5, 2.5].map(k => [k * Math.PI, 1] as const), 1e-10);
  });

  it('a derivative has its zeros and its lowest point', () => {
    const result = run(['derivative(x^3 - 3x, x)']);
    expect(result.notes).toEqual([]);
    expect(of(result, 'root').map(point => point.xText)).toEqual(['-1', '1']);
    expect(of(result, 'minimum')[0]).toMatchObject({ xText: '0', yText: '-3' });
  });

  it('meets a relation, whichever of the two comes first', () => {
    // x^2/2 meets the circle of radius 6 where x^2 = sqrt(148) - 2.
    const x = Math.sqrt(Math.sqrt(148) - 2);
    for (const rows of [['x^2+y^2=36', 'integral(t, 0, x)'], ['integral(t, 0, x)', 'x^2+y^2=36']]) {
      const points = meets(run(rows));
      expect(places(points).map(([px, py]) => [+px!.toFixed(4), +py!.toFixed(4)])).toEqual([[+(-x).toFixed(4), +(x * x / 2).toFixed(4)], [+x.toFixed(4), +(x * x / 2).toFixed(4)]]);
      for (const point of points) expect(Math.abs(Math.abs(point.x) - x)).toBeLessThanOrEqual(point.xError);
    }
  });

  it('a curve with many turns has a dot on each of them in the whole view, not on its left half only', () => {
    // The turns of the integral of cos(t^2) are where t^2 is an odd multiple of pi/2: 32 on each side of zero before 10.
    const result = run(['integral(cos(t^2), 0, x)']);
    expect(result.notes).toEqual([]);
    const turns = [...of(result, 'maximum'), ...of(result, 'minimum')].sort((a, b) => a.x - b.x);
    expect(turns).toHaveLength(64);
    for (const [index, point] of turns.entries()) {
      const k = index < 32 ? 31 - index : index - 32, x = Math.sign(index - 31.5) * Math.sqrt(Math.PI / 2 + k * Math.PI);
      expect(Math.abs(point.x - x), `turn ${index}`).toBeLessThanOrEqual(point.xError + 1e-9);
    }
  });

  it('with more turns than the steps reach, the dots stand around the middle of the view and a note says that there are more', () => {
    const result = run(['integral(cos(t^2), 0, x)'], { xMin: -20, xMax: 20, yMin: -10, yMax: 10 });
    const xs = [...of(result, 'maximum'), ...of(result, 'minimum')].map(point => point.x).sort((a, b) => a - b);
    expect(xs.length).toBeGreaterThanOrEqual(48);
    // One turn more on one side at most: they are less than a fifth apart out there.
    expect(Math.abs(xs[0]! + xs[xs.length - 1]!)).toBeLessThan(0.2);
    expect(xs[xs.length - 1]!).toBeLessThan(15);
    expect(result.notes).toEqual([{ kind: 'more', ids: ['r1'], what: 'extrema' }]);
  });

  it('a quick function with more turns than are listed has them around the middle of the view too', () => {
    const result = run(['sin(40x)'], { xMin: 90, xMax: 110, yMin: -2, yMax: 2 });
    const xs = [...of(result, 'maximum'), ...of(result, 'minimum')].map(point => point.x).sort((a, b) => a - b);
    expect(xs.length).toBeGreaterThan(32);
    expect(xs.length).toBeLessThanOrEqual(POINTS.maxExtrema);
    expect((xs[0]! + xs[xs.length - 1]!) / 2).toBeCloseTo(100, 0);
    expect(result.notes).toContainEqual({ kind: 'more', ids: ['r1'], what: 'extrema' });
    expect(result.notes.some(note => note.kind === 'unfinished')).toBe(false);
  });

  it('a curve that still grows has no points and no note', () => {
    const compiled = compileAll([{ id: 'r1', text: 'integral(sin(t), 0, x)' }], 'radians');
    const spec = { view: VIEW, columns: 720, height: 420 };
    const [entry] = finish(plotJob(compiled, spec, undefined, true));
    expect(entry!.curve!.growing).toBe(true);
    expect(finish(pointsJob(compiled.filter((fn): fn is PlottableFunction => fn.ok), [entry!], spec))).toEqual({ points: [], notes: [], holes: [] });
  });
});

describe('functions that take long are searched on their drawn values: a second derivative, several derivative rows on a sheet (#720, N3)', () => {
  /** The points of one kind of one row, by x, each within its own half-width of the exact place and that half-width small. */
  function expectAt(result: PointsResult, kind: string, id: string, want: readonly (readonly [number, number])[], most = 1e-6): void {
    const points = of(result, kind, id).sort((a, b) => a.x - b.x);
    expect(points.map(point => +point.x.toFixed(3) + 0), `${kind} of ${id}`).toEqual(want.map(([x]) => +x.toFixed(3) + 0));
    for (const [index, point] of points.entries()) {
      const [x, y] = want[index]!;
      expect(Math.abs(point.x - x), `${kind} ${index} of ${id}: x`).toBeLessThanOrEqual(point.xError + 1e-12);
      expect(Math.abs(point.y - y), `${kind} ${index} of ${id}: y`).toBeLessThanOrEqual(point.yError + 1e-12);
      expect(point.xError, `${kind} ${index} of ${id}: half-width of x`).toBeLessThanOrEqual(most);
      expect(point.yError, `${kind} ${index} of ${id}: half-width of y`).toBeLessThanOrEqual(1e-6);
      // What is printed is the place to the digits printed, and at least the five that a label shows.
      // The last digit printed stands in the place of the half-width, or the one above it, and is at most the twelfth.
      expect(Math.abs(Number(point.xText) - x)).toBeLessThanOrEqual(6 * point.xError + 10 ** (1 - POINTS.maxDigits) * Math.max(1, Math.abs(x)));
      if (Number(point.xText) !== x) expect(point.xText.replace(/[-.]/g, '').replace(/^0+/, '').length, `${kind} ${index} of ${id}: digits of ${point.xText}`).toBeGreaterThanOrEqual(5);
    }
  }
  /** A zero of a function written out here, from a place near it, by Newton's method: the exact place to compare with. */
  const zero = (h: (x: number) => number, near: number): number => {
    let x = near;
    for (let step = 0; step < 60; step += 1) x -= h(x) / ((h(x + 1e-6) - h(x - 1e-6)) / 2e-6);
    return x;
  };
  const finished = (result: PointsResult): void => expect(result.notes.filter(note => note.kind === 'unfinished' || note.kind === 'unresolved')).toEqual([]);
  const turn = (kind: string, x: number, y: number): readonly [number, number] => (void kind, [x, y]);

  it('a second derivative alone has its zeros, where the curve turns its bend, and its lowest point', () => {
    // f = x^4 - 4x^2 + x: f'' = 12x^2 - 8 is zero at plus and minus the root of 2/3 and lowest at (0, -8).
    const result = run(['f(x)=x^4-4x^2+x', "y=f''(x)"]);
    finished(result);
    const r = Math.sqrt(2 / 3);
    expectAt(result, 'root', 'r2', [[-r, 0], [r, 0]]);
    expectAt(result, 'minimum', 'r2', [turn('minimum', 0, -8)], 1e-4);
    expect(of(result, 'intercept', 'r2')).toEqual([]);
  });

  it('with the first derivative on the sheet both have their zeros, and the two meet where they do', () => {
    const result = run(['f(x)=x^4-4x^2+x', "y=f''(x)", "y=f'(x)"]);
    finished(result);
    const r = Math.sqrt(2 / 3);
    expectAt(result, 'root', 'r2', [[-r, 0], [r, 0]]);
    // 4x^3 - 8x + 1 = 0.
    expectAt(result, 'root', 'r3', [-1.473, 0.126, 1.347].map(near => [zero(x => 4 * x ** 3 - 8 * x + 1, near), 0] as const));
    // f' turns where f'' is zero.
    expectAt(result, 'maximum', 'r3', [[-r, 4 * (-r) ** 3 + 8 * r + 1]], 1e-4);
    expectAt(result, 'minimum', 'r3', [[r, 4 * r ** 3 - 8 * r + 1]], 1e-4);
    // 12x^2 - 8 = 4x^3 - 8x + 1 three times in the view.
    const meet = meets(result, 'r2,r3');
    expect(meet).toHaveLength(3);
    for (const point of meet) {
      const slope = Math.abs(24 * point.x - (12 * point.x ** 2 - 8));
      expect(Math.abs(12 * point.x ** 2 - 8 - (4 * point.x ** 3 - 8 * point.x + 1)) / slope).toBeLessThanOrEqual(point.xError + 1e-12);
      expect(point.xError).toBeLessThanOrEqual(1e-6);
      expect(Math.abs(point.y - (12 * point.x ** 2 - 8))).toBeLessThanOrEqual(point.yError + 1e-9);
    }
  });

  it('f, its derivative written with d/dx, f\' and f\'\' together: the critical points and the inflection point of x^3 - 3x', () => {
    const result = run(['f(x)=x^3-3x', 'derivative(f(x), x)', "y=f'(x)", "y=f''(x)"]);
    finished(result);
    for (const id of ['r2', 'r3']) {
      expectAt(result, 'root', id, [[-1, 0], [1, 0]]);
      expectAt(result, 'minimum', id, [[0, -3]], 1e-4);
    }
    expectAt(result, 'root', 'r4', [[0, 0]]);
    // The same curve twice is not a chain of meeting points.
    expect(meets(result, 'r2,r3')).toEqual([]);
    // 3x^2 - 3 = 6x at 1 plus and minus the root of 2.
    expectAt(result, 'intersection', 'r3,r4', [[1 - Math.SQRT2, 6 * (1 - Math.SQRT2)], [1 + Math.SQRT2, 6 * (1 + Math.SQRT2)]]);
  });

  it('f, f\' and f\'\' of x e^(-x)', () => {
    const result = run(['f(x)=x e^(-x)', "y=f'(x)", "y=f''(x)"]);
    finished(result);
    expectAt(result, 'maximum', 'r1', [[1, Math.exp(-1)]], 1e-4);
    expectAt(result, 'root', 'r2', [[1, 0]]);
    expectAt(result, 'minimum', 'r2', [[2, -Math.exp(-2)]], 1e-4);
    expectAt(result, 'root', 'r3', [[2, 0]]);
    expectAt(result, 'maximum', 'r3', [[3, Math.exp(-3)]], 1e-4);
    // (1 - x) e^(-x) = (x - 2) e^(-x) at 1.5.
    expectAt(result, 'intersection', 'r2,r3', [[1.5, -0.5 * Math.exp(-1.5)]]);
  });

  it('f, f\' and f\'\' of sin(x)/x', () => {
    const result = run(['f(x)=sin(x)/x', "y=f'(x)", "y=f''(x)"]);
    finished(result);
    // tan x = x. Not zero itself: f has no value there, and so no slope.
    expectAt(result, 'root', 'r2', [-7.725, -4.493, 4.493, 7.725].map(near => [zero(x => Math.tan(x) - x, near), 0] as const));
    // (2 - x^2) sin x = 2x cos x.
    expectAt(result, 'root', 'r3', [-9.206, -5.94, -2.082, 2.082, 5.94, 9.206].map(near => [zero(x => (2 - x * x) * Math.sin(x) - 2 * x * Math.cos(x), near), 0] as const));
  });

  it('f, f\' and f\'\' of ln(x^2 + 1)', () => {
    const result = run(['f(x)=ln(x^2+1)', "y=f'(x)", "y=f''(x)"]);
    finished(result);
    expectAt(result, 'root', 'r2', [[0, 0]]);
    expectAt(result, 'minimum', 'r2', [[-1, -1]], 1e-4);
    expectAt(result, 'maximum', 'r2', [[1, 1]], 1e-4);
    expectAt(result, 'root', 'r3', [[-1, 0], [1, 0]]);
    expectAt(result, 'maximum', 'r3', [[0, 2]], 1e-4);
    expectAt(result, 'minimum', 'r3', [[-Math.sqrt(3), -0.25], [Math.sqrt(3), -0.25]], 1e-4);
  });

  it('the zeros of a second derivative are there in a narrow view too, where it does not settle for columns around them', () => {
    // The function's own value does not settle within about 0.0035 of the zero, whatever the view.
    const r = Math.sqrt(2 / 3);
    for (const view of [{ xMin: -5, xMax: 5, yMin: -2.9, yMax: 2.9 }, { xMin: -1.5, xMax: 1.5, yMin: -1, yMax: 1 }, { xMin: 0.5, xMax: 1.5, yMin: -0.5, yMax: 0.5 }]) {
      const ln = run(['f(x)=ln(x^2+1)', "y=f'(x)", "y=f''(x)"], view, { chosen: 'r3' });
      expectAt(ln, 'root', 'r3', [[-1, 0], [1, 0]].filter(([x]) => x! > view.xMin && x! < view.xMax) as [number, number][]);
      const quartic = run(['f(x)=x^4-4x^2+x', "y=f''(x)"], view, { chosen: 'r2' });
      expectAt(quartic, 'root', 'r2', [[-r, 0], [r, 0]].filter(([x]) => x! > view.xMin && x! < view.xMax) as [number, number][]);
    }
  }, 30_000);

  it('where the drawing leaves a gap around the zero, the zero is known to that gap and printed with as few digits', () => {
    // A column wide: 0.8164966 is 0.8165 to a column of this view.
    const near = run(['f(x)=x^4-4x^2+x', "y=f''(x)"], { xMin: 0.81, xMax: 0.82, yMin: -0.05, yMax: 0.05 }, { chosen: 'r2' });
    const [root] = of(near, 'root', 'r2');
    expect(Math.abs(root!.x - Math.sqrt(2 / 3))).toBeLessThanOrEqual(root!.xError);
    expect(root!.xError).toBeLessThanOrEqual(0.01 / 720 + 1e-12);
    expect(root!.xText).toBe('0.8165');
    // Five columns wide.
    const wide = run(['f(x)=ln(x^2+1)', "y=f''(x)"], { xMin: 0.7, xMax: 1.1, yMin: -0.1, yMax: 0.1 }, { chosen: 'r2' });
    const [one] = of(wide, 'root', 'r2');
    expect(Math.abs(one!.x - 1)).toBeLessThanOrEqual(one!.xError);
    expect(one!.xError).toBeLessThanOrEqual(8 * 0.4 / 720);
    expect(one!.xText).toBe('1');
    // A pole and a jump through zero have none.
    expect(of(run(['f(x)=ln(abs(x))', "y=f'(x)"]), 'root', 'r2')).toEqual([]);
    expect(of(run(['derivative(abs(x), x)']), 'root')).toEqual([]);
  }, 30_000);

  it('a second derivative that only touches zero has one point there, a root and a minimum', () => {
    // f = x^4/12 + x^2: f'' = x^2 + 2 has none; f = x^4/12: f'' = x^2 touches zero at 0.
    const result = run(['f(x)=x^4/12', "y=f''(x)"]);
    finished(result);
    const at = result.points.filter(point => point.ids.join() === 'r2');
    expect(at.map(point => point.kinds.join('+'))).toEqual(['root+minimum']);
    expect(at[0]).toMatchObject({ y: 0, touch: true });
    expect(Math.abs(at[0]!.x)).toBeLessThanOrEqual(at[0]!.xError);
    expect(at[0]!.xError).toBeLessThan(1e-3);
  });

  it('a second derivative that is zero everywhere is not a chain of roots', () => {
    const result = run(['f(x)=3x+1', "y=f''(x)"]);
    // Only where it crosses the y axis, as any level line has.
    expect(result.points.filter(point => point.ids.includes('r2')).map(point => `${point.kinds.join('+')} (${point.xText}, ${point.yText})`)).toEqual(['intercept (0, 0)']);
  });

  it('the derivative of an accumulation function has its zeros around the middle of the view first, and says when there are more', () => {
    // g' = cos(x^2): zero where x^2 is an odd multiple of pi/2. One value of g' itself costs up to a hundred thousand steps.
    const result = run(['g(x)=integral(cos(t^2),0,x)', "y=g'(x)"]);
    const roots = of(result, 'root', 'r2').sort((a, b) => a.x - b.x);
    expect(roots.length).toBeGreaterThanOrEqual(8);
    expect(Math.abs(roots[0]!.x + roots[roots.length - 1]!.x)).toBeLessThan(0.5);
    for (const root of roots) {
      const k = Math.round((root.x ** 2 - Math.PI / 2) / Math.PI);
      expect(Math.abs(Math.abs(root.x) - Math.sqrt(Math.PI / 2 + k * Math.PI))).toBeLessThanOrEqual(root.xError + 1e-12);
      expect(root.xError).toBeLessThanOrEqual(1e-9);
    }
    expect(result.notes).toContainEqual({ kind: 'more', ids: ['r2'], what: 'roots' });
    // In a view with a few of them, all are there and nothing is left to say.
    const near = run(['g(x)=integral(cos(t^2),0,x)', "y=g'(x)"], { xMin: -3, xMax: 3, yMin: -2, yMax: 2 });
    finished(near);
    expect(near.notes.filter(note => note.kind === 'more')).toEqual([]);
    expectAt(near, 'root', 'r2', [-2.8025, -2.1708, -1.2533, 1.2533, 2.1708, 2.8025].map(x => [Math.sign(x) * Math.sqrt(Math.PI / 2 + Math.round((x * x - Math.PI / 2) / Math.PI) * Math.PI), 0] as const));
  }, 30_000);

  it('a crossing that is flat has its root, known as far as the values on both sides stand clear', () => {
    const result = run(['derivative(x^6/6, x)']);
    const roots = of(result, 'root');
    expect(roots.map(point => point.xText)).toEqual(['0']);
    expect(roots[0]!.xError).toBeLessThan(0.028);
    expect(result.holes).toEqual([]);
  });

  it('the end of an accumulation curve is a point with the value the function has there', () => {
    // The integrand sqrt(1 + t^3) ends at -1; h(-1) = -0.841309263...
    const result = run(['h(x)=integral(sqrt(1+t^3),0,x)']);
    finished(result);
    const [end] = of(result, 'endpoint');
    expect(end).toMatchObject({ xText: '-1', x: -1 });
    expect(Math.abs(end!.y + 0.8413092632)).toBeLessThanOrEqual(end!.yError);
    expect(end!.yError).toBeLessThan(1e-5);
    expect(end!.yText).toMatch(/^-0\.84131?/);
    expect(result.holes).toEqual([]);
    // An end that is no round number is printed to what it is known to, inside the domain.
    const circle = run(['integral(sqrt(3-t^2),0,x)']);
    const ends = of(circle, 'endpoint').sort((a, b) => a.x - b.x);
    expect(ends.map(point => point.xText)).toEqual(['-1.732', '1.732']);
    for (const point of ends) {
      expect(Math.abs(Math.abs(point.x) - Math.sqrt(3))).toBeLessThanOrEqual(point.xError);
      expect(Math.abs(Math.abs(point.y) - 3 * Math.PI / 4)).toBeLessThanOrEqual(point.yError + 1e-4);
    }
    // Where the integrand starts at zero, the end is a root too.
    expect(run(['integral(sqrt(t),0,x)']).points.map(point => `${point.kinds.join('+')} (${point.xText}, ${point.yText})`)).toEqual(['root+endpoint (0, 0)']);
  });

  it('a derivative that ends where its function does has an open end there: a ring, not a point beside it', () => {
    const result = run(['f(x)=(x-1)^(3/2)', "y=f'(x)"]);
    expect(of(result, 'endpoint', 'r2')).toEqual([]);
    expect(result.notes).toContainEqual({ kind: 'gap', ids: ['r2'], at: 1, atText: '1' });
    expect(result.holes.map(hole => `${hole.id} ${hole.xText}`)).toEqual(['r2 1']);
  });

  it('a stretch along zero is said once, with its rounding, and has no ring where the derivative only does not settle', () => {
    const result = run(['f(x)=3x+1', "y=f''(x)"]);
    expect(result.notes.filter(note => note.ids.includes('r2'))).toEqual([{ kind: 'zero', ids: ['r2'], from: -10, to: 10, fromText: '-10', toText: '10' }]);
    expect(result.holes).toEqual([]);
    const half = run(['integral(abs(t)-t,0,x)']);
    expect(half.notes).toMatchObject([{ kind: 'zero', fromText: '0', toText: '10' }]);
  });

  it('the chosen row is not kept waiting by the others: nine rows, three of them second derivatives', () => {
    const rows = ['f(x)=x e^(-x)', "y=f'(x)", "y=f''(x)", 'g(x)=sin(x)/x', "y=g'(x)", "y=g''(x)", 'h(x)=ln(x^2+1)', "y=h'(x)", "y=h''(x)"];
    for (const chosen of ['r3', 'r6', 'r9']) {
      const result = run(rows, VIEW, { chosen });
      expect(result.notes.filter(note => (note.kind === 'unfinished' || note.kind === 'unresolved') && note.ids.includes(chosen)), chosen).toEqual([]);
      expect(of(result, 'root', chosen).length, chosen).toBeGreaterThan(0);
    }
  }, 120_000);
});

describe('the same path typed twice (#720, K10)', () => {
  it('is not a chain of meeting points: only where the curve crosses itself', () => {
    // (t^2, t^3 - t) passes (1, 0) at t = -1 and at t = 1.
    for (const rows of [['(t^2, t^3-t)', '(t^2, t^3-t) : -2<=t<=2'], ['(t^2, t^3-t) : -2<=t<=2', '(t^2, t^3-t) : -1.5<=t<=1.7']]) {
      const result = run(rows, { xMin: -3, xMax: 5, yMin: -3, yMax: 3 });
      const points = meets(result);
      expect(points.map(point => [+point.x.toFixed(6) + 0, +point.y.toFixed(6) + 0]), rows.join(' ; ')).toEqual([[1, 0]]);
    }
  });

  it('two paths that do cross keep their points', () => {
    // The circle of radius 2 and the line y = x as paths; a cardioid and a circle.
    const cross = meets(run(['(2cos(t), 2sin(t))', '(t, t) : -3<=t<=3'], { xMin: -4, xMax: 4, yMin: -3, yMax: 3 }));
    expect(cross.map(point => +point.x.toFixed(6))).toEqual([-1.414214, 1.414214]);
    const rose = meets(run(['r=2+2cos(theta)', 'r=3sin(theta)'], { xMin: -3, xMax: 5, yMin: -2.5, yMax: 3.2 }));
    expect(rose.length).toBeGreaterThanOrEqual(2);
  });
});

describe('what a point is called (#720, K12)', () => {
  it('a relation meets the x axis at its x-intercepts; a function has roots', () => {
    const circle = run(['x^2+y^2=25']);
    const cut = of(circle, 'root').sort((a, b) => a.x - b.x);
    expect(cut.map(point => pointName(point, () => 'x^2+y^2=25', true))).toEqual(['X-intercept of x^2+y^2=25', 'X-intercept of x^2+y^2=25']);
    expect(of(circle, 'intercept').map(point => pointName(point, () => 'x^2+y^2=25', true))).toEqual(['Y-intercept of x^2+y^2=25', 'Y-intercept of x^2+y^2=25']);
    const [root] = of(run(['x-3']), 'root');
    expect(pointName(root!, () => 'x-3')).toBe('Root of x-3');
  });
});
