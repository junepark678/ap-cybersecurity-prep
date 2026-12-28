import { describe, expect, it } from 'vitest';
import corpus from './corpus.json';
import { evaluateExpression, evaluateRows, LIMITS, type RowOutput } from './index';
import { CalculatorSession, type SessionUpdate } from './session';
import { isFailure } from './types';
import { valueOf } from './testing';

/** A record of corpus.json, as far as the calculus fixtures use it. */
interface CorpusRecord {
  id: string;
  op: string;
  input: { expression: string; at?: number; interval?: number[] };
  expected: { value?: number; error?: { code: string } };
  tolerance: { kind: string; value: string } | null;
}

const records = (corpus as CorpusRecord[]).filter(item => item.op === 'derivative' || item.op === 'integral');

/** Asserts a failure with this code and no value anywhere in it. */
function expectCode(text: string, code: string): void {
  const result = evaluateExpression(text);
  expect(result, text).toMatchObject({ code, message: expect.any(String) });
  expect(result, text).not.toHaveProperty('value');
}

/** Asserts a failure with one of these codes and no value anywhere in it (the contract names the alternatives). */
function expectCodeIn(text: string, codes: string[]): void {
  const result = evaluateExpression(text);
  expect(result, text).toMatchObject({ code: expect.stringMatching(new RegExp(`^(${codes.join('|')})$`)), message: expect.any(String) });
  expect(result, text).not.toHaveProperty('value');
}

/** The contract's "value or one named failure" outcome: the value within `tolerance` (relative) of `expected`, else exactly that failure. */
function expectValueOrCode(text: string, expected: number, tolerance: number, code: string): void {
  const result = evaluateExpression(text);
  if (isFailure(result)) expectCode(text, code);
  else expect(Math.abs(valueOf(result) - expected), text).toBeLessThanOrEqual(tolerance * Math.abs(expected));
}

/** The relative error of `text`'s value against an independently known `expected`. */
const relativeError = (text: string, expected: number): number => Math.abs(valueOf(evaluateExpression(text)) - expected) / Math.abs(expected);

describe('calculus corpus', () => {
  it.each(records)('$id', record => {
    const expression = record.op === 'derivative'
      ? `derivative(${record.input.expression},${record.input.at})`
      : `integral(${record.input.expression},${record.input.interval![0]},${record.input.interval![1]})`;
    const result = evaluateExpression(expression);
    if (record.expected.error) {
      expect(result).toMatchObject({ code: record.expected.error.code });
      expect(result).not.toHaveProperty('value');
    } else {
      const tolerance = Number(record.tolerance!.value);
      const expected = record.expected.value!;
      expect(Math.abs(valueOf(result) - expected)).toBeLessThanOrEqual(record.tolerance!.kind === 'relative' ? tolerance * Math.abs(expected) : tolerance);
    }
  });
});

