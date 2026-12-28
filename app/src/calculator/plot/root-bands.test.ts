import { describe, expect, it } from 'vitest';
import { finish } from '../scheduler';
import { compileFunction } from './compile';
import { pointsJob } from './points';
import { pointNoteText, shownBy } from './points-text';
import { sampleFunction } from './sampler';

const DEFAULT = { xMin: -10, xMax: 10, yMin: -10, yMax: 10 };
const EVERY = Array.from({ length: 1141 }, (_, index) => 160 + index);

function plot(text: string, columns: number, view = DEFAULT) {
  const fn = compileFunction({ id: 'f', text }, 0, 'radians');
  if (!fn.ok) throw new Error('compile');
  const spec = { view, columns, height: 400 };
  const curve = finish(sampleFunction(fn, spec));
  return finish(pointsJob([fn], [{
    id: fn.id, label: fn.label, text, curve, relation: null, failure: null, reason: 'plotted',
  }], spec));
}

// Each expanded polynomial has precisely one exact zero at x = 1.
describe.each([
  'x^2-2*x+1',
  'x^3-3*x^2+3*x-1',
  'x^4-4*x^3+6*x^2-4*x+1',
  'x^5-5*x^4+10*x^3-10*x^2+5*x-1',
])('expanded multiple root of %s', text => {
  it.each([[0.99, 1.01], [0.5, 1.5], [0, 2]])('contains the unique root in [%s, %s] at every width', (xMin, xMax) => {
    const fn = compileFunction({ id: 'f', text }, 0, 'radians');
    if (!fn.ok) throw new Error('compile');
    const problems: string[] = [];
    for (const columns of EVERY) {
      const spec = { view: { ...DEFAULT, xMin, xMax }, columns, height: 400 };
      const curve = finish(sampleFunction(fn, spec));
      const { points, notes } = finish(pointsJob([fn], [{
        id: fn.id, label: fn.label, text, curve, relation: null, failure: null, reason: 'plotted',
      }], spec));
      const roots = points.filter(point => point.kinds.includes('root'));
      const bands = notes.filter(note => note.kind === 'rootBand' || note.kind === 'zero');
      if (roots.some(root => Math.abs(root.x - 1) > root.xError) ||
        bands.some(band => band.from > 1 || band.to < 1) || (!roots.length && !bands.length)) {
        if (problems.length < 8) problems.push(`${columns}: ${JSON.stringify({ roots, notes })}`);
      }
    }
    expect(problems).toEqual([]);
  }, 120_000);
});

describe('root bands preserve ordinary graph behavior', () => {
  it.each([
    ['1-cos(x)', [-2 * Math.PI, 0, 2 * Math.PI]],
    ['cos(x)+1', [-3 * Math.PI, -Math.PI, Math.PI, 3 * Math.PI]],
    ['sin(x)-1', [-3 * Math.PI / 2, Math.PI / 2, 5 * Math.PI / 2]],
    ['x^2-18*x+81', [9]],
    ['10-10*cos(x/10)', [0]],
  ] as const)('locates the touches of %s at every width', (text, expected) => {
    const fn = compileFunction({ id: 'f', text }, 0, 'radians');
    if (!fn.ok) throw new Error('compile');
    const failures: number[] = [];
    for (const columns of EVERY) {
      const spec = { view: DEFAULT, columns, height: 400 };
      const curve = finish(sampleFunction(fn, spec));
      const { points, notes } = finish(pointsJob([fn], [{
        id: fn.id, label: fn.label, text, curve, relation: null, failure: null, reason: 'plotted',
      }], spec));
      if (!expected.every(x => points.some(point => point.kinds.includes('root') && Math.abs(point.x - x) <= point.xError) ||
        notes.some(note => note.kind === 'rootBand' && note.from <= x && note.to >= x))) failures.push(columns);
    }
    expect(failures.slice(0, 8)).toEqual([]);
  }, 120_000);
});

it.each([
  ['abs(x-1)-(x-1)', 1, 10],
  ['max(x,0.5)-0.5', -10, 0.5],
  ['floor(x)/2-0.5', 1, 2],
  ['5*floor(x)-15', 3, 4],
] as const)('keeps the exact zero stretch of %s', (text, from, to) => {
  for (const columns of [160, 261, 533, 800, 1300]) {
    const { notes } = plot(text, columns);
    expect(notes).toEqual([expect.objectContaining({ kind: 'zero', fromText: String(from), toText: String(to) })]);
  }
});

