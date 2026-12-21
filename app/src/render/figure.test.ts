// @vitest-environment jsdom
// v2 figure blocks (#448, ADR 0008): an image of a package file, its caption and its long description, none of which
// is text of the scope. The selection rules for figures are in annotations/figure-selection.test.ts.
import { h, render } from 'preact';
import { afterEach, describe, expect, it } from 'vitest';
import type { VersionedBlock } from '../content/versioned';
import { mathText } from '../text/math';
import { FIGURE_ATTRIBUTE, scopeText } from './dom-contract';
import { VersionedBlocks, versionedFigureUrl, type FigureSource } from './VersionedBlocks';
import { planVersioned, planVersionedText } from './versioned-plan';

const host = document.createElement('div');
document.body.append(host);
afterEach(() => {
  document.getSelection()!.removeAllRanges();
  render(null, host);
});

const SCOPE = 'P:fx-figure-m1-q01:stem';
const SHA = 'a'.repeat(64);
const figure = {
  type: 'figure', src: 'figures/graph.svg', sha256: SHA, alt: 'Graph of f through four points.',
  long_description: 'The graph rises from the origin.\nIt then falls to the axis.', caption: 'Figure 1. The graph of f',
};
const blocks = [
  { type: 'paragraph', text: 'Before \\(x\\) here.' },
  figure,
  { type: 'paragraph', text: 'After the figure.' },
] as VersionedBlock[];
const source: FigureSource = { directory: 'exams/fx-figure', inventory: { 'figures/graph.svg': SHA } };

/** `null` draws with no figure source at all. */
function draw(figures: FigureSource | null = source, content = blocks, scope = SCOPE) {
  render(h(VersionedBlocks, { blocks: content, scope, figures: figures ?? undefined, annotations: { scope, records: [] } }), host);
  return host.firstElementChild!;
}
const settle = () => new Promise(resolve => setTimeout(resolve, 0));

describe('figure blocks', () => {
  it('add no runs and no offsets to the scope', () => {
    const planned = planVersioned(blocks);
    expect(planVersionedText(planned)).toBe('Before \\(x\\) here.After the figure.');
    expect(planned[1]).toEqual({
      type: 'figure', path: '1', src: 'figures/graph.svg', sha256: SHA, alt: 'Graph of f through four points.',
      description: ['The graph rises from the origin.', 'It then falls to the axis.'], caption: 'Figure 1. The graph of f',
    });
    const scope = draw();
    expect(scopeText(scope)).toBe('Before \\(x\\) here.After the figure.');
    expect(scope.querySelector(`[${FIGURE_ATTRIBUTE}] [data-apcy-o]`)).toBeNull();
  });

  it('draw the image from the catalogue directory, the caption under it and the description closed after it', () => {
    const scope = draw();
    const block = scope.querySelector(`[data-apcy-block="1"]`)!;
    expect(block.hasAttribute(FIGURE_ATTRIBUTE)).toBe(true);
    const [element, details] = [...block.children];
    expect(element.tagName).toBe('FIGURE');
    const image = element.querySelector('img')!;
    expect(image.getAttribute('src')).toBe('exams/fx-figure/figures/graph.svg');
    expect(image.getAttribute('alt')).toBe('Graph of f through four points.');
    expect(image.closest('.PlanFigure__scroll')).not.toBeNull();
    expect(element.lastElementChild!.tagName).toBe('FIGCAPTION');
    expect(element.lastElementChild!.textContent).toBe('Figure 1. The graph of f');
    expect(details.tagName).toBe('DETAILS');
    expect((details as HTMLDetailsElement).open).toBe(false);
    const summary = details.querySelector('summary')!;
    expect(summary.textContent).toBe(mathText.figureDescription);
    expect(summary.getAttribute('tabindex')).toBe('0');
    expect([...details.querySelectorAll('p')].map(paragraph => paragraph.textContent))
      .toEqual(['The graph rises from the origin.', 'It then falls to the axis.']);
  });

  it('draw no caption when the block has none', () => {
    const { caption: _, ...bare } = figure;
    const scope = draw(source, [bare] as VersionedBlock[]);
    expect(scope.querySelector('figcaption')).toBeNull();
    expect(scope.querySelector('figure img')).not.toBeNull();
  });

  it('make a URL only from a catalogue directory and a file the inventory lists by the same digest', () => {
    const block = { src: 'figures/graph.svg', sha256: SHA };
    expect(versionedFigureUrl(source, block)).toBe('exams/fx-figure/figures/graph.svg');
    expect(versionedFigureUrl({ directory: 'exams/calculus-bc/may-2027/fx-figure', inventory: source.inventory }, block))
      .toBe('exams/calculus-bc/may-2027/fx-figure/figures/graph.svg');
    expect(versionedFigureUrl(undefined, block)).toBeNull();
    for (const directory of ['', 'fx-figure', 'exams', 'exams/', 'exams/../x', 'https://example.invalid/exams/x', 'exams/Fx', '/exams/x'])
      expect(versionedFigureUrl({ directory, inventory: source.inventory }, block), directory).toBeNull();
    expect(versionedFigureUrl(source, { ...block, sha256: 'b'.repeat(64) })).toBeNull();
    expect(versionedFigureUrl(source, { ...block, src: 'figures/other.svg' })).toBeNull();
    for (const src of ['figures/../plan.js', 'figures/a.png', 'data:image/svg+xml,x', 'figures/A.svg', 'toString'])
      expect(versionedFigureUrl({ ...source, inventory: { ...source.inventory, [src]: SHA } }, { src, sha256: SHA }), src).toBeNull();
  });

  it('show a box with the alt text in place of an image with no source, and the description still opens', () => {
    for (const figures of [null, { ...source, inventory: {} }]) {
      const scope = draw(figures);
      expect(scope.querySelector('img')).toBeNull();
      const box = scope.querySelector('.PlanFigure__missing')!;
      expect(box.getAttribute('role')).toBe('img');
      expect(box.getAttribute('aria-label')).toBe('Figure could not be shown: Graph of f through four points.');
      expect(box.textContent).toBe('Figure could not be shown: Graph of f through four points.');
      const details = scope.querySelector('details')!;
      details.open = true;
      expect(details.querySelectorAll('p')).toHaveLength(2);
      render(null, host);
    }
  });

  it('show the box when the image fails to load or decode', async () => {
    const scope = draw();
    scope.querySelector('img')!.dispatchEvent(new Event('error'));
    await settle();
    expect(scope.querySelector('img')).toBeNull();
    expect(scope.querySelector('.PlanFigure__missing')).not.toBeNull();
    expect(scope.querySelector('figcaption')!.textContent).toBe('Figure 1. The graph of f');
  });

  it('draw the next prompt\'s figure afresh, with its description closed and its image tried again', async () => {
    let scope = draw();
    scope.querySelector('img')!.dispatchEvent(new Event('error'));
    await settle();
    (scope.querySelector('details') as HTMLDetailsElement).open = true;
    scope = draw(source, blocks, 'P:fx-figure-m1-q02:stem');
    expect((scope.querySelector('details') as HTMLDetailsElement).open).toBe(false);
    expect(scope.querySelector('img')).not.toBeNull();
  });
});
