// @vitest-environment jsdom
import { h, render } from 'preact';
import { afterEach, describe, expect, it, vi } from 'vitest';
import type { VersionedBlock } from '../content/versioned';
import { offsetAt, passageText, pointAt, rangeFor, runsOf, scopeText, type Anchor, type AnnotationLayer } from './dom-contract';
import { VersionedBlocks, versionedWithSeparateStops } from './VersionedBlocks';
import { planVersioned, planVersionedText } from './versioned-plan';

const host = document.createElement('div');
document.body.append(host);
afterEach(() => {
  document.getSelection()!.removeAllRanges();
  render(null, host);
});

const SCOPE = 'I:m:m1:q01:stem';
const blocks: VersionedBlock[] = [
  { type: 'paragraph', text: 'Let \\(x^2\\) be given and \\[y = \\frac{1}{2}\\] hold.' },
  { type: 'math-display', tex: '\\sqrt{2}', alt: 'root two' },
  { type: 'table', columns: ['n', 'value'], rows: [['1', '\\(\\sum_{k=1}^{n} k\\)']] },
  { type: 'diagram', kind: 'flow', alt: 'Two steps', data: { nodes: [{ id: 'a', label: 'Start \\(a\\)' }, { id: 'b', label: 'End' }], edges: [{ from: 'a', to: 'b' }] } },
] as VersionedBlock[];
const text = planVersionedText(planVersioned(blocks));
const at = (needle: string) => text.indexOf(needle);

function draw(annotations?: AnnotationLayer) {
  render(h(VersionedBlocks, { blocks, scope: SCOPE, annotations: annotations ?? { scope: SCOPE, records: [] } }), host);
  return host.firstElementChild!;
}
const atoms = (scope: Element) => [...scope.querySelectorAll('[data-apcy-atom]')];
/** Every element with its attributes, and the text, in document order. */
const signature = (root: Element) => [...root.querySelectorAll('*')]
  .map(element => `${element.tagName}[${[...element.attributes].map(attribute => `${attribute.name}=${attribute.value}`).join(' ')}]`)
  .join('|') + root.textContent;
const highlight = (start: number, end: number, order = 1, startBlock = '0', endBlock = startBlock) =>
  ({ anchor: { scope: SCOPE, start, end, startBlock, endBlock }, style: { colour: 'yellow', underline: false }, order }) as const;

describe('formulas in the DOM', () => {
  it('holds exactly the planned text, each formula as one atom of its source', () => {
    const scope = draw();
    expect(scopeText(scope)).toBe(text);
    expect(atoms(scope).map(atom => atom.getAttribute('data-apcy-atom'))).toEqual(
      ['\\(x^2\\)', '\\[y = \\frac{1}{2}\\]', '\\sqrt{2}', '\\(\\sum_{k=1}^{n} k\\)', '\\(a\\)']);
    expect(runsOf(scope).filter(run => !run.text).map(run => run.spoken)).toEqual(
      ['x squared', 'y equals 1 over 2', 'root two', 'the sum from k equals 1 to n of k', 'a']);
  });

  it('draws the linear form, read by its words, where the engine lays out no MathML', () => {
    const scope = draw();
    expect(scope.querySelector('math')).toBeNull();
    const fallback = [...scope.querySelectorAll('.Math__fallback')];
    expect(fallback.map(item => item.textContent)).toEqual(['x^2', 'y = 1/2', 'sqrt(2)', 'sum_(k = 1)^n k', 'a']);
    expect(fallback.every(item => item.getAttribute('role') === 'math')).toBe(true);
    expect(fallback[2].getAttribute('aria-label')).toBe('root two');
  });

  it('sets display formulas on lines of their own that scroll sideways rather than clip', () => {
    const scope = draw();
    const display = [...scope.querySelectorAll('.Math--display')];
    expect(display.map(item => item.getAttribute('data-apcy-atom'))).toEqual(['\\[y = \\frac{1}{2}\\]', '\\sqrt{2}']);
    expect(display.every(item => item.parentElement!.classList.contains('Math__scroll'))).toBe(true);
    expect(scope.querySelectorAll('.Math--inline')).toHaveLength(3);
  });

  it('keeps closing punctuation with the inline formula before it, and only that punctuation (#435)', () => {
    const source = 'Is \\(v = 1\\). Then \\(x\\), and \\(y\\)?! done. \\(z\\)';
    const one: VersionedBlock[] = [{ type: 'paragraph', text: source }] as VersionedBlock[];
    render(h(VersionedBlocks, { blocks: one, scope: SCOPE }), host);
    const scope = host.firstElementChild!;
    expect(scopeText(scope)).toBe(source);
    const groups = [...scope.querySelectorAll('.Math__attach')];
    expect(groups.map(group => [group.querySelector('[data-apcy-atom]')!.getAttribute('data-apcy-atom'), group.lastElementChild!.textContent]))
      .toEqual([['\\(v = 1\\)', '.'], ['\\(x\\)', ','], ['\\(y\\)', '?!']]);
    expect(groups.every(group => group.lastElementChild!.classList.contains('Blocks__text'))).toBe(true);
    expect(scope.querySelectorAll('[data-apcy-atom]')).toHaveLength(4);
    expect(atoms(scope).find(atom => atom.getAttribute('data-apcy-atom') === '\\(z\\)')!.closest('.Math__attach')).toBeNull();
  });

  it('reads tables by header and diagrams step by step', () => {
    const scope = draw();
    expect([...scope.querySelectorAll('th')].map(cell => cell.getAttribute('scope'))).toEqual(['col', 'col']);
    const figure = scope.querySelector('figure.Flow')!;
    expect(figure.getAttribute('role')).toBe('group');
    expect(figure.getAttribute('aria-label')).toBe('Diagram: Two steps');
    expect([...figure.querySelectorAll('li')].map(step => step.getAttribute('data-step'))).toEqual(['1', '2']);
    expect([...figure.querySelectorAll('.Flow__label')].map(label => label.getAttribute('data-n'))).toEqual(['Step 1', 'Step 2']);
    expect([...figure.querySelectorAll('.Flow__links')].map(item => item.textContent)).toEqual(['Leads to step 2', 'End of diagram']);
  });
});

