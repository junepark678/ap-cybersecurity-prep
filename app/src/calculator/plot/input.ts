import { evaluateExpression } from '../index';
import { isFailure, isValue } from '../types';

export type ParsedNumber = { readonly ok: true; readonly value: number } | { readonly ok: false; readonly reason: string };

/**
 * Reads a number a person typed into a graph field, with the calculator's own expression syntax (`-2pi`, `1e3`,
 * `sqrt(2)`), so a bound can be given the way a row would. Never throws; the reason is the evaluator's diagnostic.
 */
export function parseNumber(text: string): ParsedNumber {
  if (text.trim() === '') return { ok: false, reason: '' };
  const result = evaluateExpression(text);
  if (isValue(result)) return { ok: true, value: result.value };
  return { ok: false, reason: isFailure(result) ? result.message : '' };
}
