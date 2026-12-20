// Map a single DOM range to the renderer's text model, including after marks split a run.
import {
  ANNOTATIONS_ATTRIBUTE, BLOCK_ATTRIBUTE, SCOPE_ATTRIBUTE, pointAt, rangeFor, rangeOffsets, runsOf, scopeOf,
  validTextRange, type Anchor,
} from '../render/dom-contract';

export interface AnnotationTarget { element: Element; anchor: Anchor }

const editor = 'textarea, input, select, [role="textbox"], [contenteditable]:not([contenteditable="false"])';
const excluded = editor + ', button, [data-apcy-no-annotate]';
const elementOf = (node: Node) => node.nodeType === 1 ? node as Element : node.parentElement;
const blockOf = (node: Node) => elementOf(node)?.closest('[' + BLOCK_ATTRIBUTE + ']')?.getAttribute(BLOCK_ATTRIBUTE);

/**
 * DEC-47, DEC-53. In document order, clip to the start scope, falling back to the end scope
 * if the first has no eligible, nonblank text. A triple-click can end at the next heading.
 * Keep the element for validation at Save. Only the anchor goes into the engine.
 */
export function captureSelection(selection: Selection | null): AnnotationTarget | null {
  if (!selection || selection.rangeCount !== 1 || selection.isCollapsed) return null;
  const range = selection.getRangeAt(0);
  const { startContainer, endContainer } = range;
  // Text fields can retain a stale document selection while their own text is selected.
  if (startContainer.ownerDocument?.activeElement?.closest(editor) ||
      elementOf(startContainer)?.closest(excluded) || elementOf(endContainer)?.closest(excluded)) return null;

  for (const element of new Set([scopeOf(startContainer), scopeOf(endContainer)])) {
    const scope = element?.getAttribute(ANNOTATIONS_ATTRIBUTE);
    if (!element || !scope) continue;
    for (const child of element.querySelectorAll(excluded + ', [' + SCOPE_ATTRIBUTE + ']'))
      if (range.intersectsNode(child)) return null;

    const runs = runsOf(element);
    const offsets = rangeOffsets(element, range, runs);
    if (!offsets) continue;
    const text = runs.map(run => run.data).join('');
    if (!validTextRange(text, offsets)) return null;
    const { start, end } = offsets;
    if (!text.slice(start, end).trim()) continue;
    const from = pointAt(element, start, 'start', runs);
    const to = pointAt(element, end, 'end', runs);
    const startBlock = from && blockOf(from.node);
    const endBlock = to && blockOf(to.node);
    if (!startBlock || !endBlock) return null;
    return { element, anchor: { scope, startBlock, endBlock, start, end } };
  }
  return null;
}

/** Where a press on a choice began: the click that ends it tells a choice from a drag that selected text. */
export interface PressStart { x: number; y: number }

/** True while the student has text selected inside `element`: a drag to select words for Annotate is not a choice. */
export function selectingTextIn(element: Element): boolean {
  const selection = element.ownerDocument.getSelection();
  return !!selection && !selection.isCollapsed && !!selection.anchorNode && element.contains(selection.anchorNode);
}

/**
 * One pointer gesture on a choice whose text can be selected. `start` is where the latest press began; `first` is the
 * choice the gesture's first click went to, with that choice's state from before the click.
 */
export interface ChoiceGesture<T> { start: PressStart | null; first: { element: Element; before: T } | null }

export const choiceGesture = <T>(): ChoiceGesture<T> => ({ start: null, first: null });

/** Remember where a press on a choice began. */
export function pressChoice(gesture: ChoiceGesture<unknown>, event: PointerEvent): void {
  gesture.start = { x: event.clientX, y: event.clientY };
}

/** What a click on a choice does: choose it, nothing, or put back the state from before its gesture began. */
export type ChoiceClick<T> = { act: 'choose' } | { act: 'none' } | { act: 'restore'; before: T };

/**
 * Decide a click on a choice (ADR 0005 section 5). A plain click chooses at once, with no wait, and keys never come
 * here. A drag that selects text in the choice chooses nothing; browsers can keep the highlighted text through the next
 * click, so that click still chooses. A double or triple click selects words only at its second press, after its first
 * click has chosen, so the click that ends with text selected in the choice returns the state from before the first
 * click, once, for the caller to put back. A double click that selects nothing (on the letter) is two clicks, as
 * before. `now` is the choice's state as this click finds it. The question screen's choices and the formula lab's
 * labelled radios both ask this.
 */
export function clickChoice<T>(gesture: ChoiceGesture<T>, event: MouseEvent, element: Element, now: T): ChoiceClick<T> {
  const start = gesture.start;
  gesture.start = null;
  const selecting = selectingTextIn(element);
  // A click that counts no repeat (`detail` 0, as assistive technology may send) is a click of its own.
  if (!(event.detail > 1)) {
    const dragged = !!start && Math.hypot(event.clientX - start.x, event.clientY - start.y) >= 2;
    gesture.first = dragged && selecting ? null : { element, before: now };
    return gesture.first ? { act: 'choose' } : { act: 'none' };
  }
  if (!selecting) return { act: 'choose' };
  const first = gesture.first;
  gesture.first = null;
  return first?.element === element ? { act: 'restore', before: first.before } : { act: 'none' };
}

export function selectionAnchor(selection: Selection | null): Anchor | null {
  return captureSelection(selection)?.anchor ?? null;
}

/** Resolve against the current DOM for reading or positioning, without touching the user's selection. */
export function restoreAnchor(scope: Element, anchor: Anchor): Range | null {
  if (scope.getAttribute(ANNOTATIONS_ATTRIBUTE) !== anchor.scope) return null;
  const runs = runsOf(scope);
  const text = runs.map(run => run.data).join('');
  if (!validTextRange(text, anchor) || !text.slice(anchor.start, anchor.end).trim()) return null;
  const range = rangeFor(scope, anchor.start, anchor.end, runs);
  if (!range || blockOf(range.startContainer) !== anchor.startBlock || blockOf(range.endContainer) !== anchor.endBlock) return null;
  return range;
}
