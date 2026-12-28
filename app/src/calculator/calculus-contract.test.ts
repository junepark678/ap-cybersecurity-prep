import { writeFileSync } from 'node:fs';
import { describe, expect, it } from 'vitest';
import corpus from './calculus-contract-corpus.json';
import { CalculatorSession, evaluateExpression, evaluateRows, isFailure, type RowInput, type RowResult, type SessionUpdate } from './index';

/**
 * The frozen calculus reliability contract (issue #359, PR #428; reconciliation rulings K1-K11, and K12 and K13 of #720). Every row of
 * `calculus-contract-corpus.json` is a gate unless it is a documented limitation. A row has one of these outcomes:
 *
 *   value             the number, within its tolerance, and nothing else
 *   zero              exactly 0
 *   failure           a failure whose code is one of `codes` (more than one only where the contract says so)
 *   value-or-failure  the number within tolerance, or the one named failure; never any other number
 *   structural-*      a request of several rows, judged on its last row (sync and scheduled)
 *   limitation        documented and not judged: it must only not crash
 *
 * The expected numbers were derived by `tests/calculus_contract_oracle.py` (closed forms and Decimal series),
 * and `tests/test_calculus_contract_corpus.py` checks them there; nothing was read back from this app.
 */
interface Row {
  id: string;
  expression?: string;
  angle?: 'degrees' | 'radians';
  outcome: 'value' | 'zero' | 'failure' | 'value-or-failure' | 'limitation' | 'structural-failure' | 'structural-value';
  expected?: string;
  tolerance?: { kind: 'relative' | 'absolute' | 'exact'; value: string };
  codes?: string[];
  gate: boolean;
  rows?: RowInput[];
}

const rows = corpus as Row[];

/** A reason the result violates the row, or null when it satisfies it. */
function violation(row: Row, result: RowResult): string | null {
  const failed = isFailure(result);
  if (failed && 'value' in result) return 'a failure carries a value';
  const matchesValue = (): string | null => {
    if (failed) return null;
    if (!('value' in result)) return 'not a value';
    const actual = result.value;
    const expected = Number(row.expected);
    const tolerance = row.tolerance!;
    if (!Number.isFinite(actual)) return `non-finite value ${actual}`;
    if (tolerance.kind === 'exact') return actual === 0 ? null : `${actual} is not exactly 0`;
    const limit = Number(tolerance.value) * (tolerance.kind === 'relative' ? Math.abs(expected) : 1);
    return Math.abs(actual - expected) <= limit ? null : `${actual} is off by ${Math.abs(actual - expected)} (allowed ${limit}) from ${expected}`;
  };
  const matchesCode = (): string | null =>
    failed && row.codes!.includes(result.code) ? null : `${failed ? `code ${result.code}` : 'a value'} is not one of ${row.codes!.join(', ')}`;
  switch (row.outcome) {
    case 'value':
    case 'zero':
    case 'structural-value':
      return failed ? `failed with ${result.code}: ${result.message}` : matchesValue();
    case 'failure':
    case 'structural-failure':
      return matchesCode();
    case 'value-or-failure':
      return failed ? matchesCode() : matchesValue();
    case 'limitation':
      return null;
  }
}

/** What an evaluation returned, for the baseline record: a value (full precision) or a failure code. */
const observed = (result: RowResult): string =>
  isFailure(result) ? result.code : 'value' in result ? String(result.value) : JSON.stringify(result);

/** The result of the last row of a request, evaluated synchronously. */
const evaluateLast = (row: Row): RowResult =>
  row.rows ? evaluateRows(row.rows)[row.rows.length - 1]!.result : evaluateExpression(row.expression!, row.angle ?? 'radians');

/** The same request through a session whose scheduler the test drives one slice at a time. */
function evaluateScheduled(input: readonly RowInput[]): RowResult {
  const callbacks: (() => void)[] = [];
  const published: SessionUpdate[] = [];
  let time = 0;
  const session = new CalculatorSession({ schedule: task => callbacks.push(task), now: () => time++, onResult: update => published.push(update) });
  session.request(input);
  while (callbacks.length) callbacks.shift()!();
  expect(published).toHaveLength(1);
  return published[0]!.rows[input.length - 1]!.result;
}

const judged = rows.filter(row => row.gate);

describe('calculus contract corpus', () => {
  it('has the frozen shape', () => {
    expect(rows).toHaveLength(77);
    expect(judged).toHaveLength(75);
    expect(rows.filter(row => !row.gate).map(row => row.outcome)).toEqual(['limitation', 'limitation']);
  });

  it.each(judged.map(row => [row.id, row.expression ?? row.outcome, row] as const))('%s %s', (_id, _text, row) => {
    const result = evaluateLast(row);
    expect(violation(row, result), JSON.stringify(result)).toBeNull();
    if (row.rows) expect(violation(row, evaluateScheduled(row.rows)), 'scheduled').toBeNull();
  });

  it('does not crash on the documented limitations (their values are not judged)', () => {
    for (const row of rows.filter(item => !item.gate)) {
      const result = evaluateLast(row);
      expect('value' in result || isFailure(result), row.expression).toBe(true);
    }
  });

  it('gives the same result when the scheduler drives a scalar row', () => {
    for (const row of judged.filter(item => item.expression && ['cc01', 'cc07', 'cc15', 'cc35', 'cc46', 'cc47'].includes(item.id))) {
      const sync = evaluateLast(row);
      const scheduled = evaluateScheduled([{ id: 'expression', text: row.expression! }]);
      expect(JSON.stringify(scheduled), row.expression).toBe(JSON.stringify(sync));
    }
  });

  it.runIf(process.env.CALCULUS_CONTRACT_OBSERVED)('writes what every row returned, for the baseline record', () => {
    const lines = rows.map(row => {
      const result = evaluateLast(row);
      return { id: row.id, expression: row.expression ?? row.outcome, gate: row.gate, observed: observed(result), pass: violation(row, result) === null, why: violation(row, result) };
    });
    writeFileSync(process.env.CALCULUS_CONTRACT_OBSERVED!, JSON.stringify(lines, null, 1) + '\n');
  });
});
