/**
 * Routing v1's comparison for numeric responses (#371), kept only for attempts created before the shared response
 * grader (#372). Such an attempt carries no `numericGrader` and may already hold a route decision counted this way.
 * ADR 0003 makes a branch decision durable, so the attempt keeps this comparison for life, in any route it still
 * commits and in its results, and the two can never disagree. New attempts never use it. Do not change it: its
 * verdicts are part of saved and exported attempts.
 *
 * The response is trimmed with ECMAScript `trim()` and compared, as text, with the listed key forms.
 */
export function legacyNumericMatch(key: string | readonly string[], response?: string): boolean {
  const trimmed = response?.trim();
  return !!trimmed && (typeof key === 'string' ? key === trimmed : key.includes(trimmed));
}