describe('calculus edge cases', () => {
  it('differentiates polynomials, trigonometric and composite expressions', () => {
    expect(valueOf(evaluateExpression('derivative(x^3+sin(x),2)'))).toBeCloseTo(12 + Math.cos(2), 6);
    expect(valueOf(evaluateExpression('derivative(exp(x^2),1)'))).toBeCloseTo(2 * Math.E, 6);
  });
  it('handles reversed and equal limits and scales bounded intervals', () => {
    expect(valueOf(evaluateExpression('integral(x,3,1)'))).toBeCloseTo(-4);
    expect(valueOf(evaluateExpression('integral(x,2,2)'))).toBe(0);
    expect(valueOf(evaluateExpression('integral(2,0,3)'))).toBeCloseTo(6);
    expect(valueOf(evaluateExpression('integral(x,0,1)'))).toBeCloseTo(0.5);
  });
  it('pins a non-elementary Gaussian integral to an independent reference', () => {
    expect(valueOf(evaluateExpression('integral(exp(-x^2),0,1)'))).toBeCloseTo(0.746824132812427, 9);
    // The whole half line: sqrt(pi)/2.
    expect(valueOf(evaluateExpression('integral(exp(-x^2),0,100)'))).toBeCloseTo(Math.sqrt(Math.PI) / 2, 9);
  });
  it('rejects the cusp derivative at the corner of abs(x)', () => {
    expectCode('derivative(abs(x),0)', 'notConverged');
  });
  it('gives the derivative of abs(x) next to its corner as 1, or refuses it (contract K5): never any other number', () => {
    // The corner is at 0, not at x = 1e-12, so the true derivative is 1; the supported stencil straddles the corner.
    expectValueOrCode('derivative(abs(x),1e-12)', 1, 1e-8, 'notConverged');
  });
  it('rejects an integral over a pole or outside the domain', () => {
    expectCode('integral(1/x,-1,1)', 'undefinedInInterval');
    expectCode('integral(ln(x),-1,1)', 'undefinedInInterval');
    // Refinement narrows onto the pole until the leaf is a few doubles wide; scanning them lands on the pole
    // exactly, and that sample is undefined, so it is reported so (gate cc36 requires this code, not notConverged).
    expectCode('integral(1/(x-0.1),0,1)', 'undefinedInInterval');
  });
  it('reports malformed syntax with a diagnostic and no value', () => {
    const result = evaluateExpression('integral(x,0,)');
    expect(result).toMatchObject({ code: 'syntax', message: expect.any(String) });
    expect(result).not.toHaveProperty('value');
  });
});

describe('R1: symmetric cancellation is not convergence', () => {
  it('rejects tan over an interval with a pole, whose samples cancel by symmetry', () => {
    // Which code depends on whether a sample lands exactly on a pole (contract K8): either is a refusal.
    expectCodeIn('integral(tan(x),-2,2)', ['undefinedInInterval', 'notConverged']);
  });
  it('rejects x/(x^2-1) over an interval with two poles', () => {
    expectCodeIn('integral(x/(x^2-1),-2,2)', ['undefinedInInterval', 'notConverged']);
  });
  it('does not let a constant offset hide the same poles', () => {
    expectCodeIn('integral(20+tan(x),-2,2)', ['undefinedInInterval', 'notConverged']);
    expectCodeIn('integral(3+x/(x^2-1),-2,2)', ['undefinedInInterval', 'notConverged']);
  });
  it('rejects a divergent integrand of tiny magnitude: the tolerance scales with the integrand', () => {
    expectCode('integral(1e-12/x,0,1)', 'notConverged');
    expectCode('integral(1/x,0,1)', 'notConverged');
  });
  it('still accepts a sign-changing integral that really does cancel', () => {
    expect(valueOf(evaluateExpression('integral(sin(x),-pi,pi)'))).toBe(0);
    expect(relativeError('integral(sin(50*x),0,10)', (1 - Math.cos(500)) / 50)).toBeLessThan(1e-9);
  });
});

describe('R2: contributions at the ends of the interval', () => {
  it('finds the mass of a decay that the interior samples cannot see', () => {
    expect(valueOf(evaluateExpression('integral(exp(-x),0,10000)'))).toBeCloseTo(1, 9);
  });
  it('finds the mass of a power that is only large at the endpoint', () => {
    expect(relativeError('integral(x^10000,0,1)', 1 / 10001)).toBeLessThan(1e-9);
  });
  it('treats an endpoint where the integrand is undefined as an improper integral, not as an error', () => {
    // ln(0) is undefined: the endpoint value is ignored and the interior samples decide.
    expect(valueOf(evaluateExpression('integral(ln(x),0,1)'))).toBeCloseTo(-1, 8);
    expect(valueOf(evaluateExpression('integral(ln(x),1,0)'))).toBeCloseTo(1, 8);
    // ...and an improper integral that diverges still fails: it is never a number.
    expectCode('integral(1/x,0,1)', 'notConverged');
  });
});