describe('selection over formulas', () => {
  it('takes a whole formula when a selection starts or ends inside it', () => {
    const scope = draw();
    const inside = scope.querySelector('.Math__fallback')!.firstChild!;
    expect(offsetAt(scope, inside, 1, 'start')).toBe(at('\\(x^2\\)'));
    expect(offsetAt(scope, inside, 1, 'end')).toBe(at('\\(x^2\\)') + '\\(x^2\\)'.length);
  });

  it('has no DOM point inside a formula, only at its edges', () => {
    const scope = draw();
    const start = at('\\(x^2\\)');
    expect(pointAt(scope, start + 2, 'start')).toBeNull();
    const before = pointAt(scope, start, 'start')!;
    const atom = atoms(scope)[0];
    expect(before.node).toBe(atom.parentNode);
    expect(before.node.childNodes[before.offset]).toBe(atom);
    const range = rangeFor(scope, start, start + '\\(x^2\\)'.length)!;
    expect(range.toString()).toBe('x^2');
  });

  it('quotes a formula by its words', () => {
    const plan = planVersioned(blocks);
    const runs = plan[0].type === 'paragraph' ? plan[0].text : [];
    expect(passageText(runs, { start: 0, end: at(' be given') })).toBe('Let x squared');
  });
});

describe('highlights over formulas', () => {
  it('paints a highlighted formula whole as one mark', () => {
    const start = at('\\(x^2\\)');
    const scope = draw({ scope: SCOPE, records: [highlight(start, start + '\\(x^2\\)'.length)] });
    const mark = scope.querySelector('mark.Math')!;
    expect(mark.getAttribute('data-apcy-atom')).toBe('\\(x^2\\)');
    expect(mark.getAttribute('data-apcy-mark')).toBe('1');
    expect(mark.getAttribute('aria-label')).toBe('Edit highlight 1 “x squared”');
    expect(mark.getAttribute('tabindex')).toBe('0');
    expect(scopeText(scope)).toBe(text);
  });

  it('paints text and formula together across a block', () => {
    const start = at('be given');
    const end = at(' hold.');
    const scope = draw({ scope: SCOPE, records: [highlight(start, end)] });
    const painted = [...scope.querySelectorAll('[data-apcy-mark~="1"]')];
    expect(painted.map(item => item.getAttribute('data-apcy-atom') ?? item.textContent)).toEqual(['be given and ', '\\[y = \\frac{1}{2}\\]']);
  });

  it('paints nothing for an anchor that cuts a formula', () => {
    const start = at('\\(x^2\\)');
    const scope = draw({ scope: SCOPE, records: [highlight(0, start + 2), highlight(start + 3, at(' hold.'), 2)] });
    expect(scope.querySelectorAll('mark')).toHaveLength(0);
    expect(scopeText(scope)).toBe(text);
  });

  it('paints a formula in a table cell and in a diagram step', () => {
    const cell = at('\\(\\sum');
    const label = at('\\(a\\)');
    const scope = draw({ scope: SCOPE, records: [highlight(cell, cell + '\\(\\sum_{k=1}^{n} k\\)'.length, 1, '2'), highlight(label, label + 6, 2, '3')] });
    expect([...scope.querySelectorAll('mark.Math')].map(mark => mark.getAttribute('data-apcy-atom'))).toEqual(['\\(\\sum_{k=1}^{n} k\\)', '\\(a\\)']);
  });

  it('returns stops separately for a choice whose control sits beside it', () => {
    const start = at('\\(x^2\\)');
    const { stops } = versionedWithSeparateStops({ blocks, scope: SCOPE, annotations: { scope: SCOPE, records: [highlight(start, start + 7)] } });
    expect(stops.map(stop => stop.order)).toEqual([1]);
  });

  it('keeps every highlight whose ends sit at formula edges after a fresh render', () => {
    const anchor: Anchor = { scope: SCOPE, start: at('\\sqrt{2}'), end: at('\\sqrt{2}') + '\\sqrt{2}'.length, startBlock: '1', endBlock: '1' };
    const first = draw({ scope: SCOPE, records: [{ anchor, style: { colour: 'blue', underline: true }, order: 4 }] });
    const before = signature(first);
    render(null, host);
    const again = draw({ scope: SCOPE, records: [{ anchor, style: { colour: 'blue', underline: true }, order: 4 }] });
    expect(signature(again)).toBe(before);
    expect(again.querySelector('mark.Math')!.className).toBe('Math Math--display Blocks__mark Blocks__mark--blue Blocks__mark--underline');
  });
});

