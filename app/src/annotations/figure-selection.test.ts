// @vitest-environment jsdom
// Selections and v2 figures (#448; ADR 0007, ADR 0008): a figure's image, caption and description are not text of the
// scope, so a selection with an end in one is refused, and one around a figure takes only the text beside it.
import { afterEach, describe, expect, it } from 'vitest';
import { FIGURE_ATTRIBUTE } from '../render/dom-contract';
import { drawVersioned, unmount } from '../testing/annotation-view';
import { blockTargets, captureSelection } from './index';

const host = document.createElement('div');
document.body.append(host);
afterEach(() => {
  document.getSelection()!.removeAllRanges();
  unmount(host);
});

const SCOPE = 'P:fx-figure-m1-q01:stem';
const blocks = [
  { type: 'paragraph', text: 'Before \\(x\\) here.' },
  {
    type: 'figure', src: 'figures/graph.svg', sha256: 'a'.repeat(64), alt: 'Graph of f through four points.',
    long_description: 'The graph rises from the origin.\nIt then falls to the axis.', caption: 'Figure 1. The graph of f',
  },
  { type: 'paragraph', text: 'After the figure.' },
] as Parameters<typeof drawVersioned>[1];

const draw = () => drawVersioned(host, blocks, { scope: SCOPE, records: [] }, SCOPE);
const textIn = (element: Element) => document.createTreeWalker(element, NodeFilter.SHOW_TEXT).nextNode() as Text;
function select(start: Node, startOffset: number, end: Node, endOffset: number) {
  const range = document.createRange();
  range.setStart(start, startOffset);
  range.setEnd(end, endOffset);
  const selection = document.getSelection()!;
  selection.removeAllRanges();
  selection.addRange(range);
  return captureSelection(selection);
}

describe('selections and figures (ADR 0007, ADR 0008)', () => {
  it('refuse a selection that starts or ends in the caption, the description or the image box', () => {
    const scope = draw();
    const before = textIn(scope.querySelector('[data-apcy-block="0"] .Blocks__text')!);
    const after = textIn(scope.querySelector('[data-apcy-block="2"] .Blocks__text')!);
    const caption = textIn(scope.querySelector('figcaption')!);
    const description = textIn(scope.querySelector('details p')!);
    const summary = textIn(scope.querySelector('summary')!);
    const box = scope.querySelector('.PlanFigure__scroll')!;
    expect(select(before, 0, caption, 4)).toBeNull();
    expect(select(caption, 0, after, 5)).toBeNull();
    expect(select(caption, 0, caption, 6)).toBeNull();
    expect(select(before, 0, description, 3)).toBeNull();
    expect(select(summary, 0, after, 5)).toBeNull();
    expect(select(box, 0, after, 5)).toBeNull();
  });

  it('allow a selection of the text around a figure, which takes none of it', () => {
    const scope = draw();
    const before = textIn(scope.querySelector('[data-apcy-block="0"] .Blocks__text')!);
    const after = textIn(scope.querySelector('[data-apcy-block="2"] .Blocks__text')!);
    const target = select(before, 0, after, 5);
    expect(target?.anchor).toEqual({ scope: SCOPE, startBlock: '0', endBlock: '2', start: 0, end: 'Before \\(x\\) here.After'.length });
    // A point on the figure's own edge is beside it, not in it.
    const figureBlock = scope.querySelector(`[${FIGURE_ATTRIBUTE}]`)!;
    expect(select(before, 0, figureBlock, 0)?.anchor).toMatchObject({ start: 0, end: 'Before \\(x\\) here.'.length, endBlock: '0' });
  });

  it('offer no block target for a figure when nothing is selected', () => {
    const scope = draw();
    expect(blockTargets(scope).map(target => target.anchor.startBlock)).toEqual(['0', '2']);
  });
});
