import { COORDINATES, type Node } from '../ast';
import { LIMITS } from '../limits';
import { parseRow } from '../parser';
import { finish } from '../scheduler';
import { planRowModel } from '../row-model';

/**
 * Parameters: a value a row defines (`a = 2`) that the graph lets the reader move with a slider (ADR 0004, #363 amendment).
 *
 * The value stays where it always was, the text of its row, so it is saved, restored, undone and recomputed with the rest of the
 * calculator and a restored attempt shows exactly the row it was left with; the slider only rewrites that text. What the slider
 * adds is its range and step, which the reader can change and which are saved with the graph, in a tagged entry of `tables`
 * (`{kind: 'parameters', list: [{name, min, max, step}]}`) that the graph owns and the paired data of #375 does not touch.
 *
 * A row is a parameter when it defines a name that is not x or y with a plain number (`a = 2`, `k = -0.5`, `n = 1e3`) and some
 * other row uses that name. Everything else (`a = 2b`, `a = sqrt(2)`) is an ordinary definition: it has no single number to move.
 */
export const PARAMETERS = {
  /** Parameters that keep a saved range: the rows that qualify are at most 32, and a slider is offered for the first of them. */
  maxSaved: LIMITS.maxRows,
  /** A range bound is within this of 0. */
  bound: 1_000_000,
  /** The smallest step. */
  minStep: 1e-6,
  /** Positions a range can have: `(max - min) / step`. More makes a slider that cannot be walked by keyboard in reasonable time. */
  maxPositions: 20_000,
  /** The tagged entry of `tables`. */
  kind: 'parameters'
} as const;

export interface ParameterSpec { readonly name: string; readonly min: number; readonly max: number; readonly step: number }

/** A row that can be moved by a slider: where its number is and what it is now. */
export interface ParameterRow { readonly id: string; readonly name: string; readonly value: number }

export type ParameterProblem = 'bound' | 'order' | 'step' | 'positions';

/** Why a range and step cannot be used, or null. */
export function parameterProblem(spec: Pick<ParameterSpec, 'min' | 'max' | 'step'>): ParameterProblem | null {
  const { min, max, step } = spec;
  if (![min, max, step].every(Number.isFinite) || Math.abs(min) > PARAMETERS.bound || Math.abs(max) > PARAMETERS.bound) return 'bound';
  if (!(min < max)) return 'order';
  if (!(step >= PARAMETERS.minStep) || step > max - min) return 'step';
  if ((max - min) / step > PARAMETERS.maxPositions) return 'positions';
  return null;
}

/** Decimal places that write `step` (and `min`) exactly: 0.05 has 2, 2 has 0. At most 9. */
export function placesOf(...numbers: readonly number[]): number {
  let places = 0;
  for (const value of numbers) {
    for (let at = places; at <= 9; at += 1) {
      if (Math.abs(Number(value.toFixed(at)) - value) <= Math.abs(value) * 1e-12) { places = Math.max(places, at); break; }
      if (at === 9) places = 9;
    }
  }
  return places;
}

/** A value as the text a row holds: the shortest decimal that is the number, never `0.30000000000000004`. */
export function numberText(value: number, places = 9): string {
  const rounded = Number(value.toFixed(Math.min(9, places)));
  return String(Object.is(rounded, -0) ? 0 : rounded);
}

/** The text of a parameter's row with a new value. The row is `name = value`, as a slider writes it. */
export const rowText = (name: string, value: number, spec: Pick<ParameterSpec, 'min' | 'step'>): string =>
  `${name} = ${numberText(value, placesOf(spec.step, spec.min))}`;

/**
 * A range for a value that has none saved: the smallest power of ten (at least 10) that holds it, either side of 0, in steps of a
 * hundredth of that. The panel saves it when the student first moves the slider, so it does not move with the value.
 */
export function defaultSpec(name: string, value: number): ParameterSpec {
  const size = 10 ** Math.max(1, Math.ceil(Math.log10(Math.max(1, Math.abs(value)))));
  const bound = Math.min(size, PARAMETERS.bound);
  return { name, min: -bound, max: bound, step: Math.max(PARAMETERS.minStep, bound / 100) };
}