it.each([
  ['(x^3-3*x^2+3*x-1)^(1/3)', 160, 0.99, 1.01, 1],
  ['(x^3-3*x^2+3*x-1)^(1/3)', 261, 0.99, 1.01, 1],
  ['(x^3-3*x^2+3*x-1)^(4/3)', 160, 0.99, 1.01, 1],
  ['(x^3-3*x^2+3*x-1)^(5/3)', 160, 0.99, 1.01, 1],
] as const)('brackets the unique root of %s at %s columns', (text, columns, xMin, xMax, root) => {
  const { points, notes } = plot(text, columns, { ...DEFAULT, xMin, xMax });
  expect(points.filter(point => shownBy('roots', point))).toEqual([]);
  const bands = notes.filter(note => note.kind === 'rootBand');
  expect(bands).toHaveLength(1);
  const [band] = bands;
  expect(band!.from).toBeLessThan(root);
  expect(band!.to).toBeGreaterThan(root);
  expect(band!.unresolved).toBe(false);
});

it.each(['(x^3-3*x^2+3*x-1)^0.5', '(x^3-3*x^2+3*x-1)^(-1/3)', '(x^3-3*x^2+3*x-1)^(4/3)+1e-12'])(
  'does not certify a root from ambiguous power samples of %s', text => {
    const { points, notes } = plot(text, 160, { ...DEFAULT, xMin: 0.99, xMax: 1.01 });
    expect(points.filter(point => shownBy('roots', point))).toEqual([]);
    expect(notes.filter(note => note.kind === 'rootBand' && !note.unresolved)).toEqual([]);
  }
);

it('keeps reliable power crossings and an exact domain endpoint', () => {
  const crossings = plot('x^(4/3)-1', 800, { ...DEFAULT, xMin: -2, xMax: 2 });
  expect(crossings.points.filter(point => shownBy('roots', point)).map(point => point.x)).toEqual([-1, 1]);
  const inverse = plot('(0.1*x)^(-1-1)-1', 800, { ...DEFAULT, xMin: -20, xMax: 20 });
  expect(inverse.points.filter(point => shownBy('roots', point)).map(point => point.x)).toEqual([-10, 10]);
  const endpoint = plot('(x-1)^0.5', 160, { ...DEFAULT, xMin: 0.99, xMax: 1.01 });
  expect(endpoint.points.filter(point => shownBy('roots', point))).toEqual([
    expect.objectContaining({ x: 1, kinds: ['root', 'endpoint'] }),
  ]);
});

it.each([
  ['(x-0.1)^0.5', 'sqrt(x-0.1)', [0.1]],
  ['(3-x^2)^(1/2)', 'sqrt(3-x^2)', [-Math.sqrt(3), Math.sqrt(3)]],
] as const)('reports the same domain endpoint roots for %s and %s', (power, sqrt, expected) => {
  for (const columns of [160, 261, 533, 800, 1300]) {
    const { points, notes } = plot(power, columns);
    const roots = points.filter(point => shownBy('roots', point));
    expect(roots.map(point => point.xText)).toEqual(
      plot(sqrt, columns).points.filter(point => shownBy('roots', point)).map(point => point.xText),
    );
    expect(roots).toHaveLength(expected.length);
    for (const [index, point] of roots.entries()) {
      expect(point.kinds).toEqual(['root', 'endpoint']);
      expect(Math.abs(point.x - expected[index]!)).toBeLessThanOrEqual(point.xError);
    }
    expect(notes).toEqual([]);
  }
});

it.each([
  '(x-(1+1e-16-0.9))^0.5', // The exact endpoint is 0.1000000000000001, beyond the sampled x tolerance.
  '(x-0.1)^0.5+1e-9', // The domain ends near 0.1, where the function remains above zero.
])('keeps the endpoint root unresolved for %s', text => {
  for (const columns of [160, 800, 1300]) {
    const { points, notes } = plot(text, columns);
    expect(points.filter(point => shownBy('roots', point))).toEqual([]);
    expect(notes).toEqual([expect.objectContaining({ kind: 'unresolved' })]);
  }
});

it('does not report a resolved root at the removable hole at any width', () => {
  const failures: number[] = [];
  for (const columns of EVERY) {
    const { points, notes } = plot('(x^2-6*x+9)/(x-3)', columns);
    if (points.some(point => shownBy('roots', point)) || notes.some(note => note.kind === 'rootBand' && !note.unresolved)) failures.push(columns);
  }
  expect(failures.slice(0, 20)).toEqual([]);
  expect(plot('(x^2-6*x+9)/(x-3)', 980).notes).toContainEqual({ kind: 'gap', ids: ['f'], at: 3, atText: '3' });
}, 120_000);

