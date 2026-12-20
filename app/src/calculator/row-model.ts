import type { Node, ParsedRow } from './ast';
import { BUILTINS, CONSTANTS } from './functions';
import { LIMITS } from './limits';
import type { ParseOutcome } from './parser';
import type { Failure, RowInput, RowKind, Span } from './types';

/** One use of a name inside a row, in source order. */
export interface Reference {
  readonly name: string;
  /** The name itself. */
  readonly span: Span;
  readonly isCall: boolean;
  readonly argumentCount: number;
  /** The whole call, for diagnostics about its arguments. */
  readonly callSpan: Span;
}

/** What the model knows about one row before anything is evaluated. */
export interface AnalyzedRow {
  readonly index: number;
  readonly id: string;
  readonly text: string;
  readonly kind: RowKind;
  readonly parsed: ParsedRow | null;
  /** Name this row defines, or null. */
  readonly defines: string | null;
  /** Names used by the row (a function's parameter is not a reference), in source order. */
  readonly references: readonly Reference[];
  /** True when the row calls a trigonometric function, so changing the angle mode changes its result. */
  readonly usesAngle: boolean;
  /** Indexes of the rows that define a name this row uses, ascending, without duplicates. */
  readonly dependencies: readonly number[];
  /** A failure known without evaluating: parse error, limit, bad name, arity or cycle. */
  readonly staticFailure: Failure | null;
}

export interface RowModel {
  readonly rows: readonly AnalyzedRow[];
  /** Names to the indexes of the rows defining them. More than one definer makes the name ambiguous. */
  readonly definers: ReadonlyMap<string, readonly number[]>;
  /** Row indexes, every row after the rows it depends on; ties and cycle members in row order. */
  readonly order: readonly number[];
  /** The seeds plus every row that depends on them, directly or through other rows. */
  withDependents(seeds: Iterable<number>): Set<number>;
}

const wholeRow = (text: string): Span => ({ start: 0, end: text.length });

/**
 * Builds the row model of one request: classifies each row, finds the names rows define and use, links
 * rows into a dependency graph, flags cycles and orders the rows so each follows what it depends on.
 * The order of the rows in the request never changes what any row means (row 33 onward is the one
 * exception: ADR 0004 caps the number of rows). `parse` is injected so the caller can cache parses.
 */
export function buildRowModel(inputs: readonly RowInput[], parse: (text: string) => ParseOutcome): RowModel {
  const seen = new Set<string>();
  for (const input of inputs) {
    if (seen.has(input.id)) throw new TypeError(`Duplicate calculator row id '${input.id}'.`);
    seen.add(input.id);
  }

  const drafts = inputs.map((input, index) => draft(input, index, parse));
  const definers = new Map<string, number[]>();
  for (const row of drafts) {
    if (row.defines) definers.set(row.defines, [...(definers.get(row.defines) ?? []), row.index]);
  }
  for (const row of drafts) {
    row.dependencies = [...new Set(row.references.flatMap(ref => definers.get(ref.name) ?? []))].sort((a, b) => a - b);
  }

  const { order, cyclic } = orderRows(drafts);
  const rows: AnalyzedRow[] = drafts.map(row => {
    const staticFailure = row.staticFailure ?? cycleFailure(row, cyclic, drafts) ?? resolutionFailure(row, drafts, definers);
    return { ...row, staticFailure };
  });

  const dependents: number[][] = rows.map(() => []);
  for (const row of rows) for (const dependency of row.dependencies) dependents[dependency]!.push(row.index);

  return {
    rows, definers, order,
    withDependents(seeds) {
      const result = new Set<number>(seeds);
      const pending = [...result];
      for (let next = pending.pop(); next !== undefined; next = pending.pop()) {
        for (const dependent of dependents[next]!) {
          if (!result.has(dependent)) {
            result.add(dependent);
            pending.push(dependent);
          }
        }
      }
      return result;
    }
  };
}

type Draft = { -readonly [K in keyof AnalyzedRow]: AnalyzedRow[K] };

function draft(input: RowInput, index: number, parse: (text: string) => ParseOutcome): Draft {
  const base = { index, id: input.id, text: input.text, defines: null, references: [], usesAngle: false, dependencies: [] };
  if (index >= LIMITS.maxRows) {
    return {
      ...base, kind: 'invalid', parsed: null,
      staticFailure: { code: 'limitExceeded', span: wholeRow(input.text), message: `A calculator can have at most ${LIMITS.maxRows} rows.` }
    };
  }
  const outcome = parse(input.text);
  if (!outcome.ok) return { ...base, kind: 'invalid', parsed: null, staticFailure: outcome.failure };
  const parsed = outcome.row;
  if (parsed.kind === 'blank') return { ...base, kind: 'blank', parsed, staticFailure: null };
  // A function's parameter is not a reference to any row: it shadows a row of the same name.
  const scope = parsed.kind === 'function' ? parsed.parameter : null;
  const references = collectReferences(parsed.expression, scope);
  return {
    ...base, kind: parsed.kind, parsed, references, staticFailure: null,
    defines: parsed.kind === 'variable' || parsed.kind === 'function' ? parsed.name : null,
    usesAngle: references.some(ref => ref.isCall && BUILTINS.get(ref.name)?.usesAngle === true)
  };
}

