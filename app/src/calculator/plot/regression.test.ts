import { beforeAll, describe, expect, it } from 'vitest';
import { finish } from '../scheduler';
import { compileFunction } from './compile';
import { pointsJob } from './points';
import { sampleFunction, type Curve } from './sampler';
import type { Viewport } from './viewport';

/**
 * The regression corpus of #348 (round 5): every function the judges named, run at every width (or every few), with what an
 * ordinary function must do. Each group is a list of problems that must be empty. It sits beside sweep.test.ts, which keeps the
 * invariants; this keeps the cases. A fix for one class of function that breaks another shows up here.
 */
const DEFAULT: Viewport = { xMin: -10, xMax: 10, yMin: -10, yMax: 10 };
const tall = (half: number): Viewport => ({ xMin: -10, xMax: 10, yMin: -half, yMax: half });
const range = (from: number, to: number, step = 1): number[] => { const out: number[] = []; for (let value = from; value <= to; value += step) out.push(value); return out; };
const EVERY = range(160, 1300);

interface Result { readonly curve: Curve; readonly valueAt: (x: number) => number | undefined; readonly dx: number; readonly scale: number }
function sample(text: string, view: Viewport, columns: number, height = 400): Result {
  const fn = compileFunction({ id: 'f', text }, 0, 'radians');
  if (!fn.ok) throw new Error(`cannot compile ${text}`);
  const curve = finish(sampleFunction(fn, { view, columns, height }));
  const valueAt = (x: number): number | undefined => { const value = fn.valueAt(x); return typeof value === 'number' ? value : undefined; };
  return { curve, valueAt, dx: (view.xMax - view.xMin) / columns, scale: height / (view.yMax - view.yMin) };
}
const caveat = (curve: Curve): boolean => curve.coarse || curve.unresolved.length > 0;
const near = (values: readonly number[], wanted: number, tolerance: number): boolean => values.some(value => Math.abs(value - wanted) <= tolerance);

/** Runs `check` for every (width, height) and collects what it reports. */
function sweep(text: string, view: Viewport, widths: readonly number[], heights: readonly number[], check: (r: Result, at: string) => string | null): string[] {
  const problems: string[] = [];
  for (const height of heights) for (const columns of widths) {
    const result = sample(text, view, columns, height);
    const message = check(result, `${text} on y +-${view.yMax}, ${columns}x${height}`);
    if (message) problems.push(`${text} on x [${view.xMin}, ${view.xMax}] y [${view.yMin}, ${view.yMax}], ${columns}x${height}: ${message}`);
  }
  return problems;
}

describe('C1: continuous roots are not cut (every width)', () => {
  const cases: [string, number][] = [
    ['x^3-3x^2+3x-1', 1], ['x^3-6x^2+12x-8', 2], ['x^3+3x^2+3x+1', -1], ['8x^3-12x^2+6x-1', 0.5], ['x^3-9x^2+27x-27', 3],
    ['x^5-5x^4+10x^3-10x^2+5x-1', 1], ['exp(x)-1-x-x^2/2', 0], ['nthroot(x-0.3,3)', 0.3], ['(x-1)^(1/3)', 1]
  ];
  for (const [text, root] of cases) {
    it(`${text} is one piece through its root at ${root}, lists it, and has no break there`, () => {
      const problems = sweep(text, DEFAULT, EVERY, [400], ({ curve, dx }) => {
        if (!near(curve.roots, root, dx)) return `root ${root} not listed: ${curve.roots}`;
        if (near(curve.breaks, root, 2 * dx)) return `breaks at the root: ${curve.breaks}`;
        if (curve.coarse) return 'coarse';
        return null;
      });
      expect(problems.slice(0, 12)).toEqual([]);
    }, 300_000);
  }
});

