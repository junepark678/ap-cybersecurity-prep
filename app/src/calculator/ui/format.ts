import { ct, type CalculatorTextKey } from '../../text/calculator';
import { isDefined, isFailure, isValue, type ErrorCode, type Failure, type RowOutput } from '../types';

/** Significant digits shown for a value. Twelve hide the last bits of binary rounding (`0.1+0.2` shows 0.3). */
export const SIGNIFICANT_DIGITS = 12;

/**
 * A value in the evaluator's own ASCII syntax, so what is shown can be typed back: plain decimals from 1e-6 up to
 * 1e12, scientific notation (`1.5e15`, `-2.5e-7`) beyond, at most twelve significant digits and no trailing zeros.
 */
export function formatValue(value: number): string {
  if (value === 0) return '0';
  const magnitude = Math.abs(value);
  if (magnitude >= 1e12 || magnitude < 1e-6) {
    const [mantissa, exponent] = value.toExponential(SIGNIFICANT_DIGITS - 1).split('e') as [string, string];
    const trimmed = mantissa.includes('.') ? mantissa.replace(/\.?0+$/, '') : mantissa;
    return `${trimmed}e${Number(exponent)}`;
  }
  return String(Number(value.toPrecision(SIGNIFICANT_DIGITS)));
}

const TITLES: Partial<Record<ErrorCode, CalculatorTextKey>> = {
  syntax: 'errorSyntax',
  unknownName: 'errorUnknownName',
  arity: 'errorArity',
  limitExceeded: 'errorLimitExceeded',
  invalidDomain: 'errorInvalidDomain',
  divisionByZero: 'errorDivisionByZero',
  overflow: 'errorOverflow',
  budgetExceeded: 'errorBudgetExceeded',
  cycle: 'errorCycle'
};

/** The short title a diagnostic code is shown under; numerical codes later issues use share one. */
export const failureTitle = (code: ErrorCode): string => ct(TITLES[code] ?? 'errorNumeric');

/** Where a failure points, in words: 1-based character positions of its span in the expression's text. */
export function failurePlace(failure: Failure, text: string): string {
  const { start, end } = failure.span;
  if (start >= text.length) return ct('problemAtEnd');
  if (end - start <= 1) return ct('problemAtCharacter', { start: start + 1 });
  return ct('problemAt', { start: start + 1, end });
}

/**
 * What one row's result says, as one line of text: `= 0.5`, `a = 2`, `Defines f(x)`, the empty string for a blank
 * row, or the diagnostic title and sentence. `text` is the source the output was computed from. Used for the result
 * line, history entries and announcements.
 */
export function describeOutput(output: RowOutput, text: string): string {
  const { result } = output;
  if (isFailure(result)) return `${failureTitle(result.code)}. ${result.message}`;
  if (isDefined(result)) return ct('resultDefinesFunction', { name: result.defined.name, parameter: result.defined.parameter });
  if (isValue(result)) {
    const value = formatValue(result.value);
    const name = output.kind === 'variable' ? variableName(text) : null;
    return name ? ct('resultVariable', { name, value }) : ct('resultValue', { value });
  }
  return '';
}

/** The name a variable definition defines (`a=2` defines `a`). */
export const variableName = (text: string): string | null => /^\s*([A-Za-z_][A-Za-z0-9_]*)\s*=/.exec(text)?.[1] ?? null;
