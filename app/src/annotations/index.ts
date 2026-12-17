// The engine stores opaque JSON under section-qualified keys. Screen code passes attempt.annotations
// here, sends a returned command to the engine and renders the resulting state (DEC-51, DEC-52).
import type { Anchor, Highlight, HighlightStyle } from '../render/dom-contract';
export type { Anchor, HighlightStyle } from '../render/dom-contract';
export { restoreAnchor, selectionAnchor } from './selection';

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
type Change = { type: 'setAnnotations'; scope: string; payload: Annotation[] };
const blockPath = (path: unknown) => typeof path === 'string' && /^\d+(?:\.\d+)*$/.test(path);

function valid(value: unknown, scope: string): value is Annotation {
  const item = value as Annotation | null;
  const anchor = item?.anchor;
  const style = item?.style;
  return !!item && Number.isSafeInteger(item.order) && item.order > 0 &&
    !!anchor && anchor.scope === scope && /^II?:.+/.test(scope) &&
    Number.isSafeInteger(anchor.start) && anchor.start >= 0 && Number.isSafeInteger(anchor.end) && anchor.end > anchor.start &&
    blockPath(anchor.startBlock) && blockPath(anchor.endBlock) &&
    !!style && ['yellow', 'blue', 'pink'].includes(style.colour) && typeof style.underline === 'boolean' &&
    typeof item.note === 'string' && item.note.length <= NOTE_LIMIT;
}

/** The layer to pass to Blocks. Ignore malformed records from an opaque snapshot, including duplicate ids. */
export function annotationsFor(store: AnnotationStore, scope: string) {
  const payload = store[scope];
  const records: Annotation[] = [];
  const seen = new Set<number>();
  if (Array.isArray(payload)) {
    for (const item of payload) {
      if (valid(item, scope) && !seen.has(item.order)) {
        records.push(item);
        seen.add(item.order);
        if (records.length === ANNOTATION_LIMIT) break;
      }
    }
  }
  return { scope, records: records.sort((a, b) => a.order - b.order) };
}

/** DEC-50: the earliest-created affected record is the one to edit. Touching endpoints do not overlap. */
export function firstOverlap(store: AnnotationStore, anchor: Anchor): Annotation | undefined {
  return annotationsFor(store, anchor.scope).records.find(item => item.anchor.start < anchor.end && anchor.start < item.anchor.end);
}

/** Omit order for a new highlight. Editing keeps its order and remains possible at the attempt limit. */
export function saveAnnotation(store: AnnotationStore, draft: { anchor: Anchor; style: HighlightStyle; note: string; order?: number }): Change | null {
  const scope = draft.anchor.scope;
  const { records } = annotationsFor(store, scope);
  let order = draft.order;
  if (order === undefined) {
    let count = 0;
    let last = 0;
    for (const key of Object.keys(store)) {
      for (const item of annotationsFor(store, key).records) {
        if (++count >= ANNOTATION_LIMIT) return null;
        last = Math.max(last, item.order);
      }
    }
    order = last + 1;
  } else if (!records.some(item => item.order === order)) return null;
  const saved = { anchor: draft.anchor, style: draft.style, note: draft.note, order };
  if (!valid(saved, scope)) return null;
  const payload = draft.order === undefined ? [...records, saved] : records.map(item => item.order === order ? saved : item);
  return { type: 'setAnnotations', scope, payload };
}

export function removeAnnotation(store: AnnotationStore, scope: string, order: number): Change | null {
  const { records } = annotationsFor(store, scope);
  const payload = records.filter(item => item.order !== order);
  return payload.length === records.length ? null : { type: 'setAnnotations', scope, payload };
}