describe('R3: derivatives of ordinary functions and of large offsets', () => {
  it('differentiates smooth functions to the requested tolerance', () => {
    expect(relativeError('derivative(exp(x),1)', Math.E)).toBeLessThan(1e-8);
    expect(relativeError('derivative(sin(x),pi)', -1)).toBeLessThan(1e-8);
    expect(relativeError('derivative(x^2,1.1)', 2.2)).toBeLessThan(1e-8);
    expect(relativeError('derivative(ln(x),0.001)', 1000)).toBeLessThan(1e-8);
    expect(relativeError('derivative(exp(x),700)', Math.exp(700))).toBeLessThan(1e-8);
  });
  it('steps back from the edge of the domain', () => {
    expect(relativeError('derivative(sqrt(x),0.5)', Math.SQRT1_2)).toBeLessThan(1e-8);
    expectCode('derivative(sqrt(x),0)', 'invalidDomain');
  });
  it('is not fooled by a large constant offset', () => {
    // Rounding of 1e10 leaves too little of the slope for a local derivative to reach 1e-8: the value 1 or a refusal
    // (contract K3), never the 0 that round 1 returned.
    expectValueOrCode('derivative(1e10+x,1)', 1, 1e-8, 'notConverged');
    // The two sides of a cusp differ by 2, however large the offset that hides it from a tiny step.
    expectCode('derivative(1e9+abs(x),0)', 'notConverged');
    // The offset is so large that no step gives the derivative; the rules for slopes do not see it (K12).
    expectValueOrCode('derivative(1e15+sin(x),1)', Math.cos(1), 1e-8, 'notConverged');
  });
  it('shows a derivative that is zero up to its own error as exactly 0', () => {
    expect(valueOf(evaluateExpression('derivative(sin(x),pi/2)'))).toBe(0);
    expect(valueOf(evaluateExpression('derivative(5,1)'))).toBe(0);
  });
  it('rejects jumps and one-sided roots', () => {
    expectCode('derivative(floor(x),1)', 'notConverged');
    expectCode('derivative(x^(1/3),0)', 'notConverged');
  });
});

describe('R4: nesting calculus inside functions cannot exhaust the call stack', () => {
  /** `depth` integrals nested in one another around `inner`. */
  const nested = (depth: number, inner: string): string => 'integral('.repeat(depth) + inner + ',0,1)'.repeat(depth);

  it('fails with a diagnostic when 31 functions each hold 31 nested integrals', () => {
    const rows = [{ id: 'f1', text: `f1(t)=${nested(31, 't')}` }];
    for (let index = 2; index <= 31; index += 1) rows.push({ id: `f${index}`, text: `f${index}(t)=${nested(31, `f${index - 1}(t)`)}` });
    rows.push({ id: 'call', text: 'f31(1)' });
    // Every row is inside the parser's limits...
    const outputs = evaluateRows(rows);
    for (const output of outputs.slice(0, 31)) expect(output.result).toMatchObject({ defined: expect.anything() });
    // ...and the call reports the nesting bound instead of throwing a RangeError.
    expect(outputs[31]!.result).toMatchObject({ code: 'limitExceeded', message: expect.stringContaining(String(LIMITS.maxCalculusDepth)) });
  });
  it('also fails the same way through a session, where the scheduler drives the job', () => {
    const rows = [{ id: 'f1', text: `f1(t)=${nested(31, 't')}` }];
    for (let index = 2; index <= 31; index += 1) rows.push({ id: `f${index}`, text: `f${index}(t)=${nested(31, `f${index - 1}(t)`)}` });
    rows.push({ id: 'call', text: 'f31(1)' });
    const callbacks: (() => void)[] = [];
    const published: SessionUpdate[] = [];
    let time = 0;
    const session = new CalculatorSession({ schedule: task => callbacks.push(task), now: () => time++, onResult: update => published.push(update) });
    session.request(rows);
    while (callbacks.length) callbacks.shift()!();
    expect(published).toHaveLength(1);
    expect(published[0]!.rows[rows.length - 1]!.result).toMatchObject({ code: 'limitExceeded' });
  });
  it('allows nesting up to the bound and rejects one level more', () => {
    expect(valueOf(evaluateExpression(nested(3, '1')))).toBeCloseTo(1, 12);
    expect(valueOf(evaluateExpression('integral(integral(x,0,1),0,1)'))).toBeCloseTo(0.5, 12);
    expectCode(nested(LIMITS.maxCalculusDepth + 1, '1'), 'limitExceeded');
  });
  it('evaluates the limits of a nested call without recursion of their own', () => {
    expect(valueOf(evaluateExpression('integral(x,0,integral(1,0,2))'))).toBeCloseTo(2, 9);
  });
});

