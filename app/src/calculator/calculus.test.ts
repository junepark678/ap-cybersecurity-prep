import { describe, expect, it } from 'vitest';
import corpus from './corpus.json';
import { evaluateExpression } from './index';
import { CalculatorSession } from './session';
import { valueOf } from './testing';

const records = (corpus as { id: string; op: string; input: { expression: string; at?: number; interval?: number[] }; expected: { value?: number; error?: { code: string } }; tolerance: { kind: string; value: string } | null }[])
  .filter(item => item.op === 'derivative' || item.op === 'integral');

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
  });
  it.each(['derivative(abs(x),0)', 'derivative(abs(x),1e-12)'])('rejects cusp derivative %s', text => {
    expect(evaluateExpression(text)).toMatchObject({ code: 'notConverged' });
  });
  it.each(['integral(1/x,-1,1)', 'integral(ln(x),-1,1)', 'integral(1/(x-0.1),0,1)'])('rejects undefined integral %s', text => {
    const result = evaluateExpression(text);
    expect(result).toMatchObject({ code: text.includes('0.1') ? 'notConverged' : 'undefinedInInterval' });
    expect(result).not.toHaveProperty('value');
  });
  it('reports malformed syntax with a diagnostic and no value', () => {
    const result = evaluateExpression('integral(x,0,)');
    expect(result).toMatchObject({ code: 'syntax', message: expect.any(String) });
    expect(result).not.toHaveProperty('value');
  });
  it('cancels a long integral after a scheduler step without publishing a result', () => {
    const callbacks: (() => void)[] = [];
    const output: unknown[] = [];
    let time = 0;
    const session = new CalculatorSession({ schedule: task => callbacks.push(task), now: () => time++, onResult: result => output.push(result) });
    session.request([{ id: 'i', text: 'integral(exp(-x^2),0,100)' }]);
    callbacks.shift()!();
    session.cancel();
    expect(output).toEqual([]);
  });
});
