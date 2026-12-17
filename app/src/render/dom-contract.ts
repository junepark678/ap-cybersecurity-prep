// The DOM contract of rendered content (#77, ADR 0001 section 12): the only part of render/ the annotations module
// may import. It reads the DOM and never changes it, and it has no Preact.
//
//   [data-apcy-scope="<id>"]   one scope: a stem, an option, a stimulus, a source, a prompt, directions or an explanation
//   [data-apcy-block="<path>"] one block of the scope ("0", "1", "2.0" for the first block of a message or excerpt body)
//   [data-apcy-o="<start>"]    one run: an element whose only child is one text node, starting at that offset
//
// A scope's text is its runs' text joined in document order, and an offset is a position in it (plan.ts). Everything
// that is not a run (row numbers, the colon after a message header name, figure images) is drawn by CSS or is not
// text, so a selection never starts or ends inside it and no offset counts it.

export const SCOPE_ATTRIBUTE = 'data-apcy-scope';
/** Opt-in storage key. Several views of the same passage can have different DOM ids and the same key. */
export const ANNOTATIONS_ATTRIBUTE = 'data-apcy-annotations';
export const BLOCK_ATTRIBUTE = 'data-apcy-block';
export const OFFSET_ATTRIBUTE = 'data-apcy-o';
/** First run of a paragraph, cell, log row, list item or other structural unit. Adds no selectable text. */
export const BREAK_ATTRIBUTE = 'data-apcy-break';
/** On a saved highlight's keyboard stop: the order Enter or Space reopens (DEC-50). */
export const START_ATTRIBUTE = 'data-apcy-start';
/** Groups scopes with any highlight controls that must sit outside them, e.g. after the choice radios. */
export const CONTROLS_ATTRIBUTE = 'data-apcy-controls';
/** On every painted piece: the orders of the records covering it, earliest first, separated by spaces. */
export const MARK_ATTRIBUTE = 'data-apcy-mark';

export interface DomRun { element: Element; text: Text; start: number; end: number }
export interface TextPoint { node: Text; offset: number }
export interface OffsetRange { start: number; end: number }

/** A single-line quotation. Only structural breaks add spaces, never inline formatting or highlight boundaries. */
export function passageText(runs: readonly { start: number; text: string; breakBefore: boolean }[], { start, end }: OffsetRange): string {
  let quote = '';
  for (const run of runs) {
    if (run.start >= end) break;
    if (run.start + run.text.length <= start) continue;
    if (run.breakBefore) quote += ' ';
    quote += run.text.slice(Math.max(0, start - run.start), end - run.start);
  }
  return quote.replace(/\s+/g, ' ').trim();
}

/** Half-open UTF-16 scope offsets, plus the block paths of the first and last included characters. */
export interface Anchor extends OffsetRange { scope: string; startBlock: string; endBlock: string }
export interface HighlightStyle { colour: 'yellow' | 'blue' | 'pink'; underline: boolean }
export interface Highlight { anchor: Anchor; style: HighlightStyle; order: number }
export interface AnnotationLayer {
  scope: string;
  records: readonly Highlight[];
  editing?: number;
  /** False where no annotate tool can reopen a highlight (the development gallery): its marks take no focus. */
  reopen?: boolean;
}

/** A cut after the high half of a surrogate pair would split one character between two text nodes. */
export function validTextRange(text: string, { start, end }: OffsetRange): boolean {
  const boundary = (at: number) => at === 0 || text.codePointAt(at - 1)! <= 0xffff;
  return Number.isSafeInteger(start) && Number.isSafeInteger(end) && start >= 0 && start < end &&
    end <= text.length && boundary(start) && boundary(end);
}

const TEXT_NODE = 3;

/** The scope element that holds a node, or null when the node is outside every scope. */
export function scopeOf(node: Node | null): Element | null {
  for (let at: Node | null = node; at; at = at.parentNode)
    if (at.nodeType === 1 && (at as Element).hasAttribute(SCOPE_ATTRIBUTE)) return at as Element;
  return null;
}