describe('R5: the enclosing scope stays visible inside a calculus expression', () => {
  const value = (rows: { id: string; text: string }[]): number => valueOf(evaluateRows(rows)[rows.length - 1]!.result);

  it('keeps the parameter of the enclosing function, whatever a global of that name holds', () => {
    expect(value([{ id: 't', text: 't=10' }, { id: 'f', text: 'f(t)=integral(t*x,0,1)' }, { id: 'c', text: 'f(4)' }])).toBeCloseTo(2, 9);
  });
  it('does not need a global of that name at all', () => {
    expect(value([{ id: 'f', text: 'f(t)=integral(t*x,0,1)' }, { id: 'c', text: 'f(4)' }])).toBeCloseTo(2, 9);
    expect(value([{ id: 'f', text: 'f(t)=derivative(t*x^2,3)' }, { id: 'c', text: 'f(4)' }])).toBeCloseTo(24, 6);
  });
  it('shadows only x: the variable of the calculus call wins over a function parameter or a row named x', () => {
    expect(value([{ id: 'g', text: 'g(x)=integral(x,0,1)' }, { id: 'c', text: 'g(7)' }])).toBeCloseTo(0.5, 9);
    expect(value([{ id: 'x', text: 'x=5' }, { id: 'c', text: 'integral(x,0,1)' }])).toBeCloseTo(0.5, 9);
  });
  it('still reports a name that is really unknown inside the expression', () => {
    const result = evaluateExpression('integral(q*x,0,1)');
    expect(result).toMatchObject({ code: 'unknownName' });
  });
  it('depends on the rows its expression names, and recomputes when they change', () => {
    const rows = (t: string) => [{ id: 'c', text: 'integral(t*x,0,1)' }, { id: 't', text: t }];
    expect(valueOf(evaluateRows(rows('t=2'))[0]!.result)).toBeCloseTo(1, 9);
    expect(valueOf(evaluateRows(rows('t=6'))[0]!.result)).toBeCloseTo(3, 9);
  });
});

describe('R6: limits near the largest double do not overflow', () => {
  it('integrates over a very large interval', () => {
    expect(relativeError('integral(1/x,1e308,1.5e308)', Math.log(1.5))).toBeLessThan(1e-9);
  });
  it('reports a result too large to represent instead of publishing infinity', () => {
    expectCode('integral(5e307,0,4)', 'overflow');
    expectCode('integral(5e307,-4,0)', 'overflow');
  });
  it('does not overflow in the middle of a sum that ends up representable', () => {
    expect(relativeError('integral(1e308,0,1e-300)', 1e8)).toBeLessThan(1e-9);
  });
});

describe('R7: precision is relative to the integrand, and cancellation is shown as zero', () => {
  it('shows a result below the roundoff floor of its own integrand as exactly 0', () => {
    expect(valueOf(evaluateExpression('integral(1e15*(3*x^2-1),0,1)'))).toBe(0);
  });
  it('keeps full relative precision on large results', () => {
    expect(relativeError('integral(x^2,0,1000)', 1e9 / 3)).toBeLessThan(1e-9);
  });
  it('keeps relative precision on results far below 1', () => {
    expect(relativeError('integral(1e-12*x^2,0,1)', 1e-12 / 3)).toBeLessThan(1e-9);
  });
});

