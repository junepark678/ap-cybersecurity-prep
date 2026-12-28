import { boundBy, COORDINATES, endless, INDEXED_CALLS, PATH_PARAMETER, type CallNode, type Comparison, type Node, type ParsedRow } from './ast';
import { BUILTINS, CONSTANTS, ENDLESS } from './functions';
import { LIMITS } from './limits';
import { namesOf, type Names } from './names';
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
  /**
   * True for a call written with the enclosing function's own parameter name, such as `x(3)` inside
   * `f(x)=x(3)`. The parameter shadows every row of that name, so this is a number being "called": it never
   * depends on a row, and always fails.
   */
  readonly shadowed: boolean;
  /** Of a letter in letters that stand right before a parenthesis: where they stand. */
  readonly run?: Span;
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
  /** What the rows define, as `parseRow` and the calculator's field take it. */
  readonly names: Names;
  /** Names to the indexes of the rows defining them. More than one definer makes the name ambiguous. */
  readonly definers: ReadonlyMap<string, readonly number[]>;
  /**
   * Row indexes, every row after the rows it depends on; ties and cycle members in row order. The rows past
   * the row limit come last, in row order.
   */
  readonly order: readonly number[];
  /** The seeds (indexes below the row limit) plus every row that depends on them, directly or through other rows. */
  withDependents(seeds: Iterable<number>): Set<number>;
}

const wholeRow = (text: string): Span => ({ start: 0, end: text.length });

/** Throws `TypeError` when two of the rows the calculator evaluates (the first `LIMITS.maxRows`) share an id. */
export function assertUniqueIds(inputs: readonly RowInput[]): void {
  const seen = new Set<string>();
  for (let index = 0, end = Math.min(inputs.length, LIMITS.maxRows); index < end; index += 1) {
    const id = inputs[index]!.id;
    if (seen.has(id)) throw new TypeError(`Duplicate calculator row id '${id}'.`);
    seen.add(id);
  }
}

const NONE: readonly never[] = [];

/**
 * A row past the row limit. It is only marked: its text is never parsed, hashed or copied, and only its
 * length is read (the failure covers the whole row), so a huge row costs the same as an empty one.
 */
function overflowRow(input: RowInput, index: number): AnalyzedRow {
  return {
    index, id: input.id, text: input.text, kind: 'invalid', parsed: null, defines: null, references: NONE,
    usesAngle: false, dependencies: NONE,
    staticFailure: { code: 'limitExceeded', span: wholeRow(input.text), message: `at most ${LIMITS.maxRows} rows` }
  };
}

/**
 * Builds the row model of one request: classifies each row, finds the names rows define and use, links
 * rows into a dependency graph, flags cycles and orders the rows so each follows what it depends on.
 * The order of the rows in the request never changes what any row means (row 33 onward is the one
 * exception: ADR 0004 caps the number of rows). `parse` is injected so the caller can cache parses; it is given the names the
 * rows define, which say what a run of letters means.
 *
 * Cooperative: it yields after each unit of work (parsing one row, linking one row, visiting one row of the
 * ordering, marking one row past the limit), so a scheduler can interleave other work and cancel it. Only the
 * first `LIMITS.maxRows` rows are parsed and linked; the rest are marked and nothing more. The caller is
 * responsible for `assertUniqueIds`, which must run before the first step.
 */
