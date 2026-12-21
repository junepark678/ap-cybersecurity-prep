// @vitest-environment jsdom
import { afterEach, describe, expect, it } from 'vitest';
import { scopeText } from '../render/dom-contract';
import { drawVersioned, unmount } from '../testing/annotation-view';
import {
  annotationsFor, blockTargets, canAddAnnotation, captureSelection, defaultStyle, firstOverlap, parsePlanScope,
  planAnnotationEdit, planAnnotationStore, planScope, planSurface, removeAnnotation, restoreAnchor, saveAnnotation,
  updateAnnotation, type PlanRecord,
} from './index';

// ADR 0007 (#452): a plan item's highlights through the annotate tool's store, keyed `P:<item id>:<surface>`.
const host = document.createElement('div');
const other = document.createElement('div');
document.body.append(host, other);
afterEach(() => {
  document.getSelection()!.removeAllRanges();
  unmount(host);
  unmount(other);
});

const ITEM = 'fx-math-m1-q08';
const STEM = planScope(ITEM, planSurface.stem);
type Blocks = Parameters<typeof drawVersioned>[1];
const stem = [
  { type: 'paragraph', text: 'Let \\(x^2\\) be given.' },
  { type: 'math-display', tex: '\\sqrt{2}' },
  { type: 'paragraph', text: 'Then read the table.' },
  { type: 'table', columns: ['n', 'value'], rows: [['1', '\\(a\\)'], ['2', 'b']] },
  { type: 'diagram', kind: 'flow', alt: 'Two steps', data: { nodes: [{ id: 'a', label: 'Start' }, { id: 'b', label: 'End \\(z\\)' }], edges: [{ from: 'a', to: 'b' }] } },
  { type: 'paragraph', text: '   ' },
] as Blocks;

const record = (order: number, start = 0, end = 3, note = ''): PlanRecord =>
  ({ anchor: { startBlock: '0', endBlock: '0', start, end }, style: { colour: 'yellow', underline: false }, note, order });
const payload = (scopes: Record<string, PlanRecord[]>) => ({ v: 1 as const, scopes });

function select(start: Node, startOffset: number, end: Node, endOffset: number) {
  const range = document.createRange();
  range.setStart(start, startOffset);
  range.setEnd(end, endOffset);
  const selection = document.getSelection()!;
  selection.removeAllRanges();
  selection.addRange(range);
  return captureSelection(selection);
}
const textNodes = (element: Element) => {
  const walker = document.createTreeWalker(element, NodeFilter.SHOW_TEXT);
  const nodes: Text[] = [];
  while (walker.nextNode()) nodes.push(walker.currentNode as Text);
  return nodes;
};
const containing = (element: Element, needle: string) => textNodes(element).find(node => node.data.includes(needle))!;

describe('plan keys', () => {
  it('names an item surface and reads it back', () => {
    expect(planScope(ITEM, planSurface.choice('C'))).toBe('P:fx-math-m1-q08:choice:C');
    for (const surface of ['stem', 'passage', 'choice:A', 'choice:Z'])
      expect(parsePlanScope(planScope(ITEM, surface))).toEqual({ item: ITEM, surface });
  });

  it.each(['I:m:m1:q01:stem', 'II:B:i', 'P:' + ITEM, 'P::stem', 'P:' + ITEM + ':directions', 'P:' + ITEM + ':choice:c',
    'P:' + ITEM + ':choice:AB', 'P:' + ITEM + ':stem:extra'])('reads %s as no plan surface', scope => {
    expect(parsePlanScope(scope)).toBeNull();
  });
});

