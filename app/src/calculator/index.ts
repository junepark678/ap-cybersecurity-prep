/**
 * Offline calculator core (ADR 0004). Pure TypeScript, no UI, no browser API, no dynamic code execution.
 *
 *   tokenizer.ts   text to tokens                       parser.ts      Pratt parser, AST with spans, limits
 *   functions.ts   scientific operations                row-model.ts   rows, names, dependency graph, cycles
 *   evaluator.ts   step-wise evaluation of one row      engine.ts      incremental recompute and cache
 *   scheduler.ts   cooperative slices                   session.ts     generation tokens, cancel, publish
 */
import { RowEngine } from './engine';
import type { Angle, RowInput, RowOutput, RowResult } from './types';

export { LIMITS } from './limits';
export { RowEngine, RecomputeJob, type EngineHooks } from './engine';
export { CalculatorSession, type SessionOptions, type SessionUpdate } from './session';
export { drive, type Clock, type Scheduler } from './scheduler';
export { parseRow, type ParseOutcome } from './parser';
export {
  isDefined, isFailure, isValue,
  type Angle, type BlankResult, type DefinedResult, type ErrorCode, type Failure, type RowInput, type RowKind,
  type RowOutput, type RowResult, type Span, type ValueResult
} from './types';

/** Evaluates all rows in one go, without scheduling. For tests, tools and small inputs. */
export function evaluateRows(rows: readonly RowInput[], angle: Angle = 'radians'): readonly RowOutput[] {
  const job = new RowEngine().plan(rows, angle).run();
  for (let step = job.next(); ; step = job.next()) if (step.done) return step.value;
}

/** Evaluates one stand-alone expression (no other rows to refer to). */
export function evaluateExpression(text: string, angle: Angle = 'radians'): RowResult {
  return evaluateRows([{ id: 'expression', text }], angle)[0]!.result;
}