describe('C2: corner touches are found (every width)', () => {
  const sqrt2 = Math.SQRT2;
  const cases: [string, number[], Viewport?][] = [
    ['abs(x-3)', [3]], ['abs(x+1)', [-1]], ['abs(2x-5)', [2.5]], ['2*abs(x-3)', [3]], ['abs(3x+1)', [-1 / 3]],
    ['abs(x^2-4)', [-2, 2]], ['abs(x^2-2)', [-sqrt2, sqrt2]], ['abs(sin(x))', range(-3, 3).map(k => k * Math.PI)], ['abs(ln(x))', [1]],
    ['max(x-1,1-x)', [1]], ['abs(x-3)', [3], tall(1000)]
  ];
  for (const [text, roots, view] of cases) {
    it(`${text}${view ? ' at y +-1000' : ''} lists ${roots.length === 1 ? 'its root' : 'every root'}`, () => {
      const problems = sweep(text, view ?? DEFAULT, EVERY, [400], ({ curve, dx }) => {
        const missing = roots.filter(root => !near(curve.roots, root, Math.max(dx, 1e-6)));
        return missing.length ? `missing ${missing.join(', ')}: ${curve.roots}` : null;
      });
      expect(problems.slice(0, 12)).toEqual([]);
    }, 300_000);
  }
});

describe('C3: no false touch (every 7th width)', () => {
  const widths = range(160, 1300, 7);
  for (const base of ['(x-1)^2', 'abs(x-3)', 'abs(3x+1)']) {
    it(`${base} + c never reaches zero for c of 1e-4 to 1e-14, at y +-10, 1e3 and 1e9`, () => {
      const problems: string[] = [];
      for (const c of ['1e-4', '1e-8', '1e-12', '1e-14']) for (const half of [10, 1e3, 1e9]) {
        problems.push(...sweep(`${base}+${c}`, tall(half), widths, [400], ({ curve }) => (curve.roots.length || curve.zeroSpans.length ? `roots ${curve.roots}, zero spans ${curve.zeroSpans.length}` : null)));
      }
      expect(problems.slice(0, 12)).toEqual([]);
    }, 300_000);
  }
});

describe('C4: touches are kept (every width)', () => {
  const cases: [string, number[]][] = [
    ['(x-1)^2', [1]], ['x^2-2x+1', [1]], ['x^2', [0]], ['(x-pi)^2', [Math.PI]], ['(x-0.3)^2', [0.3]], ['-(x-2)^2', [2]], ['(x-1)^4', [1]],
    ['cos(x)+1', [-3 * Math.PI, -Math.PI, Math.PI, 3 * Math.PI]], ['sin(x)^2', range(-3, 3).map(k => k * Math.PI)]
  ];
  for (const [text, roots] of cases) {
    it(`${text} lists exactly ${roots.length === 1 ? 'its touching root' : 'its touching roots'}`, () => {
      const problems = sweep(text, DEFAULT, EVERY, [400], ({ curve, dx }) => {
        const tolerance = Math.max(dx / 4, 1e-6);
        if (curve.roots.length !== roots.length || !roots.every(root => near(curve.roots, root, tolerance))) return `roots ${curve.roots}`;
        return null;
      });
      expect(problems.slice(0, 12)).toEqual([]);
    }, 300_000);
  }
});

describe('C5: steps are breaks with no root', () => {
  const SIZES = [160, 320, 601, 800, 1203];
  const cases: [string, Viewport][] = [
    ['floor(x)-1e-7', tall(1e3)], ['floor(x)-1e-7', tall(1e6)], ['floor(x)-1e-7', tall(1e9)], ['floor(x)/1000-0.0005', tall(1e3)],
    ['floor(x)-0.5', tall(1e5)], ['x-0.3+0.002*floor(x-0.3)+0.001', tall(1e3)], ['abs(x-0.3)/(x-0.3)*1e-6', DEFAULT], ['abs(x-0.3)/(x-0.3)*1e-7', DEFAULT]
  ];
  it('lists no root for a jump across zero, at 5 sizes', () => {
    const problems: string[] = [];
    for (const [text, view] of cases) problems.push(...sweep(text, view, SIZES, [400], ({ curve }) => (curve.roots.length ? `roots ${curve.roots}` : null)));
    expect(problems.slice(0, 12)).toEqual([]);
  });
  it('lists no root for the same jumps at x of 1 +- 8e-10 (a deep zoom), at 800, 1000 and 1203 by 472', () => {
    const view = (half: number): Viewport => ({ xMin: 0.9999999992, xMax: 1.0000000008, yMin: -half, yMax: half });
    const problems = [
      ...sweep('floor(x)-1e-7', view(1e6), [800, 1000, 1203], [472], ({ curve }) => (curve.roots.length ? `roots ${curve.roots}` : null)),
      ...sweep('floor(x)/1000-0.0005', view(1e3), [800, 1000, 1203], [472], ({ curve }) => (curve.roots.length ? `roots ${curve.roots}` : null))
    ];
    expect(problems.slice(0, 12)).toEqual([]);
  });
});