describe('the store the tool reads', () => {
  it('keys each surface of each item, its anchors carrying that key, and skips anything but version 1', () => {
    const store = planAnnotationStore({
      [ITEM]: { annotations: payload({ stem: [record(2)], 'choice:B': [record(1)] }) },
      'fx-math-m1-q01': { annotations: payload({ stem: [] }) },
      'fx-math-m1-q02': { annotations: { v: 2, scopes: { stem: [record(3)] } } },
      'fx-math-m1-q03': {},
    });
    expect(Object.keys(store).sort()).toEqual(['P:fx-math-m1-q01:stem', 'P:fx-math-m1-q08:choice:B', STEM]);
    expect(annotationsFor(store, STEM).records).toEqual([{ ...record(2), anchor: { scope: STEM, ...record(2).anchor } }]);
  });

  it('orders and limits records across the whole attempt and keeps editing and removal at capacity', () => {
    const scopes = Array.from({ length: 4 }, (_, i) => [`fx-math-m1-q0${i + 1}`, Array.from({ length: 100 }, (_, n) => record(i * 100 + n + 1))] as const);
    const items = Object.fromEntries(scopes.map(([id, records]) => [id, { annotations: payload({ stem: records }) }]));
    const store = planAnnotationStore({ ...items, [ITEM]: {} });
    expect(canAddAnnotation(store)).toBe(false);
    const element = drawVersioned(host, stem, annotationsFor(store, STEM), STEM);
    const anchor = { scope: STEM, startBlock: '0', endBlock: '0', start: 0, end: 3 };
    expect(saveAnnotation(store, { element, anchor, style: defaultStyle, note: '' })).toBeNull();
    const first = planScope('fx-math-m1-q01', planSurface.stem);
    expect(updateAnnotation(store, first, 1, { note: 'kept' })?.payload.items[0].note).toBe('kept');
    expect(removeAnnotation(store, first, 1)?.payload.items).toHaveLength(99);

    const room = planAnnotationStore({ ...items, 'fx-math-m1-q04': { annotations: payload({ stem: [record(7)] }) }, [ITEM]: {} });
    const saved = saveAnnotation(room, { element, anchor, style: defaultStyle, note: '' })!;
    expect(saved.scope).toBe(STEM);
    expect(saved.payload.items.map(item => item.order)).toEqual([301]);
  });
});

describe('a change back to the item', () => {
  const items = { [ITEM]: { annotations: payload({ stem: [record(1)], 'choice:A': [record(2)] }) }, 'fx-math-m1-q01': {} };

  it('replaces only the changed surface, drops the anchor key and passes the session check', () => {
    const scope = planScope(ITEM, planSurface.choice('A'));
    const change = { scope, payload: { v: 1 as const, items: [{ ...record(2, 0, 3, 'why'), anchor: { scope, ...record(2).anchor } }] } };
    const edit = planAnnotationEdit(items, change)!;
    expect(edit).toEqual({ id: ITEM, payload: payload({ stem: [record(1)], 'choice:A': [record(2, 0, 3, 'why')] }) });
    expect(items[ITEM].annotations.scopes['choice:A'][0].note).toBe('');
  });

  it('removes a surface left empty and starts a payload for an item with none', () => {
    expect(planAnnotationEdit(items, { scope: STEM, payload: { v: 1, items: [] } })?.payload).toEqual(payload({ 'choice:A': [record(2)] }));
    const scope = planScope('fx-math-m1-q01', planSurface.stem);
    expect(planAnnotationEdit(items, { scope, payload: { v: 1, items: [{ ...record(3), anchor: { scope, ...record(3).anchor } }] } }))
      .toEqual({ id: 'fx-math-m1-q01', payload: payload({ stem: [record(3)] }) });
  });

  it('refuses a key that is not a plan surface or an item outside the attempt', () => {
    expect(planAnnotationEdit(items, { scope: 'I:m:m1:q01:stem', payload: { v: 1, items: [] } })).toBeNull();
    expect(planAnnotationEdit(items, { scope: planScope('fx-math-m2-q01', 'stem'), payload: { v: 1, items: [] } })).toBeNull();
    expect(planAnnotationEdit(items, { scope: planScope('constructor', 'stem'), payload: { v: 1, items: [] } })).toBeNull();
  });
});

