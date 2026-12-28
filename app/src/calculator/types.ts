/**
 * Shared vocabulary of the calculator core (ADR 0004 section 3).
 *
 * An operation returns either a value or a failure `{code, span, message}`, never both: a failed row
 * has no `value` property at all, so no partial or stale number can be read from it.
 */

/** Machine-readable failure codes pinned by ADR 0004. Later issues use the numerical ones. */
export type ErrorCode =
  | 'syntax' | 'unknownName' | 'arity' | 'limitExceeded' | 'invalidDomain' | 'divisionByZero' | 'overflow'
  | 'noRoot' | 'notConverged' | 'undefinedInInterval' | 'illConditioned' | 'insufficientData'
  | 'budgetExceeded' | 'cycle';

/** Half-open range `[start, end)` of UTF-16 offsets into the text of the row the failure belongs to. */
export interface Span { readonly start: number; readonly end: number }

/**
 * A failed operation. `code` and `span` are the contract; `message` is a human-readable diagnostic
 * (judgment call: ADR 0004 only requires `{code, span}`, an extra field cannot break a reader of that shape).
 * Syntax and expression errors always carry the offending span; for a limit on the number of rows the span
 * covers the whole row.
 */
export interface Failure {
  readonly code: ErrorCode;
  readonly span: Span;
  readonly message: string;
  /** With `unknownName`: more than one row defines the name. */
  readonly twice?: true;
}

/** A numeric result. */
export interface ValueResult { readonly value: number }

/**
 * Result of a function definition row such as `f(x)=x^2+a`. A definition has no number: it makes `f`
 * callable from other rows. Never a number, so a definition cannot be mistaken for a value.
 */
export interface DefinedResult {
  readonly defined: { readonly kind: 'function'; readonly name: string; readonly parameter: string };
}

/** Result of an empty or whitespace-only row. */
export interface BlankResult { readonly blank: true }

export type RowResult = ValueResult | DefinedResult | BlankResult | Failure;

export const isValue = (result: RowResult): result is ValueResult => 'value' in result;
export const isFailure = (result: RowResult): result is Failure => 'code' in result;
export const isDefined = (result: RowResult): result is DefinedResult => 'defined' in result;

/** Trigonometric angle unit. The default everywhere is radians. */
export type Angle = 'degrees' | 'radians';

/**
 * What a row text turned out to be. `invalid` rows failed to parse or exceeded a limit. A `relation` compares two sides
 * (`y < 2x + 1`, #376): it has no single value, and the graph draws it. So does a `parametric`, `polar` or `sequence` row (#363).
 */
export type RowKind = 'blank' | 'expression' | 'variable' | 'function' | 'relation' | 'parametric' | 'polar' | 'sequence' | 'invalid';

/** One editable row as the caller supplies it. `id` must be unique within a request. */
export interface RowInput { readonly id: string; readonly text: string }

/** One row of a computed snapshot. */
export interface RowOutput { readonly id: string; readonly kind: RowKind; readonly result: RowResult }