describe('C6: snapping', () => {
  it('1-cos(x) reads -6.28319, 0, 6.28319 at every width, at heights 240, 400 and 452', () => {
    const problems = sweep('1-cos(x)', DEFAULT, EVERY, [240, 400, 452], ({ curve }) => {
      const [a, b, c] = curve.roots;
      return curve.roots.length === 3 && b === 0 && Math.abs(a! + 2 * Math.PI) < 1e-4 && Math.abs(c! - 2 * Math.PI) < 1e-4 ? null : `roots ${curve.roots}`;
    });
    expect(problems.slice(0, 12)).toEqual([]);
  }, 300_000);
  it('1e8*(x-1e-11) keeps its root near 1e-11 at every width', () => {
    const problems = sweep('1e8*(x-1e-11)', DEFAULT, EVERY, [400], ({ curve }) => (curve.roots.length === 1 && Math.abs(curve.roots[0]! - 1e-11) < 1e-12 ? null : `roots ${curve.roots}`));
    expect(problems.slice(0, 12)).toEqual([]);
  }, 300_000);
  it('10*(x-100000000.000491) on x [99999999.9, 100000000.1] reports a root that meets the acceptance rule', () => {
    const { curve, valueAt, scale } = sample('10*(x-100000000.000491)', { xMin: 99999999.9, xMax: 100000000.1, yMin: -10, yMax: 10 }, 800, 400);
    expect(curve.roots).toHaveLength(1);
    expect(Math.abs(valueAt(curve.roots[0]!)!) * scale).toBeLessThanOrEqual(1e-3);
    expect(Math.abs(curve.roots[0]! - 100000000.000491)).toBeLessThan(1e-6);
  });
  it('(x-0.0625)^2 reads 0.0625 at 320 and 321 columns', () => {
    for (const columns of [320, 321]) {
      const { curve } = sample('(x-0.0625)^2', DEFAULT, columns, 400);
      expect(curve.roots.map(root => Number(root.toPrecision(6))), `${columns} columns`).toEqual([0.0625]);
    }
  });
  it('tan(x) at 601 reads its root at 0, and floor(x) keeps its zero stretch', () => {
    expect(sample('tan(x)', DEFAULT, 601).curve.roots).toContain(0);
    const { curve } = sample('floor(x)', DEFAULT, 800);
    expect(curve.zeroSpans).toHaveLength(1);
    expect(curve.zeroSpans[0]![0]).toBe(0);
  });
});

describe('C7: undefined and ill-conditioned edges carry a caveat', () => {
  it('sin(1/x) at 408x400 on y +-60 and 471x400 on y +-40 says it is too fine', () => {
    const problems = [
      ...sweep('sin(1/x)', tall(60), [408], [400], ({ curve }) => (caveat(curve) ? null : 'has no caveat')),
      ...sweep('sin(1/x)', tall(40), [471], [400], ({ curve }) => (caveat(curve) ? null : 'has no caveat'))
    ];
    expect(problems.slice(0, 12)).toEqual([]);
  });
  for (const text of ['tan(x)', 'cos(x)', 'tan(2x)']) {
    for (const [name, xMin, xMax] of [['x of 0 to 1e9', 0, 1e9], ['x of -1e9 to 0', -1e9, 0]] as const) {
      for (const half of [10, 100]) {
        it(`${text} over ${name} at y +-${half} carries a caveat at every width (every third width at the other heights)`, () => {
          const view: Viewport = { xMin, xMax, yMin: -half, yMax: half };
          const problems = [
            ...sweep(text, view, EVERY, [400], ({ curve }) => (caveat(curve) ? null : 'has no caveat')),
            ...sweep(text, view, range(160, 1300, 3), [240, 452], ({ curve }) => (caveat(curve) ? null : 'has no caveat'))
          ];
          expect(problems.slice(0, 12)).toEqual([]);
        }, 300_000);
      }
    }
  }
});

