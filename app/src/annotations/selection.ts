// Selection boundaries are in document order even when the user dragged backwards.
// Use the renderer's offset model throughout, including after a run has been split.
import {
  ANNOTATIONS_ATTRIBUTE, BLOCK_ATTRIBUTE, SCOPE_ATTRIBUTE, pointAt, rangeFor, rangeOffsets, runsOf, scopeOf, type Anchor,
} from '../render/dom-contract';

const editor = 'textarea, input, select, [role="textbox"], [contenteditable]:not([contenteditable="false"])';
const blockOf = (node: Node) => node.parentElement?.closest('[' + BLOCK_ATTRIBUTE + ']')?.getAttribute(BLOCK_ATTRIBUTE);

/**
 * DEC-47: accept a single nonblank range within one opted-in Blocks instance.
 * Reject both directions across a scope boundary, even between two views of the same source.
 */
export function selectionAnchor(selection: Selection | null): Anchor | null {
  if (!selection || selection.rangeCount !== 1 || selection.isCollapsed) return null;
  const range = selection.getRangeAt(0);
  const scope = scopeOf(range.startContainer);
  if (!scope || scopeOf(range.endContainer) !== scope) return null;
  const key = scope.getAttribute(ANNOTATIONS_ATTRIBUTE);
  // Text fields can leave the previous document selection intact while their own text is selected.
  if (!key || scope.closest(editor) || scope.ownerDocument.activeElement?.closest(editor)) return null;
  for (const excluded of scope.querySelectorAll(editor + ', button, [' + SCOPE_ATTRIBUTE + ']'))
    if (range.intersectsNode(excluded)) return null;

  const runs = runsOf(scope);
  const offsets = rangeOffsets(scope, range, runs);
  if (!offsets) return null;
  const { start, end } = offsets;
  if (!runs.map(run => run.text.data).join('').slice(start, end).trim()) return null;
  const from = pointAt(scope, start, 'start', runs);
  const to = pointAt(scope, end, 'end', runs);
  const startBlock = from && blockOf(from.node);
  const endBlock = to && blockOf(to.node);
  return startBlock && endBlock ? { scope: key, startBlock, endBlock, start, end } : null;
}

/** Resolve against the current DOM for reading or positioning, without touching the user's selection. */
export function restoreAnchor(scope: Element, anchor: Anchor): Range | null {
  if (scope.getAttribute(ANNOTATIONS_ATTRIBUTE) !== anchor.scope) return null;
  if (!Number.isSafeInteger(anchor.start) || !Number.isSafeInteger(anchor.end)) return null;
  const range = rangeFor(scope, anchor.start, anchor.end);
  if (!range || blockOf(range.startContainer) !== anchor.startBlock || blockOf(range.endContainer) !== anchor.endBlock) return null;
  return range;
}
