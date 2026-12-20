import { enterableKey } from './numeric-entry';

/**
 * A numeric item's key: one accepted value or a non-empty list of them. Each is an exact integer, decimal or fraction
 * (#372) whose whole part fits the entry limit, so at least one entry can be correct. The compiler applies the same rule
 * (`tools/apcy/versioned.py`).
 */
export function validNumericKey(key: unknown): boolean {
  const forms = Array.isArray(key) ? key : [key];
  return forms.length > 0 && forms.every(form => typeof form === 'string' && enterableKey(form));
}