describe('C8: negative controls get no caveat (381 widths)', () => {
  for (const text of ['ln(x)', 'sqrt(x)', '1/x', 'sqrt(4-x^2)', 'sin(x)/x', 'asin(x)', 'x^x', '1/(x^2-2)', 'x^2', 'sin(x)', 'x', 'exp(x)']) {
    it(`${text} is clean`, () => {
      const problems = sweep(text, DEFAULT, range(160, 1300, 3), [400], ({ curve }) => (caveat(curve) ? `coarse ${curve.coarse}, unresolved ${curve.unresolved}` : null));
      expect(problems.slice(0, 12)).toEqual([]);
    }, 300_000);
  }
});

describe('C9: continuous roots at zoomed views are not cut (round 6, Fable J1)', () => {
  const view = (xMin: number, xMax: number, half = 10): Viewport => ({ xMin, xMax, yMin: -half, yMax: half });
  const QUINTIC = 'x^5-5x^4+10x^3-10x^2+5x-1';
  const notCut = (root: number) => ({ curve, dx }: Result): string | null => {
    if (!near(curve.roots, root, dx)) return `root ${root} not listed: ${curve.roots}`;
    if (near(curve.breaks, root, 2 * dx)) return `breaks at the root: ${curve.breaks}`;
    if (curve.coarse || curve.unresolved.length) return `a caveat: coarse ${curve.coarse}, unresolved ${curve.unresolved}`;
    return null;
  };
  for (const [name, v] of [['x [-1, 3]', view(-1, 3)], ['x [-2, 3]', view(-2, 3)], ['x [-2, 4]', view(-2, 4)], ['x [-3, 3] y +-2', view(-3, 3, 2)]] as const) {
    it(`the quintic (x-1)^5 over ${name} lists its root and is not cut, at every 7th width`, () => {
      expect(sweep(QUINTIC, v, range(160, 1300, 7), [400], notCut(1)).slice(0, 12)).toEqual([]);
    }, 300_000);
  }
  it('the quintic over x [-1, 3] at 1203x472 lists its root', () => {
    expect(sweep(QUINTIC, view(-1, 3), [1203], [472], notCut(1))).toEqual([]);
  });
  it('(x-3)^3 expanded over x [2.9, 3.1] lists its root and is not cut, at every 7th width', () => {
    expect(sweep('x^3-9x^2+27x-27', view(2.9, 3.1), range(160, 1300, 7), [400], notCut(3)).slice(0, 12)).toEqual([]);
  });
});

describe('C10: a small step across zero on a slope is a break, not a root (round 6, Astra J1)', () => {
  const cut = ({ curve, dx }: Result): string | null => {
    if (curve.roots.length) return `roots ${curve.roots}`;
    if (!near(curve.breaks, 0.3, 2 * dx)) return `no break at 0.3: ${curve.breaks}`;
    const pieces = curve.segments.filter(segment => segment.length >= 4);
    if (pieces.length !== 2) return `${pieces.length} pieces`;
    return null;
  };
  const wide = (half: number): Viewport => ({ xMin: -half, xMax: half, yMin: -1000, yMax: 1000 });
  it('x-0.3+0.002*floor(x-0.3)+0.001 over x +-200 at 800x400, and over x +-250 at six widths', () => {
    const text = 'x-0.3+0.002*floor(x-0.3)+0.001';
    expect([...sweep(text, wide(200), [800], [400], cut), ...sweep(text, wide(250), [160, 320, 601, 800, 1203, 1300], [400], cut)]).toEqual([]);
  });
  it('x-0.3+0.00001*floor(x-0.3)+0.000005 on the default view', () => {
    expect(sweep('x-0.3+0.00001*floor(x-0.3)+0.000005', DEFAULT, [160, 320, 601, 800, 1203, 1300], [400], cut)).toEqual([]);
  });
});

