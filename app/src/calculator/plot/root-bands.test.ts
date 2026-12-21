import { describe, expect, it } from 'vitest';
import { finish } from '../scheduler';
import { compileFunction } from './compile';
import { pointsJob } from './points';
import { sampleFunction } from './sampler';

const DEFAULT = { xMin: -10, xMax: 10, yMin: -10, yMax: 10 };
const EVERY = Array.from({ length: 1141 }, (_, index) => 160 + index);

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
  const fn = compileFunction({ id: 'f', text }, 0, 'radians');
  if (!fn.ok) throw new Error('compile');
  for (const columns of [160, 261, 533, 800, 1300]) {
    const spec = { view: DEFAULT, columns, height: 400 };
    const curve = finish(sampleFunction(fn, spec));
    const { notes } = finish(pointsJob([fn], [{
      id: fn.id, label: fn.label, text, curve, relation: null, failure: null, reason: 'plotted',
    }], spec));
    expect(notes).toEqual([expect.objectContaining({ kind: 'zero', fromText: String(from), toText: String(to) })]);
  }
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
