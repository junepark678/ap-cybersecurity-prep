// ADR 0006 (#452): a plan attempt's highlights through the annotate tool. The tool reads and writes the store shape of
// DEC-51: payloads under scope keys, each anchor carrying its key. A plan item keeps its records by surface (`stem`,
// `passage`, `choice:<letter>`) in `state.items[<item id>].annotations`, and its anchors carry no key, so an address and
// its anchor cannot disagree. Here each surface is keyed `P:<item id>:<surface>` for the tool, and a change the tool
// makes is turned back into the item's whole payload for the session's `annotate` command.
import type { HighlightStyle } from '../render/dom-contract';
import type { Annotation, AnnotationStore } from './index';

const PREFIX = 'P:';
const SURFACE = /^(?:stem|passage|choice:[A-Z])$/;

/** The surface keys of ADR 0006. A passage is #373's optional field; an item without one has no passage surface. */
export const planSurface = {
  stem: 'stem',
  passage: 'passage',
  choice: (letter: string) => 'choice:' + letter,
} as const;

/** The tool's key for one surface of a plan item. Item ids hold no colon (schemas/versioned-plan.schema.json). */
export const planScope = (item: string, surface: string) => PREFIX + item + ':' + surface;

/** The item and surface a `P:` key names, or null for any other key. */
export function parsePlanScope(scope: string): { item: string; surface: string } | null {
  if (!scope.startsWith(PREFIX)) return null;
  const at = scope.indexOf(':', PREFIX.length);
  const item = scope.slice(PREFIX.length, at);
  const surface = scope.slice(at + 1);
  return at > PREFIX.length && SURFACE.test(surface) ? { item, surface } : null;
}

/** One record as a plan item keeps it: the anchor's offsets and blocks, without a scope. */
export interface PlanRecord {
  anchor: { startBlock: string; endBlock: string; start: number; end: number };
  style: HighlightStyle;
  note: string;
  order: number;
}
/** An item's payload, version 1 (ADR 0006). */
export interface PlanPayload { v: 1; scopes: Record<string, PlanRecord[]> }

/** A plan item's payload if it has the v1 shape; the session has already checked each record. */
function payloadOf(value: unknown): PlanPayload | null {
  const payload = value as Partial<PlanPayload> | null | undefined;
  if (!payload || payload.v !== 1 || !payload.scopes || typeof payload.scopes !== 'object') return null;
  return Object.values(payload.scopes).every(Array.isArray) ? payload as PlanPayload : null;
}

/**
 * The tool's store over every item of the attempt, so its limit of 400 records counts the whole attempt (DEC-51). An
 * item with no payload has no key in it.
 */
export function planAnnotationStore(items: Readonly<Record<string, { annotations?: unknown }>>): AnnotationStore {
  const store: Record<string, { v: 1; items: Annotation[] }> = {};
  for (const [id, item] of Object.entries(items)) {
    const payload = payloadOf(item.annotations);
    if (!payload) continue;
    for (const [surface, records] of Object.entries(payload.scopes)) {
      const scope = planScope(id, surface);
      store[scope] = {
        v: 1,
        items: records.map(({ anchor, style, note, order }) => ({ anchor: { scope, ...anchor }, style: { ...style }, note, order })),
      };
    }
  }
  return store;
}

/** A change the tool makes: the records one key now holds (`setAnnotations` in the legacy engine). */
export interface AnnotationChange { scope: string; payload: { v: 1; items: readonly Annotation[] } }

/**
 * The plan item and its whole new payload for a change to one of its surfaces: the other surfaces as they are, this one
 * replaced, and a surface left with no record dropped. Null when the key is not a plan item's, or the item is not in
 * the attempt.
 */
export function planAnnotationEdit(items: Readonly<Record<string, { annotations?: unknown }>>, change: AnnotationChange):
  { id: string; payload: PlanPayload } | null {
  const target = parsePlanScope(change.scope);
  if (!target || !Object.prototype.hasOwnProperty.call(items, target.item)) return null;
  const scopes = { ...payloadOf(items[target.item].annotations)?.scopes };
  const records = change.payload.items.map(({ anchor: { startBlock, endBlock, start, end }, style: { colour, underline }, note, order }) =>
    ({ anchor: { startBlock, endBlock, start, end }, style: { colour, underline }, note, order }));
  if (records.length) scopes[target.surface] = records;
  else delete scopes[target.surface];
  return { id: target.item, payload: { v: 1, scopes } };
}