describe('C11: a corner touch whose search collapses is still found (round 6, Astra J2)', () => {
  it('3*abs(x-9) lists its touch at 9 at every width 160-1300', () => {
    expect(sweep('3*abs(x-9)', DEFAULT, EVERY, [400], ({ curve, dx }) => (near(curve.roots, 9, Math.max(dx, 1e-6)) ? null : `roots ${curve.roots}`)).slice(0, 12)).toEqual([]);
  }, 300_000);
  it('3*abs(x-9)+1e-14 has no root at any width (a negative control)', () => {
    expect(sweep('3*abs(x-9)+1e-14', DEFAULT, EVERY, [400], ({ curve }) => (curve.roots.length ? `roots ${curve.roots}` : null)).slice(0, 12)).toEqual([]);
  }, 300_000);
});

describe('C12: tolerances scale with the function (round 7, Astra G1 and G2)', () => {
  const SEVENTH = range(160, 1300, 7);
  const cutAt03 = ({ curve, dx }: Result): string | null => {
    if (curve.roots.length) return `roots ${curve.roots}`;
    if (!near(curve.breaks, 0.3, 2 * dx)) return `no break at 0.3: ${curve.breaks}`;
    const pieces = curve.segments.filter(segment => segment.length >= 4);
    return pieces.length === 2 ? null : `${pieces.length} pieces`;
  };
  const noRoot = ({ curve }: Result): string | null => (curve.roots.length ? `roots ${curve.roots}` : null);
  it('1e-12 times a small jump on a slope is still a break with no root, on the default view at every 7th width', () => {
    expect(sweep('1e-12*(x-0.3+0.002*floor(x-0.3)+0.001)', DEFAULT, SEVENTH, [400], cutAt03).slice(0, 12)).toEqual([]);
  });
  it('1e12 times it is the same', () => {
    expect(sweep('1e12*(x-0.3+0.002*floor(x-0.3)+0.001)', { xMin: -10, xMax: 10, yMin: -1e13, yMax: 1e13 }, SEVENTH, [400], cutAt03).slice(0, 12)).toEqual([]);
  });
  it('a corner that stays above zero (100 |x - 9| + 1e-14, 1e4 |x - 9| + 1e-12) lists no root at every 7th width', () => {
    expect([
      ...sweep('100*abs(x-9)+1e-14', tall(1000), SEVENTH, [400], noRoot),
      ...sweep('10000*abs(x-9)+1e-12', tall(1e5), SEVENTH, [400], noRoot)
    ].slice(0, 12)).toEqual([]);
  });
  it('the corners that do reach zero keep their touch at any scale (1e-12 |x^2 - 2|, 1e12 |x^2 - 2|, 1e6 |sin(x)|)', () => {
    const problems: string[] = [];
    for (const c of ['1e-12', '1e6', '1e12']) {
      const half = 10 * Number(c);
      problems.push(...sweep(`${c}*abs(x^2-2)`, tall(half), SEVENTH, [400], ({ curve, dx }) => (near(curve.roots, Math.SQRT2, dx) && near(curve.roots, -Math.SQRT2, dx) ? null : `roots ${curve.roots}`)));
      problems.push(...sweep(`${c}*abs(sin(x))`, tall(half), SEVENTH, [400], ({ curve, dx }) => (range(-3, 3).every(k => near(curve.roots, k * Math.PI, Math.max(dx, 1e-6))) ? null : `roots ${curve.roots}`)));
    }
    expect(problems.slice(0, 12)).toEqual([]);
  }, 300_000);
});

