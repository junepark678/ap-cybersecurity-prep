import { describe, expect, it } from 'vitest';
import { evaluateExpression } from './index';
import { isFailure } from './types';
import { valueOf } from './testing';

/**
 * The jump-sweep regression of PR #428 (issue #359), rounds R1, R8 and R14-R15: a floor jump alone, or mixed with a
 * smooth term, at widths 0.01, 1 and 100 and ordinate scales 1e-6, 1 and 1e6. A case passes if it is accurate to
 * the documented jump tolerance (1e-8 of the integral of |f|) or returns a failure; a silent wrong number fails the
 * test. (`calculus-guards.test.ts` holds the single-jump sweep and the earlier families.)
 *
 * The integrand is `scale * (floor(x/width + c) + a * g(x/width))` on [0, width]; the jump is at x = width * (1 - c)
 * and the exact integral is `width * scale * (c + a * G)`, G the integral of g on [0, 1].
 */

const WIDTHS = [0.01, 1, 100];
const SCALES = [1e-6, 1, 1e6];
/** Ten jump positions, as the offset c in floor(t + c): the jump is at t = 1 - c. */
const OFFSETS = [0.0123, 0.1, 0.2517, 0.333, 0.5, 0.6171, 0.749, 0.8821, 0.921775, 0.9876];
const COEFFICIENTS = [30, 1000, 5000, 20000];
/** Jumps within 2e-5 of an end of the interval, inside the gap before the first node. */
const OUTER_OFFSETS = [0.00002, 0.00001, 0.99998, 0.99999];

interface Smooth {
  readonly name: string;
  /** The term as an expression of t = x/width, and the integral of its absolute value on [0, 1] (an upper bound). */
  readonly text: (a: number, t: string) => string;
  readonly integral: (a: number) => number;
  readonly mass: (a: number) => number;
}

const quadratic: Smooth = { name: 'quadratic', text: (a, t) => `${a}*${t}^2`, integral: a => a / 3, mass: a => a / 3 };
const exponential: Smooth = { name: 'exponential', text: (a, t) => `${a}*exp(${t})`, integral: a => a * (Math.E - 1), mass: a => a * (Math.E - 1) };
const linear: Smooth = { name: 'linear', text: (a, t) => `${a}*${t}`, integral: a => a / 2, mass: a => a / 2 };
const oscillation = (frequency: number): Smooth => ({
  name: `sin(${frequency}t)`,
  text: (a, t) => `${a}*sin(${frequency}*${t})`,
  integral: a => (a * (1 - Math.cos(frequency))) / frequency,
  mass: a => a // an upper bound of the integral of |a sin|, within a factor of two
});

/** Number of cases checked, and the silent wrong answers among them. */
function sweep(smooth: Smooth | null, offsets: readonly number[], coefficients: readonly number[]): { cases: number; wrong: string[] } {
  const wrong: string[] = [];
  let cases = 0;
  for (const width of WIDTHS) {
    for (const scale of SCALES) {
      for (const c of offsets) {
        for (const a of smooth ? coefficients : [0]) {
          const t = `(x/${width})`;
          const body = smooth ? `floor(${t}+${c})+${smooth.text(a, t)}` : `floor(${t}+${c})`;
          const text = `integral(${scale}*(${body}),0,${width})`;
          const expected = width * scale * (c + (smooth ? smooth.integral(a) : 0));
          const mass = width * scale * (c + (smooth ? smooth.mass(a) : 0));
          cases += 1;
          const result = evaluateExpression(text);
          if (isFailure(result)) continue; // a diagnostic is never a silent wrong answer
          const actual = valueOf(result);
          if (!(Math.abs(actual - expected) <= 1e-8 * mass)) wrong.push(`${text} -> ${actual} (expected ${expected})`);
        }
      }
    }
  }
  return { cases, wrong };
}

describe('jump sweeps: width x ordinate scale x jump position x smooth term', () => {
  it('plain interior jumps (90 cases)', () => {
    const { cases, wrong } = sweep(null, OFFSETS, []);
    expect(cases).toBe(90);
    expect(wrong.length, `${wrong.length} wrong, e.g. ${wrong.slice(0, 2).join(' | ')}`).toBe(0);
  }, 120_000);

  it.each([linear, quadratic, exponential])('$name mixtures (360 cases)', smooth => {
    const { cases, wrong } = sweep(smooth, OFFSETS, COEFFICIENTS);
    expect(cases).toBe(360);
    expect(wrong.length, `${wrong.length} wrong, e.g. ${wrong.slice(0, 2).join(' | ')}`).toBe(0);
  }, 120_000);

  it('oscillatory mixtures (720 cases: sin(5t) and sin(50t))', () => {
    const slow = sweep(oscillation(5), OFFSETS, COEFFICIENTS);
    const fast = sweep(oscillation(50), OFFSETS, COEFFICIENTS);
    expect(slow.cases + fast.cases).toBe(720);
    const wrong = [...slow.wrong, ...fast.wrong];
    expect(wrong.length, `${wrong.length} wrong, e.g. ${wrong.slice(0, 2).join(' | ')}`).toBe(0);
  }, 120_000);

  it('jumps in the outer gap, within 2e-5 of an end (36 cases)', () => {
    const { cases, wrong } = sweep(null, OUTER_OFFSETS, []);
    expect(cases).toBe(36);
    expect(wrong.length, `${wrong.length} wrong, e.g. ${wrong.slice(0, 2).join(' | ')}`).toBe(0);
  }, 120_000);
});

