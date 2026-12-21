import { describe, expect, it } from 'vitest';
import corpus from '../corpus.json';
import { fitRows } from './fit';
import reference from './reference.json';
import type { DataRow, Model } from './state';

const strings = (points: number[][]): DataRow[] => points.map(([x, y]) => [String(x), String(y)]);

describe('paired-data least squares', () => {
  it.each(reference)('agrees with the Decimal oracle for $name', ({ model, points, at, coefficients, prediction }) => {
    const result = fitRows(strings(points), model as Model);
    expect(result.status).toBe('fit');
    if (result.status !== 'fit') return;
    for (const [key, value] of Object.entries(coefficients)) {
      const actual = (result.fit as unknown as Record<string, number>)[key]!;
      expect(Math.abs(actual - value)).toBeLessThanOrEqual(1e-9 * Math.max(1, Math.abs(value)));
    }
    expect(Math.abs(result.fit.predict(at) - prediction)).toBeLessThanOrEqual(1e-9 * Math.max(1, Math.abs(prediction)));
  });

  it('uses the large-offset quadratic from ADR 0004 without losing accuracy near the data', () => {
    const fixture = corpus.find(entry => entry.id === 'quadratic-large-offset-fit')!;
    const result = fitRows(strings(fixture.input.points!), 'quadratic');
    expect(result.status).toBe('fit');
    if (result.status !== 'fit') return;
    const center = fixture.expected.center!;
    expect(result.fit.predict(center)).toBeCloseTo(10, 9);
    expect(result.fit.predict(center + 0.125)).toBeCloseTo(10.765625, 9);
  });

  it('ignores blank pairs but identifies missing values by source row and column', () => {
    expect(fitRows([['', ' '], ['0', '2'], [' ', '5'], ['9', '']], 'linear')).toEqual({
      status: 'invalid', points: [], issues: [{ code: 'missing', row: 3, column: 'x' }, { code: 'missing', row: 4, column: 'y' }]
    });
    expect(fitRows([['0', '2'], ['', ''], ['1', '4']], 'linear')).toMatchObject({ status: 'fit', fit: { m: 2, b: 2 } });
    expect(fitRows([['', ' ']], 'linear')).toEqual({ status: 'empty', points: [] });
  });

  it('rejects malformed and nonfinite cells without a partial fit', () => {
    expect(fitRows([['0', '2'], ['1', '4'], ['0x10', '3x'], ['2', '1e999']], 'linear')).toEqual({
      status: 'invalid', points: [], issues: [
        { code: 'numeric', row: 3, column: 'x' }, { code: 'numeric', row: 3, column: 'y' }, { code: 'numeric', row: 4, column: 'y' }
      ]
    });
  });

  it('identifies every nonpositive exponential response by source row', () => {
    const rows: DataRow[] = [['0', '2'], ['1', '0'], ['', ''], ['3', '-1'], ['4', '9']];
    expect(fitRows(rows, 'exponential')).toMatchObject({ status: 'invalid', issues: [{ code: 'positive', rows: [2, 4] }] });
    expect(fitRows(rows, 'quadratic')).toMatchObject({ status: 'fit' });
  });

  it.each([
    { model: 'quadratic', points: [[0, 1], [1, 2], [1, 3]], issue: { code: 'insufficientData', count: 3 } },
    { model: 'linear', points: [[2, 1], [2, 3], [2, 5]], issue: { code: 'illConditioned', reason: 'equalX' } },
    { model: 'exponential', points: [[2, 1]], issue: { code: 'insufficientData', count: 2 } },
    { model: 'quadratic', points: [[-1, 1], [-1 + Number.EPSILON, 2], [1, 3]], issue: { code: 'illConditioned', reason: 'rank' } }
  ])('rejects $issue.code for $model', ({ model, points, issue }) => {
    const result = fitRows(strings(points), model as Model);
    expect(result).toMatchObject({ status: 'invalid', issues: [issue] });
    expect(result).not.toHaveProperty('fit');
  });

  it.each(['linear', 'quadratic', 'exponential'] as const)('fits a constant response with undefined correlation for %s', model => {
    const result = fitRows([['0', '3'], ['1', '3'], ['2', '3']], model);
    expect(result).toMatchObject({ status: 'fit', fit: { r2: null } });
    if (result.status === 'fit') expect(result.fit.predict(3)).toBeCloseTo(3, 12);
  });
});