function collectReferences(node: Node, parameter: string | null, into: Reference[] = []): Reference[] {
  switch (node.type) {
    case 'number': break;
    case 'name':
      if (node.name !== parameter && !CONSTANTS.has(node.name)) {
        into.push({ name: node.name, span: node.span, isCall: false, argumentCount: 0, callSpan: node.span });
      }
      break;
    case 'unary':
    case 'factorial':
      collectReferences(node.operand, parameter, into);
      break;
    case 'binary':
      collectReferences(node.left, parameter, into);
      collectReferences(node.right, parameter, into);
      break;
    case 'call':
      into.push({ name: node.name, span: node.nameSpan, isCall: true, argumentCount: node.args.length, callSpan: node.span });
      for (const arg of node.args) collectReferences(arg, parameter, into);
      break;
  }
  return into;
}

/**
 * Tarjan's strongly connected components over "depends on" edges. Components come out dependencies first,
 * which is the evaluation order. A component with several rows, or one row that uses its own name, is a cycle.
 */
function orderRows(rows: readonly Draft[]): { order: number[]; cyclic: Map<number, number[]> } {
  const order: number[] = [];
  const cyclic = new Map<number, number[]>();
  const indexOf = new Map<number, number>();
  const lowLink = new Map<number, number>();
  const stack: number[] = [];
  const onStack = new Set<number>();
  let counter = 0;

  const visit = (row: number): void => {
    indexOf.set(row, counter);
    lowLink.set(row, counter);
    counter += 1;
    stack.push(row);
    onStack.add(row);
    for (const next of rows[row]!.dependencies) {
      if (!indexOf.has(next)) {
        visit(next);
        lowLink.set(row, Math.min(lowLink.get(row)!, lowLink.get(next)!));
      } else if (onStack.has(next)) {
        lowLink.set(row, Math.min(lowLink.get(row)!, indexOf.get(next)!));
      }
    }
    if (lowLink.get(row) !== indexOf.get(row)) return;
    const component: number[] = [];
    for (let member = stack.pop()!; ; member = stack.pop()!) {
      onStack.delete(member);
      component.push(member);
      if (member === row) break;
    }
    component.sort((a, b) => a - b);
    order.push(...component);
    if (component.length > 1 || rows[row]!.dependencies.includes(row)) {
      for (const member of component) cyclic.set(member, component);
    }
  };
  for (const row of rows) if (!indexOf.has(row.index)) visit(row.index);
  return { order, cyclic };
}

function cycleFailure(row: Draft, cyclic: ReadonlyMap<number, readonly number[]>, rows: readonly Draft[]): Failure | null {
  const component = cyclic.get(row.index);
  if (!component) return null;
  const names = component.map(member => rows[member]!.defines);
  // Point at the first use of a name that leads back into the cycle.
  const reference = row.references.find(ref => names.includes(ref.name));
  return {
    code: 'cycle', span: reference?.span ?? wholeRow(row.text),
    message: `Rows that depend on each other cannot be evaluated (cycle: ${names.join(', ')}).`
  };
}

/** Unknown, ambiguous or misused names and wrong argument counts, reported at the first offending use. */
function resolutionFailure(row: Draft, rows: readonly Draft[], definers: ReadonlyMap<string, readonly number[]>): Failure | null {
  for (const ref of row.references) {
    const failure = ref.isCall ? checkCall(ref, rows, definers) : checkVariable(ref, rows, definers);
    if (failure) return failure;
  }
  return null;
}

function checkVariable(ref: Reference, rows: readonly Draft[], definers: ReadonlyMap<string, readonly number[]>): Failure | null {
  if (BUILTINS.has(ref.name)) return fail('unknownName', ref.span, `'${ref.name}' is a function; write ${ref.name}(...) to call it.`);
  const found = definers.get(ref.name);
  if (!found) return fail('unknownName', ref.span, `Unknown name '${ref.name}'.`);
  if (found.length > 1) return fail('unknownName', ref.span, `'${ref.name}' is defined by more than one row.`);
  if (rows[found[0]!]!.kind === 'function') return fail('unknownName', ref.span, `'${ref.name}' is a function; write ${ref.name}(...) to call it.`);
  return null;
}

function checkCall(ref: Reference, rows: readonly Draft[], definers: ReadonlyMap<string, readonly number[]>): Failure | null {
  const builtin = BUILTINS.get(ref.name);
  if (builtin) {
    if (ref.argumentCount >= builtin.minArgs && ref.argumentCount <= builtin.maxArgs) return null;
    const expected = builtin.maxArgs === Infinity ? `at least ${builtin.minArgs}` : `${builtin.minArgs}`;
    return fail('arity', ref.callSpan, `${ref.name} takes ${expected} argument${builtin.minArgs === 1 ? '' : 's'}, not ${ref.argumentCount}.`);
  }
  const found = definers.get(ref.name);
  if (!found) return fail('unknownName', ref.span, `Unknown function '${ref.name}'.`);
  if (found.length > 1) return fail('unknownName', ref.span, `'${ref.name}' is defined by more than one row.`);
  if (rows[found[0]!]!.kind !== 'function') {
    return fail('unknownName', ref.span, `'${ref.name}' is a variable, not a function; write ${ref.name}*(...) to multiply.`);
  }
  if (ref.argumentCount !== 1) return fail('arity', ref.callSpan, `${ref.name} takes 1 argument, not ${ref.argumentCount}.`);
  return null;
}

const fail = (code: Failure['code'], span: Span, message: string): Failure => ({ code, span, message });
