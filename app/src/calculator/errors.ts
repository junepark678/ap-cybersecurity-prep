import type { ErrorCode, Failure, Span } from './types';

/**
 * Internal control flow: the tokenizer, parser and evaluator throw this and the row-level code turns it
 * into a `Failure` value. It never crosses the public API.
 */
export class CalcFailure extends Error {
  constructor(readonly code: ErrorCode, readonly span: Span, message: string) {
    super(message);
    this.name = 'CalcFailure';
  }

  toFailure(): Failure {
    return { code: this.code, span: this.span, message: this.message };
  }
}

/** Raised by the numeric helpers, which know nothing about syntax; the evaluator adds the span. */
export class MathFailure extends Error {
  constructor(readonly code: ErrorCode, message: string) {
    super(message);
    this.name = 'MathFailure';
  }
}