/** The rows that are parameters (see above), in row order. Parses and links the rows only; nothing is evaluated. */
export function parameterRows(rows: readonly { readonly id: string; readonly text: string }[]): ParameterRow[] {
  const model = finish(planRowModel(rows, parseRow));
  const result: ParameterRow[] = [];
  for (const row of model.rows) {
    const parsed = row.parsed;
    if (row.staticFailure || parsed?.kind !== 'variable' || (COORDINATES as readonly string[]).includes(parsed.name)) continue;
    if (model.definers.get(parsed.name)?.length !== 1) continue;
    const value = literalNumber(parsed.expression);
    if (value === null) continue;
    const used = model.rows.some(other => other.index !== row.index && other.references.some(reference => reference.name === parsed.name));
    if (used) result.push({ id: row.id, name: parsed.name, value });
  }
  return result;
}

/** The number of a plain literal, with signs in front: `2`, `-0.5`, `+3e2`; null for anything else. */
function literalNumber(node: Node): number | null {
  if (node.type === 'number') return node.value;
  if (node.type === 'unary') {
    const inner = literalNumber(node.operand);
    return inner === null ? null : node.op === '-' ? -inner : inner;
  }
  return null;
}

const isRecord = (value: unknown): value is Record<string, unknown> => typeof value === 'object' && value !== null && !Array.isArray(value);
const isEntry = (value: unknown): value is Record<string, unknown> => isRecord(value) && value.kind === PARAMETERS.kind;

/** The saved ranges, read from `tables`: an entry that is malformed, or has a range that cannot be used, is left out. */
export function readParameters(tables: readonly unknown[]): ParameterSpec[] {
  const entry = tables.slice(1).find(isEntry);
  if (!entry || !Array.isArray(entry.list)) return [];
  const seen = new Set<string>();
  const list: ParameterSpec[] = [];
  for (const item of entry.list.slice(0, PARAMETERS.maxSaved) as unknown[]) {
    if (!isRecord(item) || typeof item.name !== 'string' || typeof item.min !== 'number' || typeof item.max !== 'number' || typeof item.step !== 'number') continue;
    const spec = { name: item.name, min: item.min, max: item.max, step: item.step };
    if (seen.has(spec.name) || parameterProblem(spec)) continue;
    seen.add(spec.name);
    list.push(spec);
  }
  return list;
}

/** `tables` with the saved ranges replaced. The first entry and every other entry are kept; no entry is added for an empty list. */
export function withParameters(tables: readonly unknown[], list: readonly ParameterSpec[]): readonly unknown[] {
  const at = tables.findIndex((entry, position) => position > 0 && isEntry(entry));
  const entry = { kind: PARAMETERS.kind, list: list.map(({ name, min, max, step }) => ({ name, min, max, step })) };
  if (at >= 0) return tables.map((existing, position) => (position === at ? entry : existing));
  return list.length ? [tables[0] ?? null, ...tables.slice(1), entry] : tables;
}

/**
 * The entries `kept` (the calculator's own tables) with the saved ranges `from` carries, when it carries any: the graph owns the
 * ranges, so a save of its view takes them from what it gives, while the paired data stays the store's.
 */
export function adoptParameters(kept: readonly unknown[], from: readonly unknown[]): readonly unknown[] {
  const incoming = from.slice(1).find(isEntry);
  if (!incoming) return kept;
  const at = kept.findIndex((entry, position) => position > 0 && isEntry(entry));
  return at >= 0 ? kept.map((entry, position) => (position === at ? incoming : entry)) : [...kept, incoming];
}

/** `tables` with the saved ranges of `current` and none of its own: an undo brings back the paired data of a step but keeps the ranges open now. */
export function carryParameters(tables: readonly unknown[], current: readonly unknown[]): readonly unknown[] {
  const open = current.slice(1).find(isEntry);
  return [tables[0] ?? null, ...tables.slice(1).filter(entry => !isEntry(entry)), ...(open ? [open] : [])];
}
