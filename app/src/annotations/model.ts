// Annotation records (#84): plain data, kept in the engine's `annotations` map (ADR 0001 section 11), one payload per
// owner (scopes.ts). No DOM here. The look of a record (DEC-48, DEC-49) is data; drawing it is the renderer's job.
import type { MarkColour, MarkUnderline, TextMark } from '../render/dom-contract';
import type { TextAnchor } from './anchor';

/** ADR 0001 section 5 and DEC-51. */
export const MAX_NOTE_LENGTH = 250;
export const MAX_ANNOTATIONS = 400;
export const COLOURS: readonly MarkColour[] = ['yellow', 'blue', 'pink'];
export const UNDERLINES: readonly MarkUnderline[] = ['none', 'solid'];

export interface AnnotationStyle { colour: MarkColour; underline: MarkUnderline }
/** DEC-48: Yellow is the default; DEC-49: the underline starts off. */
export const DEFAULT_STYLE: AnnotationStyle = { colour: 'yellow', underline: 'none' };

/**
 * One highlight and its note. `order` is the created order: unique within its owner's list, increasing, never reused
 * while the list holds a larger one. It is also the record's identity and the id of its marks.
 */
export interface Annotation { order: number; anchor: TextAnchor; style: AnnotationStyle; note: string }

/** What the engine stores for one owner, under `I:<owner>` or `II:<owner>`. */
export interface AnnotationPayload { v: 1; items: Annotation[] }

export type EditResult =
  | { ok: true; list: Annotation[]; annotation: Annotation }
  | { ok: false; reason: 'invalidAnchor' | 'noteTooLong' | 'limitReached' | 'notFound' };

const isRecord = (value: unknown): value is Record<string, unknown> =>
  !!value && typeof value === 'object' && !Array.isArray(value);
const isCount = (value: unknown): value is number => Number.isInteger(value) && (value as number) >= 0;

export function validAnchor(anchor: unknown): anchor is TextAnchor {
  return isRecord(anchor) && typeof anchor.scope === 'string' && anchor.scope.trim() !== '' &&
    isCount(anchor.start) && isCount(anchor.end) && (anchor.end as number) > (anchor.start as number);
}

function readOne(value: unknown): Annotation | null {
  if (!isRecord(value) || !isCount(value.order) || !validAnchor(value.anchor) || !isRecord(value.style)) return null;
  const { colour, underline } = value.style;
  if (!COLOURS.includes(colour as MarkColour) || !UNDERLINES.includes(underline as MarkUnderline)) return null;
  if (typeof value.note !== 'string' || value.note.length > MAX_NOTE_LENGTH) return null;
  const { scope, start, end } = value.anchor;
  return { order: value.order, anchor: { scope, start, end }, style: { colour: colour as MarkColour, underline: underline as MarkUnderline }, note: value.note };
}

/**
 * The records of a stored payload, in created order. Never throws: an absent or foreign payload reads as no records,
 * and a record that does not check out is left out (the first of two with one order wins). Fresh objects, so the
 * engine's frozen state is never handed on.
 */
export function readAnnotations(payload: unknown): Annotation[] {
  if (!isRecord(payload) || payload.v !== 1 || !Array.isArray(payload.items)) return [];
  const seen = new Set<number>();
  const out: Annotation[] = [];
  for (const item of payload.items) {
    const record = readOne(item);
    if (!record || seen.has(record.order)) continue;
    seen.add(record.order);
    out.push(record);
  }
  return out.sort((a, b) => a.order - b.order);
}

/** The payload to store for a list: plain JSON, a fresh copy. */
export function toPayload(list: readonly Annotation[]): AnnotationPayload {
  return { v: 1, items: [...list].sort((a, b) => a.order - b.order).map((item) => ({
    order: item.order, anchor: { ...item.anchor }, style: { ...item.style }, note: item.note,
  })) };
}

/**
 * Adds a record after every existing one. `attemptCount` is the number of annotations in the whole attempt
 * (`countAnnotations`), which DEC-51 caps at 400; it defaults to this list's length.
 */
export function addAnnotation(list: readonly Annotation[], anchor: TextAnchor,
  { style = DEFAULT_STYLE, note = '', attemptCount = list.length }: { style?: AnnotationStyle; note?: string; attemptCount?: number } = {}): EditResult {
  if (!validAnchor(anchor)) return { ok: false, reason: 'invalidAnchor' };
  if (note.length > MAX_NOTE_LENGTH) return { ok: false, reason: 'noteTooLong' };
  if (attemptCount >= MAX_ANNOTATIONS) return { ok: false, reason: 'limitReached' };
  const order = list.reduce((max, item) => Math.max(max, item.order), 0) + 1;
  const annotation: Annotation = { order, anchor: { scope: anchor.scope, start: anchor.start, end: anchor.end }, style: { ...style }, note };
  return { ok: true, list: [...list, annotation], annotation };
}

/** Changes the style or note of one record. Its anchor and order never change. */
export function updateAnnotation(list: readonly Annotation[], order: number, change: { style?: Partial<AnnotationStyle>; note?: string }): EditResult {
  const at = list.findIndex((item) => item.order === order);
  if (at < 0) return { ok: false, reason: 'notFound' };
  if (change.note !== undefined && change.note.length > MAX_NOTE_LENGTH) return { ok: false, reason: 'noteTooLong' };
  const annotation: Annotation = { ...list[at], style: { ...list[at].style, ...change.style }, note: change.note ?? list[at].note };
  return { ok: true, list: list.map((item, index) => (index === at ? annotation : item)), annotation };
}

/** The list without one record (DEC-50: the highlight and its note go together). Every other record is untouched. */
export const removeAnnotation = (list: readonly Annotation[], order: number): Annotation[] =>
  list.filter((item) => item.order !== order);

/** The records whose anchors overlap a range of a scope, in created order (DEC-50 edits the first of them). */
export const annotationsAt = (list: readonly Annotation[], anchor: TextAnchor): Annotation[] =>
  list.filter((item) => item.anchor.scope === anchor.scope && item.anchor.start < anchor.end && item.anchor.end > anchor.start);

/**
 * The marks `<Blocks marks>` paints for one scope, in created order, so a later highlight is drawn over an earlier
 * one. `active` is the order of the record being edited, drawn in the editing fill (DEC-48).
 */
export function marksFor(list: readonly Annotation[], scope: string, active?: number): TextMark[] {
  return list.filter((item) => item.anchor.scope === scope).sort((a, b) => a.order - b.order).map((item) => ({
    id: String(item.order), start: item.anchor.start, end: item.anchor.end,
    colour: item.style.colour, underline: item.style.underline, ...(item.order === active ? { active: true } : {}),
  }));
}

/** How many records an attempt's whole `annotations` map holds, for the cap of DEC-51. */
export const countAnnotations = (all: Readonly<Record<string, unknown>>): number =>
  Object.values(all).reduce<number>((sum, payload) => sum + readAnnotations(payload).length, 0);
