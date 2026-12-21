import { describe, expect, it } from 'vitest';
import { finish } from '../scheduler';
import { compileFunction } from './compile';
import { factsOf } from './facts';
import { sampleFunction, type Curve } from './sampler';
import type { Viewport } from './viewport';

const VIEW: Viewport = { xMin: -10, xMax: 10, yMin: -10, yMax: 10 };
function facts(text: string, view: Viewport = VIEW, columns = 800): { text: string; curve: Curve } {
  const fn = compileFunction({ id: 'f', text }, 0, 'radians');
  if (!fn.ok) throw new Error('compile');
  const curve = finish(sampleFunction(fn, { view, columns, height: 500 }));
  return { text: factsOf(curve, view, columns), curve };
}

describe('what the legend claims about a curve', () => {
  it('says one piece and no roots only for a curve that is both', () => {
    expect(facts('x^2+1').text).toBe('Appears as one piece at this zoom. No sign change or touch of zero found in view.');
    expect(facts('2x+1').text).toBe('Appears as one piece at this zoom. Roots at x = -0.5.');
  });

  it('lists the jumps of floor(x)/20 and does not call it one piece or say it has no breaks', () => {
    const { text, curve } = facts('floor(x)/20');
    expect(curve.breaks).toHaveLength(19);
    expect(text).toMatch(/^Drawn in 20 separate pieces\. The curve breaks near x = -9, -8, -7, -6, -5, -4, -3, -2, \.\.\./);
    expect(text).not.toContain('one piece');
  });

  it('names the pole of 1/x at wide zoom as a break and no root', () => {
    const { text } = facts('1/x', { xMin: -5000, xMax: 5000, yMin: -5000, yMax: 5000 });
    expect(text).toMatch(/^Drawn in 2 separate pieces\. The curve breaks near x = 0\. .*No sign change or touch of zero found in view\.$/);
  });

  it('does not claim one piece, or no roots, where a place could not be resolved', () => {
    const resolved: Curve = {
      id: 'f', label: 'f(x)', segments: [[0, 0, 1, 1]], roots: [], rootsLimited: false, breaks: [], unresolved: [0.001], zeroSpans: [], coarse: false, failure: null
    };
    const text = factsOf(resolved, VIEW, 800);
    expect(text).not.toContain('one piece');
    expect(text).not.toContain('No sign change or touch of zero found in view');
    expect(text).toContain('Too fine to resolve near x = 0.001; nothing is drawn across it.');
    expect(text).toContain('No roots found in the parts that could be read.');
  });

  it('says the sampling is too coarse, and lists nothing, for tan(x) on x in [-1e8, 1e8]', () => {
    const { text } = facts('tan(x)', { xMin: -1e8, xMax: 1e8, yMin: -10, yMax: 10 });
    expect(text).toMatch(/^Too coarse to read at this zoom/);
    expect(text).not.toMatch(/Roots at|breaks near|one piece|No roots/);
  });

  it('still says when a curve has nothing in the view', () => {
    expect(facts('sqrt(-1-x^2)').text).toBe('Has no value inside this view.');
  });

  it('prints roots with the digits the view can tell apart: x - 1000000.5 reads 1000000.5, not 1000000 (O-J1)', () => {
    const { text } = facts('x-1000000.5', { xMin: 999999, xMax: 1000002, yMin: -3, yMax: 3 });
    expect(text).toBe('Appears as one piece at this zoom. Roots at x = 1000000.5.');
  });

  it('keeps two close roots apart: (x - 1000.0001)(x - 1000.0002) over [1000, 1000.0003] (O-J1)', () => {
    const { text } = facts('(x-1000.0001)*(x-1000.0002)', { xMin: 1000, xMax: 1000.0003, yMin: -1e-8, yMax: 1e-8 });
    expect(text).toMatch(/Roots at x = 1000\.0001, 1000\.0002\.$/);
  });

  it('keeps two close poles apart: poles at 100000.00005 and 100000.00015 do not both read 100000 (O-J1)', () => {
    const view = { xMin: 100000, xMax: 100000.0002, yMin: -10, yMax: 10 };
    const { text, curve } = facts('1/((x-100000.00005)*(x-100000.00015))', view, 800);
    expect(curve.breaks).toHaveLength(2);
    expect(text).toContain('The curve breaks near x = 100000.00005, 100000.00015.');
  });

  it('says a touching root is a root, and a flat zero stretch is a stretch', () => {
    expect(facts('(x-1)^2').text).toBe('Appears as one piece at this zoom. Roots at x = 1.');
    expect(facts('floor(x)/100', VIEW, 601).text).toMatch(/The curve is zero from about x = 0\.0\d* to 0\.9\d*\./);
    expect(facts('floor(x)/100', VIEW, 601).text).not.toContain('Roots at');
  });

  it('mentions checked root intervals without claiming there are no roots', () => {
    const { curve } = facts('x^2+1');
    const text = factsOf(curve, VIEW, 800, { roots: [], zeroSpans: [], complete: false, hasRootBands: true });
    expect(text).toContain('Root intervals are listed below.');
    expect(text).not.toContain('No roots found');
    expect(text).not.toContain('No sign change or touch of zero found');
  });

  it('never gives a complete list of roots, or "no roots", beside a place it could not resolve', () => {
    for (const columns of [160, 308, 800, 850]) {
      const { text, curve } = facts('sin(1/x)', VIEW, columns);
      expect(curve.unresolved.length, `${columns} columns`).toBeGreaterThan(0);
      expect(text, `${columns} columns`).toContain('Too fine to resolve near x =');
      expect(text, `${columns} columns`).not.toMatch(/Roots at x =|No sign change/);
      expect(text, `${columns} columns`).toMatch(/Roots found at x = .*; there may be others where the curve is too fine to resolve\./);
    }
    const flat: Curve = {
      id: 'f', label: 'f(x)', segments: [[0, 1, 1, 2]], roots: [], rootsLimited: false, breaks: [], unresolved: [0.5], zeroSpans: [], coarse: false, failure: null
    };
    expect(factsOf(flat, VIEW, 800)).toContain('No roots found in the parts that could be read.');
  });
});

it('locates the ill-conditioned tangent run beside its trustworthy boundary', () => {
  // Argument reduction accepts through 2^20 times pi/2.
  const limit = -(2 ** 19) * Math.PI;
  const { text, curve } = facts('tan(x)', { xMin: -1e9, xMax: 0, yMin: -10, yMax: 10 });
  expect(curve.illConditioned).toHaveLength(1);
  expect(Math.abs(curve.illConditioned![0]! - limit)).toBeLessThan(30);
  expect(text).toContain('Ill-conditioned near x =');
});
