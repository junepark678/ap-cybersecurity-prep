/** Helpers shared by the calculator's specs. Not part of the calculator itself. */
import { expect } from 'vitest';
import { isFailure, isValue, type RowResult } from './types';

/** The number of a successful result; fails the test when the result is anything else. */
export function valueOf(result: RowResult): number {
  if (!isValue(result)) throw new Error(`Expected a value, got ${JSON.stringify(result)}`);
  return result.value;
}

/** Asserts a failure with this code and span, and that no number leaked into it. */
export function expectFailure(result: RowResult, code: string, span: { start: number; end: number }): void {
  expect(isFailure(result), `expected failure ${code}, got ${JSON.stringify(result)}`).toBe(true);
  expect(result).toMatchObject({ code, span });
  expect(result).not.toHaveProperty('value');
  expect((result as { message: string }).message.length).toBeGreaterThan(0);
}

/** Relative closeness (absolute near zero), the corpus convention for elementary values. */
export function expectClose(actual: number, expected: number, relative = 1e-12): void {
  expect(Math.abs(actual - expected)).toBeLessThanOrEqual(relative * Math.abs(expected));
}
