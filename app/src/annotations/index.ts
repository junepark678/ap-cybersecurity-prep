// The engine stores opaque JSON under section-qualified keys. Screen code passes attempt.annotations
// here, sends a returned command to the engine and renders the resulting state (DEC-51, DEC-52).
import type { Highlight, HighlightStyle } from '../render/dom-contract';
import { restoreAnchor, type AnnotationTarget } from './selection';
export type { Anchor, HighlightStyle } from '../render/dom-contract';
export { blockTargets, captureSelection, restoreAnchor, selectionAnchor, type AnnotationTarget, type BlockTarget } from './selection';
export {
  parsePlanScope, planAnnotationEdit, planAnnotationStore, planScope, planSurface, type AnnotationChange, type PlanPayload, type PlanRecord,
} from './plan';
export {
  choiceGestures, createChoiceGestures, watchSelectingPress, type ChoiceBinding, type ChoiceContext, type ChoiceGestures,
} from './choice-gesture';

export const annotationScope = {
  stem: (question: number) => 'I:q:' + question + ':stem',
  choice: (question: number, letter: string) => 'I:q:' + question + ':choice:' + letter,
  inlineStimulus: (question: number) => 'I:q:' + question + ':stimulus',
  stimulus: (id: string) => 'I:stimulus:' + id,
  source: (id: string) => 'II:source:' + id,
  prompt: (part: string, sub: string | null) => 'II:prompt:' + part + (sub ? ':' + sub : ''),
};

export const NOTE_LIMIT = 250;
export const ANNOTATION_LIMIT = 400;
export const defaultStyle = { colour: 'yellow', underline: false } as const;
export interface Annotation extends Highlight { note: string }
export type AnnotationStore = Readonly<Record<string, unknown>>;
export interface AnnotationPayload { v: 1; items: Annotation[] }
/** The command the annotate tool sends: the records one key now holds. A plan sitting turns it into `annotate` (#452). */
export type AnnotationCommand = { type: 'setAnnotations'; scope: string; payload: AnnotationPayload };
type Change = AnnotationCommand;
const blockPath = (path: unknown) => typeof path === 'string' && /^\d+(?:\.\d+)*$/.test(path);

function valid(value: unknown, scope: string): value is Annotation {
  const item = value as Annotation | null;
  const anchor = item?.anchor;
  const style = item?.style;
  return !!item && Number.isSafeInteger(item.order) && item.order > 0 &&
    // A legacy section's key, or a plan item's surface (`P:<item id>:<surface>`, ADR 0007).
    !!anchor && anchor.scope === scope && /^(?:II?|P):.+/.test(scope) &&
    Number.isSafeInteger(anchor.start) && anchor.start >= 0 && Number.isSafeInteger(anchor.end) && anchor.end > anchor.start &&
    blockPath(anchor.startBlock) && blockPath(anchor.endBlock) &&
    !!style && ['yellow', 'blue', 'pink'].includes(style.colour) && typeof style.underline === 'boolean' &&
    typeof item.note === 'string' && item.note.length <= NOTE_LIMIT;
}

/** The engine's payloads are opaque. Keep the first valid occurrence of an id across the entire attempt. */
function readAttempt(store: AnnotationStore, scope: string) {
  const records: Annotation[] = [];
  const seen = new Set<number>();
  let last = 0;
  for (const [key, value] of Object.entries(store)) {
    const payload = value as Partial<AnnotationPayload> | null;
    if (payload?.v !== 1 || !Array.isArray(payload.items)) continue;
    for (const item of payload.items) {
      if (!valid(item, key) || seen.has(item.order)) continue;
      seen.add(item.order);
      last = Math.max(last, item.order);
      if (key === scope) records.push(item);
      if (seen.size === ANNOTATION_LIMIT) break;
    }
    if (seen.size === ANNOTATION_LIMIT) break;
  }
  records.sort((a, b) => a.order - b.order);
  return { records, count: seen.size, last };
}

/** False once the attempt holds the 400 records ADR 0001 allows; editing and deletion still work (DEC-51). */
export function canAddAnnotation(store: AnnotationStore): boolean {
  return readAttempt(store, '').count < ANNOTATION_LIMIT;
}

/** Pass this layer to Blocks to opt a passage into annotation. Editing is a transient rendering input. */
export function annotationsFor(store: AnnotationStore, scope: string, editing?: number) {
  const records = store[scope] ? readAttempt(store, scope).records : [];
  return { scope, records, editing };
}

/** DEC-50: edit the earliest affected record. Ignore stale records and touching endpoints. */
export function firstOverlap(store: AnnotationStore, { element, anchor }: AnnotationTarget): Annotation | undefined {
  return annotationsFor(store, anchor.scope).records.find(item => item.anchor.start < anchor.end &&
    anchor.start < item.anchor.end && restoreAnchor(element, item.anchor));
}

function command(scope: string, items: Annotation[]): Change {
  return { type: 'setAnnotations', scope, payload: { v: 1, items } };
}

/** Add only. Check the captured passage again before saving. DOM nodes never enter the payload. */
export function saveAnnotation(store: AnnotationStore, { element, anchor, style, note }: AnnotationTarget & { style: HighlightStyle; note: string }): Change | null {
  const { scope } = anchor;
  const { records, count, last } = readAttempt(store, scope);
  if (count >= ANNOTATION_LIMIT) return null;
  const saved = { anchor: { ...anchor }, style: { ...style }, note, order: last + 1 };
  if (!valid(saved, scope) || !restoreAnchor(element, anchor)) return null;
  return command(scope, [...records, saved]);
}

/** Edits never move either endpoint, even when a smaller, overlapping selection triggered the edit. */
export function updateAnnotation(store: AnnotationStore, scope: string, order: number,
  change: { style?: Partial<HighlightStyle>; note?: string }): Change | null {
  const { records } = annotationsFor(store, scope);
  const index = records.findIndex(item => item.order === order);
  if (index < 0) return null;
  const item = records[index];
  const edited = { ...item, style: { ...item.style, ...change.style }, note: change.note ?? item.note };
  if (!valid(edited, scope)) return null;
  records[index] = edited;
  return command(scope, records);
}

export function removeAnnotation(store: AnnotationStore, scope: string, order: number): Change | null {
  const { records } = annotationsFor(store, scope);
  const items = records.filter(item => item.order !== order);
  return items.length === records.length ? null : command(scope, items);
}
