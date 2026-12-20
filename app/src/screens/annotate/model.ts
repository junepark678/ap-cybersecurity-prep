import {
  annotationsFor, canAddAnnotation, defaultStyle, firstOverlap, removeAnnotation, restoreAnchor, saveAnnotation,
  updateAnnotation, type Anchor, type Annotation, type AnnotationStore, type AnnotationTarget, type HighlightStyle,
} from '../../annotations';
import { ANNOTATIONS_ATTRIBUTE, BREAK_ATTRIBUTE, passageText, runsOf } from '../../render';

/**
 * One open annotation sheet (#85): what it edits and the settings shown in it. Only Save turns a draft into a command
 * (DEC-52); until then the engine holds nothing new, and a new highlight exists only as a provisional record drawn
 * from this draft. The scope element is kept for this interaction only, to check the passage again at Save.
 */
export interface Draft {
  /** `new` for a fresh selection, `edit` for a saved highlight (UI-ANN-06). */
  mode: 'new' | 'edit';
  /** The storage key, which is also the anchor's scope (DEC-51). */
  scope: string;
  element: Element;
  anchor: Anchor;
  /** The record's attempt-wide order; for a new draft, the order Save will give it. */
  order: number;
  /** The passage's text, whitespace collapsed, for the title bar (UI-ANN-06). */
  quote: string;
  style: HighlightStyle;
  note: string;
}

export type Opening = { draft: Draft } | { refused: 'selection' | 'limit' };

/** The text of an anchor as one line: runs of whitespace (log rows, table cells, paragraphs) become one space. */
export function quoteOf(element: Element, anchor: Anchor): string {
  if (!restoreAnchor(element, anchor)) return '';
  return passageText(runsOf(element).map(run => ({
    start: run.start, text: run.data, spoken: run.spoken, breakBefore: run.element.hasAttribute(BREAK_ATTRIBUTE),
  })), anchor);
}

function editDraft(element: Element, record: Annotation): Draft {
  return {
    mode: 'edit', scope: record.anchor.scope, element, anchor: record.anchor, order: record.order,
    quote: quoteOf(element, record.anchor), style: { ...record.style }, note: record.note,
  };
}

/**
 * Annotate with a captured selection (DEC-47, DEC-50): a selection that overlaps a saved highlight opens the earliest
 * one it touches for editing; any other opens a provisional highlight in the default style (DEC-48, DEC-49). It is
 * refused when the passage no longer resolves, or when the attempt already holds the 400 records of DEC-51.
 */
export function openSelection(store: AnnotationStore, target: AnnotationTarget | null): Opening {
  if (!target) return { refused: 'selection' };
  const saved = firstOverlap(store, target);
  if (saved) return { draft: editDraft(target.element, saved) };
  if (!canAddAnnotation(store)) return { refused: 'limit' };
  const change = saveAnnotation(store, { ...target, style: defaultStyle, note: '' });
  if (!change) return { refused: 'selection' };
  const { order } = change.payload.items[change.payload.items.length - 1];
  return {
    draft: {
      mode: 'new', scope: target.anchor.scope, element: target.element, anchor: target.anchor, order,
      quote: quoteOf(target.element, target.anchor), style: { ...defaultStyle }, note: '',
    },
  };
}

/** A saved highlight reopened from its mark (DEC-50), or null when the record or its passage is gone. */
export function openSaved(store: AnnotationStore, element: Element, order: number): Draft | null {
  const scope = element.getAttribute(ANNOTATIONS_ATTRIBUTE);
  if (!scope) return null;
  const record = annotationsFor(store, scope).records.find(item => item.order === order);
  return record && restoreAnchor(element, record.anchor) ? editDraft(element, record) : null;
}

/**
 * What the reading views draw while a sheet is open: the stored highlights with the draft's settings applied to the
 * record being edited, and a new draft's provisional record added. The editing fill marks that record (DEC-48).
 */
export function draftView(store: AnnotationStore, draft: Draft | null): { store: AnnotationStore; editing?: number } {
  if (!draft) return { store };
  const records = annotationsFor(store, draft.scope).records
    .map(item => item.order === draft.order ? { ...item, style: draft.style } : item);
  const items = draft.mode === 'new'
    ? [...records, { anchor: draft.anchor, style: draft.style, note: draft.note, order: draft.order }]
    : records;
  return { store: { ...store, [draft.scope]: { v: 1, items } }, editing: draft.order };
}

/** Save (UI-ANN-09): the command that stores the draft, or null if the passage or the limits refuse it. */
export function saveDraft(store: AnnotationStore, draft: Draft) {
  const { style, note } = draft;
  return draft.mode === 'new'
    ? saveAnnotation(store, { element: draft.element, anchor: draft.anchor, style, note })
    : updateAnnotation(store, draft.scope, draft.order, { style, note });
}

/** Delete (UI-ANN-19, DEC-50): removes the saved highlight and its note together. */
export function deleteDraft(store: AnnotationStore, draft: Draft) {
  return draft.mode === 'edit' ? removeAnnotation(store, draft.scope, draft.order) : null;
}