describe('selections over a plan surface', () => {
  it('reads a table by headers then rows and a diagram by its labels, with nothing between strings', () => {
    const element = drawVersioned(host, stem, { scope: STEM, records: [] }, STEM);
    expect(scopeText(element)).toBe('Let \\(x^2\\) be given.\\sqrt{2}Then read the table.nvalue1\\(a\\)2bStart' + 'End \\(z\\)   ');
  });

  it('spans a display formula within one surface', () => {
    const element = drawVersioned(host, stem, { scope: STEM, records: [] }, STEM);
    const target = select(containing(element, 'Let'), 4, containing(element, 'Then'), 4)!;
    const text = scopeText(element);
    expect(target.anchor).toEqual({ scope: STEM, startBlock: '0', endBlock: '2', start: 4, end: text.indexOf(' read') });
    expect(restoreAnchor(element, target.anchor)).not.toBeNull();
    const painted = drawVersioned(host, stem, { scope: STEM, records: [{ ...target, style: defaultStyle, order: 1 }] }, STEM);
    expect([...painted.querySelectorAll('mark.Math')].map(mark => mark.getAttribute('data-apcy-atom'))).toEqual(['\\(x^2\\)', '\\sqrt{2}']);
  });

  it('clips a selection that runs from a stem into a choice to the stem', () => {
    const element = drawVersioned(host, stem.slice(0, 1), { scope: STEM, records: [] }, STEM);
    const choiceScope = planScope(ITEM, planSurface.choice('A'));
    const choice = drawVersioned(other, [{ type: 'paragraph', text: 'Choice text' }] as Blocks, { scope: choiceScope, records: [] }, choiceScope);
    const target = select(containing(element, 'Let'), 0, containing(choice, 'Choice'), 6)!;
    expect(target.anchor).toEqual({ scope: STEM, startBlock: '0', endBlock: '0', start: 0, end: scopeText(element).length });
  });

  it('refuses a selection of whitespace alone', () => {
    const element = drawVersioned(host, stem, { scope: STEM, records: [] }, STEM);
    const nodes = textNodes(element);
    const blank = nodes[nodes.length - 1];
    expect(blank.data).toBe('   ');
    expect(select(blank, 0, blank, 3)).toBeNull();
  });

  it('offers each block that holds text whole, and no blank block', () => {
    const element = drawVersioned(host, stem, { scope: STEM, records: [] }, STEM);
    const text = scopeText(element);
    const targets = blockTargets(element);
    expect(targets.map(({ anchor }) => [anchor.startBlock, text.slice(anchor.start, anchor.end)])).toEqual([
      ['0', 'Let \\(x^2\\) be given.'], ['1', '\\sqrt{2}'], ['2', 'Then read the table.'], ['3', 'nvalue1\\(a\\)2b'], ['4', 'StartEnd \\(z\\)'],
    ]);
    expect(targets.every(({ anchor }) => anchor.startBlock === anchor.endBlock && anchor.scope === STEM)).toBe(true);
  });

  it('paints and offers no record whose anchor no longer resolves, and never reopens it', () => {
    const text = 'Let \\(x^2\\) be given.';
    const inside = text.indexOf('x^2');
    const stale = [record(1, inside, inside + 6), record(2, 0, text.length + 5), { ...record(3), anchor: { startBlock: '0', endBlock: '1', start: 0, end: 3 } }];
    const store = planAnnotationStore({ [ITEM]: { annotations: payload({ stem: stale, 'choice:A': [record(4, 0, 40)] }) } });
    const element = drawVersioned(host, stem.slice(0, 1), annotationsFor(store, STEM), STEM);
    expect(element.querySelectorAll('mark')).toHaveLength(0);
    expect(firstOverlap(store, { element, anchor: { scope: STEM, startBlock: '0', endBlock: '0', start: 0, end: 3 } })).toBeUndefined();
    const choiceScope = planScope(ITEM, planSurface.choice('A'));
    const choice = drawVersioned(other, [{ type: 'paragraph', text: 'Short' }] as Blocks, annotationsFor(store, choiceScope), choiceScope);
    expect(choice.querySelectorAll('mark, [data-apcy-start]')).toHaveLength(0);
  });
});
