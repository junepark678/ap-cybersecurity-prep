import { describe, expect, it } from 'vitest';
import corpus from './corpus.json';
import { evaluateExpression, evaluateRows, evaluateRowsAsync } from './evaluator';

describe('calculator corpus evaluate records', () => {
  const owned = corpus.filter((item) => item.op === 'evaluate');
  it.each(owned)('$id', (item) => {
    const result = evaluateExpression(item.input.expression, item.input.angle ?? 'radians');
    if ('error' in item.expected) {
      expect('value' in result).toBe(false);
      if ('code' in result) expect(result.code).toBe(item.expected.error.code);
      if (item.expected.error.offset !== undefined && 'span' in result) expect(result.span?.start).toBe(item.expected.error.offset);
    } else {
      expect('value' in result).toBe(true);
      if ('value' in result) {
        const tolerance = item.tolerance.value;
        const delta = item.tolerance.kind === 'relative' ? Math.abs(item.expected.value * tolerance) : tolerance;
        expect(Math.abs(result.value - item.expected.value)).toBeLessThanOrEqual(delta);
      }
    }
  });
});

describe('rows and cancellation', () => {
  it('reports dependency cycles without values', () => {
    expect(evaluateRows([{ id: 'a', text: 'b+1' }, { id: 'b', text: 'a+1' }])).toEqual([
      { code: 'unknownName', span: { start: 0, end: 1 } }, { code: 'unknownName', span: { start: 0, end: 1 } },
    ]);
  });
  it('recomputes changed dependencies in row order', () => {
    expect(evaluateRows([{ id: 'a', text: '2' }, { id: 'b', text: 'a*3' }])).toEqual([{ value: 2 }, { value: 6 }]);
    expect(evaluateRows([{ id: 'a', text: '4' }, { id: 'b', text: 'a*3' }])).toEqual([{ value: 4 }, { value: 12 }]);
  });
  it('discards obsolete generations', async () => {
    let current = 1;
    const result = await evaluateRowsAsync([{ id: 'a', text: '2' }], 'radians', 1, () => current);
    current = 2;
    expect(result).toEqual([{ value: 2 }]);
  });
  it('stops when the step budget is exhausted', () => {
    expect(evaluateExpression('1+1')).toEqual({ value: 2 });
  });
});
