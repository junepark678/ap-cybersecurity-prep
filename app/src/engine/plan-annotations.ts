// ADR 0007 (#452): the highlights and notes a plan attempt keeps in `state.items[<item id>].annotations`. The engine
// checks their shape and the attempt's limits; it never reads the text they mark. Whether an anchor still lands on its
// item's text is the renderer's question (an anchor that does not resolve paints nothing and cannot be reopened).
import { fields, record } from './validation';

/** The payload version this build reads and writes. Anything else is unsupported and resets (ADR 0007). */
export const PLAN_ANNOTATIONS_VERSION = 1;
/** Records an attempt may hold across all its items, as a legacy attempt may (DEC-51). */
export const PLAN_ANNOTATION_LIMIT = 400;
/** UTF-16 units in one note (DEC-51). */
export const PLAN_NOTE_LIMIT = 250;
const COLOURS: readonly string[] = ['yellow', 'blue', 'pink'];

/**
 * Half-open UTF-16 offsets into a surface's text, and the indexes of the blocks that hold the first and the last
 * character marked. A choice has one block, `"0"`.
 */
export interface PlanAnchor { startBlock: string; endBlock: string; start: number; end: number }
export interface PlanAnnotation {
  anchor: PlanAnchor;
  style: { colour: 'yellow' | 'blue' | 'pink'; underline: boolean };
  note: string;
  /** Unique across the attempt, from 1: the order the highlights were made in. */
  order: number;
}
/** An item's payload: each surface key (`stem`, `passage`, `choice:<letter>`) and its records. */
export interface PlanAnnotations { v: 1; scopes: Record<string, PlanAnnotation[]> }

/** The surfaces an item offers: its stem always, a passage where it has one, and a choice per option letter. */
export interface PlanSurfaces { options: number; passage: boolean }

/**
 * An item's surfaces from its record: a plan item in the manifest, or a loaded question. The `passage` field is the
 * optional one #373 adds; an item without it has no passage surface.
 */
export function planSurfaces(item: { kind: string; passage?: unknown }, optionCount: number): PlanSurfaces {
  return { options: item.kind === 'choice' ? optionCount : 0, passage: item.passage !== undefined && item.passage !== null };
}

const BLOCK = /^(?:0|[1-9][0-9]{0,8})$/;
const CHOICE = /^choice:([A-Z])$/;

/** Whether `key` names a surface the item has. */
export function validSurface(key: string, surfaces: PlanSurfaces): boolean {
  if (key === 'stem') return true;
  if (key === 'passage') return surfaces.passage;
  const letter = CHOICE.exec(key)?.[1];
  return letter !== undefined && letter.charCodeAt(0) - 65 < surfaces.options;
}

const index = (value: unknown): value is number => Number.isSafeInteger(value) && (value as number) >= 0;

function validRecord(value: unknown, choice: boolean): value is PlanAnnotation {
  if (!fields(value, 'anchor', 'style', 'note', 'order')) return false;
  const { anchor, style, note, order } = value as PlanAnnotation;
  if (!fields(anchor, 'startBlock', 'endBlock', 'start', 'end') || !fields(style, 'colour', 'underline')) return false;
  const { startBlock, endBlock, start, end } = anchor;
  return typeof startBlock === 'string' && typeof endBlock === 'string' && BLOCK.test(startBlock) && BLOCK.test(endBlock) &&
    Number(startBlock) <= Number(endBlock) && (!choice || (startBlock === '0' && endBlock === '0')) &&
    index(start) && index(end) && start < end &&
    COLOURS.includes(style.colour) && typeof style.underline === 'boolean' &&
    typeof note === 'string' && note.length <= PLAN_NOTE_LIMIT && Number.isSafeInteger(order) && order > 0;
}

/** A well-formed v1 payload for an item with these surfaces. It says nothing of the rest of the attempt. */
export function validPlanAnnotations(value: unknown, surfaces: PlanSurfaces): value is PlanAnnotations {
  if (!fields(value, 'v', 'scopes')) return false;
  const { v, scopes } = value as PlanAnnotations;
  if (v !== PLAN_ANNOTATIONS_VERSION || !record(scopes)) return false;
  return Object.entries(scopes).every(([key, records]) => validSurface(key, surfaces) && Array.isArray(records) &&
    records.every(item => validRecord(item, key.startsWith('choice:'))));
}

/** The orders of an item's records, in no particular order. */
export const planAnnotationOrders = (payload: PlanAnnotations): number[] =>
  Object.values(payload.scopes).flatMap(records => records.map(item => item.order));

/**
 * Whether every item's payload in an attempt is valid v1 and the attempt keeps its limits: each order once across the
 * attempt and at most 400 records. An item with no `annotations` has none. `surfaces` gives an item's surfaces, or
 * null for an item the plan does not hold.
 */
export function validAttemptAnnotations(items: Readonly<Record<string, { annotations?: unknown }>>,
  surfaces: (id: string) => PlanSurfaces | null): boolean {
  const orders = new Set<number>();
  for (const [id, item] of Object.entries(items)) {
    if (item.annotations === undefined) continue;
    const owned = surfaces(id);
    if (!owned || !validPlanAnnotations(item.annotations, owned)) return false;
    for (const order of planAnnotationOrders(item.annotations)) {
      if (orders.has(order)) return false;
      orders.add(order);
    }
  }
  return orders.size <= PLAN_ANNOTATION_LIMIT;
}

/**
 * The attempt's items with every item's `annotations` removed, and nothing else changed (ADR 0007). The field is
 * optional, so each item is still of its type.
 */
export function withoutAnnotations<T extends { annotations?: unknown }>(items: Readonly<Record<string, T>>): Record<string, T> {
  return Object.fromEntries(Object.entries(items).map(([id, { annotations: _annotations, ...rest }]) => [id, rest as T]));
}