/** The scope's runs in document order. A run whose element does not hold exactly one text node is skipped. */
export function runsOf(scope: Element): DomRun[] {
  const runs: DomRun[] = [];
  for (const element of Array.from(scope.querySelectorAll(`[${OFFSET_ATTRIBUTE}]`))) {
    if (scopeOf(element) !== scope) continue; // a run of a scope nested inside this one
    const start = Number(element.getAttribute(OFFSET_ATTRIBUTE));
    const text = element.firstChild;
    if (!Number.isInteger(start) || element.childNodes.length !== 1 || !text || text.nodeType !== TEXT_NODE) continue;
    runs.push({ element, text: text as Text, start, end: start + (text as Text).data.length });
  }
  return runs;
}

/** The scope's text, which offsets index into. */
export const scopeText = (scope: Element): string => runsOf(scope).map((run) => run.text.data).join('');

/** -1, 0 or 1 as boundary point (a, aOffset) is before, at or after boundary point (b, bOffset) in the document. */
function compareBoundary(a: Node, aOffset: number, b: Node, bOffset: number): number {
  const range = (a.ownerDocument ?? (a as Document)).createRange();
  range.setStart(b, bOffset);
  return range.comparePoint(a, aOffset);
}

/**
 * The scope offset of a DOM boundary point. A point inside a run's text maps to that character. Any other point
 * (between blocks, beside a row number, on an image, or outside the scope altogether) moves to the nearest run edge:
 * forward to the start of the next run for `start`, backward to the end of the previous run for `end`. So the two
 * ends of a selection never take in text it did not cover, and a selection that runs into or out of the scope is cut
 * at the scope's edge. Null when no run lies in that direction.
 */
export function offsetAt(scope: Element, node: Node, offset: number, bias: 'start' | 'end' = 'start', runs = runsOf(scope)): number | null {
  for (const run of runs) if (run.text === node) return run.start + Math.min(Math.max(offset, 0), run.text.data.length);
  // A run element holds only its text node, so a point that is not in that text lies wholly before or after it.
  if (bias === 'start') {
    for (const run of runs) if (compareBoundary(run.text, run.text.data.length, node, offset) > 0) return run.start;
    return null;
  }
  for (let index = runs.length - 1; index >= 0; index -= 1)
    if (compareBoundary(runs[index].text, 0, node, offset) < 0) return runs[index].end;
  return null;
}

/** The DOM point of an offset: inside the run that holds it, preferring the next run at a boundary for `start`. */
export function pointAt(scope: Element, offset: number, bias: 'start' | 'end' = 'start', runs = runsOf(scope)): TextPoint | null {
  const ordered = bias === 'start' ? runs : [...runs].reverse();
  for (const run of ordered)
    if (bias === 'start' ? offset >= run.start && offset < run.end : offset > run.start && offset <= run.end)
      return { node: run.text, offset: offset - run.start };
  return null;
}

/** The offsets a DOM range covers within a scope; null if it covers no text of the scope. */
export function rangeOffsets(scope: Element, range: AbstractRange, runs = runsOf(scope)): OffsetRange | null {
  const start = offsetAt(scope, range.startContainer, range.startOffset, 'start', runs);
  const end = offsetAt(scope, range.endContainer, range.endOffset, 'end', runs);
  if (start === null || end === null || end <= start) return null;
  return { start, end };
}

/** A DOM range over offsets [start, end) of a scope, or null if they do not lie inside its text. */
export function rangeFor(scope: Element, start: number, end: number, runs = runsOf(scope)): Range | null {
  if (!(end > start)) return null;
  const from = pointAt(scope, start, 'start', runs);
  const to = pointAt(scope, end, 'end', runs);
  if (!from || !to) return null;
  const range = (scope.ownerDocument ?? document).createRange();
  range.setStart(from.node, from.offset);
  range.setEnd(to.node, to.offset);
  return range;
}