describe('C13: a touch whose residual is the same at every double beside it, and one between two doubles (round 8, Astra)', () => {
  const lists = (root: number) => ({ curve, dx }: Result): string | null => (near(curve.roots, root, Math.max(dx, 1e-6)) ? null : `roots ${curve.roots}`);
  const cases: [string, number, number, number, number][] = [
    ['x^2-6*x+9', 3, 819, 472, 3], ['x^2-10*x+25', 5, 603, 374, 5], ['x^2+6*x+9', -3, 498, 309, -3], ['exp(x)-1-x', 0, 671, 416, 0], ['abs(exp(x)-3)', Math.log(3), 620, 385, Math.log(3)]
  ];
  for (const [text, root, columns, height] of cases) {
    it(`${text} lists its root at ${columns}x${height}`, () => {
      expect(sweep(text, DEFAULT, [columns], [height], lists(root))).toEqual([]);
    });
  }
  it('the same functions list their root at every 7th width, 160-1300', () => {
    const problems = cases.flatMap(([text, root]) => sweep(text, DEFAULT, range(160, 1300, 7), [400], lists(root)));
    expect(problems.slice(0, 12)).toEqual([]);
  }, 300_000);
  it('x^2-6*x+9 zoomed to x [2.9, 3.1] y +-0.01 lists its root at every 7th width', () => {
    expect(sweep('x^2-6*x+9', { xMin: 2.9, xMax: 3.1, yMin: -0.01, yMax: 0.01 }, range(160, 1300, 7), [400], lists(3)).slice(0, 12)).toEqual([]);
  }, 300_000);
  it('x^2-6*x+9.0001 and x^2-6*x+9+1e-14 list no root (positive-offset controls) at every 7th width', () => {
    const none = ({ curve }: Result): string | null => (curve.roots.length ? `roots ${curve.roots}` : null);
    expect([...sweep('x^2-6*x+9.0001', DEFAULT, range(160, 1300, 7), [400], none), ...sweep('x^2-6*x+9+1e-14', DEFAULT, range(160, 1300, 7), [400], none)].slice(0, 12)).toEqual([]);
  }, 300_000);
});

describe('ME1.7 crossing probes', () => {
  // Odd roots are continuous and zero exactly where their radicand is zero.
  it.each([
    ['nthroot(x-0.3,3)', 0.3, [175], 10],
    ['(x-1)^(1/3)', 1, [305, 355, 370], 20],
    ['nthroot(x-0.7,3)', 0.7, [825, 850], 10],
    ['nthroot(x-0.3,5)', 0.3, range(160, 1300, 7), 10],
    ['nthroot(x,5)', 0, range(160, 1300, 7), 10],
    ['nthroot(x-2,7)', 2, range(160, 1300, 7), 10],
  ] as const)('%s has one root and no break', (text, root, widths, xMax) => {
    const problems = sweep(text, { ...DEFAULT, xMin: -xMax, xMax }, widths, [400], ({ curve }) =>
      curve.breaks.length || curve.roots.length !== 1 || Math.abs(curve.roots[0]! - root) > 1e-6
        ? `roots ${curve.roots}; breaks ${curve.breaks}` : null);
    expect(problems.slice(0, 12)).toEqual([]);
  });

  it.each([
    [1e-8, 10, 800],
    [1e-5, 250, 174],
  ])('does not report a root across a jump of %s', (jump, halfWidth, columns) => {
    // For t=x-0.3, t + jump*floor(t) + jump/2 is negative on t<0 and positive on t>=0.
    const { curve, dx } = sample(`x-0.3+${jump}*floor(x-0.3)+${jump / 2}`, {
      xMin: -halfWidth, xMax: halfWidth, yMin: -4 * halfWidth, yMax: 4 * halfWidth,
    }, columns);
    expect(curve.roots).toEqual([]);
    expect(near(curve.breaks, 0.3, 2 * dx)).toBe(true);
  });
});

it('lists the crossing on a chord kept when the refinement share runs out', () => {
  // (x - 5/4)^3 changes sign exactly once. The first pass runs short of steps near the root.
  const text = '(x-1.25)^3';
  const fn = compileFunction({ id: 'f', text }, 0, 'radians');
  if (!fn.ok) throw new Error('compile');
  const spec = { view: DEFAULT, columns: 65, height: 400 };
  const curve = finish(sampleFunction(fn, spec, { remaining: 3055 }));
  expect(curve.unresolved.length).toBeGreaterThan(0);
  expect(curve.segments.some(piece => piece[0]! < 1.25 && piece[piece.length - 2]! > 1.25)).toBe(true);
  expect(curve.roots).toEqual([1.25]);
  const listed = finish(pointsJob([fn], [{
    id: fn.id, label: fn.label, text, curve, relation: null, failure: null, reason: 'plotted',
  }], spec));
  expect(listed.points.filter(point => point.kinds.includes('root')).map(point => point.x)).toEqual([1.25]);
});