export function* planRowModel(inputs: readonly RowInput[], parse: (text: string, names: Names) => ParseOutcome): Generator<void, RowModel> {
  const count = Math.min(inputs.length, LIMITS.maxRows);
  const names = namesOf(inputs.slice(0, count).map(({ text }) => text));
  const drafts: Draft[] = [];
  for (let index = 0; index < count; index += 1) {
    drafts.push(draft(inputs[index]!, index, text => parse(text, names)));
    yield;
  }
  const definers = new Map<string, number[]>();
  for (const row of drafts) {
    if (row.defines) definers.set(row.defines, [...(definers.get(row.defines) ?? []), row.index]);
    yield;
  }
  for (const row of drafts) {
    row.references = withWords(row.references, definers);
    // A shadowed call refers to the parameter, not to a row.
    row.dependencies = [...new Set(row.references.flatMap(ref => ref.shadowed ? [] : definers.get(ref.name) ?? []))].sort((a, b) => a - b);
    yield;
  }

  const { order, cyclic } = yield* orderRows(drafts);
  const rows: AnalyzedRow[] = [];
  for (const row of drafts) {
    const staticFailure = row.staticFailure ?? cycleFailure(row, cyclic, drafts) ?? resolutionFailure(row, drafts, definers);
    rows.push({ ...row, staticFailure });
    yield;
  }

  const dependents: number[][] = rows.map(() => []);
  for (const row of rows) {
    for (const dependency of row.dependencies) dependents[dependency]!.push(row.index);
    yield;
  }

  for (let index = count; index < inputs.length; index += 1) {
    rows.push(overflowRow(inputs[index]!, index));
    order.push(index);
    yield;
  }

  return {
    rows, names, definers, order,
    withDependents(seeds) {
      const result = new Set<number>(seeds);
      const pending = [...result];
      for (let next = pending.pop(); next !== undefined; next = pending.pop()) {
        for (const dependent of dependents[next] ?? NONE) {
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

/**
 * `sgn(x)` with no such function is a name that is missing, not s times g times n (#720): where two or more of the letters right
 * before a parenthesis stand for nothing, those are read as the call of a function that is not there. `ax(x - 1)` is a product.
 */
function withWords(references: readonly Reference[], definers: ReadonlyMap<string, unknown>): readonly Reference[] {
  const missing = (ref: Reference): boolean => ref.name !== ENDLESS && !ref.shadowed && !(ref.isCall && BUILTINS.has(ref.name)) && !definers.has(ref.name) && !(COORDINATES as readonly string[]).includes(ref.name);
  return references.map(ref => {
    const { run } = ref;
    if (!run || !missing(ref) || !references.some(other => other.run?.start === run.start && other.name !== ref.name && missing(other))) return ref;
    return { ...ref, isCall: true, span: run, callSpan: run };
  });
}

type Draft = { -readonly [K in keyof AnalyzedRow]: AnalyzedRow[K] };

function draft(input: RowInput, index: number, parse: (text: string) => ParseOutcome): Draft {
  const base = { index, id: input.id, text: input.text, defines: null, references: [], usesAngle: false, dependencies: [] };
  const outcome = parse(input.text);
  if (!outcome.ok) return { ...base, kind: 'invalid', parsed: null, staticFailure: outcome.failure };
  const parsed = outcome.row;
  if (parsed.kind === 'blank') return { ...base, kind: 'blank', parsed, staticFailure: null };
  const references = referencesOf(parsed);
  return {
    ...base, kind: parsed.kind, parsed, references, staticFailure: null,
    defines: parsed.kind === 'variable' || parsed.kind === 'function' ? parsed.name : null,
    usesAngle: parsed.kind === 'polar' || references.some(ref => ref.isCall && BUILTINS.get(ref.name)?.usesAngle === true)
  };
}

const referencesOfComparison = (comparison: Comparison | null, shadowed: readonly string[], into: Reference[]): Reference[] =>
  (comparison?.operands ?? []).reduce<Reference[]>((all, operand) => collectReferences(operand, shadowed, all), into);

/**
 * The names a non-blank row uses. A function's parameter is not a reference to any row: it shadows a row of the same name. A
 * relation is drawn in x and y (#376).
 * A parametric row shadows `t`, a polar row `theta`, and a sequence its own index in its term (#363); the bounds of a sequence and
 * of a range are ordinary expressions in the rows.
 */
function referencesOf(parsed: Exclude<ParsedRow, { kind: 'blank' }>): Reference[] {
  switch (parsed.kind) {
    case 'relation': return referencesOfComparison(parsed.comparison, [...COORDINATES], []);
    case 'parametric': {
      const shadowed = [PATH_PARAMETER.parametric];
      return referencesOfComparison(parsed.range, shadowed, collectReferences(parsed.y, shadowed, collectReferences(parsed.x, shadowed)));
    }
    case 'polar': {
      const shadowed = [PATH_PARAMETER.polar];
      return referencesOfComparison(parsed.range, shadowed, collectReferences(parsed.radius, shadowed));
    }
    case 'sequence':
      return collectReferences(parsed.to, [], collectReferences(parsed.from, [], collectReferences(parsed.term, [parsed.index])));
    case 'function': return collectReferences(parsed.expression, [parsed.parameter]);
    default: return collectReferences(parsed.expression, []);
  }
}

/** Whether an argument is an integral's bound at ∞ or −∞. */
const isEndlessBound = (node: CallNode, index: number): boolean => node.name === 'integral' && index > 0 && endless(node.args[index]!) !== 0;

/**
 * `shadowed` lists the names that are not rows here: a function's parameter and, inside the expression of a
 * derivative or an integral, its letter as well. The enclosing names stay visible there, only that letter is added.
 */
function collectReferences(node: Node, shadowed: readonly string[], into: Reference[] = []): Reference[] {
  switch (node.type) {
    case 'number': break;
    case 'name':
      if (!shadowed.includes(node.name) && !CONSTANTS.has(node.name)) {
        // ∞ is no letter to give a value, and no value either.
        into.push({ name: node.name, span: node.span, isCall: node.name === ENDLESS, argumentCount: 0, callSpan: node.span, shadowed: false, run: node.run });
      }
      break;
    case 'unary':
    case 'factorial':
      collectReferences(node.operand, shadowed, into);
      break;
    case 'binary':
      collectReferences(node.left, shadowed, into);
      collectReferences(node.right, shadowed, into);
      break;
    case 'piecewise':
      for (const piece of node.pieces) {
        referencesOfComparison(piece.condition, shadowed, into);
        collectReferences(piece.value, shadowed, into);
      }
      break;
    case 'call': {
      into.push({
        name: node.name, span: node.nameSpan, isCall: true, argumentCount: node.args.length, callSpan: node.span,
        shadowed: shadowed.includes(node.name), run: node.run
      });
      const indexed = INDEXED_CALLS.includes(node.name);
      for (let index = 0; index < node.args.length; index += 1) {
        // The index of a sum is a name of the call's own, never a reference; it shadows rows inside the term.
        if ((indexed && index === 1) || isEndlessBound(node, index)) continue;
        const letter = index === 0 ? boundBy(node) : null;
        const indexName = indexed && index === 0 && node.args[1]?.type === 'name' ? [node.args[1].name] : [];
        collectReferences(node.args[index]!, letter !== null ? [...shadowed, letter] : [...shadowed, ...indexName], into);
      }
      break;
    }
  }
  return into;
}

/**
 * Tarjan's strongly connected components over "depends on" edges. Components come out dependencies first,
 * which is the evaluation order. A component with several rows, or one row that uses its own name, is a cycle.
 */
function* orderRows(rows: readonly Draft[]): Generator<void, { order: number[]; cyclic: Map<number, number[]> }> {
  const order: number[] = [];
  const cyclic = new Map<number, number[]>();
  const indexOf = new Map<number, number>();
  const lowLink = new Map<number, number>();
  const stack: number[] = [];
  const onStack = new Set<number>();
  let counter = 0;

  // Recursive, but never deeper than the number of rows that can depend on one another (at most 32).
  const visit = function* (row: number): Generator<void> {
    indexOf.set(row, counter);
    lowLink.set(row, counter);
    counter += 1;
    stack.push(row);
    onStack.add(row);
    yield;
    for (const next of rows[row]!.dependencies) {
      if (!indexOf.has(next)) {
        yield* visit(next);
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
  for (const row of rows) if (!indexOf.has(row.index)) yield* visit(row.index);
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
    message: `cycle: ${names.join(', ')}`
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
  const found = definers.get(ref.name);
  if (!found && BUILTINS.has(ref.name)) return fail('unknownName', ref.span, `'${ref.name}' is a function`);
  if (!found) return fail('unknownName', ref.span, `Unknown name '${ref.name}'.`);
  if (found.length > 1) return { ...fail('unknownName', ref.span, `'${ref.name}' is defined by more than one row.`), twice: true };
  if (rows[found[0]!]!.kind === 'function') return fail('unknownName', ref.span, `'${ref.name}' is a function`);
  return null;
}

function checkCall(ref: Reference, rows: readonly Draft[], definers: ReadonlyMap<string, readonly number[]>): Failure | null {
  if (ref.shadowed) return fail('unknownName', ref.span, `'${ref.name}' is not a function`);
  const builtin = BUILTINS.get(ref.name);
  if (builtin) {
    if (ref.argumentCount >= builtin.minArgs && ref.argumentCount <= builtin.maxArgs) return null;
    const expected = builtin.maxArgs === Infinity ? `at least ${builtin.minArgs}` : `${builtin.minArgs}`;
    return fail('arity', ref.callSpan, `${ref.name} takes ${expected} argument${builtin.minArgs === 1 ? '' : 's'}, not ${ref.argumentCount}.`);
  }
  const found = definers.get(ref.name);
  if (!found) return fail('unknownName', ref.span, `Unknown function '${ref.name}'.`);
  if (found.length > 1) return { ...fail('unknownName', ref.span, `'${ref.name}' is defined by more than one row.`), twice: true };
  if (rows[found[0]!]!.kind !== 'function') {
    return fail('unknownName', ref.span, `'${ref.name}' is not a function`);
  }
  if (ref.argumentCount !== 1) return fail('arity', ref.callSpan, `${ref.name} takes 1 argument, not ${ref.argumentCount}.`);
  return null;
}

const fail = (code: Failure['code'], span: Span, message: string): Failure => ({ code, span, message });