describe('scroll boxes', () => {
  /** A resize observer that records what it watches and never calls back, so only the box's own refresh can measure. */
  function recordObservers() {
    const watched = new Set<Element>();
    vi.stubGlobal('ResizeObserver', class {
      private targets: Element[] = [];
      observe(target: Element) { this.targets.push(target); watched.add(target); }
      unobserve() {}
      disconnect() { for (const target of this.targets) watched.delete(target); this.targets = []; }
    });
    return watched;
  }
  const settle = () => new Promise<void>(resolve => { setTimeout(resolve, 0); });
  const sqrt: Anchor = { scope: SCOPE, start: at('\\sqrt{2}'), end: at('\\sqrt{2}') + '\\sqrt{2}'.length, startBlock: '1', endBlock: '1' };
  const drawWith = (content: VersionedBlock[], records: AnnotationLayer['records'] = []) =>
    render(h(VersionedBlocks, { blocks: content, scope: SCOPE, annotations: { scope: SCOPE, records } }), host);

  it('keeps watching the formula a highlight redraws, and measures a wider formula put in its place', async () => {
    const watched = recordObservers();
    try {
      drawWith(blocks);
      const box = host.querySelectorAll<HTMLElement>('.Math__scroll')[1];
      // jsdom lays nothing out: the box's content is as wide as its text, in a box 100px wide.
      Object.defineProperty(box, 'scrollWidth', { get: () => box.textContent!.length * 10 });
      Object.defineProperty(box, 'clientWidth', { get: () => 100 });
      const current = () => box.firstElementChild!;
      expect(watched.has(current())).toBe(true);
      // Highlight the formula, then remove the highlight: each redraws its run as a new element.
      for (const records of [[{ anchor: sqrt, style: { colour: 'yellow' as const, underline: false }, order: 1 }], []]) {
        const before = current();
        drawWith(blocks, records);
        await settle();
        expect(current()).not.toBe(before);
        expect(watched.has(current()), 'the run drawn now is watched').toBe(true);
        expect([...watched].every(element => element.isConnected), 'nothing detached is watched').toBe(true);
      }
      expect(box.hasAttribute('data-wide')).toBe(false);
      // The next question puts a wider formula in the same box: it scrolls and takes focus.
      drawWith(blocks.map((block, index) => (index === 1 ? { type: 'math-display', tex: 'a + b + c + d + e + f + g + h' } as VersionedBlock : block)));
      await settle();
      expect(host.querySelectorAll('.Math__scroll')[1]).toBe(box);
      expect(box.hasAttribute('data-wide')).toBe(true);
      expect(box.tabIndex).toBe(0);
      expect(box.getAttribute('role')).toBe('region');
    } finally {
      vi.unstubAllGlobals();
    }
  });
});
