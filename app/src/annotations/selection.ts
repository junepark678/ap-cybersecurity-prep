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
 * Whether a click on a choice ends a text selection rather than choosing: the pointer moved 2 px or more since the
 * press began, or the click is the second of a double click, and text inside the choice is selected. Browsers can
 * keep highlighted text through the next click, so a plain click still chooses. The question screen's choices and the
 * formula lab's labelled radios (#342) both ask this.
 */
export function clickSelectsText(start: PressStart | null, event: MouseEvent, element: Element): boolean {
  const dragged = !!start && Math.hypot(event.clientX - start.x, event.clientY - start.y) >= 2;
  return (dragged || event.detail > 1) && selectingTextIn(element);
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