it.each([
  ['derivative(sin(x),x)', 801, Math.PI / 2],
  ['integral(2,1,x)', 601, 1],
])('reports numerical uncertainty where %s is continuous', (text, columns, root) => {
  // The exact functions are cos(x) and 2(x - 1), so neither has a break.
  const { curve, dx } = sample(text, DEFAULT, columns);
  expect(curve.breaks).toEqual([]);
  expect(near(curve.roots, root, dx) || near(curve.unresolved, root, dx)).toBe(true);
});

it.each([3, 5, 7])('keeps odd root %i continuous after vertical scaling and translation', degree => {
  for (const columns of [175, 321, 601, 800]) {
    for (const [text, half, root] of [
      [`nthroot(x-2,${degree})`, 1, 2],
      [`10*nthroot(x-2,${degree})`, 10, 2],
      [`nthroot(x-2,${degree})+1`, 10, 1],
    ] as const) {
      const { curve } = sample(text, { ...DEFAULT, yMin: -half, yMax: half }, columns);
      expect(curve.breaks, `${text} at ${columns}, y ±${half}`).toEqual([]);
      expect(curve.roots, `${text} at ${columns}, y ±${half}`).toEqual([root]);
    }
  }
});

it.each([321, 800])('finds steep absolute-value roots at %i columns', columns => {
  const { curve } = sample('1000*abs(x^2-2)', DEFAULT, columns);
  expect(curve.roots).toHaveLength(2);
  expect(curve.roots[0]).toBeCloseTo(-Math.SQRT2, 6);
  expect(curve.roots[1]).toBeCloseTo(Math.SQRT2, 6);
});

it.each([175, 399, 601, 800])('keeps the verified seventh-root segment connected at %i columns', columns => {
  const { curve } = sample('10*nthroot(x-2,7)', DEFAULT, columns);
  expect(curve.breaks).toEqual([]);
  expect(curve.roots).toEqual([2]);
  const sides = curve.segments.find(segment => segment[0]! < 2 && segment[segment.length - 2]! > 2);
  expect(sides, 'the same drawn segment reaches both sides of the tangent').toBeDefined();
});

// #483: narrow-window rounding can move the reported interval away from the true root.
describe.each([
  ['x^3-3*x^2+3*x-1', 0.99, 1.01],
  ['x^5-5*x^4+10*x^3-10*x^2+5*x-1', 0.5, 1.5],
])('expanded multiple root of %s', (text, xMin, xMax) => {
  const problems: string[] = [];

  beforeAll(() => {
    // In exact arithmetic these are (x−1)^3 and (x−1)^5: x=1 is the sole zero.
    const fn = compileFunction({ id: 'f', text }, 0, 'radians');
    if (!fn.ok) throw new Error(`Cannot compile ${text}`);
    for (const columns of EVERY) {
      const spec = { view: { ...DEFAULT, xMin, xMax }, columns, height: 400 };
      const curve = finish(sampleFunction(fn, spec));
      const result = finish(pointsJob([fn], [{
        id: fn.id, label: fn.label, text, curve, relation: null, failure: null, reason: 'plotted',
      }], spec));
      const roots = result.points.filter(point => point.kinds.includes('root'));
      const zeroStretch = result.notes.some(note => note.kind === 'zero');
      const uncertain = result.notes.some(note => note.kind === 'unresolved' || note.kind === 'unfinished');
      if (roots.length > 1 || roots.some(root => Math.abs(root.x - 1) > root.xError) ||
        zeroStretch || (!roots.length && !uncertain)) {
        problems.push(`${columns}: ${JSON.stringify({ roots, notes: result.notes })}`);
      }
    }
  }, 120_000);

  it.fails(`contains the unique root of ${text} across the width sweep`, () => {
    expect(problems.slice(0, 8)).toEqual([]);
  });
});
