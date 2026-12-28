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
  /**
   * Evaluation steps for one function with a derivative, an integral or a sum in it (#720). They are its own: the other rows are
   * drawn first, and none of them has less for it. The curve is shown as far as it has come, a piece every `plotPieceSteps`.
   */
  plotLongSteps: 16_000_000,
  plotPieceSteps: 40_000,
  /**
   * Evaluation steps all functions and pairs together may spend in one points job: roots, extrema, endpoints and
   * intersections of the drawn functions (ADR 0004 amendment, section 4, #349). Each function and each pair is granted at most
   * `plotFunctionSteps` of it.
   */
  pointsJobSteps: 600_000,
  /**
   * How many derivatives and integrals can be evaluating at once, one inside another's sampled expression
   * (through user functions too). Recorded in ADR 0004 sections 2 and 3 (the #359 amendment): it bounds the
   * generator nesting that one calculus operator inside another's integrand costs, so no chain of rows can
   * exhaust the call stack. Exceeding it is `limitExceeded`.
   */
  maxCalculusDepth: 4,
  /**
   * Terms of one `sum(term, k, from, to)` (ADR 0004, #363 amendment). The bounds must be whole numbers, and `to - from + 1`
   * above this is `limitExceeded` before any term is computed: the evaluator never truncates a sum.
   */
  maxSumTerms: 1000,
  /** Indexes of one `seq(term, n, from, to)` row (#363): more is `limitExceeded`, never a shorter plot. */
  maxSequenceTerms: 500,
  /** Pieces in one `{ ... }` (#363). */
  maxPieces: 8,
  /** Largest whole number a sum or sequence bound may be: every index below it is exact in binary64. */
  maxIndex: 1_000_000_000,
  /** Longest stretch of computation between two yields to the scheduler, in milliseconds. */
  sliceMs: 8,
  /** Longest delay before a cancelled or superseded job stops computing, in milliseconds. */
  cancelMs: 50
} as const;
