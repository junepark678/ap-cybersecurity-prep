// Map a single DOM range to the renderer's text model, including after marks split a run.
import {
  ANNOTATIONS_ATTRIBUTE, BLOCK_ATTRIBUTE, FIGURE_ATTRIBUTE, SCOPE_ATTRIBUTE, pointAt, rangeFor, rangeOffsets, runsOf, scopeOf,
  validTextRange, type Anchor,
} from '../render/dom-contract';

export interface AnnotationTarget { element: Element; anchor: Anchor }

const editor = 'textarea, input, select, [role="textbox"], [contenteditable]:not([contenteditable="false"])';
const excluded = editor + ', button, [data-apcy-no-annotate]';
const elementOf = (node: Node) => node.nodeType === 1 ? node as Element : node.parentElement;
const blockOf = (node: Node) => elementOf(node)?.closest('[' + BLOCK_ATTRIBUTE + ']')?.getAttribute(BLOCK_ATTRIBUTE);

/**
 * Whether a boundary point lies inside a figure: on its image, in its caption or in its description (ADR 0008). Its
 * words are not text of the scope, so a selection with an end there is refused. A point on the figure's own edge,
 * just before or after everything it holds, is beside it and not inside.
 */
function inFigure(node: Node, offset: number): boolean {
  const figure = elementOf(node)?.closest('[' + FIGURE_ATTRIBUTE + ']');
  return !!figure && !(node === figure && (offset === 0 || offset === figure.childNodes.length));
}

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
  if (inFigure(startContainer, range.startOffset) || inFigure(endContainer, range.endOffset)) return null;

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

/** A whole block of a scope as an annotation target, with the block's element for placing and measuring it. */
export interface BlockTarget extends AnnotationTarget { block: Element }

/**
 * Each block of an annotatable scope that holds text, as a target over all of that text, in document order (#452,
 * ADR 0007). This is what Annotate offers when nothing is selected, since the keyboard alone cannot select text where
 * the engine has no caret browsing. A block holding only whitespace offers nothing.
 */
export function blockTargets(element: Element): BlockTarget[] {
  const scope = element.getAttribute(ANNOTATIONS_ATTRIBUTE);
  if (!scope) return [];
  const spans = new Map<string, { block: Element; start: number; end: number }>();
  for (const run of runsOf(element)) {
    const block = run.element.closest('[' + BLOCK_ATTRIBUTE + ']');
    const path = block?.getAttribute(BLOCK_ATTRIBUTE);
    if (!block || !path || !element.contains(block)) continue;
    const span = spans.get(path);
    if (span) span.end = run.end;
    else spans.set(path, { block, start: run.start, end: run.end });
  }
  return [...spans].flatMap(([path, { block, start, end }]) => {
    const anchor = { scope, startBlock: path, endBlock: path, start, end };
    return restoreAnchor(element, anchor) ? [{ element, anchor, block }] : [];
  });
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
