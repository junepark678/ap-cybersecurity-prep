import { describe, expect, it } from 'vitest';
import { finish } from '../scheduler';
import { compileFunction } from './compile';
import { factsOf } from './facts';
import { sampleFunction, type Curve } from './sampler';
import type { Viewport } from './viewport';

const VIEW: Viewport = { xMin: -10, xMax: 10, yMin: -10, yMax: 10 };
function facts(text: string, view: Viewport = VIEW): { text: string; curve: Curve } {
  const fn = compileFunction({ id: 'f', text }, 0, 'radians');
  if (!fn.ok) throw new Error('compile');
  const curve = finish(sampleFunction(fn, { view, columns: 800, height: 500 }));
  return { text: factsOf(curve), curve };
}

describe('what the legend claims about a curve', () => {
  it('says one piece and no roots only for a curve that is both', () => {
    expect(facts('x^2+1').text).toBe('Drawn as one piece. No roots in view.');
    expect(facts('2x+1').text).toBe('Drawn as one piece. Roots at x = -0.5.');
  });

  it('lists the jumps of floor(x)/20 and does not call it one piece or say it has no breaks', () => {
    const { text, curve } = facts('floor(x)/20');
    expect(curve.breaks).toHaveLength(19);
    expect(text).toMatch(/^Drawn in 20 separate pieces\. The curve breaks near x = -9, -8, -7, -6, -5, -4, -3, -2, \.\.\./);
    expect(text).not.toContain('one piece');
  });

  it('names the pole of 1/x at wide zoom as a break and no root', () => {
    const { text } = facts('1/x', { xMin: -5000, xMax: 5000, yMin: -5000, yMax: 5000 });
    expect(text).toMatch(/^Drawn in 2 separate pieces\. The curve breaks near x = 0\. .*No roots in view\.$/);
  });

  it('does not claim one piece, or no roots, where a place could not be resolved', () => {
    const resolved: Curve = {
      id: 'f', label: 'f(x)', segments: [[0, 0, 1, 1]], roots: [], rootsLimited: false, breaks: [], unresolved: [0.001], coarse: false, failure: null
    };
    const text = factsOf(resolved);
    expect(text).not.toContain('one piece');
    expect(text).not.toContain('No roots in view');
    expect(text).toContain('Too fine to resolve near x = 0.001');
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
});