describe('jumps in the outer gap beside a smooth term', () => {
  it('floor(x+c) + a*x and + a*exp(x), within 2e-5 of an end of [0, 1] (36 cases)', () => {
    const wrong: string[] = [];
    let cases = 0;
    for (const c of [0.00002, 0.00001, 0.000005, 0.99998, 0.99999, 0.999995]) {
      for (const a of [1, 100, 1000]) {
        for (const [term, integral] of [[`${a}*x`, a / 2], [`${a}*exp(x)`, a * (Math.E - 1)]] as const) {
          const text = `integral(floor(x+${c})+${term},0,1)`;
          const expected = c + integral;
          cases += 1;
          const result = evaluateExpression(text);
          if (!isFailure(result) && !(Math.abs(valueOf(result) - expected) <= 1e-8 * expected)) wrong.push(`${text} -> ${valueOf(result)} (expected ${expected})`);
        }
      }
    }
    expect(cases).toBe(36);
    expect(wrong.length, `${wrong.length} wrong, e.g. ${wrong.slice(0, 2).join(' | ')}`).toBe(0);
  });
});

describe('jumps closer to a limit than 1/1024 of the outer gap (review round 4, R17)', () => {
  it('four expressions at widths 0.01, 1, 100 and ordinate scales 1e-6, 1, 1e6 (36 cases)', () => {
    const forms: readonly { body: (t: string) => string; expected: number; mass: number }[] = [
      { body: t => `floor(${t}+2e-8)`, expected: 2e-8, mass: 2e-8 },
      { body: t => `floor(${t}+0.99999998)`, expected: 0.99999998, mass: 0.99999998 },
      { body: t => `floor(${t}+2e-8)+${t}`, expected: 0.50000002, mass: 0.50000002 },
      { body: t => `floor(${t}+0.99999998)+${t}`, expected: 1.49999998, mass: 1.49999998 }
    ];
    const wrong: string[] = [];
    let cases = 0;
    for (const form of forms) {
      for (const width of WIDTHS) {
        for (const scale of SCALES) {
          const text = `integral(${scale}*(${form.body(`(x/${width})`)}),0,${width})`;
          const expected = width * scale * form.expected;
          cases += 1;
          const result = evaluateExpression(text);
          if (!isFailure(result) && !(Math.abs(valueOf(result) - expected) <= 1e-8 * width * scale * form.mass)) wrong.push(`${text} -> ${valueOf(result)} (expected ${expected})`);
        }
      }
    }
    expect(cases).toBe(36);
    expect(wrong.length, `${wrong.length} wrong, e.g. ${wrong.slice(0, 2).join(' | ')}`).toBe(0);
  });

  it.each(['integral(floor(x+2e-8),0,1)', 'integral(floor(x+0.99999998),0,1)', 'integral(floor(x+2e-8)+x,0,1)', 'integral(floor(x+0.99999998)+x,0,1)'])('%s is never a silent wrong value', text => {
    const expected: Record<string, number> = {
      'integral(floor(x+2e-8),0,1)': 2e-8, 'integral(floor(x+0.99999998),0,1)': 0.99999998,
      'integral(floor(x+2e-8)+x,0,1)': 0.50000002, 'integral(floor(x+0.99999998)+x,0,1)': 1.49999998
    };
    const result = evaluateExpression(text);
    if (!isFailure(result)) expect(Math.abs(valueOf(result) - expected[text]!)).toBeLessThanOrEqual(1e-8 * expected[text]!);
  });
});

describe('a shifted singular endpoint is not given up on (review round 4, R18)', () => {
  it.each([
    ['integral(1e8+1/sqrt(1-x),0,1)', 100000002],
    ['integral(1+1e-8/sqrt(1-x),0,1)', 1.00000002],
    ['integral(100+1e-6/sqrt(1-x),0,1)', 100.000002]
  ])('%s', (text, expected) => {
    const result = evaluateExpression(text);
    expect(isFailure(result), JSON.stringify(result)).toBe(false);
    expect(Math.abs(valueOf(result) - expected)).toBeLessThanOrEqual(1e-8 * expected);
  });
});

describe('the exact reproductions of review round 3', () => {
  it.each([
    ['integral(floor(x+0.749)+5000*x^2,0,1)', 0.749 + 5000 / 3],
    ['integral(floor(x+0.749)+20000*exp(x),0,1)', 0.749 + 20000 * (Math.E - 1)],
    ['integral(floor(x+0.921775)+1000*sin(50*x),0,1)', 0.921775 + (1000 * (1 - Math.cos(50))) / 50],
    ['integral(floor(x+0.00002),0,1)', 0.00002],
    ['integral(floor(x+0.99998),0,1)', 0.99998]
  ])('%s', (text, expected) => {
    const result = evaluateExpression(text);
    if (isFailure(result)) return;
    expect(Math.abs(valueOf(result) - expected)).toBeLessThanOrEqual(1e-8 * Math.max(Math.abs(expected), 1));
  });
});