it.each([
  ['cos(x)+1', [-3 * Math.PI, -Math.PI, Math.PI, 3 * Math.PI], ['root', 'minimum']],
  ['sin(10*x)^2', Array.from({ length: 63 }, (_, k) => (k - 31) * Math.PI / 10), ['root', 'minimum']],
  ['x-0.0001', [0.0001], ['root']],
  ['x-1/3', [1 / 3], ['root']],
] as const)('has a dot at every zero of %s that rounding hides in a band too narrow to see (#720)', (text, expected, kinds) => {
  for (const columns of [160, 343, 800]) {
    const { points, notes } = plot(text, columns);
    const roots = points.filter(point => shownBy('roots', point));
    expect(roots.map(point => point.kinds)).toEqual(expected.map(() => kinds));
    for (const [index, root] of roots.entries()) expect(Math.abs(root.x - expected[index]!)).toBeLessThanOrEqual(root.xError + 1e-15);
    expect(notes).toEqual([]);
  }
});

it('has a dot at the one zero of nthroot(x,3)+100, a million away', () => {
  const { points, notes } = plot('nthroot(x,3)+100', 800, { ...DEFAULT, xMin: -1000001, xMax: -999999 });
  expect(points).toMatchObject([{ kinds: ['root'], xText: '-1000000' }]);
  expect(Math.abs(points[0]!.x + 1e6)).toBeLessThanOrEqual(points[0]!.xError);
  expect(notes).toEqual([]);
});

it.each([['x^3-3*x^2+3*x-1', 0.99, 1.01, 1e-4], ['x^5-5*x^4+10*x^3-10*x^2+5*x-1', -10, 10, 0.01]] as const)(
  'prints tight outward endpoints for %s', (text, xMin, xMax, maxWidth) => {
    const view = { ...DEFAULT, xMin, xMax };
    const band = plot(text, 800, view).notes.find(note => note.kind === 'rootBand')!;
    expect(band).toBeDefined();
    const match = /between ([\de.+-]+) and ([\de.+-]+)\.$/.exec(pointNoteText(band, () => 'y1', view, 800))!;
    expect(match).not.toBeNull();
    const [, lower, upper] = match.map(Number);
    expect(lower).toBeLessThanOrEqual(band.from);
    expect(upper).toBeGreaterThanOrEqual(band.to);
    expect(upper! - lower!).toBeLessThan(maxWidth);
  }
);

it.each([
  ['max(x,0.1)-0.1', -10, 10, '-10', '0.1'],
  ['max(x,0.1)-0.10', -10, 10, '-10', '0.1'],
  ['max(x,.100)-01.0E-01', -10, 10, '-10', '0.1'],
  ['floor(x)/3-1/3', -10, 10, '1', '2'],
  ['abs(x+1)-(x+1)', 0.1, 1.1, '0.1', '1.1'],
] as const)('keeps the exact zero stretch after cancellation in %s', (text, xMin, xMax, fromText, toText) => {
  const { notes } = plot(text, 800, { ...DEFAULT, xMin, xMax });
  expect(notes).toEqual([expect.objectContaining({ kind: 'zero', fromText, toText })]);
});

it('keeps a stretch uncertain when distinct decimal spellings round to the same double', () => {
  const { notes } = plot('max(x,0.1)-0.10000000000000001', 800);
  expect(notes).toEqual([expect.objectContaining({ kind: 'rootBand', unresolved: true })]);
});

it('marks the band being refined when the points budget runs out', () => {
  const { points, notes } = plot('sin(30*x)^2', 175);
  expect(notes.some(note => note.kind === 'unfinished')).toBe(true);
  const unresolved = notes.filter(note => note.kind === 'rootBand').filter(note => note.unresolved);
  expect(unresolved).toHaveLength(1);
  const [band] = unresolved;
  expect(points.some(point => shownBy('roots', point) && point.x >= band!.from && point.x <= band!.to)).toBe(false);
});

it.each([
  ['1/x', [0]], ['1/(x-0.3)', [0.3]], ['tan(x)', [-Math.PI / 2, Math.PI / 2]],
  ['tan(x-0.3)', [0.3 - Math.PI / 2, 0.3 + Math.PI / 2]],
  ['floor(x)', [-1, 1]], ['floor(x-0.3)-0.5', [0.3, 1.3]],
] as const)('keeps poles and jumps of %s out of root bands', (text, discontinuities) => {
  const fn = compileFunction({ id: 'f', text }, 0, 'radians');
  if (!fn.ok) throw new Error('compile');
  for (const columns of [160, 261, 533, 800, 1300]) {
    const spec = { view: { ...DEFAULT, xMin: -2, xMax: 2 }, columns, height: 400 };
    const curve = finish(sampleFunction(fn, spec));
    const { points, notes } = finish(pointsJob([fn], [{
      id: fn.id, label: fn.label, text, curve, relation: null, failure: null, reason: 'plotted',
    }], spec));
    for (const x of discontinuities) {
      expect(points.some(point => point.kinds.includes('root') && Math.abs(point.x - x) <= point.xError)).toBe(false);
      expect(notes.some(note => note.kind === 'rootBand' && note.from <= x && note.to >= x)).toBe(false);
    }
  }
});