describe('R8: failures other than an undefined sample keep their own code', () => {
  it('keeps illConditioned from the trigonometric argument bound', () => {
    expectCode('integral(sin(1e9*x),0,1)', 'illConditioned');
  });
  it('keeps notConverged from a nested integral', () => {
    expectCode('integral(integral(1/(x*t),0,1,t),1,2)', 'notConverged');
  });
  it('evaluates a nested derivative that does converge', () => {
    expect(valueOf(evaluateExpression('integral(derivative(exp(x),x),0,1)'))).toBeCloseTo(Math.E - 1, 6);
  });
  it('reports only an undefined sample as undefinedInInterval', () => {
    expectCode('integral(sqrt(x),-1,1)', 'undefinedInInterval');
    expectCode('integral(1/x,-1,1)', 'undefinedInInterval');
    expectCode('integral(exp(1000*x),0,1)', 'undefinedInInterval');
  });
  it('keeps the limits of the integral failing for their own reason', () => {
    expectCode('integral(x,0,1/0)', 'divisionByZero');
  });
});

describe('R9: cancellation', () => {
  it('stops an integral that is already sampling: nothing is published, cached or computed afterwards', () => {
    const callbacks: (() => void)[] = [];
    const published: SessionUpdate[] = [];
    const computed: string[] = [];
    let time = 0;
    const session = new CalculatorSession({
      schedule: task => callbacks.push(task),
      now: () => time++,
      onResult: update => published.push(update),
      onRowComputed: id => computed.push(id)
    });
    const heavy = 'integral(sin(50*x),0,10)';
    const stale = session.request([{ id: 'i', text: heavy }]);

    // Run well past parsing and linking, into the sampling of the integrand: the clock counts one tick per step.
    for (let slice = 0; slice < 60; slice += 1) callbacks.shift()!();
    expect(time).toBeGreaterThan(300);
    expect(callbacks).toHaveLength(1); // the job is unfinished and has asked to continue
    expect(published).toEqual([]);

    session.cancel();
    expect(session.generation).toBe(stale + 1);
    const before = time;
    while (callbacks.length) callbacks.shift()!(); // drain everything that was queued
    expect(time).toBe(before); // the queued continuation did no work at all
    expect(published).toEqual([]);
    expect(computed).toEqual([]);
    expect(session.rows).toEqual([]); // the cache was not committed

    // A replacement request starts from nothing, computes the row afresh, and alone is published.
    const fresh = session.request([{ id: 'i', text: 'integral(x,0,1)' }]);
    expect(fresh).toBe(stale + 2);
    while (callbacks.length) callbacks.shift()!();
    expect(computed).toEqual(['i']);
    expect(published).toHaveLength(1);
    expect(published[0]!.generation).toBe(fresh);
    expect(valueOf((published[0]!.rows[0] as RowOutput).result)).toBeCloseTo(0.5, 12);
  });
  it('supersedes a sampling integral with a newer request just the same', () => {
    const callbacks: (() => void)[] = [];
    const published: SessionUpdate[] = [];
    let time = 0;
    const session = new CalculatorSession({ schedule: task => callbacks.push(task), now: () => time++, onResult: update => published.push(update) });
    const stale = session.request([{ id: 'i', text: 'integral(sin(50*x),0,10)' }]);
    for (let slice = 0; slice < 60; slice += 1) callbacks.shift()!();
    const fresh = session.request([{ id: 'i', text: '1+1' }]);
    while (callbacks.length) callbacks.shift()!();
    expect(published.map(update => update.generation)).toEqual([fresh]);
    expect(fresh).toBeGreaterThan(stale);
    expect(isFailure(published[0]!.rows[0]!.result)).toBe(false);
  });
});
