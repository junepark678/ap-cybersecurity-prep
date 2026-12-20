/**
 * Hard limits from ADR 0004 sections 1 and 2. They bound the work one request can cause, so the
 * numbers live in one place and every module (and test) reads them from here.
 */
export const LIMITS = {
  /** Rows per calculator. Rows from the 33rd on are rejected with `limitExceeded`. */
  maxRows: 32,
  /** Characters per row. The excess characters are the diagnostic span. */
  maxCharacters: 512,
  /** Syntax nodes per row. The node that would be the 257th is the diagnostic span. */
  maxNodes: 256,
  /**
   * Nesting depth per row: how many parentheses, call argument lists, prefix operators and right-hand
   * operands can enclose one another. The top level is depth 0, so 32 nested parentheses are accepted
   * and the 33rd is rejected. (Left-associative chains such as `1+1+1+...` do not nest.)
   */
  maxDepth: 32,
  /** Evaluation steps (one per syntax node visited, user-function bodies included) per job. */
  maxSteps: 100_000,
  /**
   * Evaluation steps one function may spend in one graph job (ADR 0004 amendment, section 4). The 100,000 of
   * `maxSteps` is sized for a row; a plot samples one function at hundreds of x, so it has a separate cap of the same size.
   */
  plotFunctionSteps: 100_000,
  /** Evaluation steps all functions together may spend in one graph job (ADR 0004 amendment, section 4). */
  plotJobSteps: 200_000,
  /** Longest stretch of computation between two yields to the scheduler, in milliseconds. */
  sliceMs: 8,
  /** Longest delay before a cancelled or superseded job stops computing, in milliseconds. */
  cancelMs: 50
} as const;
