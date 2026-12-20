// @vitest-environment jsdom
import { afterEach, expect, it } from 'vitest';
import { scopeText } from '../render/dom-contract';
import { drawVersioned, unmount } from '../testing/annotation-view';
import { captureSelection, firstOverlap, restoreAnchor, saveAnnotation, annotationsFor, defaultStyle } from './index';

// Selections and highlights over schema-v2 formulas (#342): a formula is atomic, so an end inside it moves to its edge.
const host = document.createElement('div');
document.body.append(host);
const SCOPE = 'I:m:m1:q01:stem';
const blocks: Parameters<typeof drawVersioned>[1] = [
  { type: 'paragraph', text: 'Let \\(x^2\\) be given.' },
  { type: 'math-display', tex: '\\sqrt{2}' },
];
afterEach(() => {
  document.getSelection()!.removeAllRanges();
  unmount(host);
});

function select(start: Node, startOffset: number, end: Node, endOffset: number) {
  const range = document.createRange();
  range.setStart(start, startOffset);
  range.setEnd(end, endOffset);
  const selection = document.getSelection()!;
  selection.removeAllRanges();
  selection.addRange(range);
  return captureSelection(selection);
}

it('captures a drag that ends inside a formula as an anchor over all of it, and restores it', () => {
  const scope = drawVersioned(host, blocks, { scope: SCOPE, records: [] }, SCOPE);
  const text = scopeText(scope);
  const first = scope.querySelector('.Blocks__text')!.firstChild!;
  const inside = scope.querySelector('.Math__fallback')!.firstChild!;
  const target = select(first, 1, inside, 1);
  expect(target?.anchor).toEqual({ scope: SCOPE, startBlock: '0', endBlock: '0', start: 1, end: text.indexOf(' be given') });
  expect(restoreAnchor(scope, target!.anchor)?.toString()).toBe('et x^2');
});

it('takes a selection wholly inside a formula as the formula, in a block of its own', () => {
  const scope = drawVersioned(host, blocks, { scope: SCOPE, records: [] }, SCOPE);
  const inside = scope.querySelectorAll('.Math__fallback')[1].firstChild!;
  const target = select(inside, 1, inside, 3);
  const start = scopeText(scope).indexOf('\\sqrt{2}');
  expect(target?.anchor).toEqual({ scope: SCOPE, startBlock: '1', endBlock: '1', start, end: start + '\\sqrt{2}'.length });
});

it('saves the anchor and finds it again by any selection inside the same formula', () => {
  const scope = drawVersioned(host, blocks, { scope: SCOPE, records: [] }, SCOPE);
  const inside = () => scope.querySelector('.Math__fallback')!.firstChild!;
  const target = select(inside(), 0, inside(), 1)!;
  const change = saveAnnotation({}, { ...target, style: defaultStyle, note: '' })!;
  const store = { [change.scope]: change.payload };
  const painted = drawVersioned(host, blocks, annotationsFor(store, SCOPE), SCOPE);
  expect(painted.querySelector('mark.Math')?.getAttribute('data-apcy-atom')).toBe('\\(x^2\\)');
  const again = select(inside(), 2, inside(), 3)!;
  expect(firstOverlap(store, again)?.order).toBe(1);
});
